"""Configuración local de la aplicación.

Los valores sensibles (PIN de administrador, contraseña del respaldo) viven en
``config.ini`` junto al programa (o en la raíz del proyecto en desarrollo), NO
en el código. Ese archivo está excluido de git.

Cada valor puede sobrescribirse con una variable de entorno.
"""
import configparser
import os

from utils.utils import get_writable_path

RUTA_CONFIG = get_writable_path('config.ini')

PLANTILLA = """; Configuracion local de Hotel Posada Riscal
; Este archivo NO se sube a git. Guardalo solo en la computadora del hotel.

[seguridad]
; PIN que se pide para cambiar los precios de las habitaciones.
; Mientras este vacio no se podran cambiar precios.
admin_pin =

[base_datos]
host = 127.0.0.1
puerto = 3306
nombre = hotel_posada_riscal

[respaldo]
; La aplicacion respalda la base sola: al iniciar sesion y cada hora revisa si
; ya existe el respaldo del dia (uno por dia, con el usuario que inicio sesion).
; automatico = no lo desactiva.
automatico = si
; Cuantos respaldos automaticos (dias) se conservan; los mas viejos se borran.
copias = 30
; Carpeta de los respaldos. Vacia = Documentos\\Hotel Posada Riscal\\Respaldos.
; No uses la carpeta del programa: se borra al volver a compilar.
; Conviene una carpeta que se sincronice con la nube o un disco externo.
carpeta =
; Ruta de mysqldump.exe si no se encuentra sola (p. ej. C:/AppServ/MySQL/bin/mysqldump.exe)
mysqldump =
; Solo para el respaldo manual (python -m utils.backup_db). Si la contrasena
; se deja vacia, el script la pide al ejecutarse.
usuario = root
contrasena =
"""


def _leer():
    lector = configparser.ConfigParser()
    if os.path.exists(RUTA_CONFIG):
        try:
            lector.read(RUTA_CONFIG, encoding='utf-8')
        except (configparser.Error, OSError, UnicodeDecodeError) as e:
            print(f"No se pudo leer {RUTA_CONFIG}: {e}")
    return lector


def obtener(seccion, clave, por_defecto='', variable_entorno=None):
    """Devuelve un valor de configuración.

    Prioridad: variable de entorno > config.ini > valor por defecto.
    """
    if variable_entorno and os.environ.get(variable_entorno):
        return os.environ[variable_entorno]
    valor = _leer().get(seccion, clave, fallback='')
    valor = valor.strip() if valor else ''
    return valor or por_defecto


def crear_si_no_existe():
    """Crea config.ini con la plantilla si todavía no existe."""
    if os.path.exists(RUTA_CONFIG):
        return
    try:
        with open(RUTA_CONFIG, 'w', encoding='utf-8') as archivo:
            archivo.write(PLANTILLA)
        print(f"Se creó el archivo de configuración: {RUTA_CONFIG}")
    except OSError as e:
        print(f"No se pudo crear {RUTA_CONFIG}: {e}")
