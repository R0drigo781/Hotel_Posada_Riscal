"""Sección Entradas: check-in, habitaciones, grupos e historial de registros."""
from flask import Blueprint

from servidor.rutas.entradas import checkin, habitaciones, grupos, historial

bp = Blueprint('entradas', __name__)
for _modulo in (checkin, habitaciones, grupos, historial):
    bp.register_blueprint(_modulo.bp)
