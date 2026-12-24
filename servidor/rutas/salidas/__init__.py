"""Sección Salidas: check-out e historial de salidas."""
from flask import Blueprint

from servidor.rutas.salidas import checkout, historial

bp = Blueprint('salidas', __name__)
for _modulo in (checkout, historial):
    bp.register_blueprint(_modulo.bp)
