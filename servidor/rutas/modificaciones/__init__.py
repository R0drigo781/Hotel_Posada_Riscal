"""Sección Modificaciones: reservaciones, borrado, precios y abonos."""
from flask import Blueprint

from servidor.rutas.modificaciones import reservaciones, eliminar, precios, abonos

bp = Blueprint('modificaciones', __name__)
for _modulo in (reservaciones, eliminar, precios, abonos):
    bp.register_blueprint(_modulo.bp)
