"""Respaldos de la base de datos con mysqldump.

Automático: la aplicación llama a respaldo_automatico() al iniciar sesión y
cada hora mientras sigue abierta. Hace como máximo un respaldo por día
(<base>_auto_AAAA-MM-DD.sql) con el usuario que inició sesión y conserva solo
los últimos N (config.ini, [respaldo] copias). Nunca borra otros archivos.

Manual (desde la carpeta del proyecto):
    python -m utils.backup_db            respaldo completo en este momento
    python -m utils.backup_db --esquema  solo la estructura -> base_datos/esquema.sql

Para el modo manual, usuario y contraseña se leen de config.ini (sección
[respaldo]) o de MYSQL_USUARIO / MYSQL_CONTRASENA; si no hay contraseña, se pide.
"""
import datetime
import getpass
import glob
import os
import re
import shutil
import subprocess
import sys
import threading

if __package__ in (None, ''):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import config  # noqa: E402

COPIAS_POR_DEFECTO = 30
TIEMPO_LIMITE_S = 600
_CARPETAS_CONOCIDAS = (
    r'C:\AppServ\MySQL\bin',
    r'C:\Program Files\MySQL\MySQL Server 8.0\bin',
)
# Clave de config.ini ([respaldo]) y variable de entorno para dar la ruta a mano.
_RUTA_CONFIGURABLE = {'mysqldump': 'MYSQLDUMP', 'mysql': 'MYSQL_CLIENTE'}
_en_curso = threading.Lock()


def _nombre_base():
    return config.obtener('base_datos', 'nombre', 'hotel_posada_riscal', 'HOTEL_DB_NOMBRE')


def carpeta_respaldos():
    """Carpeta de config.ini o, si está vacía, Documentos/Hotel Posada Riscal/Respaldos.

    No se usa la carpeta del programa: PyInstaller la borra completa cada vez
    que se vuelve a compilar, y con ella se irían los respaldos.
    """
    return (config.obtener('respaldo', 'carpeta', '', 'CARPETA_RESPALDOS')
            or os.path.join(os.path.expanduser('~'), 'Documents', 'Hotel Posada Riscal', 'Respaldos'))


def ruta_programa(nombre):
    """Ruta de un programa de MySQL ('mysqldump' o 'mysql'): la de config.ini,
    la del PATH o la de una instalación conocida (AppServ, MySQL Server 8.0)."""
    configurada = config.obtener('respaldo', nombre, '', _RUTA_CONFIGURABLE.get(nombre))
    if configurada:
        return configurada
    encontrada = shutil.which(nombre)
    if encontrada:
        return encontrada
    for carpeta in _CARPETAS_CONOCIDAS:
        ruta = os.path.join(carpeta, f'{nombre}.exe')
        if os.path.exists(ruta):
            return ruta
    return nombre


def ruta_mysqldump():
    return ruta_programa('mysqldump')


def opciones_sin_consola():
    """En Windows, que el programa no abra una ventana de consola (el .exe no tiene)."""
    return {'creationflags': subprocess.CREATE_NO_WINDOW} if os.name == 'nt' else {}


def _borrar(ruta):
    try:
        os.remove(ruta)
    except OSError:
        pass


def _esta_completo(ruta):
    """mysqldump escribe '-- Dump completed' al final solo si terminó bien."""
    try:
        with open(ruta, 'rb') as archivo:
            archivo.seek(0, os.SEEK_END)
            archivo.seek(max(0, archivo.tell() - 512))
            return b'-- Dump completed' in archivo.read()
    except OSError:
        return False


def ejecutar_mysqldump(usuario, contrasena, archivo, solo_esquema=False):
    """Escribe el respaldo en `archivo`. Devuelve None si salió bien o el
    mensaje de error. Mientras corre escribe en `archivo`.tmp, así nunca queda
    un respaldo a medias con el nombre final."""
    temporal = archivo + '.tmp'
    cmd = [
        ruta_mysqldump(),
        # Sin esto, el mysqldump de AppServ se detiene con
        # "unknown option '--no-beep'" que viene del my.ini global.
        '--no-defaults',
        f"--host={config.obtener('base_datos', 'host', '127.0.0.1', 'HOTEL_DB_HOST')}",
        f"--port={config.obtener('base_datos', 'puerto', '3306', 'HOTEL_DB_PUERTO')}",
        f'--user={usuario}',
        '--default-character-set=utf8mb4',
        '--single-transaction',
        '--no-tablespaces',
        '--routines',
        '--triggers',
        f'--result-file={temporal}',
    ]
    if solo_esquema:
        cmd.append('--no-data')
    cmd.append(_nombre_base())

    # La contraseña va por variable de entorno y no en la línea de comandos,
    # donde cualquier programa de la PC podría verla.
    entorno = dict(os.environ, MYSQL_PWD=contrasena or '')
    opciones = opciones_sin_consola()
    try:
        proceso = subprocess.run(
            cmd, env=entorno, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            encoding='utf-8', errors='replace', timeout=TIEMPO_LIMITE_S, **opciones)
    except FileNotFoundError:
        return ("No se encontró mysqldump. Escribe su ruta en config.ini "
                "([respaldo] mysqldump) o agrega la carpeta bin de MySQL al PATH.")
    except subprocess.TimeoutExpired:
        _borrar(temporal)
        return f"mysqldump tardó más de {TIEMPO_LIMITE_S // 60} minutos y se canceló."
    except OSError as e:
        _borrar(temporal)
        return f"No se pudo ejecutar mysqldump: {e}"

    if proceso.returncode != 0:
        _borrar(temporal)
        detalle = (proceso.stderr or '').strip()
        return detalle or f"mysqldump terminó con código {proceso.returncode}."
    if not _esta_completo(temporal):
        _borrar(temporal)
        return "El respaldo quedó incompleto."
    os.replace(temporal, archivo)
    return None


def _respaldos_automaticos(carpeta):
    return sorted(glob.glob(os.path.join(glob.escape(carpeta), f'{_nombre_base()}_auto_????-??-??.sql')))


def limpiar_respaldos_viejos(carpeta, copias):
    """Deja solo los `copias` respaldos automáticos más recientes. Devuelve
    los borrados. Los respaldos manuales y otros archivos no se tocan."""
    automaticos = _respaldos_automaticos(carpeta)  # el nombre lleva la fecha: orden = antigüedad
    viejos = automaticos[:-copias] if copias > 0 else []
    for ruta in viejos:
        _borrar(ruta)
    return viejos


def _copias_configuradas():
    try:
        return max(1, int(config.obtener('respaldo', 'copias', str(COPIAS_POR_DEFECTO))))
    except ValueError:
        return COPIAS_POR_DEFECTO


def respaldo_automatico(usuario, contrasena, hoy=None):
    """Hace el respaldo del día si todavía no existe.

    Devuelve (estado, detalle). estado es 'hecho', 'ya_existia', 'en_curso',
    'desactivado' o 'error'; detalle es la ruta del archivo o el error.
    """
    activado = config.obtener('respaldo', 'automatico', 'si', 'HOTEL_RESPALDO_AUTO')
    if activado.strip().lower() in ('no', '0', 'false', 'falso'):
        return 'desactivado', 'Respaldo automático desactivado en config.ini'
    if not _en_curso.acquire(blocking=False):
        return 'en_curso', 'Ya hay un respaldo en curso'
    try:
        carpeta = carpeta_respaldos()
        try:
            os.makedirs(carpeta, exist_ok=True)
        except OSError as e:
            return 'error', f"No se pudo crear la carpeta de respaldos {carpeta}: {e}"
        for temporal in glob.glob(os.path.join(glob.escape(carpeta), '*.sql.tmp')):
            _borrar(temporal)  # restos de un respaldo que se interrumpió

        hoy = hoy or datetime.date.today()
        archivo = os.path.join(carpeta, f'{_nombre_base()}_auto_{hoy:%Y-%m-%d}.sql')
        if os.path.exists(archivo):
            return 'ya_existia', archivo
        error = ejecutar_mysqldump(usuario, contrasena, archivo)
        if error:
            return 'error', error
        limpiar_respaldos_viejos(carpeta, _copias_configuradas())
        return 'hecho', archivo
    finally:
        _en_curso.release()


def _credenciales_manuales():
    usuario = config.obtener('respaldo', 'usuario', 'root', 'MYSQL_USUARIO')
    contrasena = config.obtener('respaldo', 'contrasena', '', 'MYSQL_CONTRASENA')
    if not contrasena:
        contrasena = getpass.getpass(f"Contraseña de MySQL para '{usuario}': ")
    return usuario, contrasena


def hacer_respaldo():
    """Respaldo manual completo con fecha y hora en el nombre."""
    usuario, contrasena = _credenciales_manuales()
    carpeta = carpeta_respaldos()
    os.makedirs(carpeta, exist_ok=True)
    fecha = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
    archivo = os.path.join(carpeta, f"{_nombre_base()}_backup_{fecha}.sql")
    error = ejecutar_mysqldump(usuario, contrasena, archivo)
    if error:
        print("Error al hacer el respaldo:", error)
        return None
    print(f"Respaldo realizado: {archivo}")
    return archivo


def exportar_esquema():
    """Guarda solo la estructura (tablas, vistas, triggers) en base_datos/esquema.sql."""
    usuario, contrasena = _credenciales_manuales()
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    archivo = os.path.join(raiz, 'base_datos', 'esquema.sql')
    os.makedirs(os.path.dirname(archivo), exist_ok=True)
    error = ejecutar_mysqldump(usuario, contrasena, archivo, solo_esquema=True)
    if error:
        print("Error al exportar el esquema:", error)
        return None
    # El contador AUTO_INCREMENT cambia con cada registro; sin él, el archivo
    # solo cambia en git cuando cambia la estructura.
    with open(archivo, encoding='utf-8') as f:
        texto = re.sub(r' AUTO_INCREMENT=\d+', '', f.read())
    with open(archivo, 'w', encoding='utf-8', newline='\n') as f:
        f.write(texto)
    print(f"Esquema exportado: {archivo}")
    return archivo


if __name__ == "__main__":
    funcion = exportar_esquema if '--esquema' in sys.argv[1:] else hacer_respaldo
    sys.exit(0 if funcion() else 1)
