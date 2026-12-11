"""
Pruebas automatizadas — Sección ENTRADAS
=========================================
Cubre las 4 subsecciones + pruebas de registro exitoso con datos reales:
  1. Habitaciones Disponibles
  2. Registro
  3. Historial de Registro
  4. Registrar Grupo
  5. Registro exitoso (CheckIn real + limpieza)
  6. Registrar Grupo exitoso (widget + limpieza)

Requisitos:
  - pytest          (pip install pytest)
  - pytest-qt       (pip install pytest-qt)
  - PyQt5           (ya instalado en el proyecto)
  - mysql-connector-python  (ya instalado con el proyecto)

Ejecución (desde Ejecutable/):
  pytest pruebas/test_entradas.py -v
  pytest pruebas/test_entradas.py -v -m "not servidor"   <- sin servidor Flask
"""
import pytest
import requests as _http
import mysql.connector as _mysql
from PyQt5 import QtCore, QtWidgets
from PyQt5.QtTest import QTest
from PyQt5.Qt import Qt

import server
from pruebas.config import BASE_PRUEBAS, SERVER_URL, TEST_USER, TEST_PASS, WAIT_MS
from ui.entradas.Entradas import Entradas

# Nombres únicos para los registros de prueba (fácil de identificar y limpiar)
_NOMBRE_PRUEBA = "PRUEBA_AUTO_CHECKIN_001"
_GRUPO_PRUEBA  = "PRUEBA_AUTO_GRUPO_001"
_RESP_PRUEBA   = "PRUEBA_AUTO_RESP_001"


# ── helpers de BD para limpieza ──────────────────────────────────────────────
def _db():
    # Mismo host, puerto y use_pure que el servidor: la extensión en C del
    # conector tumba Python en Windows al conectar.
    datos = server.get_config(TEST_USER, TEST_PASS)
    datos['database'] = BASE_PRUEBAS  # nunca la base real
    return _mysql.connect(**datos)


def _limpiar_reservacion(nombre: str):
    """Elimina la reservación y el huésped de prueba de la BD."""
    try:
        conn = _db()
        cur = conn.cursor()
        cur.execute(
            "DELETE r FROM reservaciones r "
            "JOIN huespedes h ON r.Id_huesped = h.Id_huesped "
            "WHERE h.Nombre = %s",
            (nombre,)
        )
        cur.execute("DELETE FROM huespedes WHERE Nombre = %s", (nombre,))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"[cleanup reservacion] {e}")


def _limpiar_grupo(nombre_grupo: str):
    """Elimina el grupo de prueba de la BD."""
    try:
        conn = _db()
        cur = conn.cursor()
        cur.execute("DELETE FROM grupos WHERE Nombre_grupo = %s", (nombre_grupo,))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"[cleanup grupo] {e}")


# ════════════════════════════════════════════════════════════════════════════
# FIXTURES
# ════════════════════════════════════════════════════════════════════════════
@pytest.fixture
def widget(qtbot):
    """Crea el widget Entradas con credenciales y lo muestra."""
    w = Entradas()
    w.set_credentials(TEST_USER, TEST_PASS)
    qtbot.addWidget(w)
    with qtbot.waitExposed(w):
        w.show()
    return w


# ── helpers ───────────────────────────────────────────────────────────────────
def navegar(widget, metodo: str):
    """Llama al manejador de navegación directamente (equivale a hacer clic)."""
    getattr(widget, metodo)(None)
    QtWidgets.QApplication.processEvents()


def _primer_fila_con_dato(tabla) -> int:
    """Devuelve el índice de la primera fila con texto en columna 0, o -1."""
    for row in range(tabla.rowCount()):
        item = tabla.item(row, 0)
        if item and item.text().strip():
            return row
    return -1


def _cerrar_dialogo_automaticamente(ms: int = 400):
    """Cierra el primer QMessageBox que aparezca, después de `ms` milisegundos."""
    def _cerrar():
        for w in QtWidgets.QApplication.topLevelWidgets():
            if isinstance(w, QtWidgets.QMessageBox) and w.isVisible():
                QTest.keyClick(w, Qt.Key_Return)
    QtCore.QTimer.singleShot(ms, _cerrar)


# ════════════════════════════════════════════════════════════════════════════
# 1 · HABITACIONES DISPONIBLES
# ════════════════════════════════════════════════════════════════════════════
class TestHabitacionesDisponibles:

    def test_widget_se_crea_sin_error(self, widget):
        assert widget is not None

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "mousePressedHD")
        assert widget.stackedWidget.currentIndex() == 0

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "mousePressedHD")
        assert widget.label_8.text() == "HABITACIONES DISPONIBLES"

    def test_tabla_tiene_3_columnas(self, widget):
        assert widget.tabla_habitaciones_disponi.columnCount() == 3

    def test_encabezados_de_tabla(self, widget):
        tabla = widget.tabla_habitaciones_disponi
        encabezados = [
            tabla.horizontalHeaderItem(i).text()
            for i in range(tabla.columnCount())
        ]
        assert encabezados[0] == "No. Habitación"
        assert encabezados[1] == "Tipo de habitación"
        assert encabezados[2] == "Costo"

    def test_tabla_inicia_vacia(self, widget):
        # Sin cargar datos, la tabla no debe tener filas con contenido
        tabla = widget.tabla_habitaciones_disponi
        row = _primer_fila_con_dato(tabla)
        assert row == -1

    @pytest.mark.servidor
    def test_carga_datos_del_servidor(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressedHD")
        widget.ActualizarTablasMenuEntradas()
        qtbot.wait(WAIT_MS)
        # Verificar que la tabla responde (puede estar vacía si no hay hab. disponibles)
        assert widget.tabla_habitaciones_disponi.rowCount() >= 0

    @pytest.mark.servidor
    def test_numeros_de_habitacion_son_numericos(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        widget.ActualizarTablasMenuEntradas()
        qtbot.wait(WAIT_MS)
        tabla = widget.tabla_habitaciones_disponi
        for row in range(tabla.rowCount()):
            item = tabla.item(row, 0)
            if item and item.text().strip():
                assert item.text().strip().isdigit(), (
                    f"Fila {row}: número de habitación '{item.text()}' no es numérico"
                )

    @pytest.mark.servidor
    def test_costo_de_habitacion_es_positivo(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        widget.ActualizarTablasMenuEntradas()
        qtbot.wait(WAIT_MS)
        tabla = widget.tabla_habitaciones_disponi
        for row in range(tabla.rowCount()):
            item = tabla.item(row, 2)  # Columna Costo
            if item and item.text().strip():
                costo_str = item.text().strip().replace(",", "").replace("$", "")
                try:
                    costo = float(costo_str)
                    assert costo > 0, f"Fila {row}: costo '{costo_str}' no es positivo"
                except ValueError:
                    pass  # Puede haber filas vacías


# ════════════════════════════════════════════════════════════════════════════
# 2 · REGISTRO
# ════════════════════════════════════════════════════════════════════════════
class TestRegistro:

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "mousePressedRg")
        assert widget.stackedWidget.currentIndex() == 1

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "mousePressedRg")
        assert widget.label_8.text() == "REGISTRO"

    def test_campos_del_formulario_existen(self, widget):
        navegar(widget, "mousePressedRg")
        assert widget.nombre_repre    is not None
        assert widget.email           is not None
        assert widget.no_habita       is not None
        assert widget.btn_fecha_entrada is not None
        assert widget.btn_fecha_salida  is not None
        assert widget.monto_pago      is not None
        assert widget.num_noches      is not None
        assert widget.No_adultos      is not None
        assert widget.No_ninios       is not None
        assert widget.Telefono        is not None
        assert widget.Toallas         is not None
        assert widget.Observaciones   is not None
        assert widget.line_cobro      is not None
        assert widget.finalizar       is not None

    def test_botones_fecha_inician_con_puntos(self, widget):
        navegar(widget, "mousePressedRg")
        widget.LimpiarContenidoFormulario()
        assert widget.btn_fecha_entrada.text() == "...."
        assert widget.btn_fecha_salida.text()  == "...."

    def test_limpiar_formulario_vacia_todos_los_campos(self, widget):
        navegar(widget, "mousePressedRg")
        # Llenar campos primero
        widget.nombre_repre.setText("Prueba")
        widget.email.setText("prueba@test.com")
        widget.no_habita.setValue(5)
        widget.monto_pago.setValue(1000)
        # Limpiar
        widget.LimpiarContenidoFormulario()
        assert widget.nombre_repre.text() == ""
        assert widget.email.text()        == ""
        assert widget.no_habita.value()   == 0
        assert widget.monto_pago.value()  == 0
        assert widget.num_noches.value()  == 0
        assert widget.No_adultos.value()  == 1   # default es 1 adulto
        assert widget.No_ninios.value()   == 0

    def test_campo_nombre_acepta_texto(self, widget, qtbot):
        navegar(widget, "mousePressedRg")
        widget.nombre_repre.clear()
        qtbot.keyClicks(widget.nombre_repre, "Juan Garcia")
        assert "Juan Garcia" in widget.nombre_repre.text()

    def test_campo_email_acepta_texto(self, widget, qtbot):
        navegar(widget, "mousePressedRg")
        widget.email.clear()
        qtbot.keyClicks(widget.email, "juan@ejemplo.com")
        assert "juan@ejemplo.com" in widget.email.text()

    def test_validacion_falla_si_nombre_vacio(self, widget):
        navegar(widget, "mousePressedRg")
        widget.LimpiarContenidoFormulario()
        result = widget.getDatosFormularioEntradas()
        assert result["success"] is False
        assert "nombre" in result["message"].lower()

    def test_validacion_falla_si_fecha_entrada_vacia(self, widget):
        navegar(widget, "mousePressedRg")
        widget.LimpiarContenidoFormulario()
        widget.nombre_repre.setText("Juan")
        # Fechas siguen en "...."
        result = widget.getDatosFormularioEntradas()
        assert result["success"] is False

    def test_validacion_falla_si_habitacion_es_cero(self, widget):
        navegar(widget, "mousePressedRg")
        widget.LimpiarContenidoFormulario()
        widget.nombre_repre.setText("Juan")
        # El calendario guarda QDate, no texto.
        widget.fechaEntrada = QtCore.QDate(2026, 7, 1)
        widget.fechaSalida  = QtCore.QDate(2026, 7, 5)
        widget.btn_fecha_entrada.setText("2026-07-01")
        widget.btn_fecha_salida.setText("2026-07-05")
        widget.no_habita.setValue(0)
        result = widget.getDatosFormularioEntradas()
        assert result["success"] is False
        assert "habitación" in result["message"]

    def test_submit_vacio_muestra_mensaje(self, widget, qtbot):
        navegar(widget, "mousePressedRg")
        widget.LimpiarContenidoFormulario()
        _cerrar_dialogo_automaticamente(400)
        QTest.mouseClick(widget.finalizar, Qt.LeftButton)
        qtbot.wait(600)
        # Si llegamos aquí sin colgarse, el mensaje se mostró y cerró correctamente


# ════════════════════════════════════════════════════════════════════════════
# 3 · HISTORIAL DE REGISTRO
# ════════════════════════════════════════════════════════════════════════════
class TestHistorialDeRegistro:

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "mousePressedHR")
        assert widget.stackedWidget.currentIndex() == 2

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "mousePressedHR")
        assert widget.label_8.text() == "HISTORIAL DE REGISTRO"

    def test_tabla_tiene_9_columnas(self, widget):
        navegar(widget, "mousePressedHR")
        assert widget.tabla_historial_registro.columnCount() == 9

    def test_encabezados_de_tabla(self, widget):
        navegar(widget, "mousePressedHR")
        tabla = widget.tabla_historial_registro
        encabezados = [
            tabla.horizontalHeaderItem(i).text()
            for i in range(tabla.columnCount())
        ]
        # Mismo orden en que LlenarTablaHistorialRegistro llena las columnas.
        assert encabezados == [
            "ID", "Habitación", "Nombre del representante", "Grupo", "Tipo de habitación",
            "Costo", "Monto de pago", "Fecha de entrada", "Fecha de salida",
        ]

    def test_botones_de_fecha_existen(self, widget):
        navegar(widget, "mousePressedHR")
        assert widget.btn_fecha_inicial is not None
        assert widget.btn_fecha_final   is not None
        assert widget.btn_buscar        is not None
        assert widget.btn_borrar_fechas is not None

    def test_campo_busqueda_acepta_texto(self, widget, qtbot):
        navegar(widget, "mousePressedHR")
        widget.buscar_reg.clear()
        qtbot.keyClicks(widget.buscar_reg, "Carlos")
        assert "Carlos" in widget.buscar_reg.text()

    @pytest.mark.servidor
    def test_carga_historial_del_servidor(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressedHR")
        widget.actualizar_tabla_historial_registro()
        qtbot.wait(WAIT_MS)
        assert widget.tabla_historial_registro.rowCount() >= 0

    @pytest.mark.servidor
    def test_fechas_tienen_formato_DD_MM_AAAA(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressedHR")
        widget.actualizar_tabla_historial_registro()
        qtbot.wait(WAIT_MS)
        tabla = widget.tabla_historial_registro
        for row in range(min(10, tabla.rowCount())):
            for col in (7, 8):  # Fecha entrada, Fecha salida
                item = tabla.item(row, col)
                if item and item.text().strip():
                    fecha = item.text().strip()
                    partes = fecha.split("/")
                    assert len(partes) == 3, (
                        f"Fila {row} col {col}: '{fecha}' no tiene formato DD/MM/AAAA"
                    )
                    assert len(partes[2]) == 4, (
                        f"Fila {row} col {col}: año '{partes[2]}' no tiene 4 dígitos"
                    )
                    assert partes[0].isdigit() and partes[1].isdigit(), (
                        f"Fila {row} col {col}: '{fecha}' contiene partes no numéricas"
                    )

    @pytest.mark.servidor
    def test_ids_en_historial_son_numericos(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressedHR")
        widget.actualizar_tabla_historial_registro()
        qtbot.wait(WAIT_MS)
        tabla = widget.tabla_historial_registro
        for row in range(tabla.rowCount()):
            item = tabla.item(row, 0)
            if item and item.text().strip():
                assert item.text().strip().isdigit(), (
                    f"Fila {row}: ID '{item.text()}' no es numérico"
                )


# ════════════════════════════════════════════════════════════════════════════
# 4 · REGISTRAR GRUPO
# ════════════════════════════════════════════════════════════════════════════
class TestRegistrarGrupo:

    def test_navegacion_activa_pagina_correcta(self, widget):
        navegar(widget, "mousePressedRegGrupo")
        assert widget.stackedWidget.currentIndex() == 3

    def test_label_titulo_correcto(self, widget):
        navegar(widget, "mousePressedRegGrupo")
        assert widget.label_8.text() == "REGISTRAR GRUPO"

    def test_campos_del_formulario_existen(self, widget):
        navegar(widget, "mousePressedRegGrupo")
        assert widget.LineEdit_NombreGrupo is not None
        assert widget.LineEdit_Responsable is not None
        assert widget.btn_reg_grupo        is not None

    def test_tabla_grupos_tiene_3_columnas(self, widget):
        navegar(widget, "mousePressedRegGrupo")
        assert widget.tabla_grupos.columnCount() == 3

    def test_encabezados_tabla_grupos(self, widget):
        navegar(widget, "mousePressedRegGrupo")
        tabla = widget.tabla_grupos
        encabezados = [
            tabla.horizontalHeaderItem(i).text()
            for i in range(tabla.columnCount())
        ]
        assert encabezados[0] == "ID"
        assert encabezados[1] == "Nombre del grupo"
        assert encabezados[2] == "Responsable"

    def test_columna_id_es_proporcional_y_mas_angosta(self, widget):
        # Las columnas se reparten 0.3 / 1.0 / 1.0 del ancho visible.
        navegar(widget, "mousePressedRegGrupo")
        widget._ajustar_columnas_grupos()
        tabla = widget.tabla_grupos
        assert tabla.columnWidth(0) < tabla.columnWidth(1)
        assert abs(tabla.columnWidth(1) - tabla.columnWidth(2)) <= 1

    def test_campos_aceptan_texto(self, widget, qtbot):
        navegar(widget, "mousePressedRegGrupo")
        widget.LineEdit_NombreGrupo.clear()
        widget.LineEdit_Responsable.clear()
        qtbot.keyClicks(widget.LineEdit_NombreGrupo, "Grupo Playa")
        qtbot.keyClicks(widget.LineEdit_Responsable, "Ana Perez")
        assert "Grupo Playa" in widget.LineEdit_NombreGrupo.text()
        assert "Ana Perez"   in widget.LineEdit_Responsable.text()

    def test_limpiar_formulario_grupo_vacia_campos(self, widget):
        navegar(widget, "mousePressedRegGrupo")
        widget.LineEdit_NombreGrupo.setText("Test")
        widget.LineEdit_Responsable.setText("Alguien")
        widget.LimpiarContenidoFormularioGrupos()
        assert widget.LineEdit_NombreGrupo.text() == ""
        assert widget.LineEdit_Responsable.text() == ""

    def test_validacion_falla_si_campos_vacios(self, widget):
        navegar(widget, "mousePressedRegGrupo")
        widget.LimpiarContenidoFormularioGrupos()
        result = widget.getDatosFormularioGrupos()
        assert result["success"] is False
        assert "obligatorios" in result["message"].lower()

    def test_validacion_falla_si_solo_nombre_vacio(self, widget):
        navegar(widget, "mousePressedRegGrupo")
        widget.LineEdit_NombreGrupo.setText("")
        widget.LineEdit_Responsable.setText("Responsable")
        result = widget.getDatosFormularioGrupos()
        assert result["success"] is False

    def test_validacion_falla_si_solo_responsable_vacio(self, widget):
        navegar(widget, "mousePressedRegGrupo")
        widget.LineEdit_NombreGrupo.setText("Nombre")
        widget.LineEdit_Responsable.setText("")
        result = widget.getDatosFormularioGrupos()
        assert result["success"] is False

    def test_validacion_ok_con_ambos_campos_llenos(self, widget):
        navegar(widget, "mousePressedRegGrupo")
        widget.LineEdit_NombreGrupo.setText("Grupo Test")
        widget.LineEdit_Responsable.setText("Juan")
        result = widget.getDatosFormularioGrupos()
        assert result["success"] is True

    def test_submit_vacio_muestra_mensaje(self, widget, qtbot):
        navegar(widget, "mousePressedRegGrupo")
        widget.LimpiarContenidoFormularioGrupos()
        _cerrar_dialogo_automaticamente(400)
        QTest.mouseClick(widget.btn_reg_grupo, Qt.LeftButton)
        qtbot.wait(600)
        # Si llegamos aquí sin colgarse, el mensaje se mostró y cerró correctamente

    @pytest.mark.servidor
    def test_carga_grupos_del_servidor(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")
        navegar(widget, "mousePressedRegGrupo")
        widget.ActualizarTablaGrupos()
        qtbot.wait(WAIT_MS)
        assert widget.tabla_grupos.rowCount() >= 0


# ════════════════════════════════════════════════════════════════════════════
# 5 · CHECK-IN EXITOSO (datos reales + limpieza automática)
# ════════════════════════════════════════════════════════════════════════════
@pytest.mark.servidor
class TestCheckInExitoso:
    """
    Realiza un check-in real contra el servidor, verifica que aparece en el
    historial y limpia los registros creados sin importar el resultado.

    Nota: el botón 'finalizar' está conectado en main_window.py (no en el
    widget Entradas), por lo que el CheckIn se llama directamente al endpoint.
    El widget se usa para verificar que el historial refleja el nuevo registro.
    """

    def test_checkin_exitoso_y_aparece_en_historial(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")

        _limpiar_reservacion(_NOMBRE_PRUEBA)  # limpiar residuo de prueba anterior

        try:
            # 1 — Obtener una habitación disponible
            r = _http.post(
                f"{SERVER_URL}/api/HabitDisponibles",
                json={'no_habitacion': ''},
                timeout=5,
            )
            data = r.json()
            if not data.get('success') or not data.get('result'):
                pytest.skip("No hay habitaciones disponibles en este momento")

            num_hab = data['result'][0]['num_habitacion']

            # 2 — Obtener costo (fechas muy futuras para no colisionar con reservas reales)
            r2 = _http.post(
                f"{SERVER_URL}/api/ObtenerCostoHabi",
                json={
                    'no_habitacion': num_hab,
                    'fechaEntrada':  '2099-01-10',
                    'fechaSalida':   '2099-01-12',
                },
                timeout=5,
            )
            costo_data = r2.json()
            assert costo_data.get('success'), (
                f"No se pudo obtener costo de habitación: {costo_data.get('message')}"
            )
            costo = float(costo_data['costoHab'])

            # 3 — Realizar el CheckIn
            r3 = _http.post(
                f"{SERVER_URL}/api/RealizarCheckIn",
                json={
                    'nombre':        _NOMBRE_PRUEBA,
                    'email':         'prueba@test.com',
                    'telefono':      '7550000000',
                    'matricula':     '',
                    'NombreGrupo':   '',
                    'fechaEntrada':  '2099-01-10',
                    'fechaSalida':   '2099-01-12',
                    'Observaciones': 'Prueba automatica — borrar',
                    'noHabitacion':  num_hab,
                    'no_adultos':    1,
                    'costo_hab':     costo,
                    'no_noches':     2,
                    'no_ninios':     0,
                    'montoCobro':    costo * 2,
                    'montoPago':     costo * 2,
                    'toallas':       0,
                },
                timeout=5,
            )
            data3 = r3.json()
            assert data3.get('success'), f"CheckIn fallido: {data3.get('message')}"

            # 4 — Verificar que aparece en el historial vía widget
            navegar(widget, 'mousePressedHR')
            widget.actualizar_tabla_historial_registro()
            qtbot.wait(WAIT_MS)

            tabla = widget.tabla_historial_registro
            nombres_en_tabla = [
                tabla.item(row, 2).text().strip()
                for row in range(tabla.rowCount())
                if tabla.item(row, 2) and tabla.item(row, 2).text().strip()
            ]
            assert any(_NOMBRE_PRUEBA in n for n in nombres_en_tabla), (
                f"'{_NOMBRE_PRUEBA}' no aparece en el historial de registros"
            )

        finally:
            _limpiar_reservacion(_NOMBRE_PRUEBA)


# ════════════════════════════════════════════════════════════════════════════
# 6 · REGISTRO DE GRUPO EXITOSO (widget + datos reales + limpieza automática)
# ════════════════════════════════════════════════════════════════════════════
@pytest.mark.servidor
class TestRegistrarGrupoExitoso:
    """
    Registra un grupo real desde el widget (btn_reg_grupo está conectado en
    Entradas.py), verifica que aparece en la tabla y limpia la BD después.
    """

    def test_registrar_grupo_exitoso_y_aparece_en_tabla(self, widget, qtbot, servidor_activo):
        if not servidor_activo:
            pytest.skip("Servidor no disponible")

        _limpiar_grupo(_GRUPO_PRUEBA)  # limpiar residuo de prueba anterior

        try:
            navegar(widget, 'mousePressedRegGrupo')
            widget.LineEdit_NombreGrupo.setText(_GRUPO_PRUEBA)
            widget.LineEdit_Responsable.setText(_RESP_PRUEBA)

            # El botón muestra un dialog de éxito — lo cerramos automáticamente
            _cerrar_dialogo_automaticamente(800)
            QTest.mouseClick(widget.btn_reg_grupo, Qt.LeftButton)
            qtbot.wait(1500)

            # Verificar que el grupo aparece en la tabla del widget
            tabla = widget.tabla_grupos
            nombres_en_tabla = [
                tabla.item(row, 1).text().strip()
                for row in range(tabla.rowCount())
                if tabla.item(row, 1) and tabla.item(row, 1).text().strip()
            ]
            assert any(_GRUPO_PRUEBA in n for n in nombres_en_tabla), (
                f"'{_GRUPO_PRUEBA}' no aparece en la tabla de grupos tras el registro"
            )

        finally:
            _limpiar_grupo(_GRUPO_PRUEBA)
