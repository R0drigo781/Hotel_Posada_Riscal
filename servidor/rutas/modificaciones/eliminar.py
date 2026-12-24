"""Borrado de reservaciones, protegido si ya tienen cobros."""
import traceback

import mysql.connector
from flask import Blueprint, jsonify

from servidor import conexiones
from servidor.validaciones import credenciales_args, leer_json

bp = Blueprint('eliminar', __name__)


def _aviso_reservaciones_protegidas(cursor, ids):
    """Mensaje de error si alguna reservación ya tiene check-out o abonos
    registrados; None si todas se pueden borrar.

    Las llaves foráneas de salidas y registro_pagos tienen ON DELETE CASCADE:
    borrar la reservación borraría también su salida y sus pagos, y esos
    ingresos desaparecerían del historial y del análisis.
    """
    marcadores = ",".join(["%s"] * len(ids))
    cursor.execute(f"SELECT DISTINCT Id_reservacion FROM salidas WHERE Id_reservacion IN ({marcadores})", ids)
    con_salida = sorted({int(fila[0]) for fila in cursor.fetchall()})
    cursor.execute(f"SELECT DISTINCT Id_reservacion FROM registro_pagos WHERE Id_reservacion IN ({marcadores})", ids)
    con_pagos = sorted({int(fila[0]) for fila in cursor.fetchall()} - set(con_salida))
    if not con_salida and not con_pagos:
        return None

    partes = ["No se borró ninguna reservación."]
    if con_salida:
        partes.append("Ya tienen check-out registrado: " + ", ".join(map(str, con_salida)))
    if con_pagos:
        partes.append("Tienen abonos registrados: " + ", ".join(map(str, con_pagos)))
    partes.append("Borrarlas eliminaría también esos cobros del historial.\n"
                  "Quita la marca de esas reservaciones (botón Deshacer) e intenta de nuevo.")
    return "\n\n".join(partes)


@bp.route('/api/eliminar_reservaciones_multiples', methods=['POST'])
def eliminar_reservaciones_multiples():
    try:
        data = leer_json()
        username = data.get("username")
        password = data.get("password")
        ids = data.get("ids", [])

        if not username or not password:
            return jsonify({"success": False, "message": "Credenciales faltantes"}), 400

        ids_validos = [str(i).strip() for i in ids if i and str(i).strip()]
        if not ids_validos:
            return jsonify({"success": False, "message": "No se especificaron IDs para eliminar"}), 400

        print(f"Solicitud de eliminación múltiple para IDs: {ids_validos}")

        with conexiones.conexion_usuario(username, password) as conn:
            cursor = conn.cursor()
            marcadores = ",".join(["%s"] * len(ids_validos))
            # FOR UPDATE: si en ese momento se hace el check-out de alguna, se
            # espera a que termine y luego se revisa con datos actuales.
            cursor.execute(f"SELECT Id_reservacion FROM Reservaciones WHERE Id_reservacion IN ({marcadores}) "
                           "FOR UPDATE", ids_validos)
            reservaciones_existentes = [str(row[0]) for row in cursor.fetchall()]

            if not reservaciones_existentes:
                return jsonify({"success": False, "message": "Ninguna de las reservaciones especificadas existe en la base de datos"}), 404

            aviso = _aviso_reservaciones_protegidas(cursor, reservaciones_existentes)
            if aviso:
                return jsonify({"success": False, "message": aviso}), 409

            marcadores = ",".join(["%s"] * len(reservaciones_existentes))
            cursor.execute(f"DELETE FROM Reservaciones WHERE Id_reservacion IN ({marcadores})", reservaciones_existentes)
            filas_afectadas = cursor.rowcount
            conn.commit()
            cursor.close()

        print(f"Eliminadas {filas_afectadas} reservaciones")

        if len(reservaciones_existentes) != len(ids_validos):
            no_encontradas = set(ids_validos) - set(reservaciones_existentes)
            mensaje = f"Se eliminaron {filas_afectadas} reservaciones. No se encontraron: {', '.join(no_encontradas)}"
        else:
            mensaje = f"Se eliminaron {filas_afectadas} reservaciones correctamente"
        return jsonify({"success": True, "message": mensaje})

    except mysql.connector.Error as e:
        print(f"Error de base de datos: {e}")
        return jsonify({"success": False, "message": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        print(f"Error en eliminación múltiple: {e}")
        traceback.print_exc()
        return jsonify({"success": False, "message": f"Error interno del servidor: {str(e)}"}), 500


@bp.route('/api/eliminar_reservacion/<int:id_reservacion>', methods=['DELETE'])
def eliminar_reservacion(id_reservacion):
    username, password = credenciales_args()
    if not username or not password:
        return jsonify({"success": False, "message": "Faltan credenciales"}), 401
    try:
        with conexiones.conexion_usuario(username, password) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT Id_reservacion FROM Reservaciones WHERE Id_reservacion = %s FOR UPDATE",
                           (id_reservacion,))
            if not cursor.fetchall():
                return jsonify({"success": False, "message": f"La reservación {id_reservacion} no existe"}), 404
            aviso = _aviso_reservaciones_protegidas(cursor, [str(id_reservacion)])
            if aviso:
                return jsonify({"success": False, "message": aviso}), 409
            cursor.execute("DELETE FROM Reservaciones WHERE Id_reservacion = %s", (id_reservacion,))
            conn.commit()
            cursor.close()
        return jsonify({"success": True, "message": f"Reservación {id_reservacion} eliminada correctamente."})
    except Exception as e:
        print(f"  Error al eliminar reservación {id_reservacion}:", e)
        return jsonify({"success": False, "message": str(e)}), 500
