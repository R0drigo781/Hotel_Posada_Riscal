"""Historial de registros."""
from flask import Blueprint, request

from servidor.consultas import SELECT_HISTORIAL_REGISTROS, consulta_simple_sesion

bp = Blueprint('historial', __name__)


@bp.route('/api/HistorialReg', methods=['GET'])
def consulta_HistorialRegistro():
    fecha_inicio = request.args.get('fecha_inicio')
    fecha_fin = request.args.get('fecha_fin')
    if fecha_inicio and fecha_fin:
        return consulta_simple_sesion(
            SELECT_HISTORIAL_REGISTROS + " WHERE r.Fecha_entrada <= %s AND r.Fecha_salida >= %s ORDER BY r.Fecha_entrada ASC",
            (fecha_fin, fecha_inicio))
    return consulta_simple_sesion(SELECT_HISTORIAL_REGISTROS + " ORDER BY r.Fecha_entrada ASC")
