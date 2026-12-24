"""Sección Reportes (pantalla Estado del hotel)."""
from flask import Blueprint

from servidor.rutas.reportes import estado, habitaciones

bp = Blueprint('reportes', __name__)
for _modulo in (estado, habitaciones):
    bp.register_blueprint(_modulo.bp)
