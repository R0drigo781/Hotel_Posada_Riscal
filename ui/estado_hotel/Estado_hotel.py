from PyQt5 import QtCore, QtGui, QtWidgets
from utils.utils import API_URL
from utils.utils import get_image_path
from utils import conexion
from ui.estado_hotel.ui_paginas import EstadoHotelUIPaginasMixin
from ui.estado_hotel.logica import EstadoHotelLogicaMixin
from dialogos.DialogoMensaje import DialogoMensaje
from ui.comun import cerrar_calendario, crear_calendario, marcar_boton_activo


class Estado_hotel(EstadoHotelLogicaMixin, EstadoHotelUIPaginasMixin, QtWidgets.QWidget):

    def __init__(self):
        super().__init__()
        self.cache = {
            "estado_hotel": None,
            "entradas_dia": None,
            "salidas_dia": None,
            "estado_habitaciones": None,
            "grupos": None,
        }
        self.setObjectName("Estado_hot")
        self.resize(998, 752)
        self.username = None
        self.password = None
        self.vistas_recibidas = set()

        self.gridLayout = QtWidgets.QGridLayout(self)
        self.gridLayout.setContentsMargins(2, 0, 0, 2)

        self.widget = QtWidgets.QWidget()
        self.widget.setStyleSheet("background-color: rgb(85, 255, 255);")
        self.horizontalLayout = QtWidgets.QHBoxLayout(self.widget)
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)

        self.widget_3 = QtWidgets.QWidget()
        self.widget_3.setStyleSheet("background-color: white;")
        self.verticalLayout_2 = QtWidgets.QVBoxLayout(self.widget_3)

        # Barra de navegación
        self.widget_4 = QtWidgets.QWidget()
        self.widget_4.setMaximumSize(QtCore.QSize(16777215, 500))
        self.widget_4.setStyleSheet("background-color: rgb(178, 210, 201);")
        self.horizontalLayout_3 = QtWidgets.QHBoxLayout(self.widget_4)

        self.btn_estado_hotel = self.crear_boton_con_icono("ESTADO DEL HOTEL", get_image_path("ocupadas.png"), "btn_estado_hotel")
        self.btn_reporte = self.crear_boton_con_icono("REPORTE DIARIO", get_image_path("salidas.png"), "btn_reporte")
        self.btn_estado_habita = self.crear_boton_con_icono("ESTADO DE HABITACIÓN", get_image_path("salidas del dia.png"), "btn_estado_habita")
        self.btn_info_grupo = self.crear_boton_con_icono("INFORMACIÓN DE GRUPOS", get_image_path("grupo.png"), "btn_info_grupo")

        self.horizontalLayout_3.addWidget(self.btn_estado_hotel)
        self.horizontalLayout_3.addWidget(self.btn_reporte)
        self.horizontalLayout_3.addWidget(self.btn_estado_habita)
        self.horizontalLayout_3.addWidget(self.btn_info_grupo)
        self.verticalLayout_2.addWidget(self.widget_4)

        # Área de contenido
        self.widget_5 = QtWidgets.QWidget()
        self.verticalLayout_6 = QtWidgets.QVBoxLayout(self.widget_5)

        self.label_8 = QtWidgets.QLabel("<html><head/><body><p>HISTORIAL DE SALIDAS</p></body></html>")
        self.label_8.setAlignment(QtCore.Qt.AlignCenter)
        self.label_8.setMinimumHeight(40)
        self.label_8.setFont(QtGui.QFont("MS Shell Dlg 2", 14, QtGui.QFont.Bold))
        self.label_8.setStyleSheet("background-color: white; border:2px solid black;")
        self.verticalLayout_6.addWidget(self.label_8)

        self.stackedWidget = QtWidgets.QStackedWidget()
        self.Hab_ocu_pag = self.crear_pagina_tabla("tabla_hab_ocup", 9)
        self.tabla_hab_ocup.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Interactive)
        self.Salidas_pag = self.crear_pagina_entradas_salidas()
        self.Estado_hab = self.crear_pagina_estado_doble_tabla()
        self.pagina_info_grupo = self.crear_pagina_info_grupo()

        self.stackedWidget.addWidget(self.Hab_ocu_pag)
        self.stackedWidget.addWidget(self.Salidas_pag)
        self.stackedWidget.addWidget(self.Estado_hab)
        self.stackedWidget.addWidget(self.pagina_info_grupo)

        self.verticalLayout_6.addWidget(self.stackedWidget)
        self.verticalLayout_2.addWidget(self.widget_5)
        self.horizontalLayout.addWidget(self.widget_3)
        self.gridLayout.addWidget(self.widget)

        self.stackedWidget.setCurrentIndex(0)
        self.asignar_encabezados()

        self.btn_estado_hotel.mousePressEvent = self.mousePressedEHo
        self.btn_reporte.mousePressEvent = self.mousePressedRep
        self.btn_estado_habita.mousePressEvent = self.mousePressedHa
        self.btn_info_grupo.mousePressEvent = self.mousePressedGrupoInfo
        self._set_active_nav(self.btn_estado_hotel)

    def _set_active_nav(self, active_btn):
        marcar_boton_activo([self.btn_estado_hotel, self.btn_reporte,
                             self.btn_estado_habita, self.btn_info_grupo], active_btn)

    def set_credentials(self, username, password):
        self.username = username
        self.password = password
        self._fecha_reporte = None
        self.stackedWidget.setCurrentIndex(0)
        self.label_8.setText("ESTADO DEL HOTEL")
        self._set_active_nav(self.btn_estado_hotel)

    def mostrar_mensaje(self, tipo, texto, titulo=""):
        dlg = DialogoMensaje(tipo, texto, titulo, parent=self)
        dlg.exec_()

    def showEvent(self, event):
        super().showEvent(event)
        QtCore.QTimer.singleShot(0, self._ajustar_columnas_estado_hotel)
        QtCore.QTimer.singleShot(0, self._ajustar_columnas_reporte)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._ajustar_columnas_estado_hotel()
        self._ajustar_columnas_reporte()

    def _ajustar_columnas_estado_hotel(self):
        total = self.tabla_hab_ocup.viewport().width()
        if total < 50:
            return
        units = [0.5, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.5, 1.0]
        for i, u in enumerate(units):
            self.tabla_hab_ocup.setColumnWidth(i, max(10, int(total * u / 9)))

    def _ajustar_columnas_reporte(self):
        # ID=0.5, Habitación=0.8, Responsable=1.7, Costo=0.5, Fecha=1, Noches=0.5, Grupo=1, Observaciones=2
        units = [0.5, 0.8, 1.7, 0.5, 1.0, 0.5, 1.0, 2.0]
        total_units = sum(units)
        for tabla in (self.tabla_entra_dia, self.tabla_salid_dia):
            total = tabla.viewport().width()
            if total < 50:
                continue
            anchos = [max(10, int(total * u / total_units)) for u in units[:-1]]
            anchos.append(max(10, total - sum(anchos)))
            for i, w in enumerate(anchos):
                tabla.setColumnWidth(i, w)


    def mousePressedEHo(self, event):
        self.stackedWidget.setCurrentIndex(0)
        self.label_8.setText("ESTADO DEL HOTEL")
        self._set_active_nav(self.btn_estado_hotel)
        columnas = ["Id_reservacion", "Num_habitacion", "Nombre_grupo", "Responsable", "Costo_total", "Fecha_entrada", "Fecha_salida", "Observaciones", "Estado"]
        tabla = self.findChild(QtWidgets.QTableWidget, "tabla_hab_ocup")
        self.obtener_datos_backend(f"{API_URL}/api/estado_hotel", tabla, columnas, self.cache["estado_hotel"])
        self._ajustar_columnas_estado_hotel()

    def mousePressedRep(self, event):
        self.stackedWidget.setCurrentIndex(1)
        self.label_8.setText("ENTRADAS DEL DIA")
        self._set_active_nav(self.btn_reporte)
        if not getattr(self, '_fecha_reporte', None):
            self._fecha_reporte = QtCore.QDate.currentDate()
        self.line_fecha_reporte.setText(self._fecha_reporte.toString("dd/MM/yyyy"))
        cols_entrada = ["Id_reservacion", "Num_habitacion", "Responsable", "Costo", "Fecha_salida", "Cantidad_noches", "Grupo", "Observaciones"]
        cols_salida  = ["Id_reservacion", "Num_habitacion", "Responsable", "Costo", "Fecha_entrada", "Cantidad_noches", "Grupo", "Observaciones"]
        self.obtener_datos_backend(
            f"{API_URL}/api/entradas_dia",
            self.tabla_entra_dia, cols_entrada, self.cache["entradas_dia"]
        )
        self.obtener_datos_backend(
            f"{API_URL}/api/salidas_dia",
            self.tabla_salid_dia, cols_salida, self.cache["salidas_dia"]
        )
        self._ajustar_columnas_reporte()

    def _abrir_cal_reporte(self):
        cerrar_calendario(getattr(self, '_cal_reporte', None))
        nuevo = crear_calendario(self._sel_fecha_reporte, emergente=True,
                                 fecha=getattr(self, '_fecha_reporte', QtCore.QDate.currentDate()))
        nuevo.move(self.btn_cal_reporte.mapToGlobal(QtCore.QPoint(0, self.btn_cal_reporte.height())))
        nuevo.show()
        self._cal_reporte = nuevo

    def _sel_fecha_reporte(self, fecha):
        self._fecha_reporte = fecha
        self.line_fecha_reporte.setText(fecha.toString("dd/MM/yyyy"))
        cal = getattr(self, '_cal_reporte', None)
        self._cal_reporte = None
        if cal is not None:
            cal.hide()
            cal.deleteLater()

    def _cargar_reporte_dia(self):
        fecha = getattr(self, '_fecha_reporte', QtCore.QDate.currentDate()).toString("yyyy-MM-dd")
        cols_entrada = ["Id_reservacion", "Num_habitacion", "Responsable", "Costo", "Fecha_salida", "Cantidad_noches", "Grupo", "Observaciones"]
        cols_salida  = ["Id_reservacion", "Num_habitacion", "Responsable", "Costo", "Fecha_entrada", "Cantidad_noches", "Grupo", "Observaciones"]
        self.btn_cargar_reporte.setEnabled(False)
        self.btn_cargar_reporte.setText("Cargando...")
        QtWidgets.QApplication.processEvents()
        try:
            params = {'username': self.username, 'password': self.password, 'fecha': fecha}
            r_e = conexion.get(f"{API_URL}/api/entradas_dia", params=params, timeout=8)
            r_s = conexion.get(f"{API_URL}/api/salidas_dia",  params=params, timeout=8)
            d_e = r_e.json()
            d_s = r_s.json()
            if d_e.get('success'):
                self.cache["entradas_dia"] = d_e['data']
            if d_s.get('success'):
                self.cache["salidas_dia"] = d_s['data']
            self.obtener_datos_backend("", self.tabla_entra_dia, cols_entrada, self.cache["entradas_dia"])
            self.obtener_datos_backend("", self.tabla_salid_dia, cols_salida, self.cache["salidas_dia"])
            self._ajustar_columnas_reporte()
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error de conexión", str(e))
        finally:
            self.btn_cargar_reporte.setEnabled(True)
            self.btn_cargar_reporte.setText("Cargar")

    def mousePressedHa(self, event):
        self.stackedWidget.setCurrentIndex(2)
        self.label_8.setText("ESTADO DE HABITACIONES")
        self._set_active_nav(self.btn_estado_habita)

    def mousePressedGrupoInfo(self, event):
        self.stackedWidget.setCurrentWidget(self.pagina_info_grupo)
        self.label_8.setText("INFORMACIÓN DE GRUPOS")
        self._set_active_nav(self.btn_info_grupo)
        columnas = ["Tipo de habitación", "Cantidad", "Costo por tipo", "Subtotal", "Números de habitación"]
        self.tabla_info_grupo.setColumnCount(len(columnas))
        self.tabla_info_grupo.setHorizontalHeaderLabels(columnas)
        self._actualizar_completador_grupos()

    def _actualizar_completador_grupos(self):
        if self.cache.get("grupos"):
            self._aplicar_completador_grupos([g['Nombre_grupo'] for g in self.cache["grupos"]])
            return
        try:
            params = {'username': self.username, 'password': self.password}
            resp = conexion.get(f"{API_URL}/api/GruposReg", params=params, timeout=8)
            data = resp.json()
            if data.get('success'):
                self.cache["grupos"] = data.get('result', [])
                self._aplicar_completador_grupos([g['Nombre_grupo'] for g in self.cache["grupos"]])
        except Exception as e:
            print(f"[grupos] Error cargando nombres: {e}")

    def _aplicar_completador_grupos(self, nombres):
        texto_actual = self.combo_grupo.currentText()
        self.combo_grupo.blockSignals(True)
        self.combo_grupo.clear()
        self.combo_grupo.addItems(nombres)
        self.combo_grupo.setCurrentText(texto_actual)
        self.combo_grupo.blockSignals(False)
        completer = QtWidgets.QCompleter(nombres, self.combo_grupo)
        completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
        completer.setFilterMode(QtCore.Qt.MatchContains)
        self.combo_grupo.setCompleter(completer)
