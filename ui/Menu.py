from PyQt5 import QtCore, QtGui, QtWidgets
from ui.entradas.Entradas import Entradas
from ui.estado_hotel.Estado_hotel import Estado_hotel
from ui.modificaciones.Modificaciones import Modificaciones
from ui.salidas.Salidas import Salidas
from utils.utils import get_image_path
# Analisis (y matplotlib, que es pesado de importar) se importa de forma
# perezosa en _asegurar_analisis(), solo cuando se visita esa pestaña.

_BTN_STYLE = """
    QPushButton {
        font: 87 12pt "Roboto Black";
        background-color: white;
        border-radius: 25px;
        border: 2px solid transparent;
        text-align: left;
        padding-left: 12px;
    }
    QPushButton:hover {
        border: 3px solid black;
    }
"""

_BTN_ACTIVE_STYLE = """
    QPushButton {
        font: 87 12pt "Roboto Black";
        background-color: white;
        border-radius: 25px;
        border: 3px solid black;
        text-align: left;
        padding-left: 12px;
    }
    QPushButton:hover {
        border: 3px solid black;
    }
"""

_BTN_BOTTOM_STYLE = """
    QPushButton {
        background-color: white;
        font: 11pt 'Roboto';
        border-radius: 10px;
        border: 2px solid transparent;
    }
    QPushButton:hover {
        border: 3px solid black;
    }
    QPushButton:pressed {
        border: 3px solid black;
    }
"""

_BTN_BOTTOM_ACTIVE_STYLE = """
    QPushButton {
        background-color: white;
        font: 11pt 'Roboto';
        border-radius: 10px;
        border: 3px solid black;
    }
    QPushButton:hover {
        border: 3px solid black;
    }
"""


class Ui_Menu(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        self.menu_Entradas      = Entradas()
        self.menu_Estado_hotel  = Estado_hotel()
        self.menu_Modificaciones = Modificaciones()
        self.menu_Salidas       = Salidas()
        self.menu_Analisis      = None   # se crea perezosamente, ver _asegurar_analisis
        self._analisis_creds    = None

        self.resize(984, 810)
        self.gridLayout = QtWidgets.QGridLayout(self)
        self.gridLayout.setContentsMargins(2, 0, 0, 2)
        self.gridLayout.setObjectName("gridLayout")

        self.widget = QtWidgets.QWidget(self)
        self.widget.setStyleSheet("background-color: rgb(85, 255, 255);\n")
        self.widget.setObjectName("widget")

        self.horizontalLayout = QtWidgets.QHBoxLayout(self.widget)
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout.setSpacing(0)
        self.horizontalLayout.setObjectName("horizontalLayout")

        self.widget_2 = QtWidgets.QWidget(self.widget)
        self.widget_2.setMinimumSize(QtCore.QSize(350, 0))
        self.widget_2.setMaximumSize(QtCore.QSize(350, 16777215))
        self.widget_2.setStyleSheet("""
            QWidget#widget_2 {
                background-color: rgb(178, 210, 201);
                border: 3px solid black;
            }
            QWidget#widget_9 {
                background-color: rgb(178, 210, 201);
            }
            QLabel {
                border: 0px solid black;
                background-color: rgb(178, 210, 201);
            }
        """)
        self.widget_2.setObjectName("widget_2")

        self.verticalLayout = QtWidgets.QVBoxLayout(self.widget_2)
        self.verticalLayout.setContentsMargins(4, 4, 4, 4)
        self.verticalLayout.setSpacing(50)
        self.verticalLayout.setObjectName("verticalLayout")

        self.label = QtWidgets.QLabel(self.widget_2)
        self.label.setText("")
        self.label.setPixmap(QtGui.QPixmap(get_image_path("logo_hotel.png")))
        self.label.setAlignment(QtCore.Qt.AlignCenter)
        self.label.setObjectName("label")
        self.verticalLayout.addWidget(self.label)

        font = QtGui.QFont()
        font.setFamily("Roboto Black")
        font.setPointSize(12)
        font.setWeight(10)

        self.entrada_btn = self._make_btn("entrada_btn", font, "entradas.svg")
        self.verticalLayout.addWidget(self.entrada_btn, 0, QtCore.Qt.AlignHCenter)

        self.salida_btn = self._make_btn("salida_btn", font, "check-out.svg")
        self.verticalLayout.addWidget(self.salida_btn, 0, QtCore.Qt.AlignHCenter)

        self.Estado_hotel_btn = self._make_btn("Estado_hotel_btn", font, "reportes.svg")
        self.verticalLayout.addWidget(self.Estado_hotel_btn, 0, QtCore.Qt.AlignHCenter)

        self.analisis_btn = self._make_btn("analisis_btn", font, "analisis.svg")
        self.verticalLayout.addWidget(self.analisis_btn, 0, QtCore.Qt.AlignHCenter)

        spacerItem = QtWidgets.QSpacerItem(
            20, 40, QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.MinimumExpanding)
        self.verticalLayout.addItem(spacerItem)

        self.widget_9 = QtWidgets.QWidget(self.widget_2)
        self.widget_9.setObjectName("widget_9")
        self.horizontalLayout_2 = QtWidgets.QHBoxLayout(self.widget_9)
        self.horizontalLayout_2.setObjectName("horizontalLayout_2")

        self.salir_btn = QtWidgets.QPushButton(self.widget_9)
        self.salir_btn.setMinimumSize(QtCore.QSize(0, 50))
        self.salir_btn.setStyleSheet(_BTN_BOTTOM_STYLE)
        self.salir_btn.setObjectName("salir_btn")
        self.horizontalLayout_2.addWidget(self.salir_btn)

        self.modificar_btn = QtWidgets.QPushButton(self.widget_9)
        self.modificar_btn.setMinimumSize(QtCore.QSize(0, 50))
        self.modificar_btn.setStyleSheet(_BTN_BOTTOM_STYLE)
        self.modificar_btn.setObjectName("modificar_btn")
        self.horizontalLayout_2.addWidget(self.modificar_btn)

        self.verticalLayout.addWidget(self.widget_9)
        self.horizontalLayout.addWidget(self.widget_2)

        self.Mostrar_menu = QtWidgets.QStackedWidget(self.widget)
        self.horizontalLayout.addWidget(self.Mostrar_menu)
        self.gridLayout.addWidget(self.widget, 0, 0, 1, 1)

        self.Mostrar_menu.addWidget(self.menu_Entradas)       # índice 0
        self.Mostrar_menu.addWidget(self.menu_Salidas)        # índice 1
        self.Mostrar_menu.addWidget(self.menu_Estado_hotel)   # índice 2
        self.Mostrar_menu.addWidget(self.menu_Modificaciones) # índice 3
        # índice 4 (Analisis) se agrega perezosamente en _asegurar_analisis

        self.entrada_btn.clicked.connect(self.mostarMenuEntradas)
        self.modificar_btn.clicked.connect(self.mostarMenuModificaciones)
        self.salida_btn.clicked.connect(self.mostarMenuSalidas)
        self.Estado_hotel_btn.clicked.connect(self.mostarMenuEstadoHotel)
        self.analisis_btn.clicked.connect(self.mostarMenuAnalisis)

        self._nav_btns = [
            self.entrada_btn,
            self.salida_btn,
            self.Estado_hotel_btn,
            self.analisis_btn,
            self.modificar_btn,
        ]
        self._set_active_btn(self.entrada_btn)

        self.retranslateUi()
        QtCore.QMetaObject.connectSlotsByName(self)

        # Al cambiar un precio se refresca la tabla de habitaciones disponibles.
        self.menu_Modificaciones.precios_actualizados.connect(
            self.menu_Entradas.actualizar_tabla_habitaciones_disp)

    def _make_btn(self, name, font, svg_file):
        btn = QtWidgets.QPushButton(self.widget_2)
        btn.setMinimumSize(QtCore.QSize(300, 70))
        btn.setMaximumSize(QtCore.QSize(330, 16777215))
        btn.setFont(font)
        btn.setStyleSheet(_BTN_STYLE)
        icon = QtGui.QIcon()
        icon.addPixmap(
            QtGui.QPixmap(get_image_path(svg_file)),
            QtGui.QIcon.Normal, QtGui.QIcon.Off)
        btn.setIcon(icon)
        btn.setIconSize(QtCore.QSize(44, 44))
        btn.setObjectName(name)
        return btn

    def _set_active_btn(self, active_btn):
        bottom_btns = {self.modificar_btn}
        for btn in self._nav_btns:
            if btn in bottom_btns:
                btn.setStyleSheet(_BTN_BOTTOM_ACTIVE_STYLE if btn is active_btn else _BTN_BOTTOM_STYLE)
            else:
                btn.setStyleSheet(_BTN_ACTIVE_STYLE if btn is active_btn else _BTN_STYLE)

    def mostarMenuEntradas(self):
        self.Mostrar_menu.setCurrentIndex(0)
        self._set_active_btn(self.entrada_btn)

    def mostarMenuSalidas(self):
        self.Mostrar_menu.setCurrentIndex(1)
        self._set_active_btn(self.salida_btn)

    def mostarMenuEstadoHotel(self):
        self.Mostrar_menu.setCurrentIndex(2)
        self._set_active_btn(self.Estado_hotel_btn)

    def mostarMenuModificaciones(self):
        self.Mostrar_menu.setCurrentIndex(3)
        self._set_active_btn(self.modificar_btn)

    def _asegurar_analisis(self):
        """Crea el widget de Analisis (e importa matplotlib) hasta que se
        necesita por primera vez, en vez de al arrancar la app."""
        if self.menu_Analisis is None:
            from ui.analisis.Analisis import Analisis
            self.menu_Analisis = Analisis()
            self.Mostrar_menu.addWidget(self.menu_Analisis)  # índice 4
            if self._analisis_creds:
                self.menu_Analisis.set_credentials(*self._analisis_creds)
        return self.menu_Analisis

    def set_credenciales_analisis(self, username, password):
        self._analisis_creds = (username, password)
        if self.menu_Analisis is not None:
            self.menu_Analisis.set_credentials(username, password)

    def mostarMenuAnalisis(self):
        analisis = self._asegurar_analisis()
        self.Mostrar_menu.setCurrentIndex(4)
        self._set_active_btn(self.analisis_btn)
        if not analisis._graficas_cargadas:
            # Primera vez que se entra a ANALISIS: precarga las 4 graficas de
            # una vez (tarda un poco aqui), para que despues cada apartado
            # (Ocupacion, Ingresos, Habitaciones, Temporadas) ya este listo
            # y no tenga que cargar de nuevo al hacerle click por primera vez.
            analisis.actualizar_graficas()

    def set_credentials(self, username, password):
        self.menu_Estado_hotel.set_credentials(username, password)
        self.menu_Estado_hotel.precargar_vistas()
        self.set_credenciales_analisis(username, password)

    def retranslateUi(self):
        _translate = QtCore.QCoreApplication.translate
        self.setWindowTitle(_translate("Menu", "Form"))
        self.entrada_btn.setText(_translate("Menu", "ENTRADAS"))
        self.salida_btn.setText(_translate("Menu", "SALIDAS"))
        self.Estado_hotel_btn.setText(_translate("Menu", "REPORTES"))
        self.analisis_btn.setText(_translate("Menu", "ANÁLISIS"))
        self.salir_btn.setText(_translate("Menu", "SALIR"))
        self.modificar_btn.setText(_translate("Menu", "MODIFICAR"))
