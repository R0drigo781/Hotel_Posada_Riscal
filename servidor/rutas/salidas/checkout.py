"""Check-out: cálculo de cargos y registro de la salida."""
import traceback
from datetime import date
from decimal import Decimal

from flask import Blueprint, jsonify

from servidor import conexiones
from servidor.validaciones import a_decimal, leer_json

bp = Blueprint('checkout', __name__)


# Cargos por artículos no devueltos al hacer check-out
COSTO_ARTICULO_FALTANTE = 100

CONTROLES_POR_HABITACION = 2


@bp.route('/api/BuscarEntrada_CheckOut', methods=['POST'])
def CheckOut():
    datos = leer_json()
    try:
        with conexiones.conexion_sesion() as conn:
            # Reservación pendiente (sin salida) más antigua de la habitación
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT Id_reservacion, Cantidad_toallas, DATE_FORMAT(Fecha_salida,'%Y-%m-%d') as Fecha_salida, "
                "Costo_Habitacion, Costo_total, Deposito "
                "FROM Reservaciones "
                "WHERE Num_habitacion = %s "
                "AND Id_reservacion NOT IN (SELECT Id_reservacion FROM salidas WHERE Id_reservacion IS NOT NULL) "
                "ORDER BY Fecha_entrada ASC "
                "LIMIT 1 ",
                (datos.get('no_habitacion'),))
            resultado = cursor.fetchall()
            cursor.close()

        if not resultado:
            return jsonify({"success": False, "message": 'No hay reservación pendiente de salida para este cuarto'}), 200

        id_reservacion = resultado[0]['Id_reservacion']
        toallas_emprestadas = resultado[0]['Cantidad_toallas'] or 0
        fecha_salida = resultado[0]['Fecha_salida']
        costo_hab = resultado[0]['Costo_Habitacion']
        MontoCobro = resultado[0]['Costo_total']
        Deposito = resultado[0]['Deposito']

        # Valores recibidos del frontend con defaults seguros
        try:
            toallas_regresadas = int(datos.get('toallas')) if datos.get('toallas') is not None else 0
        except Exception:
            toallas_regresadas = 0
        try:
            controles_entregados = int(datos.get('controles')) if datos.get('controles') is not None else 0
        except Exception:
            controles_entregados = 0
        llaves_entregadas = bool(datos.get('llaves')) if datos.get('llaves') is not None else True

        Adeudo = float(MontoCobro - Deposito)

        # Comparaciones para evitar errores en las cosas devueltas
        if toallas_regresadas > toallas_emprestadas:
            return jsonify({"success": False, "message": f'El huesped recibió {toallas_emprestadas} toallas'})
        if controles_entregados > CONTROLES_POR_HABITACION:
            return jsonify({"success": False, "message": f'El huesped recibió {CONTROLES_POR_HABITACION} controles'})

        # Costo adicional por artículos no devueltos
        costo_adi = (toallas_emprestadas - toallas_regresadas) * COSTO_ARTICULO_FALTANTE
        costo_adi += (CONTROLES_POR_HABITACION - controles_entregados) * COSTO_ARTICULO_FALTANTE
        if llaves_entregadas is False:
            costo_adi += COSTO_ARTICULO_FALTANTE

        valores = (id_reservacion, datos.get('no_habitacion'), llaves_entregadas,
                   toallas_regresadas, controles_entregados, datos.get('observaciones'), costo_adi)

        return jsonify({"success": True, "toallas": toallas_emprestadas, "costo_hab": costo_hab, "costo_adi": costo_adi,
                        "fecha_salida": fecha_salida, 'valores': valores, "Adeudo": Adeudo, "costo_original": MontoCobro})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "message": f'Error al buscar la reservación: {str(e)}'}), 500


@bp.route('/api/ConfirmarCheck_Out', methods=['POST'])
def RealizarCheck_out():
    datos = leer_json()
    valores = list(datos.get('valores') or [])
    if len(valores) != 7:
        return jsonify({'success': False, "message": 'Datos de salida incompletos'}), 400
    try:
        id_reservacion = int(valores[0])
    except (TypeError, ValueError):
        return jsonify({'success': False, "message": 'Reservación inválida'}), 400
    costo_articulos = a_decimal(valores[6] or 0) or Decimal(0)

    try:
        with conexiones.conexion_sesion() as conn:
            cursor = conn.cursor(dictionary=True)
            conn.start_transaction()

            cursor.execute(
                "SELECT Costo_total, Deposito, Costo_Habitacion, Fecha_salida FROM Reservaciones "
                "WHERE Id_reservacion = %s FOR UPDATE", (id_reservacion,))
            reservacion = cursor.fetchone()
            if not reservacion:
                return jsonify({'success': False, "message": 'Reservación no encontrada'}), 404

            # Evita registrar dos salidas para la misma reservación (doble clic)
            cursor.execute("SELECT 1 FROM Salidas WHERE Id_reservacion = %s LIMIT 1", (id_reservacion,))
            if cursor.fetchone():
                return jsonify({'success': False, "message": 'Esta reservación ya tiene una salida registrada'}), 409

            # Los cargos se calculan aquí, con los datos guardados, y no con
            # montos enviados por la interfaz.
            hoy = date.today()
            dias_extra = max((hoy - reservacion['Fecha_salida']).days, 0)
            costo_dias_extra = Decimal(reservacion['Costo_Habitacion']) * dias_extra
            costo_original = Decimal(reservacion['Costo_total'])
            adeudo_previo = costo_original - Decimal(reservacion['Deposito'])

            # Total final = estancia completa + días extra + artículos faltantes.
            # Una salida anticipada cobra la estancia completa.
            costo_total_final = costo_original + costo_dias_extra + costo_articulos
            # Al salir el huésped liquida lo pendiente más los cargos nuevos.
            cobro_final = max(adeudo_previo, Decimal(0)) + costo_dias_extra + costo_articulos

            # 1. Registrar la salida
            cursor.execute("insert into Salidas values(%s, %s, %s, %s, %s, %s, CURDATE(), %s)", valores)

            # 2. Fecha de salida real, costo total final y depósito
            cursor.execute("""
                UPDATE reservaciones
                SET Fecha_salida = %s,
                    Costo_total = %s,
                    Deposito = Deposito + %s
                WHERE Id_reservacion = %s
            """, (hoy, costo_total_final, cobro_final, id_reservacion))

            conn.commit()
            cursor.close()

        print(f"Reservación {id_reservacion}: salida registrada. Costo final ${costo_total_final} "
              f"(días extra: ${costo_dias_extra}, artículos: ${costo_articulos}); cobrado al salir: ${cobro_final}")
        return jsonify({'success': True, "message": 'Check-out realizado con exito',
                        'costo_total': float(costo_total_final), 'cobro_final': float(cobro_final),
                        'costo_dias_extra': float(costo_dias_extra), 'costo_articulos': float(costo_articulos)}), 200

    except Exception:
        traceback.print_exc()
        return jsonify({'success': False, "message": 'Hubo un error al realizar el Check-out\n intente nuevamente'}), 500
