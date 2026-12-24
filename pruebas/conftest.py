"""
Configuración compartida para todas las pruebas de Hotel Posada Riscal.

Cómo ejecutar (desde la carpeta Ejecutable/):
    pytest pruebas/ -m "not servidor"   <- sin base de datos (lo normal)
    pytest pruebas/ -v -rs              <- también las de servidor (base de pruebas)

Sin pantalla (QT_QPA_PLATFORM=offscreen): en Windows, mostrar cualquier
QMessageBox en ese modo tumba Qt. Por eso, solo en ese modo, los mensajes se
registran en vez de mostrarse (fixture `mensajes_qt`) y se responde "Aceptar"/"Sí".

Pruebas con servidor (@pytest.mark.servidor):
  - Usan SOLO la base de pruebas (HOTEL_TEST_DB, por defecto
    hotel_posada_riscal_pruebas), nunca la real. Créala una vez con:
        python -m pruebas.base_pruebas
  - Necesitan la variable HOTEL_TEST_PASS (y HOTEL_TEST_USER si no es admin).
  - Levantan su propio servidor en 127.0.0.1:5000: la aplicación del hotel
    debe estar cerrada. Si falta algo, se omiten y dicen por qué (usa -rs).
"""
import os
import socket
import sys
import threading

import pytest

# Asegurar que Ejecutable/ esté en el path para los imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Las pruebas no deben lanzar mysqldump al simular un inicio de sesión.
os.environ.setdefault("HOTEL_RESPALDO_AUTO", "no")

from pruebas.config import BASE_PRUEBAS, BASE_REAL, SERVER_URL, TEST_PASS, TEST_USER  # noqa: E402

# servidor/conexiones.py lee el nombre de la base al importarse: se fija aquí, antes de que
# cualquier prueba lo importe, para que el servidor de pruebas nunca apunte a
# la base real.
os.environ["HOTEL_DB_NOMBRE"] = BASE_PRUEBAS

_SIN_PANTALLA = os.environ.get("QT_QPA_PLATFORM", "").split(":")[0] in ("offscreen", "minimal")


# ── mensajes sin pantalla ────────────────────────────────────────────────────
def _respuesta_afirmativa(args, kwargs):
    from PyQt5.QtWidgets import QMessageBox
    botones = args[0] if args else kwargs.get("buttons", QMessageBox.Yes | QMessageBox.No)
    for boton in (QMessageBox.Yes, QMessageBox.Ok):
        if int(botones) & int(boton):
            return boton
    return QMessageBox.Ok


@pytest.fixture(autouse=True)
def mensajes_qt(monkeypatch):
    """Lista de (tipo, título, texto) de los QMessageBox de la prueba.

    Solo sin pantalla se interceptan; con pantalla los mensajes se muestran
    normal y la lista queda vacía.
    """
    registro = []
    if not _SIN_PANTALLA:
        yield registro
        return
    from PyQt5.QtWidgets import QMessageBox

    def estatico(tipo):
        def mostrar(parent, titulo, texto, *args, **kwargs):
            registro.append((tipo, titulo, texto))
            return _respuesta_afirmativa(args, kwargs) if tipo == "question" else QMessageBox.Ok
        return staticmethod(mostrar)

    for tipo in ("critical", "warning", "information", "question", "about"):
        monkeypatch.setattr(QMessageBox, tipo, estatico(tipo))

    def ejecutar(self):
        registro.append(("exec", self.windowTitle(), self.text()))
        return QMessageBox.Ok

    for nombre in ("exec_", "exec"):
        if hasattr(QMessageBox, nombre):
            monkeypatch.setattr(QMessageBox, nombre, ejecutar)
    for nombre in ("show", "open"):
        monkeypatch.setattr(QMessageBox, nombre,
                            lambda self, _n=nombre: registro.append((_n, self.windowTitle(), self.text())))
    yield registro


# ── servidor de pruebas (una sola vez por sesión) ────────────────────────────
def _puerto_ocupado(host="127.0.0.1", puerto=5000):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex((host, puerto)) == 0


@pytest.fixture(scope="session")
def servidor_activo():
    """Levanta un servidor propio conectado a la base de pruebas e inicia sesión.

    Si no se puede, omite la prueba diciendo por qué. Nunca usa la base real
    ni un servidor que ya estuviera corriendo (podría ser la app del hotel).
    """
    if BASE_PRUEBAS == BASE_REAL:
        pytest.skip("HOTEL_TEST_DB no puede ser la base real.")
    if not TEST_PASS:
        pytest.skip("Define HOTEL_TEST_PASS (contraseña de MySQL de HOTEL_TEST_USER) "
                    "para correr las pruebas con servidor.")
    if _puerto_ocupado():
        pytest.skip("Hay algo escuchando en 127.0.0.1:5000 (¿la aplicación del hotel está abierta?). "
                    "Ciérrala: estas pruebas levantan su propio servidor con la base de pruebas.")

    import mysql.connector
    import requests
    import server
    from werkzeug.serving import make_server

    if server.DB_NOMBRE != BASE_PRUEBAS:
        pytest.exit(f"El servidor apunta a '{server.DB_NOMBRE}' y no a la base de pruebas; "
                    "no se corre nada para no tocar la base real.", returncode=3)
    try:
        mysql.connector.connect(**server.get_config(TEST_USER, TEST_PASS)).close()
    except mysql.connector.Error as e:
        pytest.skip(f"No se pudo entrar a la base de pruebas '{BASE_PRUEBAS}' ({e}). "
                    "Créala con: python -m pruebas.base_pruebas")

    servidor = make_server("127.0.0.1", 5000, server.app, threaded=True)
    threading.Thread(target=servidor.serve_forever, daemon=True, name="ServidorPruebas").start()
    try:
        # Las rutas con conexion_sesion() necesitan un inicio de sesión activo.
        respuesta = requests.post(f"{SERVER_URL}/api/conexion",
                                  json={"username": TEST_USER, "password": TEST_PASS}, timeout=15)
        if not respuesta.json().get("success"):
            pytest.skip(f"No se pudo iniciar sesión en el servidor de pruebas: {respuesta.json().get('message')}")
        yield True
    finally:
        try:
            requests.get(f"{SERVER_URL}/api/CloseSession", timeout=5)
        except Exception:
            pass  # el servidor se apaga de todos modos
        servidor.shutdown()


# ── marcadores personalizados ────────────────────────────────────────────────
def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "servidor: usa un servidor propio con la base de pruebas (ver conftest.py)"
    )
