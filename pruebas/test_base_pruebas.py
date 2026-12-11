"""Pruebas del script que crea la base de pruebas (pruebas/base_pruebas.py).

No usan MySQL: la conexión y el cliente mysql se sustituyen por versiones falsas.
"""
import subprocess

import mysql.connector
import pytest

from pruebas import base_pruebas
from pruebas.config import BASE_REAL


class ConexionFalsa:
    def __init__(self, hosts=("localhost",)):
        self.sql = []
        self.commits = 0
        self.hosts = hosts

    def cursor(self):
        conexion = self

        class Cursor:
            rowcount = 3

            def execute(self, sql, params=()):
                conexion.sql.append(sql % tuple(repr(p) for p in params) if params else sql)
                self._resultado = [(h,) for h in conexion.hosts] if "FROM mysql.user" in sql else []

            def fetchall(self):
                return self._resultado

            def close(self):
                pass
        return Cursor()

    def commit(self):
        self.commits += 1

    def close(self):
        pass


@pytest.fixture
def conexion(monkeypatch):
    falsa = ConexionFalsa()
    monkeypatch.setattr(mysql.connector, "connect", lambda **_k: falsa)
    monkeypatch.setattr(base_pruebas, "cargar_esquema", lambda *_a: None)
    return falsa


class TestNombre:
    @pytest.mark.parametrize("nombre", ["hotel_posada_riscal_pruebas", "pruebas_hotel", "Hotel_Prueba_2"])
    def test_acepta_nombres_de_prueba(self, nombre):
        assert base_pruebas.validar_nombre(nombre) is None

    @pytest.mark.parametrize("nombre", [BASE_REAL, BASE_REAL.upper(), "otra_base", "",
                                        "x`; DROP DATABASE hotel_posada_riscal; -- prueba"])
    def test_rechaza_la_real_y_nombres_raros(self, nombre):
        assert base_pruebas.validar_nombre(nombre) is not None

    def test_con_nombre_real_ni_siquiera_se_conecta(self, monkeypatch):
        monkeypatch.setattr(base_pruebas, "BASE_PRUEBAS", BASE_REAL)
        conexiones = []
        monkeypatch.setattr(mysql.connector, "connect", lambda **k: conexiones.append(k))
        assert "no parece una base de pruebas" in base_pruebas.crear_base_pruebas("root", "x")
        assert conexiones == []


class TestCrearBase:
    def test_pasos_en_orden(self, conexion):
        assert base_pruebas.crear_base_pruebas("root", "x") is None
        prueba = base_pruebas.BASE_PRUEBAS
        assert conexion.sql[0] == f"DROP DATABASE IF EXISTS `{prueba}`"
        assert conexion.sql[1].startswith(f"CREATE DATABASE `{prueba}`")
        assert conexion.sql[-1] == f"GRANT ALL PRIVILEGES ON `{prueba}`.* TO 'admin'@'localhost'"
        assert conexion.commits == 1

    def test_de_la_base_real_solo_se_lee(self, conexion):
        base_pruebas.crear_base_pruebas("root", "x")
        prueba = base_pruebas.BASE_PRUEBAS
        con_la_real = [s for s in conexion.sql if f"`{BASE_REAL}`" in s]
        assert len(con_la_real) == 2  # tipos de habitación y habitaciones
        for sql in con_la_real:
            destino, origen = sql.split(" SELECT ", 1)
            assert destino.startswith(f"INSERT INTO `{prueba}`.")
            assert f"FROM `{BASE_REAL}`." in origen
        for sql in conexion.sql:
            assert not sql.upper().startswith(("DELETE", "UPDATE", "TRUNCATE", "ALTER")), sql

    def test_no_copia_huespedes_ni_reservaciones(self, conexion):
        base_pruebas.crear_base_pruebas("root", "x")
        texto = " ".join(conexion.sql).lower()
        for tabla in ("huespedes", "reservaciones", "registro_pagos", "salidas", "grupos"):
            assert f".{tabla}" not in texto

    def test_permisos_en_cada_host_del_usuario(self, conexion):
        conexion.hosts = ("localhost", "127.0.0.1")
        base_pruebas.crear_base_pruebas("root", "x")
        grants = [s for s in conexion.sql if s.startswith("GRANT")]
        assert [g.rsplit(" TO ", 1)[1] for g in grants] == ["'admin'@'localhost'", "'admin'@'127.0.0.1'"]

    def test_avisa_si_el_usuario_no_existe(self, conexion):
        conexion.hosts = ()
        assert "no existe" in base_pruebas.crear_base_pruebas("root", "x")
        assert conexion.commits == 0

    def test_error_al_cargar_esquema_detiene_todo(self, conexion, monkeypatch):
        monkeypatch.setattr(base_pruebas, "cargar_esquema", lambda *_a: "ERROR 1064 sintaxis")
        assert "1064" in base_pruebas.crear_base_pruebas("root", "x")
        assert not any(s.startswith("INSERT") for s in conexion.sql)


class TestCargarEsquema:
    def test_usa_el_cliente_mysql_con_la_contrasena_por_entorno(self, monkeypatch):
        capturado = {}

        def run(cmd, **kwargs):
            capturado["cmd"], capturado["kwargs"] = cmd, kwargs
            capturado["primera_linea"] = kwargs["stdin"].readline()
            return subprocess.CompletedProcess(cmd, 0, b"", b"")

        monkeypatch.setattr(subprocess, "run", run)
        assert base_pruebas.cargar_esquema("root", "secreta", "127.0.0.1", 3306, "base_prueba") is None
        assert "--no-defaults" in capturado["cmd"] and capturado["cmd"][-1] == "base_prueba"
        assert not any("secreta" in a for a in capturado["cmd"])
        assert capturado["kwargs"]["env"]["MYSQL_PWD"] == "secreta"
        assert capturado["primera_linea"].startswith(b"-- Estructura")

    def test_reporta_el_error_de_mysql(self, monkeypatch):
        monkeypatch.setattr(subprocess, "run", lambda cmd, **k: subprocess.CompletedProcess(
            cmd, 1, b"", "ERROR 1044: Acceso denegado".encode("utf-8")))
        assert base_pruebas.cargar_esquema("root", "x", "h", 1, "b") == "ERROR 1044: Acceso denegado"
