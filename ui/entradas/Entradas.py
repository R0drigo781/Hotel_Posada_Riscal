from PyQt5 import QtCore, QtGui, QtWidgets
from ui.entradas.formulario import EntradasFormularioMixin
from ui.entradas.tablas import EntradasTablasMixin
from ui.entradas.calendario import EntradasCalendarioMixin
from ui.entradas.ui_paginas import EntradasUIPaginasMixin


class Entradas(EntradasFormularioMixin, EntradasTablasMixin, EntradasCalendarioMixin, EntradasUIPaginasMixin, QtWidgets.QWidget):

    def __init__(self):
        super().__init__()
        self.username = None
        self.password = None

        # Estado para control de mensajes duplicados
        self._ultima_error_msg = ""
        self._ultima_error_ts = 0.0
        self._mostrando_error = False

        self.resize(1001, 795)

        # Layout raíz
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
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_2.setSpacing(0)
        self.verticalLayout_2.setObjectName("verticalLayout_2")

        # Barra de navegación (4 botones)
        self._build_nav_bar()
        self.verticalLayout_2.addWidget(self.widget_4)

        # Área de contenido
        self.widget_5 = QtWidgets.QWidget(self.widget_3)
        self.widget_5.setObjectName("widget_5")
        self.verticalLayout_6 = QtWidgets.QVBoxLayout(self.widget_5)
        self.verticalLayout_6.setContentsMargins(0, 0, 0, 0)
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
        self.stackedWidget.setSizePolicy(QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Ignored))
        self.stackedWidget.setObjectName("stackedWidget")

        # Páginas
        self.Page_Hab_Disp = self._crear_pagina_hab_disp()
        self.Page_Registro = self._crear_pagina_registro()
        self.Page_Hist_Reg = self._crear_pagina_historial()
        self.Page_grupos = self._crear_pagina_grupos()

        self.stackedWidget.addWidget(self.Page_Hab_Disp)
        self.stackedWidget.addWidget(self.Page_Registro)
        self.stackedWidget.addWidget(self.Page_Hist_Reg)
        self.stackedWidget.addWidget(self.Page_grupos)

        self.verticalLayout_6.addWidget(self.stackedWidget)
        self.verticalLayout_2.addWidget(self.widget_5)
        self.horizontalLayout.addWidget(self.widget_3)
        self.gridLayout.addWidget(self.widget, 0, 0, 1, 1)

        self.retranslateUi()
        self.modifcaciones()
        self.stackedWidget.setCurrentIndex(0)

    def retranslateUi(self):
        self.label_2.setText("HABITACIONES DISPONIBLES")
        self.label_3.setText("REGISTRO")
        self.label_4.setText("HISTORIAL DE REGISTRO")
        self.label_11.setText("REGISTRAR GRUPO")
        self.label_8.setText("HABITACIONES DISPONIBLES")

        for i, txt in enumerate(["No. Habitación", "Tipo de habitación", "Costo"]):
            item = self.tabla_habitaciones_disponi.horizontalHeaderItem(i)
            if item:
                item.setText(txt)

        self.label_direccion.setText("Direccion:")
        self.label.setText(" Hotel Posada el Riscal")
        self.label_9.setText("Paseo del Riscal S/N. Colonia Vicente Guerrero,\nZihuatanejo de Azueta")
        self.label_nombrehotel.setText("<html><head/><body><p><span style=\" font-weight:600;\">Nombre De Hotel: </span></p></body></html>")
        self.label_nombrehotel_2.setText("Nombre del huesped:")
        self.label_nombrehotel_3.setText("<html><head/><body><p><span style=\" font-weight:600;\">E-mail:</span></p></body></html>")
        self.btn_fecha_salida.setText("....")
        self.label_fechaent.setText("Fecha De Entrada:")
        self.label_Nohab.setText("No. Habitacion:")
        self.label_noninos_2.setText("No. Niños:")
        self.label_fechasal.setText("Fecha De Salida:")
        self.btn_fecha_entrada.setText("....")
        self.label_matricula_2.setText("Matricula del carro:")
        self.label_toallas_3.setText("Grupo:")
        self.label_toallas_2.setText("Toallas:")
        self.label_telf_2.setText("Teléfono:")
        self.label_noadultos_2.setText("No. Adultos:")
        self.line_cobro.setPlaceholderText("$0.00")
        self.label_cobro.setText("Cobro:")
        self.label_monto_pago.setText("Monto de pago:")
        self.label_num_noches.setText("Noches:")
        self.label_Observ.setText("<html><head/><body><p><span style=\" font-weight:600;\">Observaciones:</span></p></body></html>")
        self.finalizar.setText("FINALIZAR")
        self.buscar_reg.setPlaceholderText("Buscar por nombre de representante")
        self.buscar_grupo_hist.setPlaceholderText("Buscar por grupo")
        self.btn_fecha_inicial.setText("Fecha inicial")
        self.btn_fecha_final.setText("Fecha final")
        self.btn_buscar.setText("Buscar")
        self.btn_borrar_fechas.setText("Borrar fechas")

        for i, txt in enumerate(["ID", "Habitación", "Nombre del representante", "Grupo", "Tipo de habitación", "Costo", "Monto de pago", "Fecha de entrada", "Fecha de salida"]):
            item = self.tabla_historial_registro.horizontalHeaderItem(i)
            if item:
                item.setText(txt)

        self.label_14.setText(" Hotel Posada el Riscal")
        self.label_13.setText("Nombre del hotel: ")
        self.label_17.setText("Responsable:")
        self.label_15.setText("Dirección")
        self.label_16.setText("Paseo del Riscal S/N. Colonia Vicente Guerrero,\nZihuatanejo de Azueta")
        self.label_18.setText("Nombre del grupo:")
        self.btn_reg_grupo.setText("FINALIZAR")
        self.label_19.setText("GRUPOS REGISTRADOS")
        self.LineEdit_BuscarNombreGrupo.setPlaceholderText("Nombre del grupo")
        self.LineEdit_BuscarResponsable.setPlaceholderText("Responsable")

        for i, txt in enumerate(["ID", "Nombre del grupo", "Responsable"]):
            item = self.tabla_grupos.horizontalHeaderItem(i)
            if item:
                item.setText(txt)

    def modifcaciones(self):
        self.fecha_fina = ''
        self.fecha_inic = ''
        self.fechaEntrada = ''
        self.fechaSalida = ''
        self.anterior = 0
        self.monto_cobro = 0
        self.costo_hab = 0
        self.max_huespedes = 0

        self.No_adultos.wheelEvent = lambda event: event.ignore()
        self.monto_pago.wheelEvent = lambda event: event.ignore()
        self.Toallas.wheelEvent = lambda event: event.ignore()
        self.no_habita.wheelEvent = lambda event: event.ignore()
        self.num_noches.wheelEvent = lambda event: event.ignore()
        self.No_ninios.wheelEvent = lambda event: event.ignore()

        self.tabla_habitaciones_disponi.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        header_g = self.tabla_grupos.horizontalHeader()
        header_g.setSectionResizeMode(0, QtWidgets.QHeaderView.Interactive)
        header_g.setSectionResizeMode(1, QtWidgets.QHeaderView.Interactive)
        header_g.setSectionResizeMode(2, QtWidgets.QHeaderView.Interactive)
        self.tabla_historial_registro.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Interactive)

        self.btn_habita_dispo.mousePressEvent = self.mousePressedHD
        self.btn_registro.mousePressEvent = self.mousePressedRg
        self.btn_historial_registro.mousePressEvent = self.mousePressedHR
        self.btn_grupo.mousePressEvent = self.mousePressedRegGrupo
        self._set_active_nav(self.btn_habita_dispo)
        self.btn_buscar.mousePressEvent = self.Busqueda
        self.btn_fecha_inicial.mousePressEvent = self.MostarCalendarioFechaI
        self.btn_fecha_final.mousePressEvent = self.MostarCalendarioFechaF
        self.btn_fecha_entrada.mousePressEvent = self.MostarCalendarioFechaEntrada
        self.btn_fecha_salida.mousePressEvent = self.MostarCalendarioFechaSalida
        self.btn_borrar_fechas.mousePressEvent = self.BorrarFechas
        self.no_habita.editingFinished.connect(self.ObtenerCostoHabDisponible)
        self.No_adultos.valueChanged.connect(self.validar_numero_huespedes)
        self.No_ninios.valueChanged.connect(self.validar_numero_huespedes)
        self.btn_reg_grupo.clicked.connect(self.RegistarGrupo)
        self.LineEdit_BuscarNombreGrupo.textChanged.connect(lambda _: self._filtrar_grupos())
        self.LineEdit_BuscarResponsable.textChanged.connect(lambda _: self._filtrar_grupos())

        # Largo máximo = tamaño de la columna en la base de datos. MySQL está
        # configurado sin modo estricto y recortaba en silencio lo que sobraba.
        for campo, largo in ((self.nombre_repre, 50), (self.email, 30), (self.Telefono, 15),
                             (self.Matri_carro, 20), (self.LineEdit_Grupo, 30),
                             (self.LineEdit_NombreGrupo, 30), (self.LineEdit_Responsable, 30)):
            campo.setMaxLength(largo)

    def showEvent(self, event):
        super().showEvent(event)
        QtCore.QTimer.singleShot(0, self._ajustar_columnas_historial)
        QtCore.QTimer.singleShot(0, self._ajustar_columnas_grupos)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._ajustar_columnas_historial()
        self._ajustar_columnas_grupos()

    def _ajustar_columnas_grupos(self):
        # ID=0.3, Nombre del grupo=1.0, Responsable=1.0 → suma=2.3
        total = self.tabla_grupos.viewport().width()
        if total < 50:
            return
        units = [0.3, 1.0, 1.0]
        total_u = sum(units)
        for i, u in enumerate(units):
            self.tabla_grupos.setColumnWidth(i, max(10, int(total * u / total_u)))

    def _ajustar_columnas_historial(self):
        # ID, Habitación, Nombre rep., Grupo, Tipo hab., Costo, Monto pago, F.entrada, F.salida
        total = self.tabla_historial_registro.viewport().width()
        if total < 50:
            return
        units = [0.4, 0.8, 1.5, 0.9, 1.0, 0.6, 0.9, 1.0, 1.0]
        total_u = sum(units)
        for i, u in enumerate(units):
            self.tabla_historial_registro.setColumnWidth(i, max(10, int(total * u / total_u)))

