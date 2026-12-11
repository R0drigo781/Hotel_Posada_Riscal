from PyQt5 import QtCore, QtGui, QtWidgets
from ui.analisis.logica import AnalisisLogicaMixin
from ui.analisis.ui_paginas import AnalisisUIPaginasMixin


class Analisis(AnalisisLogicaMixin, AnalisisUIPaginasMixin, QtWidgets.QWidget):

    def __init__(self):
        super().__init__()
        self.username = None
        self.password = None
        self._graficas_cargadas   = set()
        self._hab_modo            = 'rentas'
        self._hab_sort_key        = 'valor'   # 'num' | 'valor'
        self._hab_sort_dir        = 'desc'    # 'asc'  | 'desc'
        self._datos_habitaciones  = None
        self._datos_ocupacion     = None
        self._datos_ingresos      = None
        self._datos_temporadas    = None

        self.resize(1001, 795)

        self.gridLayout = QtWidgets.QGridLayout(self)
        self.gridLayout.setContentsMargins(2, 0, 0, 2)
        self.gridLayout.setObjectName("gridLayout")

        self.widget = QtWidgets.QWidget(self)
        self.widget.setStyleSheet("background-color: rgb(85, 255, 255);")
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

        # Barra de navegación
        self._build_nav_bar()
        self.verticalLayout_2.addWidget(self.widget_4)

        # Título
        self.label_8 = QtWidgets.QLabel(self.widget_3)
        self.label_8.setMinimumSize(QtCore.QSize(0, 40))
        self.label_8.setFont(QtGui.QFont("Roboto", 11, QtGui.QFont.Bold))
        self.label_8.setStyleSheet(
            "background-color: rgb(255, 255, 255);"
            "border: 3px solid black;"
            "border-right-color: rgba(0,0,0,0);"
            "border-left-color: rgba(0,0,0,0);"
        )
        self.label_8.setAlignment(QtCore.Qt.AlignCenter)
        self.label_8.setText("OCUPACIÓN POR MES")
        self.verticalLayout_2.addWidget(self.label_8)

        # Páginas con gráficas
        self.stackedWidget = QtWidgets.QStackedWidget(self.widget_3)
        self.stackedWidget.setObjectName("stackedWidget")

        self.stackedWidget.addWidget(self._crear_pagina_ocupacion())
        self.stackedWidget.addWidget(self._crear_pagina_ingresos())
        self.stackedWidget.addWidget(self._crear_pagina_habitaciones())
        self.stackedWidget.addWidget(self._crear_pagina_temporadas())

        self.verticalLayout_2.addWidget(self.stackedWidget)
        self.horizontalLayout.addWidget(self.widget_3)
        self.gridLayout.addWidget(self.widget, 0, 0, 1, 1)

        self.stackedWidget.setCurrentIndex(0)
        self._setup_connections()
        self._set_active_nav(self.btn_nav_ocupacion)

    def _setup_connections(self):
        self.btn_nav_ocupacion.mousePressEvent    = self._nav_ocupacion
        self.btn_nav_ingresos.mousePressEvent     = self._nav_ingresos
        self.btn_nav_habitaciones.mousePressEvent = self._nav_habitaciones
        self.btn_nav_temporadas.mousePressEvent   = self._nav_temporadas

    def _cargar_si_necesario(self, key, fn):
        if key not in self._graficas_cargadas:
            fn()
            self._graficas_cargadas.add(key)

    def actualizar_graficas(self):
        """Called on login — fetches all 4 charts in parallel via background thread."""
        self._graficas_cargadas.clear()
        if self.username:
            self._iniciar_precarga()

    def _nav_ocupacion(self, event=None):
        self.stackedWidget.setCurrentIndex(0)
        self.label_8.setText("OCUPACIÓN POR MES")
        self._set_active_nav(self.btn_nav_ocupacion)
        if self.username:
            if 'ocupacion' in self._graficas_cargadas:
                QtCore.QTimer.singleShot(0, self._dibujar_ocupacion)
            else:
                self._cargar_si_necesario('ocupacion', self._cargar_ocupacion)

    def _nav_ingresos(self, event=None):
        self.stackedWidget.setCurrentIndex(1)
        self.label_8.setText("INGRESOS POR MES")
        self._set_active_nav(self.btn_nav_ingresos)
        if self.username:
            if 'ingresos' in self._graficas_cargadas:
                QtCore.QTimer.singleShot(0, self._dibujar_ingresos)
            else:
                self._cargar_si_necesario('ingresos', self._cargar_ingresos)

    def _nav_habitaciones(self, event=None):
        self.stackedWidget.setCurrentIndex(2)
        self.label_8.setText("HABITACIONES MÁS RENTADAS")
        self._set_active_nav(self.btn_nav_habitaciones)
        if self.username:
            if 'habitaciones' in self._graficas_cargadas:
                # Defer one event-loop tick so the page layout settles and
                # scroll_habitaciones.viewport().width() returns the real value.
                QtCore.QTimer.singleShot(0, self._dibujar_habitaciones)
            else:
                self._cargar_si_necesario('habitaciones', self._cargar_habitaciones)

    def _nav_temporadas(self, event=None):
        self.stackedWidget.setCurrentIndex(3)
        self.label_8.setText("TEMPORADAS ALTAS Y BAJAS")
        self._set_active_nav(self.btn_nav_temporadas)
        if self.username:
            if 'temporadas' in self._graficas_cargadas:
                QtCore.QTimer.singleShot(0, self._dibujar_temporadas)
            else:
                self._cargar_si_necesario('temporadas', self._cargar_temporadas)

    def _forzar_recarga(self, key, fn):
        """Called by each 'Actualizar' button — bypasses cache for that chart."""
        self._graficas_cargadas.discard(key)
        self._cargar_si_necesario(key, fn)
