"""
Pruebas automatizadas — Sección MODIFICACIONES
================================================
Cubre:
  1. Estructura e inicialización del widget
  2. Tabla de reservaciones (columnas, cabeceras, comportamiento)
  3. Botones de acción (ELIMINAR, MODIFICAR, GUARDAR, DESHACER, ABONAR, PRECIO)
  4. Sección de filtro por fecha (botones, calendarios, estado inicial)
  5. Credenciales (set_credentials)
  6. Estado de instancia inicial (listas internas)
  7. Señales declaradas
  8. Pruebas con servidor (filtrar, ciclo eliminar/deshacer)

Ejecución (desde Ejecutable/):
  pytest pruebas/test_modificaciones.py -v
  pytest pruebas/test_modificaciones.py -v -m "not servidor"
"""
import pytest
from PyQt5 import QtCore, QtWidgets
from PyQt5.Qt import Qt

from pruebas.config import TEST_USER, TEST_PASS
from ui.modificaciones.Modificaciones import Modificaciones

_HEADERS = ["ID", "Habitación", "Responsable", "Tipo de habitación",
            "Grupo", "Entrada", "Salida", "Costo total"]


# ── fixture principal ─────────────────────────────────────────────────────────
@pytest.fixture
def widget(qtbot):
    w = Modificaciones()
    qtbot.addWidget(w)
    w.set_credentials(TEST_USER, TEST_PASS)
    return w


# ── helpers ───────────────────────────────────────────────────────────────────
def _texto_btn(btn: QtWidgets.QWidget) -> str:
    """Texto visible del botón de acción (QWidget con QLabel interno)."""
    for lbl in btn.findChildren(QtWidgets.QLabel):
        if lbl.text() and lbl.pixmap() is None:
            return lbl.text()
    return ""


# ─────────────────────────────────────────────────────────────────────────────
class TestEstructuraBase:
    """Creación del widget y elementos estructurales básicos."""

    def test_crea_sin_error(self, qtbot):
        w = Modificaciones()
        qtbot.addWidget(w)
        assert w is not None

    def test_es_qwidget(self, widget):
        assert isinstance(widget, QtWidgets.QWidget)

    def test_titulo_reservaciones_existe(self, widget):
        labels = widget.findChildren(QtWidgets.QLabel)
        textos = [l.text() for l in labels]
        assert "RESERVACIONES" in textos

    def test_tiene_tabla(self, widget):
        assert hasattr(widget, "tabla")
        assert isinstance(widget.tabla, QtWidgets.QTableWidget)

    def test_tiene_btn_filtrar(self, widget):
        assert hasattr(widget, "btn_filtrar")
        assert isinstance(widget.btn_filtrar, QtWidgets.QPushButton)

    def test_senal_eliminacion_completada(self, widget):
        assert hasattr(widget, "eliminacion_completada")

    def test_senal_precios_actualizados(self, widget):
        assert hasattr(widget, "precios_actualizados")


# ─────────────────────────────────────────────────────────────────────────────
class TestTabla:
    """Propiedades de la tabla de reservaciones."""

    def test_columnas_son_8(self, widget):
        assert widget.tabla.columnCount() == 8

    def test_filas_iniciales_son_30(self, widget):
        assert widget.tabla.rowCount() == 30

    def test_cabecera_id(self, widget):
        assert widget.tabla.horizontalHeaderItem(0).text() == "ID"

    def test_cabecera_habitacion(self, widget):
        assert widget.tabla.horizontalHeaderItem(1).text() == "Habitación"

    def test_cabecera_responsable(self, widget):
        assert widget.tabla.horizontalHeaderItem(2).text() == "Responsable"

    def test_cabecera_tipo_habitacion(self, widget):
        assert widget.tabla.horizontalHeaderItem(3).text() == "Tipo de habitación"

    def test_cabecera_grupo(self, widget):
        assert widget.tabla.horizontalHeaderItem(4).text() == "Grupo"

    def test_cabecera_entrada(self, widget):
        assert widget.tabla.horizontalHeaderItem(5).text() == "Entrada"

    def test_cabecera_salida(self, widget):
        assert widget.tabla.horizontalHeaderItem(6).text() == "Salida"

    def test_cabecera_costo_total(self, widget):
        assert widget.tabla.horizontalHeaderItem(7).text() == "Costo total"

    def test_todas_cabeceras(self, widget):
        headers = [widget.tabla.horizontalHeaderItem(i).text() for i in range(8)]
        assert headers == _HEADERS

    def test_no_editable(self, widget):
        assert widget.tabla.editTriggers() == QtWidgets.QAbstractItemView.NoEditTriggers

    def test_seleccion_por_fila(self, widget):
        assert widget.tabla.selectionBehavior() == QtWidgets.QAbstractItemView.SelectRows

    def test_cabecera_vertical_oculta(self, widget):
        assert not widget.tabla.verticalHeader().isVisible()


# ─────────────────────────────────────────────────────────────────────────────
class TestBotonesAccion:
    """Los seis botones de acción principales."""

    def test_btn_eliminar_existe(self, widget):
        assert hasattr(widget, "btn_eliminar")
        assert isinstance(widget.btn_eliminar, QtWidgets.QWidget)

    def test_btn_modificar_existe(self, widget):
        assert hasattr(widget, "btn_modificar")
        assert isinstance(widget.btn_modificar, QtWidgets.QWidget)

    def test_btn_guardar_existe(self, widget):
        assert hasattr(widget, "btn_guardar")
        assert isinstance(widget.btn_guardar, QtWidgets.QWidget)

    def test_btn_deshacer_existe(self, widget):
        assert hasattr(widget, "btn_deshacer")
        assert isinstance(widget.btn_deshacer, QtWidgets.QWidget)

    def test_btn_abonar_existe(self, widget):
        assert hasattr(widget, "btn_abonar")
        assert isinstance(widget.btn_abonar, QtWidgets.QWidget)

    def test_btn_precio_existe(self, widget):
        assert hasattr(widget, "btn_precio")
        assert isinstance(widget.btn_precio, QtWidgets.QWidget)

    def test_texto_eliminar(self, widget):
        assert _texto_btn(widget.btn_eliminar) == "ELIMINAR"

    def test_texto_modificar(self, widget):
        assert _texto_btn(widget.btn_modificar) == "MODIFICAR"

    def test_texto_guardar(self, widget):
        assert _texto_btn(widget.btn_guardar) == "GUARDAR"

    def test_texto_deshacer(self, widget):
        assert _texto_btn(widget.btn_deshacer) == "DESHACER"

    def test_texto_abonar(self, widget):
        assert _texto_btn(widget.btn_abonar) == "ABONAR"

    def test_texto_precio(self, widget):
        assert _texto_btn(widget.btn_precio) == "PRECIO"

    def test_tamano_botones_210x160(self, widget):
        for btn in (widget.btn_eliminar, widget.btn_modificar, widget.btn_guardar,
                    widget.btn_deshacer, widget.btn_abonar, widget.btn_precio):
            assert btn.width() == 210
            assert btn.height() == 160

    def test_botones_tienen_icono(self, widget):
        for btn in (widget.btn_eliminar, widget.btn_modificar, widget.btn_guardar,
                    widget.btn_deshacer, widget.btn_abonar, widget.btn_precio):
            labels = btn.findChildren(QtWidgets.QLabel)
            assert len(labels) == 2


# ─────────────────────────────────────────────────────────────────────────────
class TestFiltroDeFechas:
    """Sección de filtro por fecha."""

    def test_btn_fecha_inicio_existe(self, widget):
        assert hasattr(widget, "btn_fecha_inicio")
        assert isinstance(widget.btn_fecha_inicio, QtWidgets.QPushButton)

    def test_btn_fecha_fin_existe(self, widget):
        assert hasattr(widget, "btn_fecha_fin")
        assert isinstance(widget.btn_fecha_fin, QtWidgets.QPushButton)

    def test_btn_filtrar_texto(self, widget):
        assert widget.btn_filtrar.text() == "🔍 Filtrar"

    def test_btn_filtrar_habilitado(self, widget):
        assert widget.btn_filtrar.isEnabled()

    def test_btn_fecha_inicio_texto_empieza_con_emoji(self, widget):
        assert widget.btn_fecha_inicio.text().startswith("📅")

    def test_btn_fecha_fin_texto_empieza_con_emoji(self, widget):
        assert widget.btn_fecha_fin.text().startswith("📅")

    def test_fecha_inicio_valor_es_qdate(self, widget):
        assert isinstance(widget.fecha_inicio_valor, QtCore.QDate)

    def test_fecha_fin_valor_es_qdate(self, widget):
        assert isinstance(widget.fecha_fin_valor, QtCore.QDate)

    def test_fecha_inicio_es_hoy(self, widget):
        assert widget.fecha_inicio_valor == QtCore.QDate.currentDate()

    def test_fecha_fin_es_hoy(self, widget):
        assert widget.fecha_fin_valor == QtCore.QDate.currentDate()

    def test_calendar_inicio_existe(self, widget):
        assert hasattr(widget, "calendar_inicio")
        assert isinstance(widget.calendar_inicio, QtWidgets.QCalendarWidget)

    def test_calendar_fin_existe(self, widget):
        assert hasattr(widget, "calendar_fin")
        assert isinstance(widget.calendar_fin, QtWidgets.QCalendarWidget)

    def test_calendarios_ocultos_inicial(self, widget):
        assert not widget.calendar_inicio.isVisible()
        assert not widget.calendar_fin.isVisible()

    def test_calendarios_son_popup(self, widget):
        assert int(widget.calendar_inicio.windowFlags()) & int(Qt.Popup)
        assert int(widget.calendar_fin.windowFlags()) & int(Qt.Popup)


# ─────────────────────────────────────────────────────────────────────────────
class TestEstadoInicial:
    """Variables de instancia antes y después de set_credentials."""

    def test_username_none_sin_credenciales(self, qtbot):
        w = Modificaciones()
        qtbot.addWidget(w)
        assert w.username is None

    def test_password_none_sin_credenciales(self, qtbot):
        w = Modificaciones()
        qtbot.addWidget(w)
        assert w.password is None

    def test_reservaciones_originales_vacia(self, qtbot):
        w = Modificaciones()
        qtbot.addWidget(w)
        assert w.reservaciones_originales == []

    def test_reservaciones_actuales_vacia(self, qtbot):
        w = Modificaciones()
        qtbot.addWidget(w)
        assert w.reservaciones_actuales == []

    def test_reservaciones_a_eliminar_vacia(self, qtbot):
        w = Modificaciones()
        qtbot.addWidget(w)
        assert w.reservaciones_a_eliminar == []

    def test_historial_deshacer_vacio(self, qtbot):
        w = Modificaciones()
        qtbot.addWidget(w)
        assert w.historial_deshacer == []


# ─────────────────────────────────────────────────────────────────────────────
class TestCredenciales:
    """set_credentials guarda valores y no carga datos automáticamente."""

    def test_guarda_username(self, widget):
        assert widget.username == TEST_USER

    def test_guarda_password(self, widget):
        assert widget.password == TEST_PASS

    def test_no_autocarga_al_set_credentials(self, qtbot):
        w = Modificaciones()
        qtbot.addWidget(w)
        w.set_credentials(TEST_USER, TEST_PASS)
        # Las listas deben seguir vacías (no auto-carga)
        assert w.reservaciones_originales == []
        assert w.reservaciones_actuales == []

    def test_tabla_sigue_vacia_tras_set_credentials(self, widget):
        # Las 30 filas iniciales deben estar sin contenido
        for row in range(widget.tabla.rowCount()):
            item = widget.tabla.item(row, 0)
            assert item is None or item.text() == ""


# ─────────────────────────────────────────────────────────────────────────────
class TestConServidor:
    """Pruebas que requieren el servidor Flask activo."""

    @pytest.mark.servidor
    def test_filtrar_no_lanza_excepcion(self, widget, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        widget.filtrar_por_fecha()

    @pytest.mark.servidor
    def test_filtrar_popula_reservaciones_originales(self, widget, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        widget.filtrar_por_fecha()
        assert isinstance(widget.reservaciones_originales, list)

    @pytest.mark.servidor
    def test_filtrar_popula_reservaciones_actuales(self, widget, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        widget.filtrar_por_fecha()
        assert isinstance(widget.reservaciones_actuales, list)

    @pytest.mark.servidor
    def test_filtrar_limpia_a_eliminar(self, widget, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        widget.reservaciones_a_eliminar = [999]
        widget.filtrar_por_fecha()
        assert widget.reservaciones_a_eliminar == []

    @pytest.mark.servidor
    def test_btn_filtrar_vuelve_a_habilitarse(self, widget, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        widget.filtrar_por_fecha()
        assert widget.btn_filtrar.isEnabled()

    @pytest.mark.servidor
    def test_btn_filtrar_vuelve_a_texto_original(self, widget, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        widget.filtrar_por_fecha()
        assert widget.btn_filtrar.text() == "🔍 Filtrar"

    @pytest.mark.servidor
    def test_filtrar_originales_igual_actuales_tras_carga(self, widget, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        widget.filtrar_por_fecha()
        assert widget.reservaciones_originales == widget.reservaciones_actuales

    @pytest.mark.servidor
    def test_tabla_tiene_filas_tras_filtrar(self, widget, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        widget.filtrar_por_fecha()
        n = len(widget.reservaciones_actuales)
        assert widget.tabla.rowCount() == max(n, 30)

    @pytest.mark.servidor
    def test_ciclo_eliminar_deshacer(self, widget, servidor_activo):
        """Marcar una fila para eliminar y luego deshacerla."""
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        widget.filtrar_por_fecha()
        if not widget.reservaciones_actuales:
            pytest.skip("Sin reservaciones para probar el ciclo eliminar/deshacer")

        widget.tabla.selectRow(0)
        widget.eliminar_reservacion(None)
        assert len(widget.reservaciones_a_eliminar) == 1

        widget.deshacer_cambios(None)
        assert widget.reservaciones_a_eliminar == []
        assert len(widget.reservaciones_actuales) == len(widget.reservaciones_originales)
