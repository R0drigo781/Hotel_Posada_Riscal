import requests
from utils.utils import API_URL
from utils import conexion
import threading
import os
from datetime import date
from utils.fechas import a_fecha, para_mostrar
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QMessageBox
from utils.utils import get_image_path
from hilos.EstadoHotelPrecargaThread import EstadoHotelPrecargaThread
from hilos.CargarVistaThread import CargarVistaThread
from dialogos.FormularioReporteDialog import FormularioReporteDialog
from dialogos.FormularioReporteMultipleDialog import FormularioReporteMultipleDialog
from utils.hilos_qt import mantener_vivo


class EstadoHotelLogicaMixin:

    def actualizar_vistas_estado(self):
        self.hilos_vistas = []
        self.vistas_recibidas = set()

        def recibir_datos(clave, datos):
            try:
                self.cache[clave] = datos
                self.vistas_recibidas.add(clave)

                if clave == "estado_hotel":
                    self.llenar_tabla(self.tabla_hab_ocup, datos)
                    QtCore.QTimer.singleShot(0, self._ajustar_columnas_estado_hotel)
                elif clave == "entradas_dia":
                    self.llenar_tabla(self.tabla_entra_dia, datos)
                elif clave == "salidas_dia":
                    self.llenar_tabla(self.tabla_salid_dia, datos)

                if self.vistas_recibidas == {'estado_hotel', 'entradas_dia', 'salidas_dia'}:
                    index_actual = self.stackedWidget.currentIndex()
                    if index_actual == 0:
                        self.mousePressedEHo(None)
                    elif index_actual == 1:
                        self.mousePressedRep(None)
                    elif index_actual == 2:
                        self.mousePressedHa(None)
                    elif index_actual == 3:
                        self.mousePressedGrupoInfo(None)
            except Exception as e:
                print(f"Error al recibir datos para {clave}: {e}")
                QtWidgets.QMessageBox.critical(None, "Error", f"Ocurrió un error al procesar los datos de {clave}: {e}")
                if clave == "estado_hotel":
                    self.tabla_hab_ocup.setRowCount(0)
                elif clave == "entradas_dia":
                    self.tabla_entra_dia.setRowCount(0)
                elif clave == "salidas_dia":
                    self.tabla_salid_dia.setRowCount(0)

        vistas = {
            "estado_hotel": f"{API_URL}/api/estado_hotel",
            "entradas_dia": f"{API_URL}/api/entradas_dia",
            "salidas_dia": f"{API_URL}/api/salidas_dia"
        }

        for clave, url in vistas.items():
            hilo = CargarVistaThread(url, clave, self.username, self.password)
            hilo.datos_cargados.connect(recibir_datos)
            self.hilos_vistas.append(hilo)
            mantener_vivo(hilo).start()

    def llenar_tabla(self, tabla, datos):
        try:
            tabla.setRowCount(0)
            tabla.setRowCount(len(datos))
            nombre_tabla = tabla.objectName()

            for row, item in enumerate(datos):
                for col, valor in enumerate(item.values()):
                    celda = QtWidgets.QTableWidgetItem(str(valor))
                    celda.setTextAlignment(QtCore.Qt.AlignCenter)
                    tabla.setItem(row, col, celda)

                if nombre_tabla == "tabla_hab_ocup":
                    estado = "Ocupada" if item.get("Id_reservacion") else "Libre"
                    item_estado = QtWidgets.QTableWidgetItem(estado)
                    item_estado.setTextAlignment(QtCore.Qt.AlignCenter)
                    item_estado.setFont(QtGui.QFont("Roboto", 11, QtGui.QFont.Bold))
                    ruta_icono = get_image_path("Check.png") if estado == "Libre" else get_image_path("Cruz.png")
                    if os.path.exists(ruta_icono):
                        item_estado.setIcon(QtGui.QIcon(ruta_icono))
                    tabla.setItem(row, len(item), item_estado)
                    tabla.setColumnWidth(len(item), 90)
        except Exception as e:
            print(f"Error llenando la tabla: {e}")
            tabla.setRowCount(0)
            QtWidgets.QMessageBox.critical(None, "Error", f"Ocurrió un error al llenar la tabla: {e}")

    def precargar_vistas_checkin(self):
        urls = {
            "estado_hotel": f"{API_URL}/api/estado_hotel",
            "entradas_dia": f"{API_URL}/api/entradas_dia"
        }
        for clave, url in urls.items():
            try:
                params = {'username': self.username, 'password': self.password}
                response = conexion.get(url, params=params, timeout=6)
                data = response.json()
                if data.get('success'):
                    self.cache[clave] = data['data']
                else:
                    print(f"   Error al precargar {clave}: {data.get('message')}")
            except Exception as e:
                print(f"  Error al precargar {clave}: {e}")

        for clave, url in urls.items():
            try:
                params = {'username': self.username, 'password': self.password}
                response = conexion.get(url, params=params, timeout=6)
                data = response.json()
                if data.get('success'):
                    self.cache[clave] = data.get('data')
                else:
                    print(f"   Error actualizando {clave}: {data.get('message')}")
            except Exception as e:
                print(f"  Error al actualizar {clave}: {e}")

    def obtener_datos_backend(self, url_base, tabla, columnas_ordenadas, datos_cacheados=None):
        if not self.username or not self.password:
            QMessageBox.critical(None, "Error", "Credenciales no definidas.")
            return
        try:
            if datos_cacheados is None:
                params = {'username': self.username, 'password': self.password}
                response = conexion.get(url_base, params=params)
                data = response.json()
                if not data['success']:
                    QMessageBox.critical(None, "Error", data['message'])
                    return
                filas = data['data']
            else:
                filas = datos_cacheados

            total_filas = max(len(filas), 20)
            tabla.setRowCount(total_filas)
            tabla.setColumnCount(len(columnas_ordenadas))

            columnas_booleanas = {"Habitaciones_ocupadas", "Habitaciones_cambio", "Habitaciones_vacias", "Habitaciones_salida"}

            for i in range(total_filas):
                fila = filas[i] if i < len(filas) else {}

                # En rojo: habitación ocupada cuya fecha de salida ya pasó.
                es_roja = False
                if tabla.objectName() == "tabla_hab_ocup":
                    id_res = fila.get("Id_reservacion")
                    fecha_salida = a_fecha(fila.get("Fecha_salida"))
                    if fecha_salida and id_res and str(id_res).lower() != "none":
                        es_roja = fecha_salida < date.today()

                for j, nombre_columna in enumerate(columnas_ordenadas):
                    valor = fila.get(nombre_columna, "")
                    item = QtWidgets.QTableWidgetItem()

                    if isinstance(valor, str) and "00:00:00" in valor:
                        valor = para_mostrar(valor)  # si no se reconoce, queda tal como llegó

                    if nombre_columna == "Disponibilidad":
                        if str(valor).lower() in ("1", "true"):
                            pixmap = QtGui.QPixmap(get_image_path("Check.png")).scaled(48, 48, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
                        else:
                            pixmap = QtGui.QPixmap(get_image_path("Cruz.png")).scaled(48, 48, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
                        item.setIcon(QtGui.QIcon(pixmap))
                        item.setText("")
                        item.setTextAlignment(QtCore.Qt.AlignCenter)
                    elif nombre_columna == "Estado":
                        if tabla.objectName() == "tabla_hab_ocup":
                            item.setText("")
                            item.setTextAlignment(QtCore.Qt.AlignCenter)
                            icono_path = get_image_path("Check.png") if not fila.get("Id_reservacion") else get_image_path("Cruz.png")
                            if os.path.exists(icono_path):
                                item.setIcon(QtGui.QIcon(icono_path))
                        else:
                            item.setText(str(valor))
                            item.setTextAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
                    elif nombre_columna in columnas_booleanas:
                        if str(valor) == "1":
                            pixmap = QtGui.QPixmap(get_image_path("Check.png")).scaled(32, 32, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
                            item.setIcon(QtGui.QIcon(pixmap))
                        else:
                            item.setText("")
                        item.setTextAlignment(QtCore.Qt.AlignCenter)
                    else:
                        texto = str(valor) if valor is not None else ""
                        if nombre_columna in ("Responsable", "Observaciones"):
                            texto = texto + "\n"
                        item.setText(texto)
                        item.setTextAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignTop)

                    item.setFont(QtGui.QFont("Roboto", 11))
                    item.setFlags(QtCore.Qt.ItemIsEnabled | QtCore.Qt.ItemIsSelectable)
                    tabla.setItem(i, j, item)

                if es_roja:
                    rojo = QtGui.QColor(255, 204, 153)
                    for j in range(len(columnas_ordenadas)):
                        item_obj = tabla.item(i, j)
                        if not item_obj:
                            item_obj = QtWidgets.QTableWidgetItem("")
                            item_obj.setFlags(QtCore.Qt.ItemIsEnabled | QtCore.Qt.ItemIsSelectable)
                            tabla.setItem(i, j, item_obj)
                        item_obj.setBackground(rojo)
                        item_obj.setToolTip("Salida no registrada. Verificar.")

            tabla.resizeRowsToContents()
            for j, col in enumerate(columnas_ordenadas):
                if "Observaciones" in col or "observaciones" in col.lower():
                    tabla.setColumnWidth(j, 350)
                else:
                    tabla.resizeColumnToContents(j)

        except requests.exceptions.RequestException as e:
            QMessageBox.critical(None, "Error", f"No se pudo obtener la información:\n{e}")

    def cargar_estado_habitaciones_doble_tabla(self):
        if not self.username or not self.password:
            return
        try:
            params = {'username': self.username, 'password': self.password}
            data = conexion.get(f"{API_URL}/api/resumen_estado_habitaciones", params=params).json()
            if data["success"]:
                filas = data["data"]
                self.tabla_resumen_estado.setRowCount(len(filas))
                for i, fila in enumerate(filas):
                    self.tabla_resumen_estado.setItem(i, 0, QtWidgets.QTableWidgetItem(str(fila["Fecha"])))
                    self.tabla_resumen_estado.setItem(i, 1, QtWidgets.QTableWidgetItem(str(fila["Estado"])))
                    self.tabla_resumen_estado.setItem(i, 2, QtWidgets.QTableWidgetItem(str(fila["Numero_Habitaciones"])))
                    self.tabla_resumen_estado.setItem(i, 3, QtWidgets.QTableWidgetItem(str(fila["Total_Habitaciones"])))
            else:
                QtWidgets.QMessageBox.warning(None, "Error", data["message"])
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"No se pudo cargar el resumen:\n{e}")

        try:
            params = {'username': self.username, 'password': self.password}
            data = conexion.get(f"{API_URL}/api/observaciones_estado_habitaciones", params=params).json()
            if data["success"]:
                filas = data["data"]
                self.tabla_observaciones_estado.setRowCount(len(filas))
                for i, fila in enumerate(filas):
                    self.tabla_observaciones_estado.setItem(i, 0, QtWidgets.QTableWidgetItem(str(fila["Num_habitacion"])))
                    self.tabla_observaciones_estado.setItem(i, 1, QtWidgets.QTableWidgetItem(str(fila["Observaciones"])))
            else:
                QtWidgets.QMessageBox.warning(None, "Error", data["message"])
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"No se pudo cargar las observaciones:\n{e}")

    def filtrar_tablas_por_fecha(self):
        if not self.username or not self.password:
            return
        fecha = self.date_edit.date().toString("yyyy-MM-dd")
        try:
            params = {'username': self.username, 'password': self.password, 'fecha': fecha}
            data = conexion.get(f"{API_URL}/api/resumen_estado_habitaciones", params=params).json()
            if data["success"]:
                filas = data["data"]
                self.tabla_resumen_estado.setRowCount(len(filas))
                for i, fila in enumerate(filas):
                    self.tabla_resumen_estado.setItem(i, 0, QtWidgets.QTableWidgetItem(str(fila["Fecha"])))
                    self.tabla_resumen_estado.setItem(i, 1, QtWidgets.QTableWidgetItem(str(fila["Estado"])))
                    self.tabla_resumen_estado.setItem(i, 2, QtWidgets.QTableWidgetItem(str(fila["Numero_Habitaciones"])))
                    self.tabla_resumen_estado.setItem(i, 3, QtWidgets.QTableWidgetItem(str(fila["Total_Habitaciones"])))
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"Error al filtrar resumen: {e}")

        try:
            params = {'username': self.username, 'password': self.password, 'fecha': fecha}
            data = conexion.get(f"{API_URL}/api/observaciones_estado_habitaciones", params=params).json()
            if data["success"]:
                filas = data["data"]
                self.tabla_observaciones_estado.setRowCount(len(filas))
                for i, fila in enumerate(filas):
                    self.tabla_observaciones_estado.setItem(i, 0, QtWidgets.QTableWidgetItem(str(fila["Num_habitacion"])))
                    self.tabla_observaciones_estado.setItem(i, 1, QtWidgets.QTableWidgetItem(str(fila["Observaciones"])))
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"Error al filtrar observaciones: {e}")

    def consultar_info_grupo(self):
        grupo_nombre = self.combo_grupo.currentText().strip()
        if not grupo_nombre:
            self.mostrar_mensaje("error", "Por favor escribe un nombre de grupo para consultar.")
            return

        _style_normal = "font: 10pt 'Roboto'; background-color: white; border: 1px solid black; padding: 5px;"
        _style_busy   = "font: 10pt 'Roboto'; background-color: #cccccc; color: #666666; border: 1px solid #aaaaaa; padding: 5px;"

        self.btn_consultar_grupo.setEnabled(False)
        self.btn_consultar_grupo.setText("Consultando...")
        self.btn_consultar_grupo.setStyleSheet(_style_busy)
        QtWidgets.QApplication.processEvents()

        try:
            params = {"username": self.username, "password": self.password, "nombre_grupo": grupo_nombre}
            response = conexion.get(f"{API_URL}/api/info_grupo", params=params)
            data = response.json()
            if not data["success"]:
                self.mostrar_mensaje("error", data.get("message", "Error al consultar el grupo."))
                return
            registros = data["data"]
            if not registros:
                self.mostrar_mensaje("error", "No se encontraron registros para ese grupo.")
                return

            self.tabla_info_grupo.clearContents()
            self.tabla_info_grupo.setRowCount(max(20, len(registros)))
            subtotal_general = deposito_total = saldo_total = 0
            responsable = ""
            for row, reg in enumerate(registros):
                self.tabla_info_grupo.setItem(row, 0, QtWidgets.QTableWidgetItem(str(reg["Tipo_habitacion"])))
                self.tabla_info_grupo.setItem(row, 1, QtWidgets.QTableWidgetItem(str(reg["Cantidad"])))
                self.tabla_info_grupo.setItem(row, 2, QtWidgets.QTableWidgetItem(f"${float(reg['Costo_noche']):.2f}"))
                self.tabla_info_grupo.setItem(row, 3, QtWidgets.QTableWidgetItem(f"${float(reg['Subtotal_por_tipo']):.2f}"))
                self.tabla_info_grupo.setItem(row, 4, QtWidgets.QTableWidgetItem(str(reg["Habitaciones_por_tipo"])))
                subtotal_general = reg["Subtotal_general"]
                deposito_total = reg["Deposito_total"]
                saldo_total = reg["Saldo_total"]
                responsable = reg["Responsable"]

            # Si se escribió solo parte del nombre, el servidor devuelve el grupo completo
            self.label_nombre_grupo.setText(f"Grupo: {registros[0].get('Nombre_grupo') or grupo_nombre}")
            self.label_subtotal.setText(f"Subtotal: ${float(subtotal_general):.2f}")
            self.label_deposito.setText(f"Depósito: ${float(deposito_total):.2f}")
            self.label_saldo.setText(f"Saldo a pagar: ${float(saldo_total):.2f}")
            self.label_responsable.setText(f"Responsable: {responsable}")
        except Exception as e:
            self.mostrar_mensaje("error", f"Error de conexión:\n{str(e)}")
        finally:
            self.btn_consultar_grupo.setEnabled(True)
            self.btn_consultar_grupo.setText("Consultar grupo")
            self.btn_consultar_grupo.setStyleSheet(_style_normal)

    def precargar_vistas(self):
        def descargar(clave, url):
            try:
                params = {'username': self.username, 'password': self.password}
                response = conexion.get(url, params=params, timeout=8)
                data = response.json()
                if data.get('success'):
                    self.cache[clave] = data['data']
                else:
                    print(f" Error cargando {clave}: {data.get('message')}")
            except Exception as e:
                print(f" Error conectando a {clave}: {e}")

        urls = {
            "estado_hotel": f"{API_URL}/api/estado_hotel",
            "entradas_dia": f"{API_URL}/api/entradas_dia",
            "salidas_dia": f"{API_URL}/api/salidas_dia",
        }
        hilos = []
        for clave, url in urls.items():
            hilo = threading.Thread(target=descargar, args=(clave, url))
            hilo.start()
            hilos.append(hilo)
        for hilo in hilos:
            hilo.join()

    def aplicar_estado_a_tabla(self, tabla):
        col_estado = tabla.columnCount() - 1
        for fila in range(tabla.rowCount()):
            item_res = tabla.item(fila, 0)
            if not item_res or not item_res.text() or item_res.text().lower() in ("none", ""):
                icono_path = get_image_path("Check.png")
            else:
                icono_path = get_image_path("Cruz.png")

            item_estado = QtWidgets.QTableWidgetItem(" ")
            item_estado.setTextAlignment(QtCore.Qt.AlignCenter)
            item_estado.setFlags(QtCore.Qt.ItemIsEnabled | QtCore.Qt.ItemIsSelectable)
            if os.path.exists(icono_path):
                item_estado.setIcon(QtGui.QIcon(icono_path))
            tabla.setItem(fila, col_estado, item_estado)
            tabla.setColumnWidth(col_estado, 90)

    def mostrar_calendario(self):
        dialog = QtWidgets.QDialog(None)
        dialog.setWindowTitle("Calendario emergente")
        dialog.setModal(True)
        layout = QtWidgets.QVBoxLayout(dialog)
        calendar = QtWidgets.QCalendarWidget(dialog)
        calendar.setGridVisible(True)
        calendar.setFirstDayOfWeek(QtCore.Qt.Monday)
        calendar.setStyleSheet("""
            QCalendarWidget { background-color: white; font: 10pt 'Roboto'; }
            QCalendarWidget QWidget#qt_calendar_navigationbar { background-color: white; }
            QCalendarWidget QToolButton { height: 40px; font-size: 12pt; background-color: white; color: black; font-weight: bold; border: none; }
            QCalendarWidget QAbstractItemView { selection-background-color: #1CB5E0; background-color: white; }
        """)
        layout.addWidget(calendar)
        btn_aceptar = QtWidgets.QPushButton("Aceptar", dialog)
        btn_aceptar.setFixedHeight(32)
        btn_aceptar.setStyleSheet("font: 10pt 'Roboto'; background-color: white; border: 1px solid #1CB5E0;")
        layout.addWidget(btn_aceptar)

        _style_normal = "font: 10pt 'Roboto'; background-color: white; border: 1px solid #1CB5E0;"
        _style_busy   = "font: 10pt 'Roboto'; background-color: #cccccc; color: #666666; border: 1px solid #aaaaaa;"

        def _reset_btn():
            btn_aceptar.setEnabled(True)
            btn_aceptar.setText("Aceptar")
            btn_aceptar.setStyleSheet(_style_normal)

        def aceptar_fecha():
            btn_aceptar.setEnabled(False)
            btn_aceptar.setText("Procesando...")
            btn_aceptar.setStyleSheet(_style_busy)
            QtWidgets.QApplication.processEvents()

            fecha = calendar.selectedDate().toString("yyyy-MM-dd")
            self.label_fecha_seleccionada.setText(f"Fecha seleccionada: {fecha}")
            try:
                params = {"username": self.username, "password": self.password, "fecha": fecha}
                res_resumen = conexion.get(f"{API_URL}/api/resumen_estado_habitaciones", params=params)
                res_obs = conexion.get(f"{API_URL}/api/observaciones_estado_habitaciones", params=params)
                resumen_data = res_resumen.json()
                obs_data = res_obs.json()
                if not resumen_data.get("success") or not obs_data.get("success"):
                    self.mostrar_mensaje("error", "Error al obtener datos del servidor.")
                    _reset_btn()
                    return
                self.obtener_datos_backend(None, self.tabla_resumen_estado, ["Fecha", "Estado", "Numero_Habitaciones", "Total_Habitaciones"], resumen_data["data"])
                self.obtener_datos_backend(None, self.tabla_observaciones_estado, ["Num_habitacion", "Observaciones"], obs_data["data"])
            except Exception as e:
                self.mostrar_mensaje("error", f"Error de conexión:\n{e}")
                _reset_btn()
                return
            dialog.accept()

        btn_aceptar.clicked.connect(aceptar_fecha)
        dialog.exec_()

    def filtrar_por_fecha_popup(self, fecha_qdate):
        self.calendar_popup.hide()
        fecha = fecha_qdate.toString("yyyy-MM-dd")
        self.label_fecha_seleccionada.setText(f"Fecha seleccionada: {fecha}")
        try:
            params = {"username": self.username, "password": self.password, "fecha": fecha}
            res_resumen = conexion.get(f"{API_URL}/api/resumen_estado_habitaciones", params=params)
            res_obs = conexion.get(f"{API_URL}/api/observaciones_estado_habitaciones", params=params)
            resumen_data = res_resumen.json()
            obs_data = res_obs.json()
            if not resumen_data.get("success") or not obs_data.get("success"):
                self.mostrar_mensaje("error", "Error al obtener datos del servidor.")
                return
            self.obtener_datos_backend(None, self.tabla_resumen_estado, ["Fecha", "Estado", "Numero_Habitaciones", "Total_Habitaciones"], resumen_data["data"])
            self.obtener_datos_backend(None, self.tabla_observaciones_estado, ["Num_habitacion", "Observaciones"], obs_data["data"])
        except Exception as e:
            self.mostrar_mensaje("error", f"Error de conexión:\n{e}")

    def abrir_formulario_reporte(self):
        dialogo = FormularioReporteDialog(self)
        if dialogo.exec_() == QtWidgets.QDialog.Accepted:
            self.insertar_reporte_a_db(dialogo.obtener_datos())

    def insertar_reporte_a_db(self, datos):
        try:
            response = conexion.post(f"{API_URL}/api/insertar_reporte", json={"username": self.username, "password": self.password, **datos})
            result = response.json()
            if result["success"]:
                self.precarga_thread_post_reporte = EstadoHotelPrecargaThread(self, self.username, self.password)
                self.precarga_thread_post_reporte.done.connect(lambda: self.mostrar_mensaje("éxito", "Reporte registrado correctamente."))
                mantener_vivo(self.precarga_thread_post_reporte).start()
            else:
                self.mostrar_mensaje("error", result["message"])
        except Exception as e:
            self.mostrar_mensaje("error", f"Error al conectar:\n{e}")

    def abrir_formulario_multiple_reporte(self):
        dialogo = FormularioReporteMultipleDialog(self)
        if dialogo.exec_() == QtWidgets.QDialog.Accepted:
            self.insertar_reportes_multiples(dialogo.obtener_datos())

    def insertar_reportes_multiples(self, datos):
        try:
            response = conexion.post(f"{API_URL}/api/insertar_reportes_multiples", json={"username": self.username, "password": self.password, **datos})
            result = response.json()
            if result["success"]:
                self.precarga_thread_post_reporte = EstadoHotelPrecargaThread(self, self.username, self.password)
                self.precarga_thread_post_reporte.done.connect(lambda: self.mostrar_mensaje("éxito", result["message"]))
                mantener_vivo(self.precarga_thread_post_reporte).start()
            else:
                self.mostrar_mensaje("error", result["message"])
        except Exception as e:
            self.mostrar_mensaje("error", f"Error al conectar:\n{e}")

    def abrir_formulario_actualizar_reporte(self):
        dialogo = FormularioReporteDialog(self, modo="actualizar", username=self.username, password=self.password)
        if dialogo.exec_() == QtWidgets.QDialog.Accepted:
            self.actualizar_reporte_en_db(dialogo.obtener_datos())

    def actualizar_reporte_en_db(self, datos):
        try:
            response = conexion.post(f"{API_URL}/api/actualizar_reporte", json={"username": self.username, "password": self.password, **datos})
            result = response.json()
            if result["success"]:
                self.precarga_thread_post_reporte = EstadoHotelPrecargaThread(self, self.username, self.password)
                self.precarga_thread_post_reporte.done.connect(lambda: self.mostrar_mensaje("éxito", "Reporte actualizado correctamente."))
                mantener_vivo(self.precarga_thread_post_reporte).start()
            else:
                self.mostrar_mensaje("error", result["message"])
        except Exception as e:
            self.mostrar_mensaje("error", f"Error al conectar:\n{e}")
