"""Rutas que no son de una sola sección."""
from flask import Blueprint

from servidor.rutas.general import sesion, busqueda

bp = Blueprint('general', __name__)
for _modulo in (sesion, busqueda):
    bp.register_blueprint(_modulo.bp)
