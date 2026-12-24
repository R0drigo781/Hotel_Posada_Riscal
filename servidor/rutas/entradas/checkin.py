"""Check-in: validación de los datos y registro."""
import traceback
from datetime import datetime
from decimal import Decimal

import mysql.connector
from flask import Blueprint, jsonify

from servidor import conexiones
from servidor.disponibilidad import CONSULTA_TRASLAPE, bloquear_habitacion
from servidor.validaciones import MAXIMO_SMALLINT, a_decimal, entero, fmt_fecha, leer_json

bp = Blueprint('checkin', __name__)


# Tamaño de las columnas de texto del check-in. Con sql_mode vacío MySQL
# recortaría en silencio lo que pase de aquí, así que se rechaza antes.
_LIMITES_TEXTO_CHECKIN = {
    'nombre': ('El nombre', 50),
    'email': ('El email', 30),
    'telefono': ('El teléfono', 15),
    'matricula': ('La matrícula', 20),
    'NombreGrupo': ('El nombre del grupo', 30),
}

_TOLERANCIA_COBRO = Decimal('0.01')


def _validar_datos_checkin(datos):
    """Revisa lo que manda la pantalla de check-in, sin tocar la base.

    Devuelve (valores, None) si todo está bien o (None, mensaje) si no.
    Las noches se calculan aquí a partir de las fechas; el precio se toma
    después de la base (ver RealizarCheckIn).
    """
    textos = {}
    for campo, (etiqueta, maximo) in _LIMITES_TEXTO_CHECKIN.items():
        valor = datos.get(campo)
        valor = '' if valor is None else str(valor).strip()
        if len(valor) > maximo:
            return None, f'{etiqueta} no puede tener más de {maximo} caracteres.'
        textos[campo] = valor
    if not textos['nombre']:
        return None, 'El nombre del huésped es obligatorio.'

    try:
        fecha_entrada = datetime.strptime(str(datos.get('fechaEntrada')), '%Y-%m-%d').date()
        fecha_salida = datetime.strptime(str(datos.get('fechaSalida')), '%Y-%m-%d').date()
    except ValueError:
        return None, 'Las fechas de entrada y salida no son válidas.'
    noches = (fecha_salida - fecha_entrada).days
    if noches <= 0:
        return None, 'La fecha de salida debe ser posterior a la de entrada.'
    if noches > MAXIMO_SMALLINT:
        return None, 'La estancia es demasiado larga.'
    noches_pantalla = datos.get('no_noches')
    if noches_pantalla is not None and entero(noches_pantalla) != noches:
        return None, (f'Las noches ({noches_pantalla}) no coinciden con las fechas '
                      f'({noches} noches). Vuelve a seleccionar las fechas.')

    num_habitacion = entero(datos.get('noHabitacion'), minimo=1, maximo=2_147_483_647)
    if num_habitacion is None:
        return None, 'El número de habitación no es válido.'
    adultos = entero(datos.get('no_adultos'), minimo=1)
    ninos = entero(datos.get('no_ninios'))
    toallas = entero(datos.get('toallas'))
    if adultos is None or ninos is None or toallas is None:
        return None, 'El número de adultos, niños o toallas no es válido.'

    pago = a_decimal(datos.get('montoPago', 0))
    if pago is None or pago < 0:
        return None, 'El monto de pago no es válido.'

    observaciones = datos.get('Observaciones')
    return {
        'nombre': textos['nombre'],
        'email': textos['email'],
        'telefono': textos['telefono'],
        'matricula': textos['matricula'],
        'nombre_grupo': textos['NombreGrupo'] or None,
        'num_habitacion': num_habitacion,
        'fecha_entrada': fecha_entrada,
        'fecha_salida': fecha_salida,
        'noches': noches,
        'adultos': adultos,
        'ninos': ninos,
        'toallas': toallas,
        'pago': pago,
        'cobro_pantalla': a_decimal(datos.get('montoCobro')),
        'observaciones': '' if observaciones is None else str(observaciones),
    }, None


@bp.route('/api/RealizarCheckIn', methods=['POST'])
def RealizarCheckIn():
    datos = leer_json()
    valores, error = _validar_datos_checkin(datos)
    if error:
        return jsonify({'success': False, 'message': error}), 400
    num_habitacion = valores['num_habitacion']
    try:
        with conexiones.conexion_sesion() as conn:
            conn.start_transaction()
            cursor = conn.cursor(dictionary=True)

            # Si dos check-ins de la misma habitación llegan juntos, el segundo
            # espera al primero y luego ve su choque.
            habitacion = bloquear_habitacion(cursor, num_habitacion)
            if not habitacion:
                return jsonify({'success': False,
                                'message': f'La habitación número {num_habitacion} no existe'}), 400
            if habitacion['Costo_noche'] is None:
                return jsonify({'success': False, 'message': (
                    f'La habitación {num_habitacion} no tiene un tipo con tarifa asignada')}), 400

            capacidad = habitacion['Numero_huespedes']
            if capacidad and valores['adultos'] + valores['ninos'] > capacidad:
                return jsonify({'success': False, 'message': (
                    f'La habitación {num_habitacion} es para {capacidad} huéspedes como máximo.')}), 400

            cursor.execute(CONSULTA_TRASLAPE,
                           (valores['fecha_salida'], valores['fecha_entrada'], num_habitacion))
            choque = cursor.fetchone()
            if choque:
                return jsonify({'success': False, 'message': (
                    f"La habitación número {num_habitacion} está ocupada del "
                    f"{fmt_fecha(choque['Fecha_entrada'])} al {fmt_fecha(choque['Fecha_salida'])}.")}), 409

            # El cobro se calcula aquí con la tarifa vigente. Si no coincide con
            # el que vio el recepcionista (p. ej. el precio cambió mientras
            # llenaba el formulario), no se registra nada.
            tarifa = Decimal(habitacion['Costo_noche'])
            costo_total = tarifa * valores['noches']
            cobro_pantalla = valores['cobro_pantalla']
            if cobro_pantalla is None or abs(cobro_pantalla - costo_total) > _TOLERANCIA_COBRO:
                return jsonify({'success': False, 'message': (
                    f"El cobro de la pantalla (${cobro_pantalla or 0:,.2f}) no coincide con la tarifa "
                    f"vigente: {valores['noches']} noche(s) × ${tarifa:,.2f} = ${costo_total:,.2f}.\n"
                    "Vuelve a escribir el número de habitación para actualizar el cobro.")}), 409

            cursor.execute(
                'insert into huespedes(Nombre, Email, Telefono, Numero_matricula) values (%s, %s, %s, %s)',
                (valores['nombre'], valores['email'], valores['telefono'], valores['matricula']))
            id_huesped = cursor.lastrowid

            # Costo_total también lo recalcula el trigger BEFORE INSERT.
            cursor.execute(
                'insert into reservaciones(Nombre_grupo, Id_huesped, Num_habitacion, Fecha_entrada, Fecha_salida, '
                'Numero_adultos, Numero_ninos, Cantidad_noches, Costo_Habitacion, Costo_total, Deposito, '
                'Cantidad_toallas, Observaciones) '
                'values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)',
                (valores['nombre_grupo'], id_huesped, num_habitacion, valores['fecha_entrada'],
                 valores['fecha_salida'], valores['adultos'], valores['ninos'], valores['noches'], tarifa,
                 costo_total, valores['pago'], valores['toallas'], valores['observaciones']))

            conn.commit()
            cursor.close()
        return jsonify({'success': True}), 200
    except mysql.connector.Error as p:
        if p.errno == 1452:
            return jsonify({'success': False, 'message': 'El grupo que intentas insertar\n no existe'}), 500
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(p)}), 500
    except Exception as e:
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(e)}), 500
