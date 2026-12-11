"""Pruebas de las piezas compartidas: fechas, texto de celdas, montos,
calendarios y barra de navegación (ui/comun.py) y la consulta de saldo."""
import re
from datetime import date, datetime
from pathlib import Path

import pytest
from PyQt5 import QtCore, QtWidgets

from utils.fechas import a_fecha, iso, para_mostrar
from utils.formateador_datos import formatear_fecha, formatear_monto
from utils.texto import ajustar_texto


# ── fechas ──────────────────────────────────────────────────────────────────
class TestFechas:
    @pytest.mark.parametrize("valor", [
        "2026-12-01", "Tue, 01 Dec 2026 00:00:00 GMT", "2026-12-01 00:00:00",
        "01/12/2026", "01-12-2026", "2026/12/01", " 2026-12-01 ",
        date(2026, 12, 1), datetime(2026, 12, 1, 15, 30),
    ])
    def test_reconoce_los_formatos_que_llegan(self, valor):
        assert a_fecha(valor) == date(2026, 12, 1)

    @pytest.mark.parametrize("valor", [None, "", "otro formato", "31/02/2026", 20261201, "12/31/2026"])
    def test_no_reconocidas(self, valor):
        assert a_fecha(valor) is None

    def test_para_mostrar(self):
        assert para_mostrar("Tue, 01 Dec 2026 00:00:00 GMT") == "01/12/2026"
        assert para_mostrar("2026-12-01", separador="-") == "01-12-2026"

    def test_para_mostrar_no_esconde_datos_raros(self):
        assert para_mostrar(None) == ""
        assert para_mostrar("") == ""
        assert para_mostrar("pendiente") == "pendiente"

    def test_iso(self):
        assert iso("01/12/2026") == "2026-12-01"
        assert iso("2026-12-01") == "2026-12-01"
        assert iso("raro") == "raro" and iso(None) == ""

    def test_formatear_fecha_conserva_su_comportamiento(self):
        assert formatear_fecha("Thu, 10 Apr 2025 00:00:00 GMT") == "10/04/2025"
        assert formatear_fecha("2025-04-10 00:00:00") == "10/04/2025"
        assert formatear_fecha("") == "" and formatear_fecha(None) == ""
        assert formatear_fecha("basura") == "basura"


# ── texto de celdas y montos ────────────────────────────────────────────────
class TestTexto:
    def test_none_se_muestra_vacio(self):
        assert ajustar_texto(None) == ""

    def test_corto_no_cambia(self):
        assert ajustar_texto("Ana", 15) == "Ana" and ajustar_texto(1500.5) == "1500.5"

    def test_corta_entre_palabras(self):
        assert ajustar_texto("una frase bastante larga", 10) == "una frase\nbastante\nlarga"

    def test_sin_espacios_corta_cada_ancho(self):
        assert ajustar_texto("x" * 25, 10) == "xxxxxxxxxx\nxxxxxxxxxx\nxxxxx"

    def test_palabra_larga_se_parte_o_no_segun_la_tabla(self):
        texto = "Hotel Supercalifragilistico"
        assert ajustar_texto(texto, 10) == "Hotel Supe\nrcalifragi\nlistico"
        assert ajustar_texto(texto, 10, cortar_palabras=False) == "Hotel\nSupercalifragilistico"


class TestMontos:
    @pytest.mark.parametrize("valor, esperado", [
        ("1500.5", "$1,500.50"), (2000, "$2,000.00"), (0, "$0.00"), (None, "$0.00"), ("", "$0.00"),
        ("no-numero", "no-numero"),
    ])
    def test_formatear_monto(self, valor, esperado):
        assert formatear_monto(valor) == esperado


# ── ui/comun.py ─────────────────────────────────────────────────────────────
class TestCalendarioComun:
    def test_estilo_y_ventana(self, qtbot):
        from ui.comun import ESTILO_CALENDARIO, crear_calendario
        cal = crear_calendario()
        qtbot.addWidget(cal)
        assert cal.styleSheet() == ESTILO_CALENDARIO
        assert cal.windowTitle() == "Calendario emergente"
        assert cal.windowFlags() & QtCore.Qt.WindowCloseButtonHint

    def test_emergente_con_fecha_y_accion(self, qtbot):
        from ui.comun import crear_calendario
        elegidas = []
        cal = crear_calendario(elegidas.append, emergente=True, fecha=QtCore.QDate(2026, 12, 1))
        qtbot.addWidget(cal)
        assert cal.windowFlags() & QtCore.Qt.Popup == QtCore.Qt.Popup
        assert cal.selectedDate() == QtCore.QDate(2026, 12, 1)
        cal.clicked.emit(QtCore.QDate(2026, 12, 3))
        assert elegidas == [QtCore.QDate(2026, 12, 3)]

    def test_cerrar_tolera_none_y_destruido(self, qtbot):
        from ui.comun import cerrar_calendario, crear_calendario
        cerrar_calendario(None)
        cal = crear_calendario()
        from PyQt5 import sip
        sip.delete(cal)
        cerrar_calendario(cal)  # no debe lanzar RuntimeError


class _Filtro(QtWidgets.QWidget):
    """Widget mínimo con lo que FiltroFechasMixin necesita."""

    def __init__(self):
        super().__init__()
        self.fecha_inic = self.fecha_fina = ''
        self.btn_fecha_inicial = QtWidgets.QPushButton('Fecha inicial')
        self.btn_fecha_final = QtWidgets.QPushButton('Fecha final')


@pytest.fixture
def filtro(qtbot):
    from ui.comun import FiltroFechasMixin

    class Filtro(FiltroFechasMixin, _Filtro):
        pass
    w = Filtro()
    qtbot.addWidget(w)
    return w


class TestFiltroFechas:
    def _elegir(self, w, mostrar, aplicar, fecha):
        getattr(w, mostrar)(None)
        w.calendar.setSelectedDate(fecha)
        getattr(w, aplicar)()

    def test_rango_valido(self, filtro):
        self._elegir(filtro, "MostarCalendarioFechaI", "getFechaI", QtCore.QDate(2026, 11, 1))
        self._elegir(filtro, "MostarCalendarioFechaF", "getFechaF", QtCore.QDate(2026, 11, 10))
        assert filtro.btn_fecha_inicial.text() == "01/11/2026"
        assert filtro.btn_fecha_final.text() == "10/11/2026"
        assert filtro.calendar is None

    def test_final_antes_de_inicial_se_rechaza(self, filtro, monkeypatch):
        avisos = []
        monkeypatch.setattr(QtWidgets.QMessageBox, "critical", staticmethod(lambda *a: avisos.append(a[2])))
        self._elegir(filtro, "MostarCalendarioFechaI", "getFechaI", QtCore.QDate(2026, 11, 10))
        self._elegir(filtro, "MostarCalendarioFechaF", "getFechaF", QtCore.QDate(2026, 11, 1))
        assert filtro.fecha_fina == '' and avisos == ["Esta fecha no es válida"]

    def test_un_solo_calendario_abierto(self, filtro):
        filtro.MostarCalendarioFechaI(None)
        primero = filtro.calendar
        filtro.MostarCalendarioFechaF(None)
        assert filtro.calendar is not primero and not primero.isVisible()

    def test_borrar_fechas(self, filtro):
        self._elegir(filtro, "MostarCalendarioFechaI", "getFechaI", QtCore.QDate(2026, 11, 1))
        filtro.BorrarFechas(None)
        assert (filtro.fecha_inic, filtro.btn_fecha_inicial.text()) == ('', 'Fecha inicial')

    def test_error_al_aplicar_se_muestra_y_no_cierra_la_app(self, filtro, monkeypatch):
        avisos = []
        monkeypatch.setattr(QtWidgets.QMessageBox, "critical", staticmethod(lambda *a: avisos.append(a[2])))
        monkeypatch.setattr(type(filtro), "_aplicar_fecha_inicial", lambda self, f: 1 / 0)
        self._elegir(filtro, "MostarCalendarioFechaI", "getFechaI", QtCore.QDate(2026, 11, 1))
        assert avisos and "fecha inicial" in avisos[0] and filtro.calendar is None


class TestNavegacion:
    def test_solo_el_activo_tiene_borde_fijo(self, qtbot):
        from ui.comun import marcar_boton_activo
        botones = []
        for i in range(3):
            b = QtWidgets.QWidget()
            b.setObjectName(f"btn_{i}")
            qtbot.addWidget(b)
            botones.append(b)
        marcar_boton_activo(botones, botones[1])
        assert "border: 3px solid black;" in botones[1].styleSheet()
        assert ":hover" not in botones[1].styleSheet()
        for b in (botones[0], botones[2]):
            assert "2px solid transparent" in b.styleSheet() and f"QWidget#{b.objectName()}:hover" in b.styleSheet()


# ── log del ejecutable ──────────────────────────────────────────────────────
class TestRegistro:
    def _leer(self, ruta):
        with open(ruta, encoding="utf-8") as f:
            return f.read()

    def test_fecha_y_hora_al_inicio_de_cada_linea(self, tmp_path):
        import re
        from utils.registro import ArchivoRegistro
        ruta = tmp_path / "app.log"
        log = ArchivoRegistro(str(ruta))
        print("Servidor listo", file=log)              # print escribe texto y "\n" por separado
        log.write("Error: algo\n  detalle de la línea 2\n")
        log.write("sin salto ")
        log.write("y luego el salto\n")
        log.close()
        lineas = self._leer(ruta).splitlines()
        assert len(lineas) == 4
        for linea in lineas:
            assert re.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} ", linea), linea
        assert lineas[0].endswith(" Servidor listo")
        assert lineas[3].endswith(" sin salto y luego el salto")

    def test_rota_al_pasar_el_tamano_y_conserva_copias(self, tmp_path):
        from utils.registro import ArchivoRegistro
        ruta = tmp_path / "app.log"
        log = ArchivoRegistro(str(ruta), tamano_maximo=200, copias=2)
        for i in range(40):
            log.write(f"renglón número {i:03d} con algo de texto\n")
        log.close()
        nombres = sorted(p.name for p in tmp_path.iterdir())
        assert nombres == ["app.log", "app.log.1", "app.log.2"]  # nunca más de 2 copias viejas
        for p in tmp_path.iterdir():
            assert p.stat().st_size <= 200 + 80
        todo = "".join(self._leer(tmp_path / n) for n in ("app.log.2", "app.log.1", "app.log"))
        assert "renglón número 039" in todo      # lo más reciente se conserva
        assert "renglón número 000" not in todo  # lo más viejo se descartó

    def test_si_windows_no_deja_renombrar_sigue_escribiendo(self, tmp_path, monkeypatch):
        import os
        from utils.registro import ArchivoRegistro
        ruta = tmp_path / "app.log"
        log = ArchivoRegistro(str(ruta), tamano_maximo=50)

        def bloqueado(*_a):
            raise PermissionError("en uso por otro proceso")
        monkeypatch.setattr(os, "replace", bloqueado)
        for i in range(5):
            log.write(f"linea {i} con texto suficiente\n")
        log.close()
        assert self._leer(ruta).count("linea") == 5

    def test_rechaza_bytes_como_un_archivo_de_texto(self, tmp_path):
        from utils.registro import ArchivoRegistro
        log = ArchivoRegistro(str(tmp_path / "app.log"))
        with pytest.raises(TypeError):
            log.write(b"")
        log.close()

    def test_flask_puede_arrancar_con_el_log_como_salida(self, tmp_path, monkeypatch):
        """Así arranca el .exe (sin consola): Flask escribe su aviso de inicio
        con click.echo. Con un log que aceptaba bytes, el servidor no arrancaba."""
        import sys
        from flask.cli import show_server_banner
        from utils.registro import ArchivoRegistro
        log = ArchivoRegistro(str(tmp_path / "app.log"))
        monkeypatch.setattr(sys, "stdout", log)
        monkeypatch.setattr(sys, "stderr", log)
        show_server_banner(False, "server")
        log.close()
        assert "Serving Flask app 'server'" in self._leer(tmp_path / "app.log")

    def test_varios_hilos_no_mezclan_lineas_completas(self, tmp_path):
        import threading
        from utils.registro import ArchivoRegistro
        ruta = tmp_path / "app.log"
        log = ArchivoRegistro(str(ruta))

        def escribir(n):
            for i in range(100):
                log.write(f"hilo{n}-{i}\n")
        hilos = [threading.Thread(target=escribir, args=(n,)) for n in range(4)]
        for h in hilos:
            h.start()
        for h in hilos:
            h.join()
        log.close()
        lineas = self._leer(ruta).splitlines()
        assert len(lineas) == 400 and all(l.split(" ", 2)[2].startswith("hilo") for l in lineas)


# ── saldo de una reservación (abonos) ───────────────────────────────────────
class _Respuesta:
    def __init__(self, datos):
        self._datos = datos

    def json(self):
        return self._datos


class TestConsultarSaldo:
    @pytest.fixture
    def responder(self, monkeypatch):
        import dialogos.DialogoAbono as modulo

        def poner(datos):
            monkeypatch.setattr(modulo.requests, "get", lambda *a, **k: _Respuesta(datos))
        return poner

    def test_saldo(self, responder):
        from dialogos.DialogoAbono import DialogoAbono
        responder({"success": True, "data": {"Costo_total": "1500.00", "Deposito": "500.00"}})
        assert DialogoAbono.consultar_saldo(1, "u", "p") == (1000.0, None)
        assert DialogoAbono.verificar_diferencia(1, "u", "p") == 1000.0

    def test_motivo_del_servidor_llega_a_la_pantalla(self, responder):
        from dialogos.DialogoAbono import DialogoAbono
        responder({"success": False, "message": "Reservación no encontrada"})
        assert DialogoAbono.consultar_saldo(1, "u", "p") == (None, "Reservación no encontrada")
        assert DialogoAbono.verificar_diferencia(1, "u", "p") is None

    def test_respuesta_incompleta(self, responder):
        from dialogos.DialogoAbono import DialogoAbono
        responder({"success": True, "data": {"Costo_total": "1500.00"}})
        saldo, motivo = DialogoAbono.consultar_saldo(1, "u", "p")
        assert saldo is None and "depósito" in motivo


# ── imágenes ────────────────────────────────────────────────────────────────
def test_existen_todas_las_imagenes_que_usa_la_interfaz():
    """Si falta una imagen Qt no avisa: el botón sale sin dibujo. Pasó con
    guardar.png y deshacer.png al borrar imágenes que parecían sin uso."""
    raiz = Path(__file__).resolve().parent.parent
    # Nunca ha existido; solo adorna la casilla "Llaves" del check-out.
    conocidas = {"tarjeta-clave.png"}
    # Windows no distingue mayúsculas en los nombres de archivo.
    existentes = {f.name.lower() for f in (raiz / "Images").iterdir()}
    codigo = [raiz / "launcher.py", *(raiz / "ui").rglob("*.py"), *(raiz / "dialogos").rglob("*.py")]
    faltan = {f"{nombre} ({archivo.name})"
              for archivo in codigo
              for nombre in re.findall(r"""["']([^"'/\\]+\.(?:png|svg|gif|ico|jpe?g))["']""",
                                       archivo.read_text(encoding="utf-8"))
              if nombre.lower() not in existentes | conocidas}
    assert not faltan
