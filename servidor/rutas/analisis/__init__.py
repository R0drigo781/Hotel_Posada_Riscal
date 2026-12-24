"""Sección Análisis."""
from flask import Blueprint

from servidor.rutas.analisis import graficas

bp = Blueprint('analisis', __name__)
for _modulo in (graficas,):
    bp.register_blueprint(_modulo.bp)
