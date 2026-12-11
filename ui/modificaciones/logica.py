from utils import conexion as requests
from utils.utils import API_URL
import threading
from datetime import datetime
from PyQt5 import QtCore, QtGui, QtWidgets
from utils.fechas import a_fecha
from utils.formateador_datos import formatear_reservaciones
from utils.texto import ajustar_texto
from dialogos.FormularioModificacion import FormularioModificacion
from dialogos.DialogoAbono import DialogoAbono
from dialogos.DialogoPrecio import DialogoPrecio


class ModificacionesLogicaMixin:

    def _wrap_text(self, texto, ancho=30):
        # Aquí las palabras largas no se parten (nombres y grupos completos).
        return ajustar_texto(texto, ancho, cortar_palabras=False)

    def registrar_abono(self, event=None):
        try:
            fila = self.tabla.currentRow()
            if fila < 0:
                QtWidgets.QMessageBox.warning(None, "Error", "Selecciona una reservación.")
                return
            item_id = self.tabla.item(fila, 0)
            if not item_id or not item_id.text().strip():
                QtWidgets.QMessageBox.warning(None, "Error", "La celda seleccionada no contiene un ID válido.")
                return
            try:
                id_res = int(item_id.text())
            except ValueError:
                QtWidgets.QMessageBox.warning(None, "Error", "El ID seleccionado no es válido.")
                return

            self._btn_set_busy(self.btn_abonar, "Consultando...")
            QtWidgets.QApplication.processEvents()
            try:
                diferencia, motivo = DialogoAbono.consultar_saldo(id_res, self.username, self.password)
            finally:
                self._btn_set_normal(self.btn_abonar, "ABONAR")

            if diferencia is None:
                QtWidgets.QMessageBox.critical(None, "Error",
                    f"No se pudo obtener la información de la reservación.\n\n{motivo}")
                return
            if diferencia <= 0:
                QtWidgets.QMessageBox.information(None, "Abono no permitido",
                    f"El cliente ya ha cubierto el monto total.\n\nSe le debe: ${abs(diferencia):.2f}\nNo se puede registrar otro abono.")
                return

            dialogo = DialogoAbono(id_res, self.username, self.password, self)
            dialogo.exec_()
        except Exception as e:
            self._btn_set_normal(self.btn_abonar, "ABONAR")
            QtWidgets.QMessageBox.critical(None, "Error", f"Error inesperado al registrar abono: {str(e)}")
            import traceback
            traceback.print_exc()

    def abrir_dialogo_precio(self, event=None):
        try:
            if not self.username or not self.password:
                QtWidgets.QMessageBox.warning(None, "Sesión", "Inicia sesión para continuar.")
                return
            self._btn_flash(self.btn_precio)
            dialogo = DialogoPrecio(self.username, self.password, self)
            result = dialogo.exec_()
            if result == QtWidgets.QDialog.Accepted:
                self.precios_actualizados.emit()
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"Error al abrir el diálogo de precio: {str(e)}")

    def filtrar_por_fecha(self):
        fecha_ini = self.fecha_inicio_valor.toPyDate()
        fecha_fin = self.fecha_fin_valor.toPyDate()
        _style_normal = (
            "QPushButton { font: 11pt 'Roboto'; background-color: #4CAF50; color: white; border-radius: 8px; }"
            "QPushButton:hover { background-color: #45a049; }"
        )
        _style_busy = (
            "QPushButton { font: 11pt 'Roboto'; background-color: #cccccc; color: #666666; border-radius: 8px; }"
        )
        self.btn_filtrar.setEnabled(False)
        self.btn_filtrar.setText("Filtrando...")
        self.btn_filtrar.setStyleSheet(_style_busy)
        QtWidgets.QApplication.processEvents()
        try:
            params = {'username': self.username, 'password': self.password, 'fecha_inicio': '2000-01-01', 'fecha_fin': '2100-12-31'}
            response = requests.get(f"{API_URL}/api/reservaciones_por_fecha", params=params)
            data = response.json()
            if data['success']:
                todas = formatear_reservaciones(data["data"])
                filtradas = []
                for r in todas:
                    entrada, salida = a_fecha(r["Fecha_entrada"]), a_fecha(r["Fecha_salida"])
                    if entrada is None or salida is None:
                        print(f"   Fechas no reconocidas en la reservación {r.get('Id_reservacion')}: "
                              f"{r['Fecha_entrada']!r} / {r['Fecha_salida']!r}")
                        continue
                    if fecha_ini <= entrada <= fecha_fin and fecha_ini <= salida <= fecha_fin:
                        filtradas.append(r)

                self.reservaciones_originales = filtradas.copy()
                self.reservaciones_actuales = filtradas.copy()
                self.reservaciones_a_eliminar = []
                self.mostrar_reservaciones_en_tabla(filtradas)
            else:
                print("  Error al obtener reservaciones:", data.get("message"))
        except Exception as e:
            print(f"   Error al cargar reservaciones: {e}")
        finally:
            self.btn_filtrar.setEnabled(True)
            self.btn_filtrar.setText("🔍 Filtrar")
            self.btn_filtrar.setStyleSheet(_style_normal)

    def seleccionar_fechas_en_rango(self, fecha_inicio, fecha_fin):
        for fila in range(self.tabla.rowCount()):
            fecha_entrada_item = self.tabla.item(fila, 5)
            fecha_salida_item = self.tabla.item(fila, 6)
            if not fecha_entrada_item or not fecha_salida_item:
                continue
            try:
                fecha_entrada = datetime.strptime(fecha_entrada_item.text(), "%d/%m/%Y").date()
                fecha_salida = datetime.strptime(fecha_salida_item.text(), "%d/%m/%Y").date()
                if fecha_inicio <= fecha_entrada <= fecha_fin or fecha_inicio <= fecha_salida <= fecha_fin:
                    self.tabla.selectRow(fila)
            except Exception as e:
                print(f"Error al analizar fechas en fila {fila}: {e}")

    def cargar_reservaciones_por_fecha(self, fecha_inicio, fecha_fin):
        if not self.username or not self.password:
            return
        try:
            params = {'username': self.username, 'password': self.password, 'fecha_inicio': fecha_inicio, 'fecha_fin': fecha_fin}
            response = requests.get(f"{API_URL}/api/reservaciones_por_fecha", params=params)
            data = response.json()
            if data['success']:
                self.reservaciones_originales = formatear_reservaciones(data["data"])
                self.reservaciones_actuales = self.reservaciones_originales.copy()
                self.reservaciones_a_eliminar = []
                self.mostrar_reservaciones_en_tabla(self.reservaciones_actuales)
            else:
                print("  Error al obtener reservaciones:", data.get("message"))
        except Exception as e:
            print(f"   Error al cargar reservaciones por fecha: {e}")

    def mostrar_calendario_inicio(self):
        self.calendar_inicio.move(QtGui.QCursor.pos())
        self.calendar_inicio.show()

    def mostrar_calendario_fin(self):
        self.calendar_fin.move(QtGui.QCursor.pos())
        self.calendar_fin.show()

    def seleccionar_fecha_inicio(self, qdate):
        self.fecha_inicio_valor = qdate
        self.btn_fecha_inicio.setText(f"📅 {qdate.toString('dd-MM-yyyy')}")
        self.calendar_inicio.hide()

    def seleccionar_fecha_fin(self, qdate):
        self.fecha_fin_valor = qdate
        self.btn_fecha_fin.setText(f"📅 {qdate.toString('dd-MM-yyyy')}")
        self.calendar_fin.hide()

    def mostrar_reservaciones_en_tabla(self, lista):
        if not lista:
            QtWidgets.QMessageBox.information(None, "Sin datos", "No hay datos por el momento.")
        filas_visibles = max(len(lista), 30)
        self.tabla.setRowCount(filas_visibles)
        for i in range(filas_visibles):
            if i < len(lista):
                res = lista[i]
                self.tabla.setItem(i, 0, QtWidgets.QTableWidgetItem(self._wrap_text(res.get("Id_reservacion", ""))))
                self.tabla.setItem(i, 1, QtWidgets.QTableWidgetItem(self._wrap_text(res.get("Num_habitacion", ""))))
                self.tabla.setItem(i, 2, QtWidgets.QTableWidgetItem(self._wrap_text(res.get("Responsable", ""))))
                self.tabla.setItem(i, 3, QtWidgets.QTableWidgetItem(self._wrap_text(res.get("Tipo_habitacion", ""))))
                self.tabla.setItem(i, 4, QtWidgets.QTableWidgetItem(self._wrap_text(res.get("Nombre_grupo", ""))))
                self.tabla.setItem(i, 5, QtWidgets.QTableWidgetItem(self._wrap_text(res.get("Fecha_entrada", ""))))
                self.tabla.setItem(i, 6, QtWidgets.QTableWidgetItem(self._wrap_text(res.get("Fecha_salida", ""))))
                self.tabla.setItem(i, 7, QtWidgets.QTableWidgetItem(self._wrap_text(res.get("Costo_total", ""))))
            else:
                for j in range(8):
                    item_vacio = QtWidgets.QTableWidgetItem("")
                    item_vacio.setFlags(QtCore.Qt.ItemIsEnabled)
                    self.tabla.setItem(i, j, item_vacio)
        self.tabla.resizeRowsToContents()

    def modificar_reservacion(self):
        fila = self.tabla.currentRow()
        if fila < 0:
            QtWidgets.QMessageBox.warning(None, "Error", "Selecciona una reservación para modificar.")
            return
        item_id = self.tabla.item(fila, 0)
        if item_id is None or not item_id.text().strip():
            QtWidgets.QMessageBox.warning(None, "Error", "El ID de reservación está vacío o no es válido.")
            return
        try:
            id_reservacion = int(item_id.text())
        except ValueError:
            QtWidgets.QMessageBox.warning(None, "Error", "El ID seleccionado no es un número válido.")
            return
        self._btn_set_busy(self.btn_modificar, "Consultando...")
        QtWidgets.QApplication.processEvents()
        try:
            params = {'username': self.username, 'password': self.password}

            url_salida = f"{API_URL}/api/tiene_salida/{id_reservacion}"
            response_salida = requests.get(url_salida, params=params)
            data_salida = response_salida.json()
            if not data_salida['success']:
                raise Exception(data_salida['message'])
            if data_salida['tiene_salida']:
                QtWidgets.QMessageBox.information(None, "Reservación con salida",
                    "Esta reservación ya marcó salida.")
                return

            url = f"{API_URL}/api/reservacion_completa/{id_reservacion}"
            response = requests.get(url, params=params)
            data = response.json()
            if not data['success']:
                raise Exception(data['message'])
            reservacion = data['data']
            self._btn_set_normal(self.btn_modificar, "MODIFICAR")
            dialogo = FormularioModificacion(reservacion, self.username, self.password, parent=self)
            dialogo.exec_()
            if dialogo.result() == QtWidgets.QDialog.Accepted:
                for widget in QtWidgets.QApplication.topLevelWidgets():
                    if hasattr(widget, "ActualizarTablas"):
                        widget.ActualizarTablas()
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"No se pudo cargar la reservación:\n{e}")
        finally:
            self._btn_set_normal(self.btn_modificar, "MODIFICAR")

    def eliminar_reservacion(self, event=None):
        self._btn_flash(self.btn_eliminar)
        try:
            fila_seleccionada = self.tabla.currentRow()
            if fila_seleccionada < 0:
                QtWidgets.QMessageBox.warning(None, "Error", "Por favor selecciona una fila válida.")
                return
            item = self.tabla.item(fila_seleccionada, 0)
            if not item or item.text().strip() == "":
                QtWidgets.QMessageBox.warning(None, "Error", "Selecciona una fila válida con un ID de reservación.")
                return
            id_res = item.text().strip()
            if id_res in self.reservaciones_a_eliminar:
                QtWidgets.QMessageBox.information(None, "Información", f"La reservación {id_res} ya está marcada para eliminar.")
                return
            registro = next((r for r in self.reservaciones_actuales if str(r["Id_reservacion"]) == id_res), None)
            if registro:
                self.reservaciones_a_eliminar.append(id_res)
                self.historial_deshacer.append(registro)
                self.reservaciones_actuales = [r for r in self.reservaciones_actuales if str(r["Id_reservacion"]) != id_res]
                self.mostrar_reservaciones_en_tabla(self.reservaciones_actuales)
            else:
                QtWidgets.QMessageBox.warning(None, "Error", f"No se encontró la reservación con ID {id_res}.")
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"Error al marcar reservación para eliminar: {str(e)}")

    def deshacer_cambios(self, event=None):
        self._btn_flash(self.btn_deshacer)
        if not self.historial_deshacer:
            QtWidgets.QMessageBox.information(None, "Sin cambios", "No hay cambios pendientes por deshacer.")
            return
        ultimo = self.historial_deshacer.pop()
        id_ultimo = str(ultimo["Id_reservacion"])
        if id_ultimo in self.reservaciones_a_eliminar:
            self.reservaciones_a_eliminar.remove(id_ultimo)
        self.reservaciones_actuales.append(ultimo)
        self.reservaciones_actuales.sort(key=lambda r: int(r.get("Id_reservacion", 0)))
        self.mostrar_reservaciones_en_tabla(self.reservaciones_actuales)

    def guardar_cambios(self, event=None):
        try:
            if not self.reservaciones_a_eliminar:
                QtWidgets.QMessageBox.information(None, "Nada que eliminar", "No hay reservaciones marcadas para eliminar.")
                return
            ids_validos = [str(id_res).strip() for id_res in self.reservaciones_a_eliminar if id_res and str(id_res).strip()]
            if not ids_validos:
                QtWidgets.QMessageBox.warning(None, "Error", "No hay IDs válidos para eliminar.")
                return
            ids_texto = ", ".join(ids_validos)
            confirm = QtWidgets.QMessageBox.question(None, "Confirmar eliminación",
                f"¿Deseas eliminar las siguientes reservaciones?\n\nID(s): {ids_texto}\n\nEsta acción no se puede deshacer.",
                QtWidgets.QMessageBox.Ok | QtWidgets.QMessageBox.Cancel)
            if confirm != QtWidgets.QMessageBox.Ok:
                return

            self._btn_set_busy(self.btn_guardar, "Guardando...")
            self.loading_dialog = QtWidgets.QProgressDialog("Eliminando reservaciones...", None, 0, 0, self)
            self.loading_dialog.setWindowModality(QtCore.Qt.WindowModal)
            self.loading_dialog.show()
            QtWidgets.QApplication.processEvents()

            def eliminar():
                try:
                    response = requests.post(f"{API_URL}/api/eliminar_reservaciones_multiples",
                        json={"username": self.username, "password": self.password, "ids": ids_validos}, timeout=30)
                    if response.status_code == 200:
                        data = response.json()
                        success = data.get("success", False)
                        mensaje = data.get("message", "Sin mensaje")
                    else:
                        success = False
                        mensaje = response.json().get("message") or f"Error del servidor: {response.status_code}"
                    self.eliminacion_completada.emit(success, mensaje)
                except requests.exceptions.Timeout:
                    self.eliminacion_completada.emit(False, "Tiempo de espera agotado. Intenta de nuevo.")
                except requests.exceptions.ConnectionError:
                    self.eliminacion_completada.emit(False, "No se pudo contactar con el servidor.\nPor favor reinicie la aplicación.")
                except Exception as e:
                    self.eliminacion_completada.emit(False, f"Error inesperado: {str(e)}")

            self.eliminacion_completada.connect(self._mostrar_resultado_eliminacion)
            threading.Thread(target=eliminar, daemon=True).start()
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"Error al procesar eliminación: {str(e)}")

    def _mostrar_resultado_eliminacion(self, success, mensaje):
        try:
            if hasattr(self, 'loading_dialog'):
                self.loading_dialog.close()
            self._btn_set_normal(self.btn_guardar, "GUARDAR")
            self.eliminacion_completada.disconnect(self._mostrar_resultado_eliminacion)
            if success:
                eliminados = len(self.reservaciones_a_eliminar)
                self.reservaciones_a_eliminar.clear()
                self.historial_deshacer.clear()
                self.filtrar_por_fecha()
                try:
                    for widget in QtWidgets.QApplication.topLevelWidgets():
                        if hasattr(widget, "ActualizarTablas"):
                            widget.ActualizarTablas()
                except Exception as e:
                    print(f"Error al actualizar vistas: {e}")
                QtWidgets.QMessageBox.information(None, "Éxito", f"Se eliminaron {eliminados} reservación(es) correctamente.")
            else:
                QtWidgets.QMessageBox.critical(None, "Error", f"No se pudieron eliminar las reservaciones:\n\n{mensaje}")
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"Error al procesar resultado: {str(e)}")
