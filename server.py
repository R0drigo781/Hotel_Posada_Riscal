"""Servidor Flask de la aplicación. Lo arranca launcher.py en un hilo.

Aquí solo se crea la app y se registran las rutas, que están en
servidor/rutas/<sección>/. Lo que comparten las secciones está en servidor/.
"""
import logging

from flask import Flask

from servidor.conexiones import DB_NOMBRE, get_config  # noqa: F401  (los usan las pruebas)
from servidor.rutas import SECCIONES


app = Flask(__name__)

# Flask/Werkzeug anota cada petición con su URL completa. Varias rutas reciben
# usuario y contraseña en la URL, así que ese registro las dejaba en el log en
# texto plano. Solo se registran advertencias y errores.
logging.getLogger('werkzeug').setLevel(logging.WARNING)

for _seccion in SECCIONES:
    app.register_blueprint(_seccion.bp)


if __name__ == '__main__':
    # Nunca en modo debug: el depurador de Werkzeug permite ejecutar código.
    app.run(host='127.0.0.1', port=5000, debug=False)
