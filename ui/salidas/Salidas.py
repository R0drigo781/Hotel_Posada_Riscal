from PyQt5 import QtCore, QtGui, QtWidgets
from ui.salidas.logica import SalidasLogicaMixin
from ui.salidas.ui_paginas import SalidasUIPaginasMixin


class Salidas(SalidasLogicaMixin, SalidasUIPaginasMixin, QtWidgets.QWidget):

    def __init__(self):
        super().__init__()
        self.username = None
        self.password = None

        self.resize(1064, 861)
        self.gridLayout = QtWidgets.QGridLayout(self)
        self.gridLayout.setContentsMargins(2, 0, 0, 2)
        self.gridLayout.setObjectName("gridLayout")

        self.widget = QtWidgets.QWidget(self)
        self.widget.setStyleSheet("background-color: rgb(85, 255, 255);\n\n")
        self.widget.setObjectName("widget")

        self.horizontalLayout = QtWidgets.QHBoxLayout(self.widget)
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout.setSpacing(0)
        self.horizontalLayout.setObjectName("horizontalLayout")

        self.widget_3 = QtWidgets.QWidget(self.widget)
        self.widget_3.setStyleSheet("background-color: white;")
        self.widget_3.setObjectName("widget_3")

        self.verticalLayout_2 = QtWidgets.QVBoxLayout(self.widget_3)
        self.verticalLayout_2.setContentsMargins(0, 0, 0, -1)
        self.verticalLayout_2.setSpacing(0)
        self.verticalLayout_2.setObjectName("verticalLayout_2")

        # Barra de navegación
        self._build_nav_bar()
        self.verticalLayout_2.addWidget(self.widget_4)

        # Área de contenido
        self.widget_5 = QtWidgets.QWidget(self.widget_3)
        self.widget_5.setStyleSheet("background-color: rgb(255, 255, 255);")
        self.widget_5.setObjectName("widget_5")
        self.verticalLayout_6 = QtWidgets.QVBoxLayout(self.widget_5)
        self.verticalLayout_6.setContentsMargins(0, 0, 0, 11)
        self.verticalLayout_6.setSpacing(0)
        self.verticalLayout_6.setObjectName("verticalLayout_6")

        self.label_8 = QtWidgets.QLabel(self.widget_5)
        self.label_8.setMinimumSize(QtCore.QSize(0, 40))
        self.label_8.setFont(QtGui.QFont("Roboto", 11, QtGui.QFont.Bold))
        self.label_8.setStyleSheet("background-color: rgb(255, 255, 255); border:3px solid black; border-right-color:0px rgb(255, 255, 255); border-left-color: 0px rgb(255, 255, 255);")
        self.label_8.setAlignment(QtCore.Qt.AlignCenter)
        self.label_8.setObjectName("label_8")
        self.verticalLayout_6.addWidget(self.label_8)

        self.stackedWidget = QtWidgets.QStackedWidget(self.widget_5)
        self.stackedWidget.setObjectName("stackedWidget")

        page_2 = self._crear_pagina_hab_ocupadas()
        self.Salidas_pag = self._crear_pagina_salidas_form()
        page = self._crear_pagina_historial()

        self.stackedWidget.addWidget(page_2)
        self.stackedWidget.addWidget(self.Salidas_pag)
        self.stackedWidget.addWidget(page)

        self.verticalLayout_6.addWidget(self.stackedWidget)
        self.verticalLayout_2.addWidget(self.widget_5)
        self.horizontalLayout.addWidget(self.widget_3)
        self.gridLayout.addWidget(self.widget, 0, 0, 1, 1)

        self.retranslateUi()
        self.stackedWidget.setCurrentIndex(0)
        self._setup_connections()

    def _setup_connections(self):
        self.fecha_fina = ''
        self.fecha_inic = ''

        self.tabla_salidas_dia.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Interactive)

        self.lineEdit.setPlaceholderText("Escribe el nombre de un responsable y presiona enter")
        self.buscar_salidas_dia.setPlaceholderText("Buscar por nombre de representante")

        self.tabla_historial_salidas.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Interactive)
        self.tabla_historial_salidas.verticalHeader().setVisible(False)

        self.inicializar_tabla_historial_salidas()

        self.btn_habitaciones_ocu.mousePressEvent = self.mousePressed_HO
        self.btn_salidas.mousePressEvent = self.mousePressed_Salid
        self.btn_salidad_dia.mousePressEvent = self.mousePressed_SD
        self._set_active_nav(self.btn_habitaciones_ocu)
        self.btn_fecha_inicial.mousePressEvent = self.MostarCalendarioFechaI
        self.btn_fecha_final.mousePressEvent = self.MostarCalendarioFechaF
        self.btn_buscar.mousePressEvent = self.Busqueda
        self.btn_borrar_fechas.mousePressEvent = self.BorrarFechas
        self.lineEdit.returnPressed.connect(self.BuscarHuesped)

    def showEvent(self, event):
        super().showEvent(event)
        QtCore.QTimer.singleShot(0, self._ajustar_columnas_salidas_dia)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._ajustar_columnas_salidas_dia()

    def _ajustar_columnas_salidas_dia(self):
        # ID=0.5, Habitación=1, Responsable=1.5, resto=1 c/u → suma=9 (igual al original)
        total = self.tabla_salidas_dia.viewport().width()
        if total < 50:
            return
        units = [0.5, 1.0, 1.5, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
        for i, u in enumerate(units):
            self.tabla_salidas_dia.setColumnWidth(i, max(10, int(total * u / 9)))

    def _ajustar_columnas_historial_salidas(self):
        # ID=0.5, Habitación=1, Responsable=1.5, resto=1 c/u → suma=9 (igual al original)
        total = self.tabla_historial_salidas.viewport().width()
        if total < 50:
            return
        units = [0.5, 1.0, 1.5, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
        for i, u in enumerate(units):
            self.tabla_historial_salidas.setColumnWidth(i, max(10, int(total * u / 9)))

    def retranslateUi(self):
        self.label_2.setText("SALIDAS DEL DIA")
        self.label_3.setText("SALIDAS")
        self.label_4.setText("HISTORIAL SALIDAS")
        self.label_8.setText("SALIDAS DEL DIA")
        self.tabla_salidas_dia.setHorizontalHeaderLabels(
            ["ID", "Habitación", "Reponsable", "Grupo", "Tipo_habitación", "Costo", "Toallas", "Fecha_entrada", "Fecha_salida"]
        )
        self.tabla_historial_salidas.setHorizontalHeaderLabels(
            ["ID", "Habitación", "Responsable", "Llaves", "Toallas", "Controles", "Observaciones", "Cobro adicional", "Fecha de salida"]
        )
