"""Conexión a MySQL y sesión activa.

Las rutas deben usar `conexiones.conexion_usuario(...)` y `conexiones.conexion_sesion()`
con el nombre del módulo, no importar las funciones sueltas: así las pruebas
pueden sustituir la base cambiando un solo lugar.
"""
import threading
from contextlib import contextmanager

import mysql.connector
from mysql.connector import Error

from utils import config


DB_HOST = config.obtener('base_datos', 'host', '127.0.0.1', 'HOTEL_DB_HOST')
DB_PUERTO = int(config.obtener('base_datos', 'puerto', '3306', 'HOTEL_DB_PUERTO'))
DB_NOMBRE = config.obtener('base_datos', 'nombre', 'hotel_posada_riscal', 'HOTEL_DB_NOMBRE')


def get_config(username, password):
    return {
        'host': DB_HOST,
        'port': DB_PUERTO,
        'user': username,
        'password': password,
        'database': DB_NOMBRE,
        # La extension nativa C de mysql-connector-python provoca un
        # segmentation fault al conectar dentro del .exe compilado con
        # PyInstaller. use_pure=True fuerza la implementacion en Python puro.
        'use_pure': True,
    }


# ─────────────── Reserva de conexiones ───────────────
#
# Abrir una conexión nueva tarda ~130 ms, así que las conexiones se reutilizan.
# Se guardan por (usuario, contraseña): una conexión solo se entrega a quien
# trae exactamente las mismas credenciales con que se abrió, así que la
# validación de usuario se conserva.

class _ReservaConexiones:
    def __init__(self, maximo_libres=8):
        self._libres = {}
        self._lock = threading.Lock()
        self._maximo_libres = maximo_libres

    def obtener(self, username, password):
        clave = (username, password)
        while True:
            with self._lock:
                libres = self._libres.get(clave)
                conn = libres.pop() if libres else None
            if conn is None:
                return mysql.connector.connect(**get_config(username, password))
            try:
                if conn.is_connected():
                    return conn
            except Exception:
                pass
            _cerrar_sin_error(conn)

    def devolver(self, username, password, conn):
        # rollback descarta lo no confirmado y libera la "foto" de lectura de
        # la transacción, para que el siguiente uso vea datos actuales.
        try:
            conn.rollback()
        except Exception:
            _cerrar_sin_error(conn)
            return
        with self._lock:
            libres = self._libres.setdefault((username, password), [])
            if len(libres) < self._maximo_libres:
                libres.append(conn)
                return
        _cerrar_sin_error(conn)

    def vaciar(self):
        with self._lock:
            todas = [c for libres in self._libres.values() for c in libres]
            self._libres.clear()
        for conn in todas:
            _cerrar_sin_error(conn)


def _cerrar_sin_error(conn):
    try:
        conn.close()
    except Exception:
        pass


_reserva = _ReservaConexiones()

# (usuario, contraseña) del login activo. Solo se cambia con iniciar_sesion() y
# cerrar_sesion(): quien la importara por su nombre se quedaría con el valor viejo.
_sesion = None


def iniciar_sesion(username, password):
    """Guarda las credenciales que usará conexion_sesion()."""
    global _sesion
    _sesion = (username, password)


def cerrar_sesion():
    """Olvida las credenciales y cierra las conexiones guardadas."""
    global _sesion
    _sesion = None
    _reserva.vaciar()


@contextmanager
def conexion_usuario(username, password):
    """Conexión con las credenciales que trae la petición. Siempre se devuelve."""
    if not username or password is None:
        raise Error(msg='Faltan credenciales')
    conn = _reserva.obtener(username, password)
    try:
        yield conn
    finally:
        _reserva.devolver(username, password, conn)


@contextmanager
def conexion_sesion():
    """Conexión con las credenciales del login activo. Siempre se devuelve."""
    sesion = _sesion
    if sesion is None:
        raise Error(msg='No hay una sesión iniciada')
    with conexion_usuario(*sesion) as conn:
        yield conn
