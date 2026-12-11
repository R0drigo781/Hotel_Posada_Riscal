from PyQt5 import QtCore, QtGui, QtWidgets
from utils.utils import get_image_path

_BTN_STYLE_FECHA_INI = """
QPushButton#btn_fecha_inicial { background-color: rgb(45, 64, 89); color: white; border: 2px solid rgb(35, 54, 75); border-radius: 10px; }
QPushButton#btn_fecha_inicial:hover { background-color: rgb(55, 74, 109); border-color: rgb(65, 84, 119); }
QPushButton#btn_fecha_inicial:pressed { background-color: rgb(35, 54, 75); border-color: rgb(25, 44, 65); }
"""
_BTN_STYLE_FECHA_FIN = """
QPushButton#btn_fecha_final { background-color: rgb(67, 160, 120); color: white; border: 2px solid rgb(46, 115, 86); border-radius: 10px; }
QPushButton#btn_fecha_final:hover { background-color: rgb(76, 175, 136); border-color: rgb(34, 92, 69); }
QPushButton#btn_fecha_final:pressed { background-color: rgb(46, 115, 86); border-color: rgb(25, 67, 50); }
"""
_BTN_STYLE_BUSCAR = """
QPushButton#btn_buscar { background-color: #0078D7; color: white; border: 2px solid #005A9E; border-radius: 10px; font: 10pt "Verdana"; font-weight: bold; }
QPushButton#btn_buscar:hover { background-color: #005A9E; border-color: #003B6F; }
QPushButton#btn_buscar:pressed { background-color: #003B6F; border-color: #001F3F; }
"""
_BTN_STYLE_BORRAR = """
QPushButton#btn_borrar_fechas { font: 10pt "Verdana"; background-color: #FF4C4C; color: white; border: 2px solid #B22222; border-radius: 10px; font-weight: bold; }
QPushButton#btn_borrar_fechas:hover { background-color: #FF6F6F; border-color: #FF0000; }
QPushButton#btn_borrar_fechas:pressed { background-color: #B22222; border-color: #8B0000; }
"""


class SalidasUIPaginasMixin:

    def _build_nav_bar(self):
        self.widget_4 = QtWidgets.QWidget(self.widget_3)
        self.widget_4.setMinimumSize(QtCore.QSize(0, 0))
        self.widget_4.setMaximumSize(QtCore.QSize(16777215, 500))
        self.widget_4.setStyleSheet("background-color: rgb(178, 210, 201);")
        self.widget_4.setObjectName("widget_4")
        self.horizontalLayout_3 = QtWidgets.QHBoxLayout(self.widget_4)
        self.horizontalLayout_3.setObjectName("horizontalLayout_3")

        self.btn_habitaciones_ocu = self._crear_btn_nav("btn_habitaciones_ocu")
        self.label_2 = QtWidgets.QLabel(self.btn_habitaciones_ocu)
        self.label_2.setFont(QtGui.QFont("Roboto", 11, QtGui.QFont.Bold))
        self.label_2.setTextFormat(QtCore.Qt.PlainText)
        self.label_2.setAlignment(QtCore.Qt.AlignCenter)
        self.label_2.setObjectName("label_2")
        self.label_5 = QtWidgets.QLabel(self.btn_habitaciones_ocu)
        self.label_5.setPixmap(QtGui.QPixmap(get_image_path("ocupadas.png")))
        self.label_5.setAlignment(QtCore.Qt.AlignCenter)
        self.label_5.setObjectName("label_5")
        lay = QtWidgets.QVBoxLayout(self.btn_habitaciones_ocu)
        lay.addWidget(self.label_2)
        lay.addWidget(self.label_5)
        self.horizontalLayout_3.addWidget(self.btn_habitaciones_ocu)

        self.btn_salidas = self._crear_btn_nav("btn_salidas")
        self.label_3 = QtWidgets.QLabel(self.btn_salidas)
        self.label_3.setFont(QtGui.QFont("Roboto", 11, QtGui.QFont.Bold))
        self.label_3.setTextFormat(QtCore.Qt.PlainText)
        self.label_3.setAlignment(QtCore.Qt.AlignCenter)
        self.label_3.setObjectName("label_3")
        self.label_6 = QtWidgets.QLabel(self.btn_salidas)
        self.label_6.setPixmap(QtGui.QPixmap(get_image_path("salidas.png")))
        self.label_6.setAlignment(QtCore.Qt.AlignCenter)
        self.label_6.setObjectName("label_6")
        lay2 = QtWidgets.QVBoxLayout(self.btn_salidas)
        lay2.addWidget(self.label_3)
        lay2.addWidget(self.label_6)
        self.horizontalLayout_3.addWidget(self.btn_salidas)

        self.btn_salidad_dia = self._crear_btn_nav("btn_salidad_dia")
        self.label_4 = QtWidgets.QLabel(self.btn_salidad_dia)
        self.label_4.setFont(QtGui.QFont("Roboto", 11, QtGui.QFont.Bold))
        self.label_4.setTextFormat(QtCore.Qt.PlainText)
        self.label_4.setAlignment(QtCore.Qt.AlignCenter)
        self.label_4.setObjectName("label_4")
        self.label_7 = QtWidgets.QLabel(self.btn_salidad_dia)
        self.label_7.setPixmap(QtGui.QPixmap(get_image_path("salidas del dia.png")))
        self.label_7.setAlignment(QtCore.Qt.AlignCenter)
        self.label_7.setObjectName("label_7")
        lay3 = QtWidgets.QVBoxLayout(self.btn_salidad_dia)
        lay3.addWidget(self.label_4)
        lay3.addWidget(self.label_7)
        self.horizontalLayout_3.addWidget(self.btn_salidad_dia)

    def _crear_btn_nav(self, object_name):
        btn = QtWidgets.QWidget(self.widget_4)
        btn.setMaximumSize(QtCore.QSize(16777215, 16777215))
        btn.setStyleSheet(f"QWidget{{border-radius:10px;background-color: rgb(255, 255, 255)}}QWidget#{object_name}:hover{{border:3px solid Black;}}")
        btn.setObjectName(object_name)
        return btn

    def _crear_pagina_hab_ocupadas(self):
        page_2 = QtWidgets.QWidget()
        page_2.setObjectName("page_2")
        layout = QtWidgets.QVBoxLayout(page_2)
        layout.setContentsMargins(30, 40, 30, -1)
        layout.setSpacing(20)

        widget_2 = QtWidgets.QWidget(page_2)
        widget_2.setStyleSheet("QWidget#widget_2{border-radius:15px;border: 1px solid black;}")
        widget_2.setObjectName("widget_2")
        h_layout = QtWidgets.QHBoxLayout(widget_2)
        h_layout.setContentsMargins(5, 5, 5, 5)
        h_layout.setSpacing(0)

        self.label_12 = QtWidgets.QLabel(widget_2)
        self.label_12.setMinimumSize(QtCore.QSize(40, 40))
        self.label_12.setMaximumSize(QtCore.QSize(40, 16777215))
        self.label_12.setPixmap(QtGui.QPixmap(get_image_path("lupa_2.png")))
        self.label_12.setAlignment(QtCore.Qt.AlignCenter)
        self.label_12.setObjectName("label_12")
        h_layout.addWidget(self.label_12)

        self.lineEdit = QtWidgets.QLineEdit(widget_2)
        self.lineEdit.setMinimumSize(QtCore.QSize(500, 40))
        self.lineEdit.setMaximumSize(QtCore.QSize(700, 16777215))
        self.lineEdit.setStyleSheet("border: 0px; font: 10pt \"Verdana\";")
        self.lineEdit.setObjectName("lineEdit")
        h_layout.addWidget(self.lineEdit)
        layout.addWidget(widget_2, 0, QtCore.Qt.AlignHCenter)

        self.tabla_salidas_dia = QtWidgets.QTableWidget(page_2)
        self.tabla_salidas_dia.setStyleSheet(
            "QTableWidget { font: 10pt 'Roboto'; background-color: rgb(255, 255, 204); border: 1px solid black; }"
            "QHeaderView::section { background-color: white; font: bold 10pt 'Roboto'; border: 1px solid #DDD; }"
            "QTableWidget::item { border: none; padding: 6px; }"
            "QTableWidget::item:selected { background-color: #3399FF; color: white; }")
        self.tabla_salidas_dia.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.tabla_salidas_dia.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.tabla_salidas_dia.setWordWrap(True)
        self.tabla_salidas_dia.setRowCount(50)
        self.tabla_salidas_dia.setColumnCount(9)
        self.tabla_salidas_dia.setObjectName("tabla_salidas_dia")
        self.tabla_salidas_dia.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.tabla_salidas_dia.verticalHeader().setVisible(False)
        layout.addWidget(self.tabla_salidas_dia)
        return page_2

    def _crear_pagina_salidas_form(self):
        Salidas_pag = QtWidgets.QWidget()
        Salidas_pag.setObjectName("Salidas_pag")
        layout = QtWidgets.QVBoxLayout(Salidas_pag)
        layout.setContentsMargins(65, 35, 65, 0)
        layout.setSpacing(15)

        widget_6 = QtWidgets.QWidget(Salidas_pag)
        widget_6.setMinimumSize(QtCore.QSize(650, 0))
        widget_6.setStyleSheet("QWidget{ background-color: rgb(178, 210, 201); }QTextEdit{ font: 10pt \"Verdana\"; background-color: rgb(255, 255, 255); border-radius:10px; border: 1px solid black; }QSpinBox{ font: 10pt \"Verdana\"; background-color: rgb(255, 255, 255); }")
        widget_6.setObjectName("widget_6")
        v_layout = QtWidgets.QVBoxLayout(widget_6)
        v_layout.setContentsMargins(30, 20, 30, 20)
        v_layout.setSpacing(10)

        self.label_nohabitacion = QtWidgets.QLabel("No. Habitación:")
        self.label_nohabitacion.setFont(QtGui.QFont("Verdana", 10, QtGui.QFont.Bold))
        self.label_nohabitacion.setMaximumSize(QtCore.QSize(16777215, 40))
        v_layout.addWidget(self.label_nohabitacion)

        self.NoHabitacion = QtWidgets.QSpinBox(widget_6)
        self.NoHabitacion.setMinimumSize(QtCore.QSize(250, 40))
        self.NoHabitacion.setMaximumSize(QtCore.QSize(250, 16777215))
        self.NoHabitacion.setStyleSheet("border-radius:10px; border:1px solid black;")
        self.NoHabitacion.setButtonSymbols(QtWidgets.QAbstractSpinBox.NoButtons)
        self.NoHabitacion.setMinimum(1)
        self.NoHabitacion.setMaximum(999)
        v_layout.addWidget(self.NoHabitacion)

        self.label_toallasentregadas = QtWidgets.QLabel("Toallas Entregadas: ")
        self.label_toallasentregadas.setFont(QtGui.QFont("Verdana", 10, QtGui.QFont.Bold))
        self.label_toallasentregadas.setMaximumSize(QtCore.QSize(16777215, 40))
        v_layout.addWidget(self.label_toallasentregadas)

        self.Toallas_entregadas = QtWidgets.QSpinBox(widget_6)
        self.Toallas_entregadas.setMinimumSize(QtCore.QSize(250, 40))
        self.Toallas_entregadas.setMaximumSize(QtCore.QSize(150, 16777215))
        self.Toallas_entregadas.setStyleSheet("border-radius:10px; border:1px solid black;")
        self.Toallas_entregadas.setButtonSymbols(QtWidgets.QAbstractSpinBox.NoButtons)
        v_layout.addWidget(self.Toallas_entregadas)

        self.label_toallasentregadas_2 = QtWidgets.QLabel("Controles entregados:")
        self.label_toallasentregadas_2.setFont(QtGui.QFont("Verdana", 10, QtGui.QFont.Bold))
        self.label_toallasentregadas_2.setMaximumSize(QtCore.QSize(16777215, 40))
        v_layout.addWidget(self.label_toallasentregadas_2)

        self.controles_entre = QtWidgets.QSpinBox(widget_6)
        self.controles_entre.setMinimumSize(QtCore.QSize(250, 40))
        self.controles_entre.setMaximumSize(QtCore.QSize(150, 16777215))
        self.controles_entre.setStyleSheet("border-radius:10px; border:1px solid black;")
        self.controles_entre.setButtonSymbols(QtWidgets.QAbstractSpinBox.NoButtons)
        self.controles_entre.setMaximum(10)
        v_layout.addWidget(self.controles_entre)

        self.llaves = QtWidgets.QCheckBox("Llaves", widget_6)
        self.llaves.setMinimumSize(QtCore.QSize(150, 40))
        self.llaves.setMaximumSize(QtCore.QSize(150, 16777215))
        self.llaves.setFont(QtGui.QFont("Verdana", 10, QtGui.QFont.Bold))
        self.llaves.setStyleSheet("border-radius:10px; background-color: rgb(255, 255, 255); border:1px solid black;")
        icon = QtGui.QIcon()
        icon.addPixmap(QtGui.QPixmap(get_image_path("tarjeta-clave.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
        self.llaves.setIcon(icon)
        v_layout.addWidget(self.llaves)

        self.label_observacion = QtWidgets.QLabel("Observaciones:")
        self.label_observacion.setFont(QtGui.QFont("Verdana", 10, QtGui.QFont.Bold))
        self.label_observacion.setMaximumSize(QtCore.QSize(16777215, 40))
        v_layout.addWidget(self.label_observacion)

        self.observaciones = QtWidgets.QTextEdit(widget_6)
        self.observaciones.setFont(QtGui.QFont("Verdana", 10))
        v_layout.addWidget(self.observaciones)

        self.btn_finalizar = QtWidgets.QPushButton("FINALIZAR", widget_6)
        self.btn_finalizar.setMinimumSize(QtCore.QSize(200, 40))
        self.btn_finalizar.setStyleSheet("background-color: rgb(71, 130, 75); font: 87 10pt \"Roboto Black\"; color:rgb(255, 255, 255)")
        v_layout.addWidget(self.btn_finalizar, 0, QtCore.Qt.AlignHCenter)

        layout.addWidget(widget_6, 0, QtCore.Qt.AlignHCenter)
        return Salidas_pag

    def _crear_pagina_historial(self):
        page = QtWidgets.QWidget()
        page.setObjectName("page")
        layout = QtWidgets.QVBoxLayout(page)
        layout.setContentsMargins(30, 40, 30, -1)
        layout.setSpacing(20)

        widget_10 = QtWidgets.QWidget(page)
        h_layout = QtWidgets.QHBoxLayout(widget_10)
        h_layout.setContentsMargins(0, -1, 0, -1)
        h_layout.setSpacing(10)

        h_inner = QtWidgets.QHBoxLayout()
        h_inner.setSpacing(0)
        self.label_9 = QtWidgets.QLabel(widget_10)
        self.label_9.setMinimumSize(QtCore.QSize(40, 40))
        self.label_9.setStyleSheet("border-bottom:1px solid black;")
        self.label_9.setPixmap(QtGui.QPixmap(get_image_path("lupa_2.png")))
        h_inner.addWidget(self.label_9, 0, QtCore.Qt.AlignVCenter)

        self.buscar_salidas_dia = QtWidgets.QLineEdit(widget_10)
        self.buscar_salidas_dia.setMinimumSize(QtCore.QSize(390, 40))
        self.buscar_salidas_dia.setMaximumSize(QtCore.QSize(700, 16777215))
        self.buscar_salidas_dia.setFont(QtGui.QFont("Verdana", 10))
        self.buscar_salidas_dia.setStyleSheet("border-top:0px; border-bottom:1px solid black;")
        self.buscar_salidas_dia.setObjectName("buscar_salidas_dia")
        h_inner.addWidget(self.buscar_salidas_dia, 0, QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        h_layout.addLayout(h_inner)

        font_btn = QtGui.QFont("Verdana", 10, QtGui.QFont.Bold)

        self.btn_fecha_inicial = QtWidgets.QPushButton("Fecha inicial", widget_10)
        self.btn_fecha_inicial.setMinimumSize(QtCore.QSize(130, 40))
        self.btn_fecha_inicial.setMaximumSize(QtCore.QSize(170, 16777215))
        self.btn_fecha_inicial.setFont(font_btn)
        self.btn_fecha_inicial.setStyleSheet(_BTN_STYLE_FECHA_INI)
        self.btn_fecha_inicial.setObjectName("btn_fecha_inicial")
        h_layout.addWidget(self.btn_fecha_inicial)

        self.btn_fecha_final = QtWidgets.QPushButton("Fecha final", widget_10)
        self.btn_fecha_final.setMinimumSize(QtCore.QSize(130, 40))
        self.btn_fecha_final.setMaximumSize(QtCore.QSize(170, 16777215))
        self.btn_fecha_final.setFont(font_btn)
        self.btn_fecha_final.setStyleSheet(_BTN_STYLE_FECHA_FIN)
        self.btn_fecha_final.setObjectName("btn_fecha_final")
        h_layout.addWidget(self.btn_fecha_final)

        self.btn_buscar = QtWidgets.QPushButton("Buscar", widget_10)
        self.btn_buscar.setMinimumSize(QtCore.QSize(130, 40))
        self.btn_buscar.setMaximumSize(QtCore.QSize(170, 16777215))
        self.btn_buscar.setFont(font_btn)
        self.btn_buscar.setStyleSheet(_BTN_STYLE_BUSCAR)
        self.btn_buscar.setObjectName("btn_buscar")
        h_layout.addWidget(self.btn_buscar)

        self.btn_borrar_fechas = QtWidgets.QPushButton("Borrar fechas", widget_10)
        self.btn_borrar_fechas.setMinimumSize(QtCore.QSize(140, 40))
        self.btn_borrar_fechas.setMaximumSize(QtCore.QSize(170, 16777215))
        self.btn_borrar_fechas.setFont(font_btn)
        self.btn_borrar_fechas.setStyleSheet(_BTN_STYLE_BORRAR)
        self.btn_borrar_fechas.setObjectName("btn_borrar_fechas")
        h_layout.addWidget(self.btn_borrar_fechas)

        layout.addWidget(widget_10, 0, QtCore.Qt.AlignLeft)

        self.tabla_historial_salidas = QtWidgets.QTableWidget(page)
        self.tabla_historial_salidas.setStyleSheet(
            "QTableWidget { font: 10pt 'Roboto'; background-color: rgb(255, 255, 204); border: 1px solid black; }"
            "QHeaderView::section { background-color: white; font: bold 10pt 'Roboto'; border: 1px solid #DDD; }"
            "QTableWidget::item { border: none; padding: 6px; }"
            "QTableWidget::item:selected { background-color: #3399FF; color: white; }")
        self.tabla_historial_salidas.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.tabla_historial_salidas.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.tabla_historial_salidas.setWordWrap(True)
        self.tabla_historial_salidas.setRowCount(50)
        self.tabla_historial_salidas.setColumnCount(9)
        self.tabla_historial_salidas.setObjectName("tabla_historial_salidas")
        self.tabla_historial_salidas.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.tabla_historial_salidas.verticalHeader().setVisible(False)
        layout.addWidget(self.tabla_historial_salidas)
        return page
