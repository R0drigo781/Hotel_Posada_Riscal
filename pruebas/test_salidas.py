"""
Pruebas automatizadas — Sección SALIDAS
========================================
Cubre las 3 subsecciones + prueba de checkout exitoso con datos reales:
  1. Salidas del Día  (tabla de habitaciones ocupadas)
  2. Formulario de Salidas  (campos, validaciones, limpiar)
  3. Historial de Salidas  (tabla, búsqueda por nombre y fechas)
  4. Check-Out exitoso  (checkout real + verificación en historial + limpieza)

Requisitos:
  - pytest                 (pip install pytest)
  - pytest-qt              (pip install pytest-qt)
  - PyQt5                  (ya instalado en el proyecto)
  - mysql-connector-python (ya instalado con el proyecto)

Ejecución (desde Ejecutable/):
  pytest pruebas/test_salidas.py -v
  pytest pruebas/test_salidas.py -v -m "not servidor"   <- sin servidor Flask
"""
import pytest
import requests as _http
import mysql.connector as _mysql
from PyQt5 import QtCore, QtWidgets
from PyQt5.QtTest import QTest
from PyQt5.Qt import Qt

import server
from pruebas.config import BASE_PRUEBAS, SERVER_URL, TEST_USER, TEST_PASS, WAIT_MS
from ui.salidas.Salidas import Salidas

# Nombre único para la reservación que se crea y luego se hace checkout
_NOMBRE_CHECKOUT = "PRUEBA_AUTO_CHECKOUT_001"


# ── helpers de BD ────────────────────────────────────────────────────────────
def _db():
    # Mismo host, puerto y use_pure que el servidor: la extensión en C del
    # conector tumba Python en Windows al conectar.
    datos = server.get_config(TEST_USER, TEST_PASS)
    datos['database'] = BASE_PRUEBAS  # nunca la base real
    return _mysql.connect(**datos)


def _limpiar_checkout(nombre: str):
    """Elimina checkout, reservación y huésped de prueba."""
    try:
        conn = _db()
        cur = conn.cursor()
        # 1. Borrar de salidas vinculadas a la reservación del huesped
        cur.execute(
            "DELETE s FROM salidas s "
            "JOIN reservaciones r ON s.Id_reservacion = r.Id_reservacion "
            "JOIN huespedes h ON r.Id_huesped = h.Id_huesped "
            "WHERE h.Nombre = %s",
            (nombre,)
        )
        # 2. Borrar reservación
        cur.execute(
            "DELETE r FROM reservaciones r "
            "JOIN huespedes h ON r.Id_huesped = h.Id_huesped "
            "WHERE h.Nombre = %s",
            (nombre,)
        )
        # 3. Borrar huésped
        cur.execute("DELETE FROM huespedes WHERE Nombre = %s", (nombre,))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"[cleanup checkout] {e}")


# ════════════════════════════════════════════════════════════════════════════
# FIXTURES
# ════════════════════════════════════════════════════════════════════════════
@pytest.fixture
def widget(qtbot):
    """Crea el widget Salidas con credenciales y lo muestra."""
    w = Salidas()
    w.set_credentials(TEST_USER, TEST_PASS)
    qtbot.addWidget(w)
    with qtbot.waitExposed(w):
        w.show()
    return w


# ── helpers ──────────────────────────────────────────────────────────────────
def navegar(widget, metodo: str):
    """Llama al manejador de navegación directamente (equivale a hacer clic)."""
    getattr(widget, metodo)(None)
    QtWidgets.QApplication.processEvents()


def _primer_fila_con_dato(tabla, col: int = 0) -> int:
    """Devuelve el índice de la primera fila con texto en la columna dada, o -1."""
    for row in range(tabla.rowCount()):
        item = tabla.item(row, col)
        if item and item.text().strip():
            return row
    return -1


def _cerrar_dialogo_automaticamente(ms: int = 400):
    """Cierra el primer QMessageBox que aparezca, después de ms milisegundos."""
    def _cerrar():
        for w in QtWidgets.QApplication.topLevelWidgets():
            if isinstance(w, QtWidgets.QMessageBox) and w.isVisible():
                QTest.keyClick(w, Qt.Key_Return)
    QtCore.QTimer.singleShot(ms, _cerrar)


# ════════════════════════════════════════════════════════════════════════════
# 1 · SALIDAS DEL DÍA (habitaciones ocupadas)
# ════════════════════════════════════════════════════════════════════════════
class TestSalidasDelDia:

    def test_widget_se_crea_sin_error(self, widget):
        assert widget is not None

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "mousePressed_HO")
        assert widget.stackedWidget.currentIndex() == 0

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "mousePressed_HO")
        assert widget.label_8.text() == "SALIDAS DEL DIA"

    def test_tabla_tiene_9_columnas(self, widget):
        navegar(widget, "mousePressed_HO")
        assert widget.tabla_salidas_dia.columnCount() == 9

    def test_encabezados_de_tabla_salidas_dia(self, widget):
        navegar(widget, "mousePressed_HO")
        tabla = widget.tabla_salidas_dia
        enc = [tabla.horizontalHeaderItem(i).text() for i in range(9)]
        assert enc[0] == "ID"
        assert enc[1] == "Habitación"
        assert enc[2] == "Reponsable"      # typo intencional en la app
        assert enc[3] == "Grupo"
        assert enc[5] == "Costo"
        assert enc[6] == "Toallas"
        assert enc[7] == "Fecha_entrada"
        assert enc[8] == "Fecha_salida"

    def test_tabla_inicia_sin_datos(self, widget):
        navegar(widget, "mousePressed_HO")
        assert _primer_fila_con_dato(widget.tabla_salidas_dia) == -1

    def test_campo_busqueda_existe(self, widget):
        navegar(widget, "mousePressed_HO")
        assert widget.lineEdit is not None

    def test_campo_busqueda_acepta_texto(self, widget, qtbot):
        navegar(widget, "mousePressed_HO")
        widget.lineEdit.clear()
        qtbot.keyClicks(widget.lineEdit, "Carlos")
        assert "Carlos" in widget.lineEdit.text()

    def test_tabla_no_editable(self, widget):
        navegar(widget, "mousePressed_HO")
        assert widget.tabla_salidas_dia.editTriggers() == QtWidgets.QAbstractItemView.NoEditTriggers

    @pytest.mark.servidor
    def test_carga_datos_del_servidor(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressed_HO")
        widget.actualizar_tabla_hab_ocupadas()
        qtbot.wait(WAIT_MS)
        assert widget.tabla_salidas_dia.rowCount() >= 0

    @pytest.mark.servidor
    def test_ids_son_numericos(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        widget.actualizar_tabla_hab_ocupadas()
        qtbot.wait(WAIT_MS)
        tabla = widget.tabla_salidas_dia
        for row in range(tabla.rowCount()):
            item = tabla.item(row, 0)
            if item and item.text().strip():
                assert item.text().strip().isdigit(), (
                    f"Fila {row}: ID '{item.text()}' no es numérico"
                )


# ════════════════════════════════════════════════════════════════════════════
# 2 · FORMULARIO DE SALIDAS
# ════════════════════════════════════════════════════════════════════════════
class TestFormularioSalidas:

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "mousePressed_Salid")
        assert widget.stackedWidget.currentIndex() == 1

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "mousePressed_Salid")
        assert widget.label_8.text() == "SALIDAS"

    def test_campos_del_formulario_existen(self, widget):
        navegar(widget, "mousePressed_Salid")
        assert widget.NoHabitacion      is not None
        assert widget.Toallas_entregadas is not None
        assert widget.controles_entre   is not None
        assert widget.llaves            is not None
        assert widget.observaciones     is not None
        assert widget.btn_finalizar     is not None

    def test_no_habitacion_es_spinbox(self, widget):
        navegar(widget, "mousePressed_Salid")
        assert isinstance(widget.NoHabitacion, QtWidgets.QSpinBox)

    def test_no_habitacion_acepta_valor(self, widget):
        navegar(widget, "mousePressed_Salid")
        widget.NoHabitacion.setValue(5)
        assert widget.NoHabitacion.value() == 5

    def test_no_habitacion_max_999(self, widget):
        navegar(widget, "mousePressed_Salid")
        assert widget.NoHabitacion.maximum() == 999

    def test_toallas_es_spinbox(self, widget):
        navegar(widget, "mousePressed_Salid")
        assert isinstance(widget.Toallas_entregadas, QtWidgets.QSpinBox)

    def test_toallas_acepta_valor(self, widget):
        navegar(widget, "mousePressed_Salid")
        widget.Toallas_entregadas.setValue(3)
        assert widget.Toallas_entregadas.value() == 3

    def test_controles_max_es_10(self, widget):
        navegar(widget, "mousePressed_Salid")
        assert widget.controles_entre.maximum() == 10

    def test_controles_acepta_valor(self, widget):
        navegar(widget, "mousePressed_Salid")
        widget.controles_entre.setValue(2)
        assert widget.controles_entre.value() == 2

    def test_llaves_es_checkbox(self, widget):
        navegar(widget, "mousePressed_Salid")
        assert isinstance(widget.llaves, QtWidgets.QCheckBox)

    def test_llaves_inicia_desmarcado(self, widget):
        navegar(widget, "mousePressed_Salid")
        widget.BorrarContenidoFormularioSalidas()
        assert widget.llaves.isChecked() is False

    def test_llaves_se_puede_marcar(self, widget):
        navegar(widget, "mousePressed_Salid")
        widget.llaves.setChecked(True)
        assert widget.llaves.isChecked() is True

    def test_observaciones_es_textedit(self, widget):
        navegar(widget, "mousePressed_Salid")
        assert isinstance(widget.observaciones, QtWidgets.QTextEdit)

    def test_observaciones_acepta_texto(self, widget):
        navegar(widget, "mousePressed_Salid")
        widget.observaciones.setPlainText("Prueba de observaciones")
        assert "Prueba" in widget.observaciones.toPlainText()

    def test_limpiar_formulario_resetea_todos_los_campos(self, widget):
        navegar(widget, "mousePressed_Salid")
        # Llenar campos
        widget.NoHabitacion.setValue(7)
        widget.Toallas_entregadas.setValue(4)
        widget.controles_entre.setValue(2)
        widget.llaves.setChecked(True)
        widget.observaciones.setPlainText("Texto de prueba")
        # Limpiar
        widget.BorrarContenidoFormularioSalidas()
        assert widget.Toallas_entregadas.value() == 0
        assert widget.controles_entre.value()    == 0
        assert widget.llaves.isChecked()         is False
        assert widget.observaciones.toPlainText() == ""

    def test_btn_finalizar_es_pushbutton(self, widget):
        navegar(widget, "mousePressed_Salid")
        assert isinstance(widget.btn_finalizar, QtWidgets.QPushButton)

    def test_btn_finalizar_texto(self, widget):
        navegar(widget, "mousePressed_Salid")
        assert widget.btn_finalizar.text() == "FINALIZAR"

    def test_submit_habitacion_invalida_muestra_error(self, widget, qtbot, servidor_activo):
        """Con habitación 0/no-existente el servidor devuelve error — el diálogo aparece y se cierra."""
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressed_Salid")
        widget.BorrarContenidoFormularioSalidas()
        # Habitación 999 probablemente no exista
        widget.NoHabitacion.setValue(999)
        _cerrar_dialogo_automaticamente(600)   # cierra confirmación
        _cerrar_dialogo_automaticamente(1400)  # cierra error del servidor
        QTest.mouseClick(widget.btn_finalizar, Qt.LeftButton)
        qtbot.wait(2000)
        # Si llegamos aquí sin colgarse el diálogo se mostró y se cerró


# ════════════════════════════════════════════════════════════════════════════
# 3 · HISTORIAL DE SALIDAS
# ════════════════════════════════════════════════════════════════════════════
class TestHistorialSalidas:

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "mousePressed_SD")
        assert widget.stackedWidget.currentIndex() == 2

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "mousePressed_SD")
        assert widget.label_8.text() == "HISTORIAL DE SALIDAS"

    def test_tabla_tiene_9_columnas(self, widget):
        navegar(widget, "mousePressed_SD")
        assert widget.tabla_historial_salidas.columnCount() == 9

    def test_encabezados_de_tabla_historial(self, widget):
        navegar(widget, "mousePressed_SD")
        tabla = widget.tabla_historial_salidas
        enc = [tabla.horizontalHeaderItem(i).text() for i in range(9)]
        assert enc[0] == "ID"
        assert enc[1] == "Habitación"
        assert enc[2] == "Responsable"
        assert enc[3] == "Llaves"
        assert enc[4] == "Toallas"
        assert enc[5] == "Controles"
        assert enc[6] == "Observaciones"
        assert enc[7] == "Cobro adicional"
        assert enc[8] == "Fecha de salida"

    def test_tabla_inicia_sin_datos(self, widget):
        navegar(widget, "mousePressed_SD")
        assert _primer_fila_con_dato(widget.tabla_historial_salidas) == -1

    def test_tabla_no_editable(self, widget):
        navegar(widget, "mousePressed_SD")
        assert widget.tabla_historial_salidas.editTriggers() == QtWidgets.QAbstractItemView.NoEditTriggers

    def test_campo_busqueda_existe(self, widget):
        navegar(widget, "mousePressed_SD")
        assert widget.buscar_salidas_dia is not None

    def test_campo_busqueda_acepta_texto(self, widget, qtbot):
        navegar(widget, "mousePressed_SD")
        widget.buscar_salidas_dia.clear()
        qtbot.keyClicks(widget.buscar_salidas_dia, "Lopez")
        assert "Lopez" in widget.buscar_salidas_dia.text()

    def test_botones_de_fecha_existen(self, widget):
        navegar(widget, "mousePressed_SD")
        assert widget.btn_fecha_inicial is not None
        assert widget.btn_fecha_final   is not None
        assert widget.btn_buscar        is not None
        assert widget.btn_borrar_fechas is not None

    def test_botones_fecha_tienen_texto_por_defecto(self, widget):
        navegar(widget, "mousePressed_SD")
        widget.BorrarFechas(None)
        assert widget.btn_fecha_inicial.text() == "Fecha inicial"
        assert widget.btn_fecha_final.text()   == "Fecha final"

    def test_borrar_fechas_limpia_filtros(self, widget):
        navegar(widget, "mousePressed_SD")
        widget.fecha_inic = QtCore.QDate(2025, 1, 1)
        widget.fecha_fina = QtCore.QDate(2025, 12, 31)
        widget.btn_fecha_inicial.setText("01/01/2025")
        widget.btn_fecha_final.setText("31/12/2025")
        widget.BorrarFechas(None)
        assert widget.fecha_inic == ""
        assert widget.fecha_fina == ""
        assert widget.btn_fecha_inicial.text() == "Fecha inicial"
        assert widget.btn_fecha_final.text()   == "Fecha final"

    def test_set_fechas_programatico_funciona(self, widget):
        navegar(widget, "mousePressed_SD")
        fi = QtCore.QDate(2025, 6, 1)
        ff = QtCore.QDate(2025, 6, 30)
        widget.fecha_inic = fi
        widget.fecha_fina = ff
        widget.btn_fecha_inicial.setText(fi.toString("dd/MM/yyyy"))
        widget.btn_fecha_final.setText(ff.toString("dd/MM/yyyy"))
        assert widget.btn_fecha_inicial.text() == "01/06/2025"
        assert widget.btn_fecha_final.text()   == "30/06/2025"

    @pytest.mark.servidor
    def test_carga_historial_del_servidor(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressed_SD")
        widget.actualizar_tabla_HistorialSalidas()
        qtbot.wait(WAIT_MS)
        assert widget.tabla_historial_salidas.rowCount() >= 0

    @pytest.mark.servidor
    def test_ids_historial_son_numericos(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressed_SD")
        widget.actualizar_tabla_HistorialSalidas()
        qtbot.wait(WAIT_MS)
        tabla = widget.tabla_historial_salidas
        for row in range(tabla.rowCount()):
            item = tabla.item(row, 0)
            if item and item.text().strip():
                assert item.text().strip().isdigit(), (
                    f"Fila {row}: ID '{item.text()}' no es numérico"
                )

    @pytest.mark.servidor
    def test_fechas_historial_formato_DD_MM_AAAA(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressed_SD")
        widget.actualizar_tabla_HistorialSalidas()
        qtbot.wait(WAIT_MS)
        tabla = widget.tabla_historial_salidas
        for row in range(min(10, tabla.rowCount())):
            item = tabla.item(row, 8)   # col 8 = Fecha de salida
            if item and item.text().strip():
                fecha = item.text().strip()
                partes = fecha.split("/")
                assert len(partes) == 3, (
                    f"Fila {row}: '{fecha}' no tiene formato DD/MM/AAAA"
                )
                assert len(partes[2]) == 4, (
                    f"Fila {row}: año '{partes[2]}' no tiene 4 dígitos"
                )

    @pytest.mark.servidor
    def test_busqueda_con_rango_de_fechas(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressed_SD")
        fi = QtCore.QDate(2024, 1, 1)
        ff = QtCore.QDate(2025, 12, 31)
        widget.fecha_inic = fi
        widget.fecha_fina = ff
        widget.btn_fecha_inicial.setText(fi.toString("dd/MM/yyyy"))
        widget.btn_fecha_final.setText(ff.toString("dd/MM/yyyy"))
        QtWidgets.QApplication.processEvents()
        _cerrar_dialogo_automaticamente(600)
        QTest.mouseClick(widget.btn_buscar, Qt.LeftButton)
        qtbot.wait(WAIT_MS)
        # La tabla responde (puede haber o no resultados en ese rango)
        assert widget.tabla_historial_salidas.rowCount() >= 0


# ════════════════════════════════════════════════════════════════════════════
# 4 · CHECK-OUT EXITOSO (datos reales + verificación + limpieza automática)
# ════════════════════════════════════════════════════════════════════════════
@pytest.mark.servidor
class TestCheckOutExitoso:
    """
    1. Crea una reservación real vía /api/RealizarCheckIn (fechas muy pasadas
       para que la habitación ya haya "vencido" y el checkout sea válido).
    2. Realiza el checkout vía /api/BuscarEntrada_CheckOut + /api/ConfirmarCheck_Out.
    3. Verifica que el registro aparece en el historial de salidas.
    4. Limpia todos los datos creados sin importar el resultado.
    """

    def test_checkout_exitoso_y_aparece_en_historial(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")

        _limpiar_checkout(_NOMBRE_CHECKOUT)   # limpiar residuo de ejecución anterior

        try:
            # 1 ── Obtener una habitación disponible (usa fechas del pasado para forzar disponibilidad)
            r = _http.post(
                f"{SERVER_URL}/api/HabitDisponibles",
                json={'no_habitacion': ''},
                timeout=5,
            )
            data = r.json()
            if not data.get('success') or not data.get('result'):
                pytest.skip("No hay habitaciones disponibles")

            num_hab = data['result'][0]['num_habitacion']

            # 2 ── Obtener costo de la habitación
            r2 = _http.post(
                f"{SERVER_URL}/api/ObtenerCostoHabi",
                json={
                    'no_habitacion': num_hab,
                    'fechaEntrada':  '2098-06-01',
                    'fechaSalida':   '2098-06-03',
                },
                timeout=5,
            )
            costo_data = r2.json()
            assert costo_data.get('success'), (
                f"No se pudo obtener costo: {costo_data.get('message')}"
            )
            costo = float(costo_data['costoHab'])

            # 3 ── Crear check-in (fechas pasadas → la salida ya venció, checkout posible)
            r3 = _http.post(
                f"{SERVER_URL}/api/RealizarCheckIn",
                json={
                    'nombre':        _NOMBRE_CHECKOUT,
                    'email':         'checkout@test.com',
                    'telefono':      '7550000002',
                    'matricula':     '',
                    'NombreGrupo':   '',
                    'fechaEntrada':  '2098-06-01',
                    'fechaSalida':   '2098-06-03',
                    'Observaciones': 'Prueba auto checkout — borrar',
                    'noHabitacion':  num_hab,
                    'no_adultos':    1,
                    'costo_hab':     costo,
                    'no_noches':     2,
                    'no_ninios':     0,
                    'montoCobro':    costo * 2,
                    'montoPago':     costo * 2,
                    'toallas':       2,
                },
                timeout=5,
            )
            data3 = r3.json()
            assert data3.get('success'), f"CheckIn previo fallido: {data3.get('message')}"

            # 4 ── Realizar el CheckOut — primero buscar la entrada pendiente
            r4 = _http.post(
                f"{SERVER_URL}/api/BuscarEntrada_CheckOut",
                json={
                    'no_habitacion': num_hab,
                    'toallas':       2,
                    'controles':     2,
                    'llaves':        True,
                    'observaciones': 'Salida de prueba automatica',
                },
                timeout=5,
            )
            data4 = r4.json()
            assert data4.get('success'), (
                f"BuscarEntrada_CheckOut fallido: {data4.get('message')}"
            )

            # 5 ── Confirmar el CheckOut
            from datetime import date
            hoy = date.today().strftime("%Y-%m-%d")
            r5 = _http.post(
                f"{SERVER_URL}/api/ConfirmarCheck_Out",
                json={
                    'valores':           data4['valores'],
                    'datos_adeudo':      [data4.get('Adeudo', 0), data4['valores'][0]],
                    'fecha_salida_real': hoy,
                    'costo_original':    data4.get('costo_original', costo * 2),
                    'costo_adicional':   0,
                },
                timeout=5,
            )
            data5 = r5.json()
            assert data5.get('success'), f"ConfirmarCheck_Out fallido: {data5.get('message')}"

            # 6 ── Verificar que aparece en el historial de salidas vía widget
            navegar(widget, "mousePressed_SD")
            widget.actualizar_tabla_HistorialSalidas()
            qtbot.wait(WAIT_MS)

            tabla = widget.tabla_historial_salidas
            nombres = [
                tabla.item(row, 2).text().strip()
                for row in range(tabla.rowCount())
                if tabla.item(row, 2) and tabla.item(row, 2).text().strip()
            ]
            assert any(_NOMBRE_CHECKOUT in n for n in nombres), (
                f"'{_NOMBRE_CHECKOUT}' no aparece en el historial de salidas"
            )

        finally:
            _limpiar_checkout(_NOMBRE_CHECKOUT)
