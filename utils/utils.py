import os
import sys

# Directorio raíz del proyecto (Ejecutable/), independiente de dónde esté este archivo
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Dirección del servidor interno. Se usa 127.0.0.1 y NO "localhost": en Windows
# "localhost" se intenta primero por IPv6 (::1), donde el servidor no escucha,
# y cada petición tardaba ~2 segundos de más.
API_URL = "http://127.0.0.1:5000"


def get_image_path(nombre_archivo):
    """Devuelve la ruta absoluta a una imagen en Images/, compatible con ejecutable y desarrollo."""
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = ROOT_DIR
    return os.path.join(base_path, 'Images', nombre_archivo)


def get_root_path(relativo=''):
    """Devuelve la ruta a un recurso empaquetado (solo lectura, p.ej. plantillas).

    Compilado con PyInstaller, esto apunta a sys._MEIPASS, una carpeta temporal
    que se borra al cerrar la app: NUNCA escribir archivos generados aquí.
    Para archivos que la app genera (Word, backups, etc.) usar get_writable_path.
    """
    if getattr(sys, 'frozen', False):
        base = sys._MEIPASS
    else:
        base = ROOT_DIR
    return os.path.join(base, relativo) if relativo else base


def get_writable_path(relativo=''):
    """Devuelve una ruta donde la app puede escribir archivos de forma persistente.

    En desarrollo es la raíz del proyecto; compilado, es la carpeta donde
    vive el .exe (no la carpeta temporal de extracción de PyInstaller).
    """
    if getattr(sys, 'frozen', False):
        base = os.path.dirname(sys.executable)
    else:
        base = ROOT_DIR
    return os.path.join(base, relativo) if relativo else base


def formato_moneda(valor):
    try:
        return "$ {:,.2f}".format(float(valor))
    except Exception:
        return str(valor)
