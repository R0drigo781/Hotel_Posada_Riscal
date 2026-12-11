from PyQt5 import QtCore, QtGui, QtWidgets
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from utils.utils import get_image_path
from ui.comun import marcar_boton_activo



def _combo_style():
    arrow = get_image_path("arrow_down.svg").replace("\\", "/")
    return f"""
    QComboBox {{
        font: 9pt 'Roboto';
        border: 2px solid rgb(50, 100, 180);
        border-radius: 5px;
        padding: 2px 22px 2px 8px;
        background: white;
        color: #333;
        min-width: 80px;
    }}
    QComboBox::drop-down {{
        subcontrol-origin: padding;
        subcontrol-position: top right;
        width: 22px;
        border-left: 1px solid rgb(180, 210, 240);
        border-top-right-radius: 3px;
        border-bottom-right-radius: 3px;
    }}
    QComboBox::down-arrow {{
        image: url({arrow});
        width: 10px;
        height: 6px;
    }}
    QComboBox QAbstractItemView {{
        border: 1px solid #aaa;
        selection-background-color: rgb(50, 100, 180);
        selection-color: white;
    }}
"""

_REFRESH_STYLE = """
    QPushButton {
        background-color: rgb(100, 160, 140);
        color: white;
        border-radius: 6px;
        font: bold 9pt 'Roboto';
        padding: 4px 14px;
    }
    QPushButton:hover {
        background-color: rgb(70, 130, 110);
    }
"""


class AnalisisUIPaginasMixin:

    def _build_nav_bar(self):
        self.widget_4 = QtWidgets.QWidget(self.widget_3)
        self.widget_4.setMinimumSize(QtCore.QSize(0, 145))
        self.widget_4.setMaximumSize(QtCore.QSize(16777215, 145))
        self.widget_4.setStyleSheet("background-color: rgb(178, 210, 201);")
        self.widget_4.setObjectName("widget_4")

        hlay = QtWidgets.QHBoxLayout(self.widget_4)
        hlay.setContentsMargins(10, 8, 10, 8)
        hlay.setSpacing(8)

        self.btn_nav_ocupacion    = self._crear_btn_nav("btn_nav_ocupacion",    "OCUPACIÓN",    "ocupacion.svg")
        self.btn_nav_ingresos     = self._crear_btn_nav("btn_nav_ingresos",     "INGRESOS",     "ingresos.svg")
        self.btn_nav_habitaciones = self._crear_btn_nav("btn_nav_habitaciones", "HABITACIONES", "habitaciones.svg")
        self.btn_nav_temporadas   = self._crear_btn_nav("btn_nav_temporadas",   "TEMPORADAS",   "temporadas.svg")

        for btn in [self.btn_nav_ocupacion, self.btn_nav_ingresos,
                    self.btn_nav_habitaciones, self.btn_nav_temporadas]:
            hlay.addWidget(btn)

    def _crear_btn_nav(self, name, text, svg_file=None):
        widget = QtWidgets.QWidget(self.widget_4)
        widget.setObjectName(name)
        widget.setStyleSheet(f"""
            QWidget#{name} {{
                border-radius: 10px;
                background-color: white;
                border: 2px solid transparent;
            }}
            QWidget#{name}:hover {{ border: 3px solid black; }}
        """)

        layout = QtWidgets.QVBoxLayout(widget)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(4)

        label_texto = QtWidgets.QLabel(text)
        label_texto.setFont(QtGui.QFont("Roboto", 10, QtGui.QFont.Bold))
        label_texto.setAlignment(QtCore.Qt.AlignCenter)
        label_texto.setStyleSheet("background-color: transparent; border: none;")
        layout.addWidget(label_texto)

        if svg_file:
            label_icono = QtWidgets.QLabel()
            pixmap = QtGui.QPixmap(get_image_path(svg_file))
            label_icono.setPixmap(
                pixmap.scaled(72, 72, QtCore.Qt.KeepAspectRatio,
                              QtCore.Qt.SmoothTransformation))
            label_icono.setAlignment(QtCore.Qt.AlignCenter)
            label_icono.setStyleSheet("background-color: transparent; border: none;")
            layout.addWidget(label_icono)

        return widget

    def _set_active_nav(self, active_btn):
        marcar_boton_activo([self.btn_nav_ocupacion, self.btn_nav_ingresos,
                             self.btn_nav_habitaciones, self.btn_nav_temporadas], active_btn)

    def _conectar_actualizar(self, btn, on_refresh):
        _busy = (
            "QPushButton { background-color: #cccccc; color: #666666; "
            "border-radius: 6px; font: bold 9pt 'Roboto'; padding: 4px 14px; }"
        )
        def handler():
            btn.setEnabled(False)
            btn.setText("Actualizando...")
            btn.setStyleSheet(_busy)
            QtWidgets.QApplication.processEvents()
            try:
                on_refresh()
            finally:
                btn.setEnabled(True)
                btn.setText("  Actualizar")
                btn.setStyleSheet(_REFRESH_STYLE)
        btn.clicked.connect(handler)

    def _crear_canvas(self, figsize=(10, 6)):
        fig = Figure(figsize=figsize, dpi=100)
        canvas = FigureCanvas(fig)
        canvas.setMinimumSize(300, 300)
        return canvas

    def _crear_pagina_con_canvas(self, canvas, on_refresh):
        page = QtWidgets.QWidget()
        page.setStyleSheet("background-color: white;")
        vlay = QtWidgets.QVBoxLayout(page)
        vlay.setContentsMargins(10, 6, 10, 10)
        vlay.setSpacing(4)

        top = QtWidgets.QWidget()
        top.setMaximumHeight(40)
        top_lay = QtWidgets.QHBoxLayout(top)
        top_lay.setContentsMargins(0, 0, 0, 0)
        top_lay.addStretch()

        btn_refresh = QtWidgets.QPushButton("  Actualizar")
        btn_refresh.setFixedHeight(32)
        btn_refresh.setMinimumWidth(130)
        btn_refresh.setStyleSheet(_REFRESH_STYLE)
        self._conectar_actualizar(btn_refresh, on_refresh)
        top_lay.addWidget(btn_refresh)

        vlay.addWidget(top)
        vlay.addWidget(canvas)
        return page

    def _crear_pagina_ocupacion(self):
        self.canvas_ocupacion = self._crear_canvas()
        return self._crear_pagina_con_filtro_año(
            self.canvas_ocupacion,
            lambda: self._forzar_recarga('ocupacion', self._cargar_ocupacion),
            'combo_año1_ocup', 'combo_año2_ocup',
            self._on_combo_ocup_changed
        )

    def _crear_pagina_ingresos(self):
        self.canvas_ingresos = self._crear_canvas()
        return self._crear_pagina_con_filtro_año(
            self.canvas_ingresos,
            lambda: self._forzar_recarga('ingresos', self._cargar_ingresos),
            'combo_año1_ing', 'combo_año2_ing',
            self._on_combo_ing_changed
        )

    def _crear_pagina_con_filtro_año(self, canvas, on_refresh,
                                      combo1_attr, combo2_attr, on_change):
        page = QtWidgets.QWidget()
        page.setStyleSheet("background-color: white;")
        vlay = QtWidgets.QVBoxLayout(page)
        vlay.setContentsMargins(10, 6, 10, 10)
        vlay.setSpacing(4)

        top = QtWidgets.QWidget()
        top.setMaximumHeight(44)
        top_lay = QtWidgets.QHBoxLayout(top)
        top_lay.setContentsMargins(0, 0, 0, 0)
        top_lay.setSpacing(8)

        lbl1 = QtWidgets.QLabel("Año:")
        lbl1.setStyleSheet(
            "font: bold 9pt 'Roboto'; color: #444; "
            "background: transparent; border: none;")
        top_lay.addWidget(lbl1)

        combo1 = QtWidgets.QComboBox()
        combo1.setFixedSize(90, 30)
        combo1.setStyleSheet(_combo_style())
        setattr(self, combo1_attr, combo1)
        combo1.currentTextChanged.connect(on_change)
        top_lay.addWidget(combo1)

        lbl2 = QtWidgets.QLabel("hasta:")
        lbl2.setStyleSheet(
            "font: 9pt 'Roboto'; color: #666; "
            "background: transparent; border: none;")
        top_lay.addWidget(lbl2)

        combo2 = QtWidgets.QComboBox()
        combo2.setFixedSize(90, 30)
        combo2.setStyleSheet(_combo_style())
        setattr(self, combo2_attr, combo2)
        combo2.currentTextChanged.connect(on_change)
        top_lay.addWidget(combo2)

        top_lay.addStretch()

        btn_refresh = QtWidgets.QPushButton("  Actualizar")
        btn_refresh.setFixedHeight(32)
        btn_refresh.setMinimumWidth(120)
        btn_refresh.setStyleSheet(_REFRESH_STYLE)
        self._conectar_actualizar(btn_refresh, on_refresh)
        top_lay.addWidget(btn_refresh)

        vlay.addWidget(top)
        vlay.addWidget(canvas)
        return page

    def _poblar_combos_años(self, combo1, combo2, años):
        """Populate year dropdowns; second combo has a blank first option."""
        sel1 = combo1.currentText()
        sel2 = combo2.currentText()

        combo1.blockSignals(True)
        combo2.blockSignals(True)

        combo1.clear()
        combo2.clear()
        combo2.addItem("")

        for a in años:
            combo1.addItem(str(a))
            combo2.addItem(str(a))

        idx1 = combo1.findText(sel1)
        combo1.setCurrentIndex(max(0, idx1))

        idx2 = combo2.findText(sel2)
        combo2.setCurrentIndex(max(0, idx2))

        combo1.blockSignals(False)
        combo2.blockSignals(False)

    def _crear_pagina_habitaciones(self):
        self.canvas_habitaciones = self._crear_canvas(figsize=(10, 6))

        page = QtWidgets.QWidget()
        page.setStyleSheet("background-color: white;")
        vlay = QtWidgets.QVBoxLayout(page)
        vlay.setContentsMargins(10, 6, 10, 10)
        vlay.setSpacing(4)

        # ── top bar: mode toggle | sort combos | actualizar ──────────────────
        top = QtWidgets.QWidget()
        top.setFixedHeight(50)
        top.setStyleSheet(
            "background-color: #eef2fb; border-radius: 8px;")
        top_lay = QtWidgets.QHBoxLayout(top)
        top_lay.setContentsMargins(10, 6, 10, 6)
        top_lay.setSpacing(8)

        _modo_activo = ("background-color: rgb(50,120,100); color: white; "
                        "border-radius: 6px; font: bold 9pt 'Roboto'; "
                        "padding: 4px 14px; border: 2px solid rgb(40,100,80);")
        _modo_inactivo = ("background-color: white; color: rgb(50,120,100); "
                          "border-radius: 6px; font: bold 9pt 'Roboto'; "
                          "padding: 4px 14px; border: 2px solid rgb(50,120,100);")
        _sort_activo_combo = (
            "QComboBox { background-color: rgb(50,100,180); color: white; "
            "border-radius: 5px; font: bold 8pt 'Roboto'; "
            "padding: 3px 10px; border: none; min-width: 150px; }"
            "QComboBox::drop-down { border: none; width: 0; }"
            "QComboBox QAbstractItemView { background: white; color: #333; "
            "selection-background-color: rgb(50,100,180); selection-color: white; border: 1px solid #aaa; }")
        _sort_inactivo_combo = (
            "QComboBox { background-color: white; color: rgb(50,100,180); "
            "border-radius: 5px; font: bold 8pt 'Roboto'; "
            "padding: 3px 10px; border: 2px solid rgb(50,100,180); min-width: 150px; }"
            "QComboBox::drop-down { border: none; width: 0; }"
            "QComboBox QAbstractItemView { background: white; color: #333; "
            "selection-background-color: rgb(50,100,180); selection-color: white; border: 1px solid #aaa; }")

        self.btn_hab_rentas = QtWidgets.QPushButton("Veces Rentadas")
        self.btn_hab_rentas.setFixedHeight(32)
        self.btn_hab_rentas.setStyleSheet(_modo_activo)
        self.btn_hab_rentas.clicked.connect(lambda: self._toggle_hab_modo('rentas'))
        top_lay.addWidget(self.btn_hab_rentas)

        self.btn_hab_ingresos = QtWidgets.QPushButton("Ingresos Generados")
        self.btn_hab_ingresos.setFixedHeight(32)
        self.btn_hab_ingresos.setStyleSheet(_modo_inactivo)
        self.btn_hab_ingresos.clicked.connect(lambda: self._toggle_hab_modo('ingresos'))
        top_lay.addWidget(self.btn_hab_ingresos)

        # separator
        sep = QtWidgets.QFrame()
        sep.setFrameShape(QtWidgets.QFrame.VLine)
        sep.setStyleSheet("color: #ccc;")
        sep.setFixedHeight(28)
        top_lay.addWidget(sep)

        lbl_ord = QtWidgets.QLabel("Ordenar:")
        lbl_ord.setStyleSheet(
            "font: 9pt 'Roboto'; color: #555; background: transparent; border: none;")
        top_lay.addWidget(lbl_ord)

        self.combo_sort_num = QtWidgets.QComboBox()
        self.combo_sort_num.addItems(["No. Habitación: Ascendente ▲", "No. Habitación: Descendente ▼"])
        self.combo_sort_num.setFixedHeight(30)
        self.combo_sort_num.setStyleSheet(_sort_inactivo_combo)
        self.combo_sort_num.activated.connect(
            lambda i: self._set_hab_sort('num', 'asc' if i == 0 else 'desc'))
        top_lay.addWidget(self.combo_sort_num)

        self.combo_sort_val = QtWidgets.QComboBox()
        self.combo_sort_val.addItems(["Valor: Ascendente ▲", "Valor: Descendente ▼"])
        self.combo_sort_val.setCurrentIndex(1)
        self.combo_sort_val.setFixedHeight(30)
        self.combo_sort_val.setStyleSheet(_sort_activo_combo)
        self.combo_sort_val.activated.connect(
            lambda i: self._set_hab_sort('valor', 'asc' if i == 0 else 'desc'))
        top_lay.addWidget(self.combo_sort_val)

        top_lay.addStretch()

        btn_refresh = QtWidgets.QPushButton("  Actualizar")
        btn_refresh.setFixedHeight(32)
        btn_refresh.setMinimumWidth(120)
        btn_refresh.setStyleSheet(_REFRESH_STYLE)
        self._conectar_actualizar(
            btn_refresh,
            lambda: self._forzar_recarga('habitaciones', self._cargar_habitaciones))
        top_lay.addWidget(btn_refresh)

        vlay.addWidget(top)

        # ── scroll area ───────────────────────────────────────────────────────
        self.scroll_habitaciones = QtWidgets.QScrollArea()
        self.scroll_habitaciones.setWidgetResizable(False)
        self.scroll_habitaciones.setHorizontalScrollBarPolicy(
            QtCore.Qt.ScrollBarAlwaysOff)
        self.scroll_habitaciones.setVerticalScrollBarPolicy(
            QtCore.Qt.ScrollBarAsNeeded)
        self.scroll_habitaciones.setStyleSheet(
            "QScrollArea { border: none; background: white; }")
        self.scroll_habitaciones.setWidget(self.canvas_habitaciones)
        vlay.addWidget(self.scroll_habitaciones)

        return page

    def _crear_pagina_temporadas(self):
        self.canvas_temporadas = self._crear_canvas()
        return self._crear_pagina_con_canvas(
            self.canvas_temporadas,
            lambda: self._forzar_recarga('temporadas', self._cargar_temporadas)
        )
