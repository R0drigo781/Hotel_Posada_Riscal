"""Inicio y cierre de sesión."""
import mysql.connector
from flask import Blueprint, jsonify

from servidor import conexiones
from servidor.validaciones import leer_json

bp = Blueprint('sesion', __name__)


@bp.route('/api/conexion', methods=['POST'])
def iniciar_sesion():
    datos = leer_json()
    username = datos.get('username')
    password = datos.get('password')

    try:
        with conexiones.conexion_usuario(username, password) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM Habitaciones_Disponibles")
            consulta_res = cursor.fetchall()
            cursor.close()
        conexiones.iniciar_sesion(username, password)
        return jsonify({"success": True, "result": consulta_res}), 200

    except mysql.connector.errors.ProgrammingError:
        return jsonify({"success": False, "message": "Usuario o contraseña no válidos"}), 401

    except Exception as e:
        return jsonify({"success": False, "message": f"Ocurrió un problema: {e}"}), 500


@bp.route('/api/CloseSession', methods=['GET'])
def cerrar_sesion():
    conexiones.cerrar_sesion()
    return jsonify({"success": True}), 200
