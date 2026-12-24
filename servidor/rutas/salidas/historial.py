"""Habitaciones por salir e historial de salidas."""
from flask import Blueprint, request

from servidor.consultas import consulta_simple_sesion

bp = Blueprint('historial', __name__)


@bp.route('/api/HabtOcupadas', methods=['GET'])
def consulta_HabitOcupadas():
    return consulta_simple_sesion("select * from salidas_dia_info")


@bp.route('/api/HistorialSalidas', methods=['GET'])
def consulta_HistorialSalidas():
    fecha_inicio = request.args.get('fecha_inicio')
    fecha_fin = request.args.get('fecha_fin')
    if fecha_inicio and fecha_fin:
        return consulta_simple_sesion(
            "SELECT * FROM Historial_Salidas WHERE Fecha BETWEEN %s AND %s ORDER BY Fecha ASC",
            (fecha_inicio, fecha_fin))
    return consulta_simple_sesion("select * from Historial_Salidas ORDER BY Fecha ASC")
