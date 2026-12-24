"""Consultas que usan varias secciones."""
import traceback

from flask import jsonify

from servidor import conexiones


SELECT_HISTORIAL_REGISTROS = (
    "SELECT r.Id_reservacion, r.Num_habitacion, h.Nombre AS Responsable, "
    "ha.Tipo_habitacion, r.Costo_total, r.Deposito, "
    "r.Fecha_entrada, r.Fecha_salida, r.Nombre_grupo "
    "FROM reservaciones r "
    "JOIN huespedes h  ON r.Id_huesped    = h.Id_huesped "
    "JOIN habitaciones ha ON r.Num_habitacion = ha.Num_habitacion"
)


def consultar_sql(query, username, password, params=()):
    try:
        with conexiones.conexion_usuario(username, password) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params)
            datos = cursor.fetchall()
            cursor.close()
        return jsonify(success=True, data=datos)
    except Exception as e:
        print("  Error SQL:", e)
        return jsonify(success=False, message=str(e)), 500


def consultar_vista(nombre_vista, username, password):
    # nombre_vista solo llega desde este archivo, nunca del cliente.
    return consultar_sql(f"SELECT * FROM {nombre_vista}", username, password)


def consulta_simple_sesion(consulta, params=()):
    """Ejecuta una consulta con la sesión activa y responde {"success", "result"}."""
    try:
        with conexiones.conexion_sesion() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(consulta, params)
            consulta_res = cursor.fetchall()
            cursor.close()
        return jsonify({"success": True, "result": consulta_res}), 200
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "message": str(e)}), 500
