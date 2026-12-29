"""Consultar y modificar reservaciones."""
import traceback
from datetime import datetime
from decimal import Decimal

from flask import Blueprint, jsonify, request

from servidor import conexiones
from servidor.consultas import consultar_sql
from servidor.disponibilidad import CONSULTA_TRASLAPE, bloquear_habitacion
from servidor.validaciones import a_decimal, credenciales_args, fmt_fecha, leer_json

bp = Blueprint('reservaciones', __name__)


@bp.route('/api/reservacion_completa/<int:id_reservacion>', methods=['GET'])
def obtener_reservacion_completa(id_reservacion):
    try:
        with conexiones.conexion_usuario(*credenciales_args()) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT r.Id_reservacion, r.Num_habitacion, r.Id_huesped, r.Nombre_grupo,
                       r.Fecha_entrada, r.Fecha_salida, r.Numero_adultos,
                       r.Numero_ninos, r.Cantidad_toallas, r.Costo_total,
                       r.Costo_Habitacion, r.Deposito, r.Observaciones,
                       h.Nombre AS Responsable
                FROM Reservaciones r
                JOIN Huespedes h ON r.Id_huesped = h.Id_huesped
                WHERE r.Id_reservacion = %s
            """, (id_reservacion,))
            resultado = cursor.fetchone()
            cursor.close()

        if resultado:
            return jsonify({'success': True, 'data': resultado})
        return jsonify({'success': False, 'message': 'Reservación no encontrada'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/api/reservaciones_por_fecha')
def reservaciones_por_fecha():
    return consultar_sql(
        "SELECT * FROM Reservaciones_por_fecha WHERE Fecha_entrada BETWEEN %s AND %s",
        *credenciales_args(),
        params=(request.args.get('fecha_inicio'), request.args.get('fecha_fin')))


@bp.route('/api/tiene_salida/<int:id_reservacion>', methods=['GET'])
def tiene_salida(id_reservacion):
    try:
        with conexiones.conexion_usuario(*credenciales_args()) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM Salidas WHERE Id_reservacion = %s LIMIT 1", (id_reservacion,))
            resultado = cursor.fetchone()
            cursor.close()
        return jsonify({'success': True, 'tiene_salida': resultado is not None})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/api/costo_habitacion/<int:num_habitacion>', methods=['GET'])
def obtener_costo_habitacion(num_habitacion):
    try:
        with conexiones.conexion_usuario(*credenciales_args()) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT t.Costo_noche, t.Numero_huespedes
                FROM Habitaciones h
                JOIN Tipo_Habitacion t ON h.Tipo_habitacion = t.Tipo_habitacion
                WHERE h.Num_habitacion = %s
            """, (num_habitacion,))
            resultado = cursor.fetchone()
            cursor.close()

        if resultado:
            return jsonify({
                'success': True,
                'costo_noche': resultado[0],
                'numero_huespedes': resultado[1]
            })
        return jsonify({'success': False, 'message': 'Habitación no encontrada'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/api/disponible_en_rango', methods=['GET'])
def verificar_disponibilidad_en_rango():
    try:
        num_habitacion = request.args['num_habitacion']
        fecha_entrada = request.args['fecha_entrada']
        fecha_salida = request.args['fecha_salida']
        excluir_reservacion = request.args.get('excluir_reservacion')  # Opcional

        query = """
            SELECT COUNT(*) FROM Reservaciones
            WHERE Num_habitacion = %s
              AND (
                    (Fecha_entrada <= %s AND Fecha_salida > %s) OR
                    (Fecha_entrada < %s AND Fecha_salida >= %s) OR
                    (Fecha_entrada >= %s AND Fecha_salida <= %s)
                  )
        """
        params = [num_habitacion, fecha_entrada, fecha_entrada,
                  fecha_salida, fecha_salida,
                  fecha_entrada, fecha_salida]

        if excluir_reservacion:
            query += " AND Id_reservacion != %s"
            params.append(int(excluir_reservacion))

        with conexiones.conexion_usuario(*credenciales_args()) as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            resultado = cursor.fetchone()[0]
            cursor.close()

        return jsonify({"success": True, "ocupado": resultado > 0})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "message": str(e)}), 500


@bp.route('/api/modificar_reservacion', methods=['PUT'])
def modificar_reservacion():
    datos = leer_json()
    try:
        id_reservacion = int(datos['Id_reservacion'])
        num_habitacion = int(datos['Num_habitacion'])
        fecha_entrada = datetime.strptime(datos['Fecha_entrada'], '%Y-%m-%d').date()
        fecha_salida = datetime.strptime(datos['Fecha_salida'], '%Y-%m-%d').date()
        deposito_nuevo = a_decimal(datos.get('Deposito', 0))
    except (KeyError, TypeError, ValueError):
        return jsonify({'success': False, 'message': 'Datos de la reservación incompletos o inválidos'}), 400

    cantidad_noches = (fecha_salida - fecha_entrada).days
    if cantidad_noches <= 0:
        return jsonify({'success': False, 'message': 'La fecha de salida debe ser posterior a la de entrada'}), 400
    if deposito_nuevo is None or deposito_nuevo < 0:
        return jsonify({'success': False, 'message': 'El depósito no es válido'}), 400

    try:
        with conexiones.conexion_usuario(datos.get('username'), datos.get('password')) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT Num_habitacion, Costo_Habitacion, Deposito FROM Reservaciones "
                "WHERE Id_reservacion = %s FOR UPDATE",
                (id_reservacion,))
            actual = cursor.fetchone()
            if not actual:
                return jsonify({'success': False, 'message': 'Reservación no encontrada'}), 404

            # Bloquea la habitación destino antes de buscar choques, igual que
            # el check-in, para que dos operaciones no puedan encimarse.
            habitacion = bloquear_habitacion(cursor, num_habitacion)
            if not habitacion:
                return jsonify({'success': False, 'message': 'Habitación no encontrada'}), 400

            if num_habitacion == actual['Num_habitacion']:
                # Se respeta la tarifa con la que se hizo la reservación,
                # aunque el precio de la habitación haya cambiado después.
                costo_noche = actual['Costo_Habitacion']
            else:
                # Cambio de habitación: aplica la tarifa vigente de la nueva.
                costo_noche = habitacion['Costo_noche']
                if costo_noche is None:
                    return jsonify({'success': False, 'message': (
                        f'La habitación {num_habitacion} no tiene un tipo con tarifa asignada')}), 400

            cursor.execute(CONSULTA_TRASLAPE + " AND Id_reservacion != %s",
                           (fecha_salida, fecha_entrada, num_habitacion, id_reservacion))
            choque = cursor.fetchone()
            if choque:
                return jsonify({'success': False, 'message': (
                    f"La habitación {num_habitacion} ya está reservada del "
                    f"{fmt_fecha(choque['Fecha_entrada'])} al {fmt_fecha(choque['Fecha_salida'])}."
                )}), 409

            costo_total = Decimal(costo_noche) * cantidad_noches

            cursor.execute("""
                UPDATE Reservaciones
                SET Num_habitacion = %s,
                    Fecha_entrada = %s,
                    Fecha_salida = %s,
                    Numero_adultos = %s,
                    Numero_ninos = %s,
                    Cantidad_toallas = %s,
                    Deposito = %s,
                    Observaciones = %s,
                    Cantidad_noches = %s,
                    Costo_Habitacion = %s,
                    Costo_total = %s
                WHERE Id_reservacion = %s
            """, (
                num_habitacion,
                fecha_entrada,
                fecha_salida,
                datos.get('Numero_adultos'),
                datos.get('Numero_ninos'),
                datos.get('Cantidad_toallas'),
                deposito_nuevo,
                datos.get('Observaciones'),
                cantidad_noches,
                costo_noche,
                costo_total,
                id_reservacion,
            ))

            # Si el depósito cambió, queda constancia en el registro de pagos.
            # Va después del UPDATE: el trigger lee el costo y el depósito nuevos.
            diferencia = deposito_nuevo - Decimal(actual['Deposito'])
            if diferencia != 0:
                cursor.execute(
                    "INSERT INTO Registro_Pagos (Id_reservacion, Deposito, Fecha_pago) VALUES (%s, %s, CURDATE())",
                    (id_reservacion, diferencia))

            conn.commit()
            cursor.close()

        return jsonify({'success': True})
    except Exception as e:
        print("  Error al actualizar la reservación:", e)
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/api/actualizar_disponibilidad', methods=['PUT'])
def actualizar_disponibilidad():
    try:
        data = leer_json()
        with conexiones.conexion_usuario(data.get('username'), data.get('password')) as conn:
            cursor = conn.cursor()
            if 'hab_anterior' in data:
                cursor.execute("UPDATE Habitaciones SET Disponibilidad = TRUE WHERE Num_habitacion = %s",
                               (data['hab_anterior'],))
            if 'hab_nueva' in data:
                cursor.execute("UPDATE Habitaciones SET Disponibilidad = FALSE WHERE Num_habitacion = %s",
                               (data['hab_nueva'],))
            conn.commit()
            cursor.close()
        return jsonify({"success": True})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "message": str(e)}), 500
