"""Registro y lista de grupos."""
import traceback

import mysql.connector
from flask import Blueprint, jsonify

from servidor import conexiones
from servidor.consultas import consulta_simple_sesion
from servidor.validaciones import leer_json

bp = Blueprint('grupos', __name__)


@bp.route('/api/RegistrarGrupo', methods=['POST'])
def RegistrarGrupo():
    datos = leer_json()
    try:
        with conexiones.conexion_sesion() as conn:
            cursor = conn.cursor()
            cursor.execute('insert into grupos values (%s, %s)',
                           (datos['nombre_grupo'], datos['nombre_responsable']))
            conn.commit()
            cursor.close()
        return jsonify({'success': True})
    except mysql.connector.Error as p:
        if p.errno == 1062:
            return jsonify({'success': False, 'message': 'Nombre de grupo repetido'}), 500
        return jsonify({'success': False, 'message': str(p)}), 500
    except Exception:
        traceback.print_exc()
        return jsonify({'success': False, 'message': 'Algo ocurrio con la sesion\n'}), 500


@bp.route('/api/GruposReg', methods=['GET'])
def consultar_GruposRegistrados():
    return consulta_simple_sesion("select * from grupos")
