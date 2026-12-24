"""Habitaciones disponibles y su costo para el check-in."""
import traceback

from flask import Blueprint, jsonify

from servidor import conexiones
from servidor.disponibilidad import CONSULTA_TRASLAPE
from servidor.validaciones import fmt_fecha, leer_json

bp = Blueprint('habitaciones', __name__)


@bp.route('/api/HabitDisponibles', methods=['POST'])
def consulta_habitaciones_disp():
    datos = leer_json()
    try:
        with conexiones.conexion_sesion() as conn:
            cursor = conn.cursor(dictionary=True)
            if datos.get('no_habitacion') == "":
                cursor.execute("""
                    SELECT
                        h.num_habitacion,
                        h.tipo_habitacion,
                        h.costo_noche
                    FROM
                        habitaciones_disponibles h
                    WHERE
                        h.Num_habitacion NOT IN (
                            SELECT
                                r.Num_habitacion
                            FROM
                                reservaciones r
                            WHERE
                                r.Id_reservacion NOT IN (
                                    SELECT s.Id_reservacion FROM salidas s WHERE s.Id_reservacion IS NOT NULL
                                )
                                AND CURDATE() >= r.Fecha_entrada
                                AND CURDATE() <= r.Fecha_salida
                        )
                    ORDER BY h.Num_habitacion ASC
                """)
            else:
                cursor.execute("SELECT costo_noche FROM Habitaciones_Disponibles WHERE num_habitacion = %s",
                               (datos.get('no_habitacion'),))
            resultado = cursor.fetchall()
            cursor.close()
        return jsonify({"success": True, "result": resultado})
    except Exception:
        traceback.print_exc()
        return jsonify({"success": False}), 500


@bp.route('/api/ObtenerCostoHabi', methods=['POST'])
def ObtenerCostoHabitacion():
    datos = leer_json()
    num_habitacion = datos.get('no_habitacion')
    try:
        with conexiones.conexion_sesion() as conn:
            cursor = conn.cursor()
            cursor.execute(CONSULTA_TRASLAPE,
                           (datos.get('fechaSalida'), datos.get('fechaEntrada'), num_habitacion))
            resultado = cursor.fetchall()

            if resultado:
                cursor.close()
                message = (f'La habitación número {num_habitacion} esta ocupada para el\n '
                           f'{fmt_fecha(resultado[0][1])} al {fmt_fecha(resultado[0][2])}')
                return jsonify({"success": False, "message": message})

            # Costo de la habitacion y numero de huespedes
            cursor.execute(
                "SELECT Costo_noche, Numero_huespedes FROM tipo_habitacion WHERE Tipo_habitacion IN "
                "(SELECT Tipo_habitacion FROM habitaciones WHERE Num_habitacion = %s)",
                (num_habitacion,))
            resultado_habitacion = cursor.fetchall()
            cursor.close()

        if not resultado_habitacion:
            return jsonify({"success": False, "message": f"La habitación número {num_habitacion} no existe"})
        return jsonify({"success": True, "costoHab": resultado_habitacion[0][0],
                        "numero_huespedes": resultado_habitacion[0][1]})
    except Exception:
        traceback.print_exc()
        return jsonify({"success": False, "message": "Algo ha ocurrido con la sesión"})
