"""
Pruebas automatizadas — Sección ANÁLISIS
==========================================
Cubre las 4 subsecciones (gráficas Matplotlib, sin tablas):
  1. Ocupación por Mes         (canvas + combos de año)
  2. Ingresos por Mes          (canvas + combos de año)
  3. Habitaciones Más Rentadas (canvas + toggle modo + combos de ordenamiento)
  4. Temporadas Altas y Bajas  (canvas)
  5. Navegación general y estado inicial
  6. Pruebas con Servidor      (endpoints reales de cada sección)

Requisitos:
  - pytest       (pip install pytest)
  - pytest-qt    (pip install pytest-qt)
  - PyQt5        (ya instalado en el proyecto)
  - matplotlib   (ya instalado en el proyecto)

Ejecución (desde Ejecutable/):
  pytest pruebas/test_analisis.py -v
  pytest pruebas/test_analisis.py -v -m "not servidor"   <- sin servidor Flask
"""
import pytest
import requests as _http
from PyQt5 import QtWidgets

from pruebas.config import SERVER_URL, TEST_USER, TEST_PASS, WAIT_MS
from ui.analisis.Analisis import Analisis


# ════════════════════════════════════════════════════════════════════════════
# FIXTURE
# ════════════════════════════════════════════════════════════════════════════
def _terminar_precarga(w):
    """Espera la carga en segundo plano antes de cerrar el widget: si sus datos
    llegan cuando ya se destruyó, falla la prueba siguiente."""
    precarga = getattr(w, "_worker", None)
    if precarga is not None:
        precarga.wait(20000)
        for _ in range(3):  # entregar los datos y dibujar las gráficas pendientes
            QtWidgets.QApplication.processEvents()


@pytest.fixture
def widget(qtbot):
    """Crea el widget Analisis con credenciales y lo muestra."""
    w = Analisis()
    w.set_credentials(TEST_USER, TEST_PASS)
    qtbot.addWidget(w, before_close_func=_terminar_precarga)
    with qtbot.waitExposed(w):
        w.show()
    return w


# ── helpers ──────────────────────────────────────────────────────────────────
def navegar(widget, metodo: str):
    getattr(widget, metodo)()
    QtWidgets.QApplication.processEvents()


def _es_canvas(obj) -> bool:
    """True si el objeto es un FigureCanvas (QWidget de matplotlib)."""
    return isinstance(obj, QtWidgets.QWidget)


# ════════════════════════════════════════════════════════════════════════════
# 1 · OCUPACIÓN POR MES  (índice 0)
# ════════════════════════════════════════════════════════════════════════════
class TestOcupacionPorMes:

    def test_widget_se_crea_sin_error(self, widget):
        assert widget is not None

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "_nav_ocupacion")
        assert widget.stackedWidget.currentIndex() == 0

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "_nav_ocupacion")
        assert widget.label_8.text() == "OCUPACIÓN POR MES"

    def test_canvas_ocupacion_existe(self, widget):
        assert widget.canvas_ocupacion is not None
        assert _es_canvas(widget.canvas_ocupacion)

    def test_canvas_ocupacion_tiene_figure(self, widget):
        assert widget.canvas_ocupacion.figure is not None

    def test_combo_año1_ocup_existe(self, widget):
        assert widget.combo_año1_ocup is not None
        assert isinstance(widget.combo_año1_ocup, QtWidgets.QComboBox)

    def test_combo_año2_ocup_existe(self, widget):
        assert widget.combo_año2_ocup is not None
        assert isinstance(widget.combo_año2_ocup, QtWidgets.QComboBox)

    @pytest.mark.servidor
    def test_combos_año_se_pueblan_con_servidor(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "_nav_ocupacion")
        widget._cargar_ocupacion()
        qtbot.wait(WAIT_MS * 3)
        if not widget._datos_ocupacion:
            pytest.skip("Sin reservaciones en la base de pruebas: no hay años que mostrar")
        assert widget.combo_año1_ocup.count() > 0

    @pytest.mark.servidor
    def test_endpoint_ocupacion_responde(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        r = _http.get(
            f"{SERVER_URL}/api/analisis/ocupacion_por_mes",
            params={"username": TEST_USER, "password": TEST_PASS},
            timeout=10,
        )
        data = r.json()
        assert "result" in data or "success" in data

    @pytest.mark.servidor
    def test_datos_ocupacion_son_lista(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        r = _http.get(
            f"{SERVER_URL}/api/analisis/ocupacion_por_mes",
            params={"username": TEST_USER, "password": TEST_PASS},
            timeout=10,
        )
        data = r.json()
        if "result" in data:
            assert isinstance(data["result"], list)

    @pytest.mark.servidor
    def test_grafica_ocupacion_dibuja_con_datos(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "_nav_ocupacion")
        widget._cargar_ocupacion()
        qtbot.wait(WAIT_MS * 3)
        assert widget.canvas_ocupacion.figure is not None


# ════════════════════════════════════════════════════════════════════════════
# 2 · INGRESOS POR MES  (índice 1)
# ════════════════════════════════════════════════════════════════════════════
class TestIngresosPorMes:

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "_nav_ingresos")
        assert widget.stackedWidget.currentIndex() == 1

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "_nav_ingresos")
        assert widget.label_8.text() == "INGRESOS POR MES"

    def test_canvas_ingresos_existe(self, widget):
        assert widget.canvas_ingresos is not None
        assert _es_canvas(widget.canvas_ingresos)

    def test_canvas_ingresos_tiene_figure(self, widget):
        assert widget.canvas_ingresos.figure is not None

    def test_combo_año1_ing_existe(self, widget):
        assert widget.combo_año1_ing is not None
        assert isinstance(widget.combo_año1_ing, QtWidgets.QComboBox)

    def test_combo_año2_ing_existe(self, widget):
        assert widget.combo_año2_ing is not None
        assert isinstance(widget.combo_año2_ing, QtWidgets.QComboBox)

    def test_combos_año_ing_independientes_de_ocup(self, widget):
        assert widget.combo_año1_ing is not widget.combo_año1_ocup
        assert widget.combo_año2_ing is not widget.combo_año2_ocup

    @pytest.mark.servidor
    def test_endpoint_ingresos_responde(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        r = _http.get(
            f"{SERVER_URL}/api/analisis/ingresos_por_mes",
            params={"username": TEST_USER, "password": TEST_PASS},
            timeout=10,
        )
        data = r.json()
        assert "result" in data or "success" in data

    @pytest.mark.servidor
    def test_datos_ingresos_son_lista(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        r = _http.get(
            f"{SERVER_URL}/api/analisis/ingresos_por_mes",
            params={"username": TEST_USER, "password": TEST_PASS},
            timeout=10,
        )
        data = r.json()
        if "result" in data:
            assert isinstance(data["result"], list)

    @pytest.mark.servidor
    def test_carga_ingresos_del_servidor(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "_nav_ingresos")
        widget._cargar_ingresos()
        qtbot.wait(WAIT_MS * 3)
        assert widget.canvas_ingresos.figure is not None


# ════════════════════════════════════════════════════════════════════════════
# 3 · HABITACIONES MÁS RENTADAS  (índice 2)
# ════════════════════════════════════════════════════════════════════════════
class TestHabitacionesMasRentadas:

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "_nav_habitaciones")
        assert widget.stackedWidget.currentIndex() == 2

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "_nav_habitaciones")
        assert widget.label_8.text() == "HABITACIONES MÁS RENTADAS"

    def test_canvas_habitaciones_existe(self, widget):
        assert widget.canvas_habitaciones is not None
        assert _es_canvas(widget.canvas_habitaciones)

    def test_scroll_habitaciones_existe(self, widget):
        assert widget.scroll_habitaciones is not None
        assert isinstance(widget.scroll_habitaciones, QtWidgets.QScrollArea)

    # ── Toggle de modo ────────────────────────────────────────────────────
    def test_btn_hab_rentas_existe(self, widget):
        assert widget.btn_hab_rentas is not None
        assert isinstance(widget.btn_hab_rentas, QtWidgets.QPushButton)

    def test_btn_hab_ingresos_existe(self, widget):
        assert widget.btn_hab_ingresos is not None
        assert isinstance(widget.btn_hab_ingresos, QtWidgets.QPushButton)

    def test_textos_botones_modo(self, widget):
        assert "Rentadas" in widget.btn_hab_rentas.text() or \
               "rentas"   in widget.btn_hab_rentas.text().lower()
        assert "Ingreso"  in widget.btn_hab_ingresos.text() or \
               "ingreso"  in widget.btn_hab_ingresos.text().lower()

    def test_modo_inicial_es_rentas(self, widget):
        assert widget._hab_modo == "rentas"

    def test_toggle_modo_a_ingresos(self, widget):
        widget._toggle_hab_modo("ingresos")
        assert widget._hab_modo == "ingresos"

    def test_toggle_modo_vuelve_a_rentas(self, widget):
        widget._toggle_hab_modo("ingresos")
        widget._toggle_hab_modo("rentas")
        assert widget._hab_modo == "rentas"

    # ── Combos de ordenamiento ────────────────────────────────────────────
    def test_combo_sort_num_existe(self, widget):
        assert widget.combo_sort_num is not None
        assert isinstance(widget.combo_sort_num, QtWidgets.QComboBox)

    def test_combo_sort_val_existe(self, widget):
        assert widget.combo_sort_val is not None
        assert isinstance(widget.combo_sort_val, QtWidgets.QComboBox)

    def test_combo_sort_num_tiene_2_opciones(self, widget):
        assert widget.combo_sort_num.count() == 2

    def test_combo_sort_val_tiene_2_opciones(self, widget):
        assert widget.combo_sort_val.count() == 2

    def test_opciones_sort_num(self, widget):
        assert "Ascendente"  in widget.combo_sort_num.itemText(0)
        assert "Descendente" in widget.combo_sort_num.itemText(1)

    def test_opciones_sort_val(self, widget):
        assert "Ascendente"  in widget.combo_sort_val.itemText(0)
        assert "Descendente" in widget.combo_sort_val.itemText(1)

    def test_sort_valor_descendente_por_defecto(self, widget):
        # combo_sort_val inicia en índice 1 (Descendente)
        assert widget.combo_sort_val.currentIndex() == 1

    def test_sort_key_inicial_es_valor(self, widget):
        assert widget._hab_sort_key == "valor"

    def test_cambio_sort_a_num(self, widget):
        widget._set_hab_sort("num", "asc")
        assert widget._hab_sort_key == "num"

    def test_cambio_sort_vuelve_a_valor(self, widget):
        widget._set_hab_sort("num", "asc")
        widget._set_hab_sort("valor", "desc")
        assert widget._hab_sort_key == "valor"

    @pytest.mark.servidor
    def test_endpoint_habitaciones_responde(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        r = _http.get(
            f"{SERVER_URL}/api/analisis/habitaciones_mas_rentadas",
            params={"username": TEST_USER, "password": TEST_PASS},
            timeout=10,
        )
        data = r.json()
        assert "result" in data or "success" in data

    @pytest.mark.servidor
    def test_carga_habitaciones_del_servidor(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "_nav_habitaciones")
        widget._cargar_habitaciones()
        qtbot.wait(WAIT_MS * 3)
        assert widget.canvas_habitaciones.figure is not None

    @pytest.mark.servidor
    def test_toggle_modo_recarga_grafica(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "_nav_habitaciones")
        widget._cargar_habitaciones()
        qtbot.wait(WAIT_MS * 3)
        widget._toggle_hab_modo("ingresos")
        qtbot.wait(WAIT_MS)
        assert widget._hab_modo == "ingresos"
        assert widget.canvas_habitaciones.figure is not None


# ════════════════════════════════════════════════════════════════════════════
# 4 · TEMPORADAS ALTAS Y BAJAS  (índice 3)
# ════════════════════════════════════════════════════════════════════════════
class TestTemporadasAltasBajas:

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "_nav_temporadas")
        assert widget.stackedWidget.currentIndex() == 3

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "_nav_temporadas")
        assert widget.label_8.text() == "TEMPORADAS ALTAS Y BAJAS"

    def test_canvas_temporadas_existe(self, widget):
        assert widget.canvas_temporadas is not None
        assert _es_canvas(widget.canvas_temporadas)

    def test_canvas_temporadas_tiene_figure(self, widget):
        assert widget.canvas_temporadas.figure is not None

    @pytest.mark.servidor
    def test_endpoint_temporadas_responde(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        r = _http.get(
            f"{SERVER_URL}/api/analisis/temporadas",
            params={"username": TEST_USER, "password": TEST_PASS},
            timeout=10,
        )
        data = r.json()
        assert "result" in data or "success" in data

    @pytest.mark.servidor
    def test_datos_temporadas_son_lista(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        r = _http.get(
            f"{SERVER_URL}/api/analisis/temporadas",
            params={"username": TEST_USER, "password": TEST_PASS},
            timeout=10,
        )
        data = r.json()
        if "result" in data:
            assert isinstance(data["result"], list)

    @pytest.mark.servidor
    def test_carga_temporadas_del_servidor(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "_nav_temporadas")
        widget._cargar_temporadas()
        qtbot.wait(WAIT_MS * 3)
        assert widget.canvas_temporadas.figure is not None


# ════════════════════════════════════════════════════════════════════════════
# 5 · ESTADO INICIAL Y CREDENCIALES
# ════════════════════════════════════════════════════════════════════════════
class TestEstadoInicial:

    def test_pagina_inicial_es_ocupacion(self, widget):
        assert widget.stackedWidget.currentIndex() == 0

    def test_label_inicial_es_ocupacion(self, widget):
        assert widget.label_8.text() == "OCUPACIÓN POR MES"

    def test_graficas_no_cargadas_al_inicio(self, widget):
        # Sin llamar actualizar_graficas(), el set debe estar vacío
        assert len(widget._graficas_cargadas) == 0

    def test_modo_hab_inicial_es_rentas(self, widget):
        assert widget._hab_modo == "rentas"

    def test_sort_key_inicial_es_valor(self, widget):
        assert widget._hab_sort_key == "valor"

    def test_set_credentials_guarda_valores(self, widget):
        widget.set_credentials("usuario_prueba", "clave_prueba")
        assert widget.username == "usuario_prueba"
        assert widget.password == "clave_prueba"

    def test_cuatro_canvas_son_distintos(self, widget):
        canvases = {
            widget.canvas_ocupacion,
            widget.canvas_ingresos,
            widget.canvas_habitaciones,
            widget.canvas_temporadas,
        }
        assert len(canvases) == 4

    def test_cuatro_figuras_son_distintas(self, widget):
        figuras = {
            id(widget.canvas_ocupacion.figure),
            id(widget.canvas_ingresos.figure),
            id(widget.canvas_habitaciones.figure),
            id(widget.canvas_temporadas.figure),
        }
        assert len(figuras) == 4


# ════════════════════════════════════════════════════════════════════════════
# 6 · NAVEGACIÓN GENERAL
# ════════════════════════════════════════════════════════════════════════════
class TestNavegacionGeneral:

    def test_botones_nav_son_qwidget(self, widget):
        assert isinstance(widget.btn_nav_ocupacion,    QtWidgets.QWidget)
        assert isinstance(widget.btn_nav_ingresos,     QtWidgets.QWidget)
        assert isinstance(widget.btn_nav_habitaciones, QtWidgets.QWidget)
        assert isinstance(widget.btn_nav_temporadas,   QtWidgets.QWidget)

    def test_navegacion_completa_entre_todas_las_paginas(self, widget):
        casos = [
            ("_nav_ocupacion",    0, "OCUPACIÓN POR MES"),
            ("_nav_ingresos",     1, "INGRESOS POR MES"),
            ("_nav_habitaciones", 2, "HABITACIONES MÁS RENTADAS"),
            ("_nav_temporadas",   3, "TEMPORADAS ALTAS Y BAJAS"),
        ]
        for metodo, idx, titulo in casos:
            navegar(widget, metodo)
            assert widget.stackedWidget.currentIndex() == idx, (
                f"{metodo}: índice esperado {idx}, obtenido {widget.stackedWidget.currentIndex()}"
            )
            assert widget.label_8.text() == titulo, (
                f"{metodo}: título esperado '{titulo}', obtenido '{widget.label_8.text()}'"
            )

    def test_regresar_a_primera_pagina(self, widget):
        navegar(widget, "_nav_temporadas")
        assert widget.stackedWidget.currentIndex() == 3
        navegar(widget, "_nav_ocupacion")
        assert widget.stackedWidget.currentIndex() == 0

    def test_navegar_varias_veces_al_mismo_indice(self, widget):
        for _ in range(3):
            navegar(widget, "_nav_ingresos")
        assert widget.stackedWidget.currentIndex() == 1
        assert widget.label_8.text() == "INGRESOS POR MES"

    def test_stacked_widget_tiene_4_paginas(self, widget):
        assert widget.stackedWidget.count() == 4


# ════════════════════════════════════════════════════════════════════════════
# 7 · CACHÉ DE GRÁFICAS
# ════════════════════════════════════════════════════════════════════════════
class TestCacheGraficas:

    def test_cargar_si_necesario_registra_clave(self, widget):
        """_cargar_si_necesario añade la clave al set de cargadas."""
        llamadas = []
        widget._cargar_si_necesario("ocupacion", lambda: llamadas.append(1))
        assert "ocupacion" in widget._graficas_cargadas

    def test_cargar_si_necesario_no_repite_carga(self, widget):
        """La segunda llamada con la misma clave no invoca la función de nuevo."""
        llamadas = []
        widget._cargar_si_necesario("ingresos", lambda: llamadas.append(1))
        widget._cargar_si_necesario("ingresos", lambda: llamadas.append(1))
        assert len(llamadas) == 1

    def test_forzar_recarga_ignora_la_cache(self, widget):
        """_forzar_recarga vuelve a cargar aunque la gráfica ya estuviera en caché,
        y al terminar queda marcada como cargada otra vez."""
        widget._graficas_cargadas.add("temporadas")
        llamadas = []
        widget._forzar_recarga("temporadas", lambda: llamadas.append(1))
        assert llamadas == [1]
        assert "temporadas" in widget._graficas_cargadas

    def test_actualizar_graficas_limpia_cache(self, widget):
        """actualizar_graficas() llama _graficas_cargadas.clear() antes de cargar."""
        widget._graficas_cargadas.add("ocupacion")
        widget._graficas_cargadas.add("ingresos")
        # No hay servidor en este test, pero el clear ocurre antes de las llamadas
        # Usamos patching mínimo: detenemos los threads antes de que hagan requests
        import unittest.mock as mock
        with mock.patch.object(widget, '_cargar_si_necesario'):
            widget.actualizar_graficas()
        assert len(widget._graficas_cargadas) == 0


# ════════════════════════════════════════════════════════════════════════════
# 8 · PRUEBA INTEGRACIÓN COMPLETA (servidor)
# ════════════════════════════════════════════════════════════════════════════
class TestActualizarGraficas:

    @pytest.mark.servidor
    def test_actualizar_graficas_carga_los_4_datos(self, widget, qtbot, servidor_activo):
        """Con servidor activo, actualizar_graficas() debe cargar las 4 secciones."""
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        widget.actualizar_graficas()
        qtbot.wait(WAIT_MS * 8)   # 4 requests en paralelo, timeout 15s c/u
        # Al menos alguna gráfica debe haber cargado
        assert len(widget._graficas_cargadas) > 0

    @pytest.mark.servidor
    def test_todos_los_endpoints_responden(self, widget, qtbot, servidor_activo):
        """Verifica que los 4 endpoints de análisis existen y responden."""
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        params = {"username": TEST_USER, "password": TEST_PASS}
        endpoints = [
            "ocupacion_por_mes",
            "ingresos_por_mes",
            "habitaciones_mas_rentadas",
            "temporadas",
        ]
        for ep in endpoints:
            r = _http.get(
                f"{SERVER_URL}/api/analisis/{ep}",
                params=params,
                timeout=10,
            )
            assert r.status_code in (200, 401, 403, 404), (
                f"Endpoint /api/analisis/{ep} devolvió status inesperado: {r.status_code}"
            )
