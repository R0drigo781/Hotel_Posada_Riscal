from PyQt5 import QtCore, QtGui, QtWidgets
from utils.utils import get_image_path

_SP_MIN = QtWidgets.QSizePolicy.Minimum
_SP_PREF = QtWidgets.QSizePolicy.Preferred
_SP_FIXED = QtWidgets.QSizePolicy.Fixed
_SP_EXP = QtWidgets.QSizePolicy.Expanding
_SP_IGN = QtWidgets.QSizePolicy.Ignored

_BTN_FECHA_STYLE = """
QPushButton { background-color: white; border: 1px solid black; border-radius: 10px; color: #333; font: 10pt "Verdana"; }
QPushButton:hover { background-color: #f5f5f5; border-color: #888; }
QPushButton:pressed { background-color: #e8e8e8; }
"""
_BTN_FI_STYLE = """
QPushButton#btn_fecha_inicial { background-color: rgb(45, 64, 89); color: white; border: 2px solid rgb(35, 54, 75); border-radius: 10px; }
QPushButton#btn_fecha_inicial:hover { background-color: rgb(55, 74, 109); }
QPushButton#btn_fecha_inicial:pressed { background-color: rgb(35, 54, 75); }
"""
_BTN_FF_STYLE = """
QPushButton#btn_fecha_final { background-color: rgb(67, 160, 120); color: white; border: 2px solid rgb(46, 115, 86); border-radius: 10px; }
QPushButton#btn_fecha_final:hover { background-color: rgb(76, 175, 136); }
QPushButton#btn_fecha_final:pressed { background-color: rgb(46, 115, 86); }
"""
_BTN_BUSCAR_STYLE = """
QPushButton#btn_buscar { background-color: #0078D7; color: white; border: 2px solid #005A9E; border-radius: 10px; font: 10pt "Verdana"; font-weight: bold; }
QPushButton#btn_buscar:hover { background-color: #005A9E; }
QPushButton#btn_buscar:pressed { background-color: #003B6F; }
"""
_BTN_BORRAR_STYLE = """
QPushButton#btn_borrar_fechas { font: 10pt "Verdana"; background-color: #FF4C4C; color: white; border: 2px solid #B22222; border-radius: 10px; font-weight: bold; }
QPushButton#btn_borrar_fechas:hover { background-color: #FF6F6F; }
QPushButton#btn_borrar_fechas:pressed { background-color: #B22222; }
"""


def _font_verdana_bold(pt=10):
    f = QtGui.QFont()
    f.setFamily("Verdana")
    f.setPointSize(pt)
    f.setBold(True)
    f.setWeight(75)
    return f

def _font_verdana(pt=10):
    f = QtGui.QFont()
    f.setFamily("Verdana")
    f.setPointSize(pt)
    return f

def _sp(h, v):
    sp = QtWidgets.QSizePolicy(h, v)
    sp.setHorizontalStretch(0)
    sp.setVerticalStretch(0)
    return sp


class EntradasUIPaginasMixin:

    def _build_nav_bar(self):
        self.widget_4 = QtWidgets.QWidget(self.widget_3)
        sp = _sp(_SP_MIN, _SP_MIN)
        self.widget_4.setSizePolicy(sp)
        self.widget_4.setMinimumSize(QtCore.QSize(0, 0))
        self.widget_4.setMaximumSize(QtCore.QSize(16777215, 500))
        self.widget_4.setStyleSheet("background-color: rgb(178, 210, 201);")
        self.widget_4.setObjectName("widget_4")
        self.horizontalLayout_3 = QtWidgets.QHBoxLayout(self.widget_4)
        self.horizontalLayout_3.setObjectName("horizontalLayout_3")

        self.btn_habita_dispo = self._crear_btn_nav_entrada("btn_habita_dispo")
        vl = QtWidgets.QVBoxLayout(self.btn_habita_dispo)
        vl.setObjectName("verticalLayout_3")
        self.label_2 = self._crear_label_nav("label_2")
        vl.addWidget(self.label_2, 0, QtCore.Qt.AlignHCenter)
        self.label_5 = self._crear_label_icono("label_5", "camita_icon.png")
        vl.addWidget(self.label_5, 0, QtCore.Qt.AlignHCenter)
        self.horizontalLayout_3.addWidget(self.btn_habita_dispo)

        self.btn_registro = self._crear_btn_nav_entrada("btn_registro")
        vl2 = QtWidgets.QVBoxLayout(self.btn_registro)
        vl2.setObjectName("verticalLayout_4")
        self.label_3 = self._crear_label_nav("label_3")
        vl2.addWidget(self.label_3, 0, QtCore.Qt.AlignHCenter)
        self.label_6 = self._crear_label_icono("label_6", "registro_icon.png")
        vl2.addWidget(self.label_6, 0, QtCore.Qt.AlignHCenter | QtCore.Qt.AlignVCenter)
        self.horizontalLayout_3.addWidget(self.btn_registro)

        self.btn_historial_registro = self._crear_btn_nav_entrada("btn_historial_registro")
        self.btn_historial_registro.setMinimumSize(QtCore.QSize(0, 0))
        vl3 = QtWidgets.QVBoxLayout(self.btn_historial_registro)
        vl3.setObjectName("verticalLayout_5")
        self.label_4 = self._crear_label_nav("label_4")
        vl3.addWidget(self.label_4, 0, QtCore.Qt.AlignHCenter)
        self.label_7 = self._crear_label_icono_fixed("label_7", "historial_icon.png")
        vl3.addWidget(self.label_7, 0, QtCore.Qt.AlignHCenter)
        self.horizontalLayout_3.addWidget(self.btn_historial_registro)

        self.btn_grupo = self._crear_btn_nav_entrada("btn_grupo")
        self.btn_grupo.setMinimumSize(QtCore.QSize(0, 0))
        vl4 = QtWidgets.QVBoxLayout(self.btn_grupo)
        vl4.setObjectName("verticalLayout_9")
        self.label_11 = self._crear_label_nav("label_11")
        vl4.addWidget(self.label_11, 0, QtCore.Qt.AlignHCenter)
        self.label_12 = self._crear_label_icono_fixed("label_12", "equipo.png")
        vl4.addWidget(self.label_12, 0, QtCore.Qt.AlignHCenter)
        self.horizontalLayout_3.addWidget(self.btn_grupo)

    def _crear_btn_nav_entrada(self, name):
        btn = QtWidgets.QWidget(self.widget_4)
        sp = _sp(_SP_MIN, _SP_MIN)
        btn.setSizePolicy(sp)
        btn.setMaximumSize(QtCore.QSize(16777215, 16777215))
        btn.setStyleSheet(f"QWidget{{border-radius:10px;background-color: rgb(255, 255, 255)}}QWidget#{name}:hover{{border:3px solid Black;}}")
        btn.setObjectName(name)
        return btn

    def _crear_label_nav(self, name):
        lbl = QtWidgets.QLabel()
        sp = _sp(_SP_PREF, _SP_PREF)
        lbl.setSizePolicy(sp)
        lbl.setFont(QtGui.QFont("Roboto", 11, QtGui.QFont.Bold))
        lbl.setTextFormat(QtCore.Qt.PlainText)
        lbl.setAlignment(QtCore.Qt.AlignCenter)
        lbl.setObjectName(name)
        return lbl

    def _crear_label_icono(self, name, imagen):
        lbl = QtWidgets.QLabel()
        lbl.setText("")
        lbl.setPixmap(QtGui.QPixmap(get_image_path(imagen)))
        lbl.setAlignment(QtCore.Qt.AlignCenter)
        lbl.setObjectName(name)
        return lbl

    def _crear_label_icono_fixed(self, name, imagen):
        lbl = QtWidgets.QLabel()
        sp = _sp(_SP_FIXED, _SP_FIXED)
        lbl.setSizePolicy(sp)
        lbl.setText("")
        lbl.setPixmap(QtGui.QPixmap(get_image_path(imagen)))
        lbl.setAlignment(QtCore.Qt.AlignCenter)
        lbl.setObjectName(name)
        return lbl

    def _crear_pagina_hab_disp(self):
        Page_Hab_Disp = QtWidgets.QWidget()
        Page_Hab_Disp.setObjectName("Page_Hab_Disp")
        vl = QtWidgets.QVBoxLayout(Page_Hab_Disp)
        vl.setContentsMargins(30, 40, 30, 30)
        vl.setSpacing(7)

        self.tabla_habitaciones_disponi = QtWidgets.QTableWidget(Page_Hab_Disp)
        self.tabla_habitaciones_disponi.setStyleSheet("font: 10pt \"Verdana\"; background-color: rgb(255, 255, 204); border: 1px solid black;")
        self.tabla_habitaciones_disponi.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.tabla_habitaciones_disponi.setRowCount(100)
        self.tabla_habitaciones_disponi.setColumnCount(3)
        self.tabla_habitaciones_disponi.setObjectName("tabla_habitaciones_disponi")
        for i, txt in enumerate(["No. Habitación", "Tipo de habitación", "Costo"]):
            item = QtWidgets.QTableWidgetItem()
            item.setFont(QtGui.QFont("Verdana", 10))
            self.tabla_habitaciones_disponi.setHorizontalHeaderItem(i, item)
        self.tabla_habitaciones_disponi.horizontalHeader().setDefaultSectionSize(350)
        self.tabla_habitaciones_disponi.horizontalHeader().setStretchLastSection(True)
        self.tabla_habitaciones_disponi.verticalHeader().setVisible(False)
        vl.addWidget(self.tabla_habitaciones_disponi)
        return Page_Hab_Disp

    def _crear_pagina_registro(self):
        Page_Registro = QtWidgets.QWidget()
        Page_Registro.setObjectName("Page_Registro")
        vl13 = QtWidgets.QVBoxLayout(Page_Registro)
        vl13.setContentsMargins(0, 0, 0, 0)
        vl13.setSpacing(0)

        scrollArea_2 = QtWidgets.QScrollArea(Page_Registro)
        scrollArea_2.setMinimumSize(QtCore.QSize(0, 40))
        scrollArea_2.setStyleSheet("background-color: rgb(250, 255, 237);")
        scrollArea_2.setWidgetResizable(True)

        scrollAreaWidgetContents_2 = QtWidgets.QWidget()
        scrollAreaWidgetContents_2.setGeometry(QtCore.QRect(0, 0, 1108, 1330))

        vl10 = QtWidgets.QVBoxLayout(scrollAreaWidgetContents_2)
        vl10.setContentsMargins(0, 35, 0, 35)
        vl10.setSpacing(0)

        widget_6 = QtWidgets.QWidget(scrollAreaWidgetContents_2)
        sp = _sp(_SP_MIN, _SP_MIN)
        widget_6.setSizePolicy(sp)
        widget_6.setMinimumSize(QtCore.QSize(684, 0))
        widget_6.setStyleSheet("""
QWidget{ background-color: rgb(178, 210, 201); border-radius: 20px; }
QLineEdit{ font: 10pt "Verdana"; background-color: rgb(255, 255, 255); border-radius:10px; border:1px solid black; }
QSpinBox{ font: 10pt "Verdana"; background-color: rgb(255, 255, 255); border-radius:10px; border:1px solid black; }
QTextEdit{ font: 10pt "Verdana"; background-color: rgb(255, 255, 255); border-radius:10px; border:1px solid black; }
""")
        widget_6.setObjectName("widget_6")

        vl7 = QtWidgets.QVBoxLayout(widget_6)

        self.formWidget = QtWidgets.QWidget(widget_6)
        formLayout = QtWidgets.QFormLayout(self.formWidget)
        formLayout.setHorizontalSpacing(0)
        formLayout.setVerticalSpacing(10)

        # Hotel info
        widget_7 = QtWidgets.QWidget(self.formWidget)
        gl5 = QtWidgets.QGridLayout(widget_7)
        gl5.setContentsMargins(0, 0, 0, 0)
        gl5.setVerticalSpacing(45)

        self.label_direccion = QtWidgets.QLabel(widget_7)
        self.label_direccion.setSizePolicy(_sp(_SP_PREF, _SP_FIXED))
        self.label_direccion.setFont(_font_verdana_bold())
        self.label_direccion.setObjectName("label_direccion")
        gl5.addWidget(self.label_direccion, 2, 0, 1, 1)

        self.label = QtWidgets.QLabel(widget_7)
        self.label.setMinimumSize(QtCore.QSize(0, 40))
        self.label.setFont(_font_verdana())
        self.label.setStyleSheet("background-color: rgb(255, 255, 255); border-radius:10px; border:1px solid black;")
        self.label.setObjectName("label")
        gl5.addWidget(self.label, 0, 1, 1, 1)

        self.label_9 = QtWidgets.QLabel(widget_7)
        self.label_9.setMinimumSize(QtCore.QSize(0, 52))
        self.label_9.setFont(_font_verdana())
        self.label_9.setStyleSheet("background-color: rgb(255, 255, 255); border-radius:10px; border:1px solid black;")
        self.label_9.setObjectName("label_9")
        gl5.addWidget(self.label_9, 2, 1, 1, 1)

        self.label_nombrehotel = QtWidgets.QLabel(widget_7)
        self.label_nombrehotel.setSizePolicy(_sp(_SP_PREF, _SP_FIXED))
        self.label_nombrehotel.setFont(_font_verdana_bold())
        self.label_nombrehotel.setObjectName("label_nombrehotel")
        gl5.addWidget(self.label_nombrehotel, 0, 0, 1, 1)

        formLayout.setWidget(2, QtWidgets.QFormLayout.FieldRole, widget_7)
        formLayout.setItem(3, QtWidgets.QFormLayout.FieldRole, QtWidgets.QSpacerItem(20, 40, QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Expanding))

        self.label_nombrehotel_2 = QtWidgets.QLabel(self.formWidget)
        self.label_nombrehotel_2.setSizePolicy(_sp(_SP_PREF, _SP_FIXED))
        self.label_nombrehotel_2.setFont(_font_verdana_bold())
        self.label_nombrehotel_2.setObjectName("label_nombrehotel_2")
        formLayout.setWidget(4, QtWidgets.QFormLayout.FieldRole, self.label_nombrehotel_2)

        self.nombre_repre = QtWidgets.QLineEdit(self.formWidget)
        self.nombre_repre.setMinimumSize(QtCore.QSize(0, 40))
        self.nombre_repre.setMaximumSize(QtCore.QSize(600, 16777215))
        self.nombre_repre.setStyleSheet("border-radius:10px;border:1px solid black;")
        self.nombre_repre.setMaxLength(50)
        formLayout.setWidget(5, QtWidgets.QFormLayout.FieldRole, self.nombre_repre)
        formLayout.setItem(6, QtWidgets.QFormLayout.FieldRole, QtWidgets.QSpacerItem(20, 40, QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Expanding))

        self.label_nombrehotel_3 = QtWidgets.QLabel(self.formWidget)
        self.label_nombrehotel_3.setSizePolicy(_sp(_SP_PREF, _SP_FIXED))
        self.label_nombrehotel_3.setFont(_font_verdana())
        self.label_nombrehotel_3.setObjectName("label_nombrehotel_3")
        formLayout.setWidget(7, QtWidgets.QFormLayout.FieldRole, self.label_nombrehotel_3)

        self.email = QtWidgets.QLineEdit(self.formWidget)
        self.email.setMinimumSize(QtCore.QSize(0, 40))
        self.email.setMaximumSize(QtCore.QSize(600, 16777215))
        self.email.setStyleSheet("border-radius:10px;border:1px solid black;")
        self.email.setMaxLength(30)
        formLayout.setWidget(8, QtWidgets.QFormLayout.FieldRole, self.email)
        formLayout.setItem(9, QtWidgets.QFormLayout.FieldRole, QtWidgets.QSpacerItem(20, 40, QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Expanding))

        # Main fields grid (fechas, habitacion, adultos, etc.)
        widget_9 = QtWidgets.QWidget(self.formWidget)
        widget_9.setSizePolicy(_sp(_SP_PREF, _SP_FIXED))
        widget_9.setObjectName("widget_9")
        gl3 = QtWidgets.QGridLayout(widget_9)
        gl3.setContentsMargins(-1, 0, -1, 0)
        gl3.setVerticalSpacing(30)

        def add_btn_fecha(name, row, col):
            btn = QtWidgets.QPushButton(widget_9)
            btn.setMinimumSize(QtCore.QSize(0, 40))
            btn.setStyleSheet(_BTN_FECHA_STYLE)
            btn.setObjectName(name)
            gl3.addWidget(btn, row, col, 1, 1)
            return btn

        self.btn_fecha_salida = add_btn_fecha("btn_fecha_salida", 4, 6)
        self.btn_fecha_entrada = add_btn_fecha("btn_fecha_entrada", 4, 2)

        def add_spinbox(name, row, col, min_val=0, max_val=999999999, readonly=False):
            sb = QtWidgets.QSpinBox(widget_9)
            sb.setSizePolicy(_sp(_SP_MIN, _SP_MIN))
            sb.setMinimumSize(QtCore.QSize(0, 40))
            sb.setButtonSymbols(QtWidgets.QAbstractSpinBox.NoButtons)
            sb.setMinimum(min_val)
            sb.setMaximum(max_val)
            sb.setObjectName(name)
            if readonly:
                sb.setReadOnly(True)
            gl3.addWidget(sb, row, col, 1, 1)
            return sb

        self.No_ninios = add_spinbox("No_ninios", 8, 6)
        self.No_adultos = add_spinbox("No_adultos", 7, 2, min_val=1)
        self.num_noches = add_spinbox("num_noches", 5, 2, readonly=True)
        self.Toallas = add_spinbox("Toallas", 9, 2)
        self.monto_pago = add_spinbox("monto_pago", 6, 2)
        self.no_habita = add_spinbox("no_habita", 5, 6)

        def add_label(name, row, col, sp_h=_SP_FIXED, sp_v=_SP_FIXED):
            lbl = QtWidgets.QLabel(widget_9)
            lbl.setSizePolicy(_sp(sp_h, sp_v))
            lbl.setFont(_font_verdana_bold())
            lbl.setObjectName(name)
            gl3.addWidget(lbl, row, col, 1, 1)
            return lbl

        self.label_fechaent = add_label("label_fechaent", 4, 0, _SP_MIN, _SP_FIXED)
        self.label_Nohab = add_label("label_Nohab", 5, 5)
        self.label_noninos_2 = add_label("label_noninos_2", 8, 5)
        self.label_fechasal = add_label("label_fechasal", 4, 5, _SP_MIN, _SP_FIXED)
        self.label_matricula_2 = add_label("label_matricula_2", 7, 5, _SP_MIN, _SP_FIXED)
        self.label_toallas_3 = add_label("label_toallas_3", 9, 5)
        self.label_toallas_2 = add_label("label_toallas_2", 9, 0)
        self.label_telf_2 = add_label("label_telf_2", 8, 0, _SP_MIN, _SP_FIXED)
        self.label_noadultos_2 = add_label("label_noadultos_2", 7, 0)
        self.label_cobro = add_label("label_cobro", 6, 5, _SP_MIN, _SP_FIXED)
        self.label_monto_pago = add_label("label_monto_pago", 6, 0)
        self.label_num_noches = add_label("label_num_noches", 5, 0)

        self.Matri_carro = QtWidgets.QLineEdit(widget_9)
        self.Matri_carro.setMinimumSize(QtCore.QSize(0, 40))
        self.Matri_carro.setMaxLength(20)
        self.Matri_carro.setObjectName("Matri_carro")
        gl3.addWidget(self.Matri_carro, 7, 6, 1, 1)

        self.Telefono = QtWidgets.QLineEdit(widget_9)
        self.Telefono.setMinimumSize(QtCore.QSize(0, 40))
        self.Telefono.setMaxLength(15)
        self.Telefono.setObjectName("Telefono")
        gl3.addWidget(self.Telefono, 8, 2, 1, 1)

        self.line_cobro = QtWidgets.QLineEdit(widget_9)
        self.line_cobro.setMinimumSize(QtCore.QSize(0, 40))
        self.line_cobro.setReadOnly(True)
        self.line_cobro.setObjectName("line_cobro")
        gl3.addWidget(self.line_cobro, 6, 6, 1, 1)

        self.LineEdit_Grupo = QtWidgets.QLineEdit(widget_9)
        self.LineEdit_Grupo.setMinimumSize(QtCore.QSize(0, 40))
        self.LineEdit_Grupo.setMaxLength(20)
        self.LineEdit_Grupo.setObjectName("LineEdit_Grupo")
        gl3.addWidget(self.LineEdit_Grupo, 9, 6, 1, 1)

        gl3.addItem(QtWidgets.QSpacerItem(40, 20, QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Minimum), 4, 3, 1, 1)

        formLayout.setWidget(10, QtWidgets.QFormLayout.FieldRole, widget_9)
        formLayout.setItem(12, QtWidgets.QFormLayout.FieldRole, QtWidgets.QSpacerItem(20, 40, QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Expanding))

        widget_10 = QtWidgets.QWidget(self.formWidget)
        widget_10.setSizePolicy(_sp(_SP_PREF, _SP_FIXED))
        widget_10.setObjectName("widget_10")
        QtWidgets.QGridLayout(widget_10)
        formLayout.setWidget(13, QtWidgets.QFormLayout.FieldRole, widget_10)

        self.label_Observ = QtWidgets.QLabel(self.formWidget)
        self.label_Observ.setSizePolicy(_sp(_SP_PREF, _SP_FIXED))
        self.label_Observ.setFont(_font_verdana())
        self.label_Observ.setObjectName("label_Observ")
        formLayout.setWidget(14, QtWidgets.QFormLayout.FieldRole, self.label_Observ)

        self.Observaciones = QtWidgets.QTextEdit(self.formWidget)
        self.Observaciones.setObjectName("Observaciones")
        formLayout.setWidget(15, QtWidgets.QFormLayout.FieldRole, self.Observaciones)

        vl7.addWidget(self.formWidget)

        self.finalizar = QtWidgets.QPushButton(widget_6)
        self.finalizar.setSizePolicy(_sp(_SP_MIN, _SP_FIXED))
        self.finalizar.setMinimumSize(QtCore.QSize(200, 40))
        self.finalizar.setStyleSheet("""
QPushButton { background-color: rgb(71, 130, 75); font-family: "Roboto Black"; font-size: 10pt; font-weight: 87; color: rgb(255, 255, 255); border: 2px solid rgb(50, 100, 55); border-radius: 10px; padding: 6px 12px; }
QPushButton:hover { background-color: rgb(60, 115, 65); border-color: rgb(40, 90, 50); }
QPushButton:pressed { background-color: rgb(50, 100, 55); border-color: rgb(30, 80, 45); }
""")
        self.finalizar.setObjectName("finalizar")
        vl7.addWidget(self.finalizar, 0, QtCore.Qt.AlignHCenter)

        vl10.addWidget(widget_6, 0, QtCore.Qt.AlignHCenter)
        scrollArea_2.setWidget(scrollAreaWidgetContents_2)
        vl13.addWidget(scrollArea_2)
        return Page_Registro

    def _crear_pagina_historial(self):
        Page_Hist_Reg = QtWidgets.QWidget()
        Page_Hist_Reg.setObjectName("Page_Hist_Reg")
        vl8 = QtWidgets.QVBoxLayout(Page_Hist_Reg)
        vl8.setContentsMargins(30, 25, 30, 30)
        vl8.setSpacing(20)

        widget_11 = QtWidgets.QWidget(Page_Hist_Reg)
        hl4 = QtWidgets.QHBoxLayout(widget_11)
        hl4.setContentsMargins(0, -1, 0, -1)
        hl4.setSpacing(10)

        hl6 = QtWidgets.QHBoxLayout()
        hl6.setSpacing(0)
        self.label_10 = QtWidgets.QLabel(widget_11)
        self.label_10.setMinimumSize(QtCore.QSize(40, 40))
        self.label_10.setStyleSheet("border-bottom:1px solid black;")
        self.label_10.setPixmap(QtGui.QPixmap(get_image_path("lupa_2.png")))
        hl6.addWidget(self.label_10, 0, QtCore.Qt.AlignVCenter)

        self.buscar_reg = QtWidgets.QLineEdit(widget_11)
        self.buscar_reg.setMinimumSize(QtCore.QSize(390, 40))
        self.buscar_reg.setMaximumSize(QtCore.QSize(700, 16777215))
        self.buscar_reg.setFont(_font_verdana())
        self.buscar_reg.setStyleSheet("border-top:0px; border-bottom:1px solid black;")
        self.buscar_reg.setObjectName("buscar_reg")
        hl6.addWidget(self.buscar_reg, 0, QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        hl4.addLayout(hl6)

        hl6b = QtWidgets.QHBoxLayout()
        hl6b.setSpacing(0)
        self.label_lupa_grupo_hist = QtWidgets.QLabel(widget_11)
        self.label_lupa_grupo_hist.setMinimumSize(QtCore.QSize(40, 40))
        self.label_lupa_grupo_hist.setStyleSheet("border-bottom:1px solid black;")
        self.label_lupa_grupo_hist.setPixmap(QtGui.QPixmap(get_image_path("lupa_2.png")))
        hl6b.addWidget(self.label_lupa_grupo_hist, 0, QtCore.Qt.AlignVCenter)
        self.buscar_grupo_hist = QtWidgets.QLineEdit(widget_11)
        self.buscar_grupo_hist.setMinimumSize(QtCore.QSize(200, 40))
        self.buscar_grupo_hist.setMaximumSize(QtCore.QSize(350, 16777215))
        self.buscar_grupo_hist.setFont(_font_verdana())
        self.buscar_grupo_hist.setStyleSheet("border-top:0px; border-bottom:1px solid black;")
        self.buscar_grupo_hist.setObjectName("buscar_grupo_hist")
        hl6b.addWidget(self.buscar_grupo_hist, 0, QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        hl4.addLayout(hl6b)

        font_btn = _font_verdana_bold()

        self.btn_fecha_inicial = QtWidgets.QPushButton("Fecha inicial", widget_11)
        self.btn_fecha_inicial.setMinimumSize(QtCore.QSize(130, 40))
        self.btn_fecha_inicial.setMaximumSize(QtCore.QSize(170, 16777215))
        self.btn_fecha_inicial.setFont(font_btn)
        self.btn_fecha_inicial.setStyleSheet(_BTN_FI_STYLE)
        self.btn_fecha_inicial.setObjectName("btn_fecha_inicial")
        hl4.addWidget(self.btn_fecha_inicial)

        self.btn_fecha_final = QtWidgets.QPushButton("Fecha final", widget_11)
        self.btn_fecha_final.setMinimumSize(QtCore.QSize(130, 40))
        self.btn_fecha_final.setMaximumSize(QtCore.QSize(170, 16777215))
        self.btn_fecha_final.setFont(font_btn)
        self.btn_fecha_final.setStyleSheet(_BTN_FF_STYLE)
        self.btn_fecha_final.setObjectName("btn_fecha_final")
        hl4.addWidget(self.btn_fecha_final)

        self.btn_buscar = QtWidgets.QPushButton("Buscar", widget_11)
        self.btn_buscar.setMinimumSize(QtCore.QSize(130, 40))
        self.btn_buscar.setMaximumSize(QtCore.QSize(170, 16777215))
        self.btn_buscar.setFont(font_btn)
        self.btn_buscar.setStyleSheet(_BTN_BUSCAR_STYLE)
        self.btn_buscar.setObjectName("btn_buscar")
        hl4.addWidget(self.btn_buscar)

        self.btn_borrar_fechas = QtWidgets.QPushButton("Borrar fechas", widget_11)
        self.btn_borrar_fechas.setMinimumSize(QtCore.QSize(140, 40))
        self.btn_borrar_fechas.setMaximumSize(QtCore.QSize(170, 16777215))
        self.btn_borrar_fechas.setFont(font_btn)
        self.btn_borrar_fechas.setStyleSheet(_BTN_BORRAR_STYLE)
        self.btn_borrar_fechas.setObjectName("btn_borrar_fechas")
        hl4.addWidget(self.btn_borrar_fechas)

        vl8.addWidget(widget_11, 0, QtCore.Qt.AlignLeft)

        self.tabla_historial_registro = QtWidgets.QTableWidget(Page_Hist_Reg)
        self.tabla_historial_registro.setStyleSheet(
            "QTableWidget { font: 10pt 'Roboto'; background-color: rgb(255, 255, 204); border: 1px solid black; }"
            "QHeaderView::section { background-color: white; font: bold 10pt 'Roboto'; border: 1px solid #DDD; }"
            "QTableWidget::item { border: none; padding: 5px; }"
            "QTableWidget::item:selected { background-color: #3399FF; color: white; }")
        self.tabla_historial_registro.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.tabla_historial_registro.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.tabla_historial_registro.setWordWrap(True)
        self.tabla_historial_registro.setRowCount(50)
        self.tabla_historial_registro.setColumnCount(9)
        for i in range(9):
            self.tabla_historial_registro.setHorizontalHeaderItem(i, QtWidgets.QTableWidgetItem())
        self.tabla_historial_registro.setObjectName("tabla_historial_registro")
        self.tabla_historial_registro.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.tabla_historial_registro.verticalHeader().setVisible(False)
        vl8.addWidget(self.tabla_historial_registro)
        return Page_Hist_Reg

    def _crear_pagina_grupos(self):
        Page_grupos = QtWidgets.QWidget()
        Page_grupos.setObjectName("Page_grupos")
        hl2 = QtWidgets.QHBoxLayout(Page_grupos)
        hl2.setContentsMargins(0, 0, 0, 0)
        hl2.setSpacing(20)

        scrollArea = QtWidgets.QScrollArea(Page_grupos)
        scrollArea.setWidgetResizable(True)
        scrollAreaWidgetContents = QtWidgets.QWidget()
        scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, -324, 976, 1390))
        vl11 = QtWidgets.QVBoxLayout(scrollAreaWidgetContents)
        vl11.setContentsMargins(0, 20, 0, 20)
        vl11.setSpacing(40)

        widget_2 = QtWidgets.QWidget(scrollAreaWidgetContents)
        widget_2.setSizePolicy(_sp(_SP_FIXED, _SP_PREF))
        widget_2.setMinimumSize(QtCore.QSize(0, 0))
        widget_2.setStyleSheet("QWidget{ background-color: rgb(178, 210, 201); border-radius: 20px; }")
        widget_2.setObjectName("widget_2")
        vl12 = QtWidgets.QVBoxLayout(widget_2)
        vl12.setContentsMargins(20, 20, 20, 20)
        vl12.setSpacing(16)

        widget_8 = QtWidgets.QWidget(widget_2)
        gl2 = QtWidgets.QGridLayout(widget_8)
        gl2.setContentsMargins(0, 0, 0, 0)
        gl2.setVerticalSpacing(12)
        gl2.setHorizontalSpacing(12)

        self.label_14 = QtWidgets.QLabel(widget_8)
        self.label_14.setFixedHeight(40)
        self.label_14.setFont(_font_verdana())
        self.label_14.setStyleSheet("background-color: rgb(255, 255, 255); border-radius:10px; border:1px solid black; padding-left: 6px;")
        self.label_14.setObjectName("label_14")
        gl2.addWidget(self.label_14, 0, 1, 1, 1)

        self.label_13 = QtWidgets.QLabel(widget_8)
        self.label_13.setFont(_font_verdana_bold())
        self.label_13.setObjectName("label_13")
        gl2.addWidget(self.label_13, 0, 0, 1, 1)

        self.label_17 = QtWidgets.QLabel(widget_8)
        self.label_17.setFont(_font_verdana_bold())
        self.label_17.setObjectName("label_17")
        gl2.addWidget(self.label_17, 2, 0, 1, 1)

        self.label_15 = QtWidgets.QLabel(widget_8)
        self.label_15.setFont(_font_verdana_bold())
        self.label_15.setObjectName("label_15")
        gl2.addWidget(self.label_15, 1, 0, 1, 1)

        self.label_16 = QtWidgets.QLabel(widget_8)
        self.label_16.setSizePolicy(_sp(_SP_PREF, _SP_FIXED))
        self.label_16.setFixedHeight(52)
        self.label_16.setFont(_font_verdana())
        self.label_16.setStyleSheet("background-color: rgb(255, 255, 255); border-radius:10px; border:1px solid black; padding-left: 6px;")
        self.label_16.setObjectName("label_16")
        gl2.addWidget(self.label_16, 1, 1, 1, 1, QtCore.Qt.AlignLeft)

        lineedit_style = "QLineEdit{ font: 10pt \"Verdana\"; background-color: rgb(255, 255, 255); border-radius:10px; border:1px solid black; }"

        self.LineEdit_Responsable = QtWidgets.QLineEdit(widget_8)
        self.LineEdit_Responsable.setMinimumSize(QtCore.QSize(0, 40))
        self.LineEdit_Responsable.setFont(_font_verdana())
        self.LineEdit_Responsable.setStyleSheet(lineedit_style)
        self.LineEdit_Responsable.setObjectName("LineEdit_Responsable")
        gl2.addWidget(self.LineEdit_Responsable, 2, 1, 1, 1)

        self.label_18 = QtWidgets.QLabel(widget_8)
        self.label_18.setFont(_font_verdana_bold())
        self.label_18.setObjectName("label_18")
        gl2.addWidget(self.label_18, 3, 0, 1, 1)

        self.LineEdit_NombreGrupo = QtWidgets.QLineEdit(widget_8)
        self.LineEdit_NombreGrupo.setMinimumSize(QtCore.QSize(0, 40))
        self.LineEdit_NombreGrupo.setFont(_font_verdana())
        self.LineEdit_NombreGrupo.setStyleSheet(lineedit_style)
        self.LineEdit_NombreGrupo.setObjectName("LineEdit_NombreGrupo")
        gl2.addWidget(self.LineEdit_NombreGrupo, 3, 1, 1, 1)

        vl12.addWidget(widget_8)

        self.btn_reg_grupo = QtWidgets.QPushButton(widget_2)
        self.btn_reg_grupo.setMinimumSize(QtCore.QSize(194, 45))
        self.btn_reg_grupo.setStyleSheet("""
QPushButton { background-color: rgb(71, 130, 75); font-family: "Roboto Black"; font-size: 10pt; font-weight: 87; color: rgb(255, 255, 255); border: 2px solid rgb(50, 100, 55); border-radius: 6px; padding: 6px 12px; }
QPushButton:hover { background-color: rgb(60, 115, 65); border-color: rgb(40, 90, 50); }
QPushButton:pressed { background-color: rgb(50, 100, 55); border-color: rgb(30, 80, 45); }
""")
        self.btn_reg_grupo.setObjectName("btn_reg_grupo")
        vl12.addWidget(self.btn_reg_grupo, 0, QtCore.Qt.AlignHCenter)
        vl11.addWidget(widget_2, 0, QtCore.Qt.AlignHCenter)

        self.label_19 = QtWidgets.QLabel(scrollAreaWidgetContents)
        self.label_19.setMinimumSize(QtCore.QSize(0, 40))
        self.label_19.setFont(QtGui.QFont("Roboto", 11, QtGui.QFont.Bold))
        self.label_19.setStyleSheet("background-color: rgb(255, 255, 255); border:3px solid black; border-right-color:0px rgb(255, 255, 255); border-left-color: 0px rgb(255, 255, 255);")
        self.label_19.setAlignment(QtCore.Qt.AlignCenter)
        self.label_19.setObjectName("label_19")
        vl11.addWidget(self.label_19)

        widget_buscar_grupo = QtWidgets.QWidget(scrollAreaWidgetContents)
        widget_buscar_grupo.setMinimumWidth(940)
        hl_buscar_g = QtWidgets.QHBoxLayout(widget_buscar_grupo)
        hl_buscar_g.setContentsMargins(4, 0, 4, 0)
        hl_buscar_g.setSpacing(40)

        _lupa_style  = "border-bottom:1px solid black;"
        _field_style = "border-top:0px; border-bottom:1px solid black;"

        hl_nombre = QtWidgets.QHBoxLayout()
        hl_nombre.setSpacing(0)
        lbl_lupa_nombre = QtWidgets.QLabel(widget_buscar_grupo)
        lbl_lupa_nombre.setMinimumSize(QtCore.QSize(40, 40))
        lbl_lupa_nombre.setStyleSheet(_lupa_style)
        lbl_lupa_nombre.setPixmap(QtGui.QPixmap(get_image_path("lupa_2.png")))
        hl_nombre.addWidget(lbl_lupa_nombre, 0, QtCore.Qt.AlignVCenter)
        self.LineEdit_BuscarNombreGrupo = QtWidgets.QLineEdit(widget_buscar_grupo)
        self.LineEdit_BuscarNombreGrupo.setMinimumSize(QtCore.QSize(300, 40))
        self.LineEdit_BuscarNombreGrupo.setFont(_font_verdana())
        self.LineEdit_BuscarNombreGrupo.setStyleSheet(_field_style)
        self.LineEdit_BuscarNombreGrupo.setObjectName("LineEdit_BuscarNombreGrupo")
        hl_nombre.addWidget(self.LineEdit_BuscarNombreGrupo, 0, QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        hl_buscar_g.addLayout(hl_nombre)

        hl_resp = QtWidgets.QHBoxLayout()
        hl_resp.setSpacing(0)
        lbl_lupa_resp = QtWidgets.QLabel(widget_buscar_grupo)
        lbl_lupa_resp.setMinimumSize(QtCore.QSize(40, 40))
        lbl_lupa_resp.setStyleSheet(_lupa_style)
        lbl_lupa_resp.setPixmap(QtGui.QPixmap(get_image_path("lupa_2.png")))
        hl_resp.addWidget(lbl_lupa_resp, 0, QtCore.Qt.AlignVCenter)
        self.LineEdit_BuscarResponsable = QtWidgets.QLineEdit(widget_buscar_grupo)
        self.LineEdit_BuscarResponsable.setMinimumSize(QtCore.QSize(300, 40))
        self.LineEdit_BuscarResponsable.setFont(_font_verdana())
        self.LineEdit_BuscarResponsable.setStyleSheet(_field_style)
        self.LineEdit_BuscarResponsable.setObjectName("LineEdit_BuscarResponsable")
        hl_resp.addWidget(self.LineEdit_BuscarResponsable, 0, QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        hl_buscar_g.addLayout(hl_resp)

        vl11.addWidget(widget_buscar_grupo, 0, QtCore.Qt.AlignHCenter)

        self.tabla_grupos = QtWidgets.QTableWidget(scrollAreaWidgetContents)
        self.tabla_grupos.setMinimumSize(QtCore.QSize(940, 700))
        self.tabla_grupos.setStyleSheet("font: 10pt \"Verdana\"; background-color: rgb(255, 255, 204); border:1px solid black;")
        self.tabla_grupos.setRowCount(50)
        self.tabla_grupos.setColumnCount(3)
        for i in range(3):
            self.tabla_grupos.setHorizontalHeaderItem(i, QtWidgets.QTableWidgetItem())
        self.tabla_grupos.horizontalHeader().setStretchLastSection(True)
        self.tabla_grupos.verticalHeader().setVisible(False)
        self.tabla_grupos.setObjectName("tabla_grupos")
        vl11.addWidget(self.tabla_grupos, 0, QtCore.Qt.AlignHCenter)

        scrollArea.setWidget(scrollAreaWidgetContents)
        hl2.addWidget(scrollArea)
        return Page_grupos
