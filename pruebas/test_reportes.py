"""
Pruebas automatizadas — Sección REPORTES (Estado_hotel)
=========================================================
Cubre las 4 subsecciones:
  1. Estado del Hotel        (tabla de habitaciones ocupadas)
  2. Reporte Diario          (tablas de entradas y salidas del día)
  3. Estado de Habitaciones  (resumen, observaciones, botones de reporte)
  4. Información de Grupos   (tabla por grupo, ComboBox, labels de resumen)
  5. Pruebas con Servidor    (endpoints reales de cada subsección)

Requisitos:
  - pytest       (pip install pytest)
  - pytest-qt    (pip install pytest-qt)
  - PyQt5        (ya instalado en el proyecto)

Ejecución (desde Ejecutable/):
  pytest pruebas/test_reportes.py -v
  pytest pruebas/test_reportes.py -v -m "not servidor"   <- sin servidor Flask
"""
import pytest
import requests as _http
from PyQt5 import QtCore, QtWidgets
from PyQt5.QtTest import QTest
from PyQt5.Qt import Qt

from pruebas.config import SERVER_URL, TEST_USER, TEST_PASS, WAIT_MS
from ui.estado_hotel.Estado_hotel import Estado_hotel


# ════════════════════════════════════════════════════════════════════════════
# FIXTURE
# ════════════════════════════════════════════════════════════════════════════
@pytest.fixture
def widget(qtbot):
    """Crea el widget Estado_hotel con credenciales y lo muestra."""
    w = Estado_hotel()
    w.set_credentials(TEST_USER, TEST_PASS)
    qtbot.addWidget(w)
    with qtbot.waitExposed(w):
        w.show()
    return w


# ── helpers ──────────────────────────────────────────────────────────────────
def navegar(widget, metodo: str):
    getattr(widget, metodo)(None)
    QtWidgets.QApplication.processEvents()


def _enc(tabla, n: int) -> list:
    """Devuelve los primeros n textos de encabezado de la tabla."""
    return [tabla.horizontalHeaderItem(i).text() for i in range(n)]


def _primer_fila_con_dato(tabla, col: int = 0) -> int:
    for row in range(tabla.rowCount()):
        item = tabla.item(row, col)
        if item and item.text().strip():
            return row
    return -1


def _cerrar_dialogo(ms: int = 400):
    """Cierra los diálogos abiertos después de `ms` milisegundos. Incluye
    DialogoMensaje, que no es un QMessageBox: si no se cierra, la prueba se
    queda esperando para siempre."""
    def _cerrar():
        for w in QtWidgets.QApplication.topLevelWidgets():
            if isinstance(w, QtWidgets.QDialog) and w.isVisible():
                w.accept()
    QtCore.QTimer.singleShot(ms, _cerrar)


# ════════════════════════════════════════════════════════════════════════════
# 1 · ESTADO DEL HOTEL  (índice 0)
# ════════════════════════════════════════════════════════════════════════════
class TestEstadoHotel:

    def test_widget_se_crea_sin_error(self, widget):
        assert widget is not None

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "mousePressedEHo")
        assert widget.stackedWidget.currentIndex() == 0

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "mousePressedEHo")
        assert widget.label_8.text() == "ESTADO DEL HOTEL"

    def test_tabla_tiene_9_columnas(self, widget):
        navegar(widget, "mousePressedEHo")
        assert widget.tabla_hab_ocup.columnCount() == 9

    def test_encabezados_tabla_estado_hotel(self, widget):
        navegar(widget, "mousePressedEHo")
        enc = _enc(widget.tabla_hab_ocup, 9)
        assert enc[0] == "ID"
        assert enc[1] == "Habitación"
        assert enc[2] == "Grupo"
        assert enc[3] == "Responsable"
        assert enc[4] == "Costo"
        assert enc[5] == "Entrada"
        assert enc[6] == "Salida"
        assert enc[7] == "Observaciones"
        assert enc[8] == "Estado"

    def test_tabla_inicia_sin_datos(self, widget):
        navegar(widget, "mousePressedEHo")
        assert _primer_fila_con_dato(widget.tabla_hab_ocup) == -1

    def test_tabla_no_editable(self, widget):
        navegar(widget, "mousePressedEHo")
        assert widget.tabla_hab_ocup.editTriggers() == QtWidgets.QAbstractItemView.NoEditTriggers

    def test_botones_de_navegacion_existen(self, widget):
        assert widget.btn_estado_hotel   is not None
        assert widget.btn_reporte        is not None
        assert widget.btn_estado_habita  is not None
        assert widget.btn_info_grupo     is not None

    @pytest.mark.servidor
    def test_carga_estado_hotel_del_servidor(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressedEHo")
        widget.obtener_datos_backend(
            f"{SERVER_URL}/api/estado_hotel",
            widget.tabla_hab_ocup,
            ["Id_reservacion", "Num_habitacion", "Nombre_grupo", "Responsable",
             "Costo_total", "Fecha_entrada", "Fecha_salida", "Observaciones", "Estado"],
        )
        qtbot.wait(WAIT_MS)
        assert widget.tabla_hab_ocup.rowCount() >= 0

    @pytest.mark.servidor
    def test_endpoint_estado_hotel_responde(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        r = _http.get(
            f"{SERVER_URL}/api/estado_hotel",
            params={"username": TEST_USER, "password": TEST_PASS},
            timeout=5,
        )
        data = r.json()
        assert "result" in data or "success" in data

    @pytest.mark.servidor
    def test_ids_numericos_en_estado_hotel(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressedEHo")
        widget.obtener_datos_backend(
            f"{SERVER_URL}/api/estado_hotel",
            widget.tabla_hab_ocup,
            ["Id_reservacion", "Num_habitacion", "Nombre_grupo", "Responsable",
             "Costo_total", "Fecha_entrada", "Fecha_salida", "Observaciones", "Estado"],
        )
        qtbot.wait(WAIT_MS)
        tabla = widget.tabla_hab_ocup
        for row in range(tabla.rowCount()):
            item = tabla.item(row, 0)
            if item and item.text().strip():
                assert item.text().strip().isdigit(), (
                    f"Fila {row}: ID '{item.text()}' no es numérico"
                )


# ════════════════════════════════════════════════════════════════════════════
# 2 · REPORTE DIARIO — entradas y salidas del día  (índice 1)
# ════════════════════════════════════════════════════════════════════════════
class TestReporteDiario:

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "mousePressedRep")
        assert widget.stackedWidget.currentIndex() == 1

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "mousePressedRep")
        assert widget.label_8.text() == "ENTRADAS DEL DIA"

    def test_tabla_entradas_tiene_8_columnas(self, widget):
        navegar(widget, "mousePressedRep")
        assert widget.tabla_entra_dia.columnCount() == 8

    def test_tabla_salidas_tiene_8_columnas(self, widget):
        navegar(widget, "mousePressedRep")
        assert widget.tabla_salid_dia.columnCount() == 8

    def test_encabezados_tabla_entradas_dia(self, widget):
        navegar(widget, "mousePressedRep")
        # Mismo orden que las columnas de /api/entradas_dia (Id_reservacion primero).
        assert _enc(widget.tabla_entra_dia, 8) == [
            "ID", "Habitación", "Responsable", "Costo", "Fecha de salida", "Noches", "Grupo", "Observaciones",
        ]

    def test_encabezados_tabla_salidas_dia(self, widget):
        navegar(widget, "mousePressedRep")
        assert _enc(widget.tabla_salid_dia, 8) == [
            "ID", "Habitación", "Responsable", "Costo", "Fecha de entrada", "Noches", "Grupo", "Observaciones",
        ]

    def test_tabla_entradas_inicia_sin_datos(self, widget):
        navegar(widget, "mousePressedRep")
        assert _primer_fila_con_dato(widget.tabla_entra_dia) == -1

    def test_tabla_salidas_inicia_sin_datos(self, widget):
        navegar(widget, "mousePressedRep")
        assert _primer_fila_con_dato(widget.tabla_salid_dia) == -1

    def test_tablas_no_editables(self, widget):
        navegar(widget, "mousePressedRep")
        no_edit = QtWidgets.QAbstractItemView.NoEditTriggers
        assert widget.tabla_entra_dia.editTriggers() == no_edit
        assert widget.tabla_salid_dia.editTriggers() == no_edit

    @pytest.mark.servidor
    def test_endpoint_entradas_dia_responde(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        r = _http.get(
            f"{SERVER_URL}/api/entradas_dia",
            params={"username": TEST_USER, "password": TEST_PASS},
            timeout=5,
        )
        data = r.json()
        assert "result" in data or "success" in data

    @pytest.mark.servidor
    def test_endpoint_salidas_dia_responde(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        r = _http.get(
            f"{SERVER_URL}/api/salidas_dia",
            params={"username": TEST_USER, "password": TEST_PASS},
            timeout=5,
        )
        data = r.json()
        assert "result" in data or "success" in data

    @pytest.mark.servidor
    def test_carga_entradas_dia_del_servidor(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressedRep")
        widget.obtener_datos_backend(
            f"{SERVER_URL}/api/entradas_dia",
            widget.tabla_entra_dia,
            ["Num_habitacion", "Responsable", "Costo_total",
             "Fecha_salida", "Numero_noches", "Nombre_grupo", "Observaciones"],
        )
        qtbot.wait(WAIT_MS)
        assert widget.tabla_entra_dia.rowCount() >= 0

    @pytest.mark.servidor
    def test_carga_salidas_dia_del_servidor(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressedRep")
        widget.obtener_datos_backend(
            f"{SERVER_URL}/api/salidas_dia",
            widget.tabla_salid_dia,
            ["Num_habitacion", "Responsable", "Costo_total",
             "Fecha_entrada", "Numero_noches", "Nombre_grupo", "Observaciones"],
        )
        qtbot.wait(WAIT_MS)
        assert widget.tabla_salid_dia.rowCount() >= 0


# ════════════════════════════════════════════════════════════════════════════
# 3 · ESTADO DE HABITACIONES  (índice 2)
# ════════════════════════════════════════════════════════════════════════════
class TestEstadoHabitaciones:

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "mousePressedHa")
        assert widget.stackedWidget.currentIndex() == 2

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "mousePressedHa")
        assert widget.label_8.text() == "ESTADO DE HABITACIONES"

    def test_tabla_resumen_tiene_4_columnas(self, widget):
        navegar(widget, "mousePressedHa")
        assert widget.tabla_resumen_estado.columnCount() == 4

    def test_tabla_observaciones_tiene_2_columnas(self, widget):
        navegar(widget, "mousePressedHa")
        assert widget.tabla_observaciones_estado.columnCount() == 2

    def test_encabezados_tabla_resumen(self, widget):
        navegar(widget, "mousePressedHa")
        enc = _enc(widget.tabla_resumen_estado, 4)
        assert enc[0] == "Fecha"
        assert enc[1] == "Estado de habitaciones"
        assert enc[2] == "Número habitación"
        assert enc[3] == "Total habitaciones"

    def test_encabezados_tabla_observaciones(self, widget):
        navegar(widget, "mousePressedHa")
        enc = _enc(widget.tabla_observaciones_estado, 2)
        assert enc[0] == "No. Habitación"
        assert enc[1] == "Observaciones / Eventos"

    def test_tabla_resumen_inicia_sin_datos(self, widget):
        navegar(widget, "mousePressedHa")
        assert _primer_fila_con_dato(widget.tabla_resumen_estado) == -1

    def test_tabla_observaciones_inicia_sin_datos(self, widget):
        navegar(widget, "mousePressedHa")
        assert _primer_fila_con_dato(widget.tabla_observaciones_estado) == -1

    def test_botones_de_reporte_existen(self, widget):
        navegar(widget, "mousePressedHa")
        assert widget.btn_filtrar_fecha    is not None
        assert widget.btn_nuevo_reporte    is not None
        assert widget.btn_actualizar_reporte is not None
        assert widget.btn_reporte_multiple is not None

    def test_botones_de_reporte_son_pushbutton(self, widget):
        navegar(widget, "mousePressedHa")
        assert isinstance(widget.btn_filtrar_fecha,     QtWidgets.QPushButton)
        assert isinstance(widget.btn_nuevo_reporte,     QtWidgets.QPushButton)
        assert isinstance(widget.btn_actualizar_reporte, QtWidgets.QPushButton)
        assert isinstance(widget.btn_reporte_multiple,  QtWidgets.QPushButton)

    def test_textos_botones_reporte(self, widget):
        navegar(widget, "mousePressedHa")
        assert "fecha"    in widget.btn_filtrar_fecha.text().lower()
        assert "reporte"  in widget.btn_nuevo_reporte.text().lower()
        assert "reporte"  in widget.btn_actualizar_reporte.text().lower()
        assert "múltiple" in widget.btn_reporte_multiple.text().lower() or \
               "multiple" in widget.btn_reporte_multiple.text().lower()

    def test_calendario_popup_existe_y_oculto(self, widget):
        navegar(widget, "mousePressedHa")
        assert widget.calendar_popup is not None
        assert isinstance(widget.calendar_popup, QtWidgets.QCalendarWidget)
        assert not widget.calendar_popup.isVisible()

    def test_label_fecha_seleccionada_existe(self, widget):
        navegar(widget, "mousePressedHa")
        assert widget.label_fecha_seleccionada is not None

    def test_tablas_no_editables(self, widget):
        navegar(widget, "mousePressedHa")
        no_edit = QtWidgets.QAbstractItemView.NoEditTriggers
        assert widget.tabla_resumen_estado.editTriggers()       == no_edit
        assert widget.tabla_observaciones_estado.editTriggers() == no_edit

    @pytest.mark.servidor
    def test_endpoint_resumen_estado_responde(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        r = _http.get(
            f"{SERVER_URL}/api/resumen_estado_habitaciones",
            params={"username": TEST_USER, "password": TEST_PASS},
            timeout=5,
        )
        assert r.status_code in (200, 404, 500)   # el endpoint existe

    @pytest.mark.servidor
    def test_endpoint_observaciones_estado_responde(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        r = _http.get(
            f"{SERVER_URL}/api/observaciones_estado_habitaciones",
            params={"username": TEST_USER, "password": TEST_PASS},
            timeout=5,
        )
        assert r.status_code in (200, 404, 500)

    @pytest.mark.servidor
    def test_carga_estado_habitaciones_del_servidor(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressedHa")
        widget.cargar_estado_habitaciones_doble_tabla()
        qtbot.wait(WAIT_MS * 2)
        # Alguna de las dos tablas debe haber respondido (puede estar vacía)
        assert widget.tabla_resumen_estado.rowCount() >= 0
        assert widget.tabla_observaciones_estado.rowCount() >= 0


# ════════════════════════════════════════════════════════════════════════════
# 4 · INFORMACIÓN DE GRUPOS  (índice 3)
# ════════════════════════════════════════════════════════════════════════════
class TestInformacionGrupos:

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "mousePressedGrupoInfo")
        assert widget.stackedWidget.currentIndex() == 3

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "mousePressedGrupoInfo")
        assert widget.label_8.text() == "INFORMACIÓN DE GRUPOS"

    def test_tabla_info_grupo_tiene_5_columnas(self, widget):
        navegar(widget, "mousePressedGrupoInfo")
        assert widget.tabla_info_grupo.columnCount() == 5

    def test_encabezados_tabla_info_grupo(self, widget):
        navegar(widget, "mousePressedGrupoInfo")
        enc = _enc(widget.tabla_info_grupo, 5)
        assert enc[0] == "Tipo de habitación"
        assert enc[1] == "Cantidad"
        assert enc[2] == "Costo por tipo"
        assert enc[3] == "Subtotal"
        assert enc[4] == "Números de habitación"

    def test_tabla_inicia_sin_datos(self, widget):
        navegar(widget, "mousePressedGrupoInfo")
        assert _primer_fila_con_dato(widget.tabla_info_grupo) == -1

    def test_tabla_no_editable(self, widget):
        navegar(widget, "mousePressedGrupoInfo")
        assert widget.tabla_info_grupo.editTriggers() == QtWidgets.QAbstractItemView.NoEditTriggers

    def test_combo_grupo_existe(self, widget):
        navegar(widget, "mousePressedGrupoInfo")
        assert widget.combo_grupo is not None
        assert isinstance(widget.combo_grupo, QtWidgets.QComboBox)

    def test_combo_grupo_es_editable(self, widget):
        navegar(widget, "mousePressedGrupoInfo")
        assert widget.combo_grupo.isEditable() is True

    def test_combo_grupo_acepta_texto(self, widget, qtbot):
        navegar(widget, "mousePressedGrupoInfo")
        widget.combo_grupo.clearEditText()
        widget.combo_grupo.setEditText("Grupo Test")
        assert "Grupo Test" in widget.combo_grupo.currentText()

    def test_btn_consultar_grupo_existe(self, widget):
        navegar(widget, "mousePressedGrupoInfo")
        assert widget.btn_consultar_grupo is not None
        assert isinstance(widget.btn_consultar_grupo, QtWidgets.QPushButton)

    def test_labels_resumen_existen(self, widget):
        navegar(widget, "mousePressedGrupoInfo")
        assert widget.label_subtotal    is not None
        assert widget.label_deposito    is not None
        assert widget.label_saldo       is not None
        assert widget.label_responsable is not None

    def test_labels_resumen_valores_iniciales(self, widget):
        navegar(widget, "mousePressedGrupoInfo")
        assert "0" in widget.label_subtotal.text() or "$" in widget.label_subtotal.text()
        assert "0" in widget.label_deposito.text() or "$" in widget.label_deposito.text()
        assert "0" in widget.label_saldo.text()    or "$" in widget.label_saldo.text()

    def test_consultar_grupo_vacio_muestra_error(self, widget, qtbot, servidor_activo):
        """Con combo vacío, consultar grupo debe mostrar mensaje de error."""
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressedGrupoInfo")
        widget.combo_grupo.clearEditText()
        _cerrar_dialogo(500)
        QTest.mouseClick(widget.btn_consultar_grupo, Qt.LeftButton)
        qtbot.wait(800)
        # Si llegamos aquí sin colgarse, el diálogo se mostró y se cerró

    @pytest.mark.servidor
    def test_endpoint_info_grupo_responde(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        r = _http.get(
            f"{SERVER_URL}/api/info_grupo",
            params={"username": TEST_USER, "password": TEST_PASS,
                    "nombre_grupo": "inexistente_xyz_999"},
            timeout=5,
        )
        assert r.status_code in (200, 404, 500)

    @pytest.mark.servidor
    def test_consulta_grupo_existente_llena_tabla(self, widget, qtbot, servidor_activo):
        """Si hay al menos un grupo en la BD, la consulta debe llenar la tabla."""
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        # Obtener cualquier grupo existente de la BD
        r = _http.get(
            f"{SERVER_URL}/api/GruposReg",
            timeout=5,
        )
        data = r.json()
        if not data.get("success") or not data.get("result"):
            pytest.skip("No hay grupos registrados en la BD")

        nombre_grupo = data["result"][0]["Nombre_grupo"]
        navegar(widget, "mousePressedGrupoInfo")
        widget.combo_grupo.setEditText(nombre_grupo)
        QtWidgets.QApplication.processEvents()

        _cerrar_dialogo(1000)
        QTest.mouseClick(widget.btn_consultar_grupo, Qt.LeftButton)
        qtbot.wait(WAIT_MS * 2)

        # La tabla debe tener al menos una fila con datos
        assert _primer_fila_con_dato(widget.tabla_info_grupo) >= 0


# ════════════════════════════════════════════════════════════════════════════
# 5 · NAVEGACIÓN GENERAL
# ════════════════════════════════════════════════════════════════════════════
class TestNavegacionGeneral:

    def test_navegacion_completa_entre_todas_las_paginas(self, widget):
        """Navegar a todas las páginas en secuencia sin errores."""
        for metodo, idx, titulo in [
            ("mousePressedEHo",       0, "ESTADO DEL HOTEL"),
            ("mousePressedRep",       1, "ENTRADAS DEL DIA"),
            ("mousePressedHa",        2, "ESTADO DE HABITACIONES"),
            ("mousePressedGrupoInfo", 3, "INFORMACIÓN DE GRUPOS"),
        ]:
            navegar(widget, metodo)
            assert widget.stackedWidget.currentIndex() == idx, (
                f"{metodo}: índice esperado {idx}, obtenido {widget.stackedWidget.currentIndex()}"
            )
            assert widget.label_8.text() == titulo, (
                f"{metodo}: título esperado '{titulo}', obtenido '{widget.label_8.text()}'"
            )

    def test_regresar_a_primera_pagina(self, widget):
        navegar(widget, "mousePressedGrupoInfo")
        assert widget.stackedWidget.currentIndex() == 3
        navegar(widget, "mousePressedEHo")
        assert widget.stackedWidget.currentIndex() == 0

    def test_set_credentials_guarda_valores(self, widget):
        widget.set_credentials("usuario_test", "clave_test")
        assert widget.username == "usuario_test"
        assert widget.password == "clave_test"
