from utils import conexion as requests
from utils.utils import API_URL
from utils.hilos_qt import en_segundo_plano
from utils.fechas import para_mostrar
from utils.texto import ajustar_texto
import traceback
from PyQt5 import QtWidgets

from ui.comun import FiltroFechasMixin, marcar_boton_activo


class SalidasLogicaMixin(FiltroFechasMixin):
    """Lógica de Salidas. Los filtros por fecha del historial (fecha
    inicial/final, Borrar fechas) vienen de FiltroFechasMixin."""

    def _wrap_text(self, texto, ancho=15):
        return ajustar_texto(texto, ancho)

    def inicializar_tabla_historial_salidas(self):
        headers = ['ID', 'Habitación', 'Responsable', 'Llaves', 'Toallas', 'Controles', 'Observaciones', 'Cobro adicional', 'Fecha de salida']
        self.tabla_historial_salidas.setColumnCount(len(headers))
        self.tabla_historial_salidas.setHorizontalHeaderLabels(headers)
        self.tabla_historial_salidas.setWordWrap(True)
        self.tabla_historial_salidas.verticalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeToContents)
        self.tabla_historial_salidas.setRowCount(0)
        self.tabla_historial_salidas.setRowCount(50)

    def LlenarTablaSalidasDia(self, consulta):
        consulta = consulta or []
        # Antes la tabla quedaba fija en 50 filas y lo demás se perdía sin aviso.
        self.tabla_salidas_dia.setRowCount(0)
        self.tabla_salidas_dia.setRowCount(max(50, len(consulta)))
        for row, habitacion in enumerate(consulta):
            self.tabla_salidas_dia.setItem(row, 0, QtWidgets.QTableWidgetItem(self._wrap_text(habitacion.get('id_reservacion', ''))))
            self.tabla_salidas_dia.setItem(row, 1, QtWidgets.QTableWidgetItem(self._wrap_text(habitacion['no_habitacion'])))
            self.tabla_salidas_dia.setItem(row, 2, QtWidgets.QTableWidgetItem(self._wrap_text(habitacion['responsable'], ancho=25)))
            grupo = habitacion['grupo'] if habitacion['grupo'] else 'Sin grupo asignado'
            self.tabla_salidas_dia.setItem(row, 3, QtWidgets.QTableWidgetItem(self._wrap_text(grupo)))
            self.tabla_salidas_dia.setItem(row, 4, QtWidgets.QTableWidgetItem(self._wrap_text(habitacion['Tipo_habitacion'])))
            self.tabla_salidas_dia.setItem(row, 5, QtWidgets.QTableWidgetItem(self._wrap_text(habitacion['costo'])))
            self.tabla_salidas_dia.setItem(row, 6, QtWidgets.QTableWidgetItem(self._wrap_text(habitacion['toallas'])))
            # Antes, una fecha vacía o en otro formato cortaba el llenado de la tabla.
            self.tabla_salidas_dia.setItem(row, 7, QtWidgets.QTableWidgetItem(para_mostrar(habitacion['Fecha_entrada'])))
            self.tabla_salidas_dia.setItem(row, 8, QtWidgets.QTableWidgetItem(para_mostrar(habitacion['Fecha_salida'])))
        self.tabla_salidas_dia.resizeRowsToContents()

    def LlenarTablaHistorialSalidas(self, consulta):
        if not consulta:
            self.tabla_historial_salidas.setRowCount(0)
            self.tabla_historial_salidas.setRowCount(50)
            QtWidgets.QMessageBox.information(None, "Sin resultados", "No hay resultados para el rango seleccionado.")
            return

        self.tabla_historial_salidas.setRowCount(0)
        self.tabla_historial_salidas.setRowCount(max(50, len(consulta)))

        tiene_id = bool(consulta) and ('ID' in consulta[0] or 'Id_reservacion' in consulta[0])

        for row, salidas in enumerate(consulta):
            if tiene_id:
                id_value = salidas.get('ID') or salidas.get('Id_reservacion', str(row + 1))
                self.tabla_historial_salidas.setItem(row, 0, QtWidgets.QTableWidgetItem(self._wrap_text(id_value)))
            else:
                self.tabla_historial_salidas.setItem(row, 0, QtWidgets.QTableWidgetItem(str(row + 1)))

            self.tabla_historial_salidas.setItem(row, 1, QtWidgets.QTableWidgetItem(self._wrap_text(salidas['Num_habitacion'])))
            self.tabla_historial_salidas.setItem(row, 2, QtWidgets.QTableWidgetItem(self._wrap_text(salidas['Responsable'], ancho=25)))
            entrego_llaves = '✅' if salidas['Llaves'] else ''
            self.tabla_historial_salidas.setItem(row, 3, QtWidgets.QTableWidgetItem(entrego_llaves))
            self.tabla_historial_salidas.setItem(row, 4, QtWidgets.QTableWidgetItem(self._wrap_text(salidas['Toallas'])))
            self.tabla_historial_salidas.setItem(row, 5, QtWidgets.QTableWidgetItem(self._wrap_text(salidas['Controles'])))
            self.tabla_historial_salidas.setItem(row, 6, QtWidgets.QTableWidgetItem(self._wrap_text(salidas['Observaciones'])))
            self.tabla_historial_salidas.setItem(row, 7, QtWidgets.QTableWidgetItem(self._wrap_text(salidas['cobro_adi'])))
            self.tabla_historial_salidas.setItem(row, 8, QtWidgets.QTableWidgetItem(para_mostrar(salidas['Fecha'])))

        self.tabla_historial_salidas.resizeRowsToContents()

    def ActualizarTablasMenuSalidas(self):
        # La descarga va en segundo plano y la tabla se llena en el hilo
        # principal (Qt no permite tocar la interfaz desde otro hilo).
        en_segundo_plano(self._descargar_hab_ocupadas, self._mostrar_hab_ocupadas)

    def _descargar_hab_ocupadas(self):
        return requests.get(f"{API_URL}/api/HabtOcupadas").json()

    def _mostrar_hab_ocupadas(self, data):
        if isinstance(data, Exception) or not data.get('success'):
            QtWidgets.QMessageBox.critical(None, "Error", "Algo ocurrio con la sesion :/")
            return
        self.LlenarTablaSalidasDia(consulta=data.get('result'))

    def BorrarContenidoFormularioSalidas(self):
        self.NoHabitacion.setValue(0)
        self.Toallas_entregadas.setValue(0)
        self.controles_entre.setValue(0)
        self.llaves.setChecked(False)
        self.observaciones.setText("")

    def actualizar_tabla_HistorialSalidas(self, fecha_inicio=None, fecha_fin=None):
        if fecha_inicio and fecha_fin:
            params = {'fecha_inicio': fecha_inicio, 'fecha_fin': fecha_fin}
            response = requests.get(f"{API_URL}/api/HistorialSalidas", params=params)
        else:
            response = requests.get(f"{API_URL}/api/HistorialSalidas")
        data = response.json()
        if data['success']:
            self.LlenarTablaHistorialSalidas(consulta=data.get('result'))
            self.tabla_historial_salidas.resizeRowsToContents()
        else:
            QtWidgets.QMessageBox.critical(None, "Error", "Algo ocurrio con la sesion :/")

    def actualizar_tabla_hab_ocupadas(self):
        self._mostrar_hab_ocupadas(self._descargar_hab_ocupadas())

    def BuscarHuesped(self):
        nom_responsable = self.lineEdit.text()
        try:
            datos = {'Fecha_i': "", 'Fecha_f': "", 'nom_responsable': nom_responsable, 'campo_fecha': "", 'vista': 'salidas_dia_info'}
            response = requests.post(f"{API_URL}/api/RealizarBusqueda", json=datos)
            data = response.json()
            if data['success']:
                self.LlenarTablaSalidasDia(consulta=data.get('resultado'))
            else:
                QtWidgets.QMessageBox.critical(None, "Error", "Algo ocurrio con la sesion :/")
        except Exception as e:
            traceback.print_exc()
            QtWidgets.QMessageBox.critical(None, "Error", f"Error:{str(e)}")

    def Busqueda(self, event):
        try:
            nom_responsable = self.buscar_salidas_dia.text().strip()
            if self.fecha_fina != '' and self.fecha_inic != '':
                fecha_inicial = self.fecha_inic.toString("yyyy-MM-dd")
                fecha_final = self.fecha_fina.toString("yyyy-MM-dd")
            else:
                if nom_responsable == '':
                    QtWidgets.QMessageBox.information(
                        None, "Filtro requerido",
                        "Por favor seleccione un rango de fechas para poder hacer la búsqueda.")
                    return
                fecha_inicial = ""
                fecha_final = ""
            _style_normal = (
                'QPushButton#btn_buscar { background-color: #0078D7; color: white; '
                'border: 2px solid #005A9E; border-radius: 10px; font: 10pt "Verdana"; font-weight: bold; }'
                'QPushButton#btn_buscar:hover { background-color: #005A9E; border-color: #003B6F; }'
                'QPushButton#btn_buscar:pressed { background-color: #003B6F; border-color: #001F3F; }'
            )
            _style_busy = (
                'QPushButton#btn_buscar { background-color: #cccccc; color: #666666; '
                'border: 2px solid #aaaaaa; border-radius: 10px; font: 10pt "Verdana"; font-weight: bold; }'
            )
            self.btn_buscar.setEnabled(False)
            self.btn_buscar.setText("Buscando...")
            self.btn_buscar.setStyleSheet(_style_busy)
            QtWidgets.QApplication.processEvents()
            try:
                datos = {'Fecha_i': fecha_inicial, 'Fecha_f': fecha_final, 'nom_responsable': nom_responsable, 'campo_fecha': 'Fecha', 'vista': 'Historial_Salidas'}
                response = requests.post(f"{API_URL}/api/RealizarBusqueda", json=datos)
                respuesta = response.json()
                self.LlenarTablaHistorialSalidas(consulta=respuesta.get('resultado'))
            finally:
                self.btn_buscar.setEnabled(True)
                self.btn_buscar.setText("Buscar")
                self.btn_buscar.setStyleSheet(_style_normal)
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"Error:{str(e)}")

    def _set_active_nav(self, active_btn):
        marcar_boton_activo([self.btn_habitaciones_ocu, self.btn_salidas, self.btn_salidad_dia], active_btn)

    def mousePressed_HO(self, event):
        self.stackedWidget.setCurrentIndex(0)
        self.label_8.setText("SALIDAS DEL DIA")
        self._set_active_nav(self.btn_habitaciones_ocu)
        self._ajustar_columnas_salidas_dia()

    def mousePressed_Salid(self, event):
        self.stackedWidget.setCurrentIndex(1)
        self.label_8.setText("SALIDAS")
        self._set_active_nav(self.btn_salidas)

    def mousePressed_SD(self, event):
        self.stackedWidget.setCurrentIndex(2)
        self.label_8.setText("HISTORIAL DE SALIDAS")
        self._set_active_nav(self.btn_salidad_dia)
        self._ajustar_columnas_historial_salidas()

    def set_credentials(self, username, password):
        self.username = username
        self.password = password
        print(" Credenciales establecidas. Esperando acción del usuario para cargar reservaciones.")
