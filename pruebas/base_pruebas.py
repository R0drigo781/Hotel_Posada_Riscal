"""Crea (o vuelve a crear desde cero) la base de pruebas.

Uso, desde la carpeta del proyecto (pide la contraseña de root de MySQL):
    python -m pruebas.base_pruebas

Qué hace:
  1. Borra y crea la base de pruebas (HOTEL_TEST_DB, por defecto
     hotel_posada_riscal_pruebas). Se niega si el nombre es el de la base real
     o no contiene "prueba".
  2. Carga la estructura de base_datos/esquema.sql (tablas, vistas, triggers).
  3. Copia SOLO el catálogo de la base real: tipos de habitación y habitaciones
     (todas disponibles). Sin huéspedes, reservaciones, grupos ni pagos.
  4. Da permisos sobre la base de pruebas al usuario de las pruebas
     (HOTEL_TEST_USER, por defecto admin).

De la base real solo se LEEN esas dos tablas.
Variables opcionales: MYSQL_ROOT_USER (por defecto root) y MYSQL_ROOT_PASS
(si no está, se pide al ejecutar).
"""
import getpass
import os
import re
import subprocess
import sys

if __package__ in (None, ''):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import mysql.connector  # noqa: E402

from pruebas.config import BASE_PRUEBAS, BASE_REAL, TEST_USER  # noqa: E402
from utils import backup_db, config  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESQUEMA = os.path.join(RAIZ, 'base_datos', 'esquema.sql')


def validar_nombre(nombre):
    """Mensaje de error si `nombre` no es seguro para una base que se borra y
    se vuelve a crear; None si está bien."""
    if not re.fullmatch(r'[A-Za-z0-9_]+', nombre or ''):
        return f"Nombre de base no válido: {nombre!r}"
    if nombre.lower() == BASE_REAL.lower() or 'prueba' not in nombre.lower():
        return (f"'{nombre}' no parece una base de pruebas. Como se borra y se vuelve a crear, "
                f"su nombre debe contener 'prueba' y no puede ser la base real ('{BASE_REAL}').")
    return None


def cargar_esquema(usuario, contrasena, host, puerto, base):
    """Carga esquema.sql con el cliente mysql, que entiende los DELIMITER de
    los triggers. Devuelve None si salió bien o el mensaje de error."""
    cmd = [backup_db.ruta_programa('mysql'), '--no-defaults', f'--host={host}', f'--port={puerto}',
           f'--user={usuario}', '--default-character-set=utf8mb4', base]
    try:
        with open(ESQUEMA, 'rb') as entrada:
            proceso = subprocess.run(
                cmd, stdin=entrada, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300,
                env=dict(os.environ, MYSQL_PWD=contrasena or ''), **backup_db.opciones_sin_consola())
    except FileNotFoundError:
        return ("No se encontró mysql.exe. Agrega la carpeta bin de MySQL al PATH o define "
                "MYSQL_CLIENTE con su ruta.")
    except subprocess.TimeoutExpired:
        return "mysql tardó más de 5 minutos en cargar el esquema."
    if proceso.returncode != 0:
        detalle = proceso.stderr.decode('utf-8', 'replace').strip()
        return detalle or f"mysql terminó con código {proceso.returncode}."
    return None


def crear_base_pruebas(usuario_root, contrasena_root):
    """Hace los 4 pasos. Devuelve None si todo salió bien o el mensaje de error."""
    error = validar_nombre(BASE_PRUEBAS)
    if error:
        return error
    host = config.obtener('base_datos', 'host', '127.0.0.1', 'HOTEL_DB_HOST')
    puerto = int(config.obtener('base_datos', 'puerto', '3306', 'HOTEL_DB_PUERTO'))
    try:
        conn = mysql.connector.connect(host=host, port=puerto, user=usuario_root,
                                       password=contrasena_root, use_pure=True)
    except mysql.connector.Error as e:
        return f"No se pudo conectar a MySQL como '{usuario_root}': {e}"
    try:
        cursor = conn.cursor()
        cursor.execute(f"DROP DATABASE IF EXISTS `{BASE_PRUEBAS}`")
        cursor.execute(f"CREATE DATABASE `{BASE_PRUEBAS}` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci")

        error = cargar_esquema(usuario_root, contrasena_root, host, puerto, BASE_PRUEBAS)
        if error:
            return f"No se pudo cargar el esquema: {error}"

        cursor.execute(f"INSERT INTO `{BASE_PRUEBAS}`.tipo_habitacion "
                       f"SELECT * FROM `{BASE_REAL}`.tipo_habitacion")
        tipos = cursor.rowcount
        cursor.execute(f"INSERT INTO `{BASE_PRUEBAS}`.habitaciones (Num_habitacion, Tipo_habitacion, Disponibilidad) "
                       f"SELECT Num_habitacion, Tipo_habitacion, 1 FROM `{BASE_REAL}`.habitaciones")
        habitaciones = cursor.rowcount

        cursor.execute("SELECT Host FROM mysql.user WHERE User = %s", (TEST_USER,))
        hosts = [fila[0] for fila in cursor.fetchall()]
        if not hosts:
            return (f"El usuario de MySQL '{TEST_USER}' no existe. Crea uno o indica otro con "
                    "HOTEL_TEST_USER. La base de pruebas quedó creada, pero sin permisos.")
        for host_usuario in hosts:
            cursor.execute(f"GRANT ALL PRIVILEGES ON `{BASE_PRUEBAS}`.* TO %s@%s", (TEST_USER, host_usuario))
        conn.commit()
        cursor.close()
    except mysql.connector.Error as e:
        return f"Error de MySQL: {e}"
    finally:
        conn.close()

    print(f"Base '{BASE_PRUEBAS}' lista: {tipos} tipos de habitación y {habitaciones} habitaciones "
          f"copiados; permisos para '{TEST_USER}' en {', '.join(hosts)}.")
    return None


def main():
    usuario = os.environ.get('MYSQL_ROOT_USER', 'root')
    print(f"Se va a BORRAR y volver a crear la base '{BASE_PRUEBAS}'. "
          f"De la base real ('{BASE_REAL}') solo se leen los tipos de habitación y las habitaciones.")
    contrasena = os.environ.get('MYSQL_ROOT_PASS') or getpass.getpass(f"Contraseña de MySQL para '{usuario}': ")
    error = crear_base_pruebas(usuario, contrasena)
    if error:
        print("ERROR:", error)
        return 1
    print("Para correr las pruebas con servidor (con la app del hotel cerrada):\n"
          "    set HOTEL_TEST_PASS=<contraseña de admin>\n"
          "    python -m pytest pruebas -v -rs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
