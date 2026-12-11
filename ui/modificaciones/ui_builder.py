from PyQt5 import QtCore, QtGui, QtWidgets
from utils.utils import get_image_path


class ModificacionesUIMixin:

    def _setup_ui(self):
        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        self._crear_botones_superiores()
        self._crear_titulo("RESERVACIONES")
        self._crear_layout_busqueda()
        self._crear_tabla_reservaciones()

    def _crear_boton_icono(self, texto, ruta_icono):
        btn = QtWidgets.QWidget()
        btn.setFixedSize(210, 160)
        btn.setStyleSheet("background: #d3d3d3; border-radius: 20px;")
        layout = QtWidgets.QVBoxLayout(btn)
        label = QtWidgets.QLabel(texto)
        label.setAlignment(QtCore.Qt.AlignCenter)
        label.setFont(QtGui.QFont("Roboto Black", 11, QtGui.QFont.Bold))
        icono = QtWidgets.QLabel()
        icono.setPixmap(QtGui.QPixmap(ruta_icono).scaled(64, 64, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
        icono.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(label)
        layout.addWidget(icono)
        return btn

    def _crear_botones_superiores(self):
        contenedor = QtWidgets.QWidget()
        contenedor.setStyleSheet("background-color: white;")
        layout = QtWidgets.QHBoxLayout(contenedor)
        layout.setContentsMargins(0, 15, 0, 15)
        layout.setSpacing(50)
        layout.setAlignment(QtCore.Qt.AlignCenter)

        self.btn_deshacer = self._crear_boton_icono("DESHACER", get_image_path("deshacer.png"))
        self.btn_eliminar = self._crear_boton_icono("ELIMINAR", get_image_path("eliminar.png"))
        self.btn_modificar = self._crear_boton_icono("MODIFICAR", get_image_path("editar.png"))
        self.btn_guardar = self._crear_boton_icono("GUARDAR", get_image_path("guardar.png"))
        self.btn_abonar = self._crear_boton_icono("ABONAR", get_image_path("abono.png"))
        self.btn_precio = self._crear_boton_icono("PRECIO", get_image_path("editar.png"))

        layout.addWidget(self.btn_eliminar)
        layout.addWidget(self.btn_modificar)
        layout.addWidget(self.btn_guardar)
        layout.addWidget(self.btn_deshacer)
        layout.addWidget(self.btn_abonar)
        layout.addWidget(self.btn_precio)
        self.btn_precio.setVisible(False)
        self.main_layout.addWidget(contenedor)

        self.btn_eliminar.mousePressEvent = self.eliminar_reservacion
        self.btn_modificar.mousePressEvent = lambda event: self.modificar_reservacion()
        self.btn_guardar.mousePressEvent = self.guardar_cambios
        self.btn_deshacer.mousePressEvent = self.deshacer_cambios
        self.btn_abonar.mousePressEvent = self.registrar_abono
        self.btn_precio.mousePressEvent = self.abrir_dialogo_precio

    def _crear_titulo(self, texto):
        titulo = QtWidgets.QLabel(texto)
        titulo.setMinimumHeight(45)
        titulo.setAlignment(QtCore.Qt.AlignCenter)
        titulo.setFont(QtGui.QFont("Roboto", 14, QtGui.QFont.Bold))
        titulo.setStyleSheet("background:white; border-top:2px solid black; border-bottom:2px solid black;")
        self.main_layout.addWidget(titulo)

    def _crear_layout_busqueda(self):
        contenedor = QtWidgets.QWidget()
        contenedor.setStyleSheet("background:white;")
        layout = QtWidgets.QHBoxLayout(contenedor)
        layout.setContentsMargins(0, 15, 0, 15)
        layout.setSpacing(30)
        layout.setAlignment(QtCore.Qt.AlignCenter)

        self.btn_fecha_inicio = QtWidgets.QPushButton("📅 Fecha inicio")
        self.btn_fecha_inicio.setFixedSize(160, 40)
        self.btn_fecha_inicio.setStyleSheet("font: 10pt 'Roboto'; background-color: white; border: 1px solid black;")
        self.btn_fecha_inicio.clicked.connect(self.mostrar_calendario_inicio)

        self.btn_fecha_fin = QtWidgets.QPushButton("📅 Fecha fin")
        self.btn_fecha_fin.setFixedSize(160, 40)
        self.btn_fecha_fin.setStyleSheet("font: 10pt 'Roboto'; background-color: white; border: 1px solid black;")
        self.btn_fecha_fin.clicked.connect(self.mostrar_calendario_fin)

        self.btn_filtrar = QtWidgets.QPushButton("🔍 Filtrar")
        self.btn_filtrar.setFixedSize(140, 40)
        self.btn_filtrar.setStyleSheet("""
            QPushButton { font: 11pt 'Roboto'; background-color: #4CAF50; color: white; border-radius: 8px; }
            QPushButton:hover { background-color: #45a049; }
        """)
        self.btn_filtrar.clicked.connect(self.filtrar_por_fecha)

        layout.addWidget(self.btn_fecha_inicio)
        layout.addWidget(self.btn_fecha_fin)
        layout.addWidget(self.btn_filtrar)
        self.main_layout.addWidget(contenedor)

        self.btn_fecha_inicio.setText(f"📅 {self.fecha_inicio_valor.toString('dd-MM-yyyy')}")
        self.btn_fecha_fin.setText(f"📅 {self.fecha_fin_valor.toString('dd-MM-yyyy')}")

    def _crear_tabla_reservaciones(self):
        self.tabla = QtWidgets.QTableWidget()
        self.tabla.setRowCount(30)
        self.tabla.setColumnCount(8)
        self.tabla.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.tabla.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.tabla.setWordWrap(True)
        self.tabla.setStyleSheet("""
            QTableWidget { font: 10pt 'Roboto'; background-color: #FAFFED; border: 1px solid #CCC; }
            QHeaderView::section { background-color: white; font: bold 10pt 'Roboto'; border: 1px solid #DDD; }
            QTableWidget::item { border: none; padding: 5px; }
            QTableWidget::item:selected { background-color: #3399FF; color: white; }
        """)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setHorizontalHeaderLabels(["ID", "Habitación", "Responsable", "Tipo de habitación", "Grupo", "Entrada", "Salida", "Costo total"])
        self.tabla.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.main_layout.addWidget(self.tabla)

    # ── button state helpers ──────────────────────────────────────────────────

    def _get_btn_label(self, btn):
        for lbl in btn.findChildren(QtWidgets.QLabel):
            if lbl.text() and lbl.pixmap() is None:
                return lbl
        return None

    def _btn_set_busy(self, btn, texto="Procesando..."):
        lbl = self._get_btn_label(btn)
        if lbl:
            lbl.setText(texto)
        btn.setStyleSheet("background: #a0a0a0; border-radius: 20px;")

    def _btn_set_normal(self, btn, texto):
        lbl = self._get_btn_label(btn)
        if lbl:
            lbl.setText(texto)
        btn.setStyleSheet("background: #d3d3d3; border-radius: 20px;")

    def _btn_flash(self, btn, duracion_ms=350):
        btn.setStyleSheet("background: #70c870; border-radius: 20px;")
        QtCore.QTimer.singleShot(
            duracion_ms,
            lambda: btn.setStyleSheet("background: #d3d3d3; border-radius: 20px;")
        )

    # ─────────────────────────────────────────────────────────────────────────

    def _crear_botones_guardado(self):
        contenedor = QtWidgets.QWidget()
        contenedor.setStyleSheet("background-color: white;")
        layout = QtWidgets.QHBoxLayout(contenedor)
        layout.setContentsMargins(0, 15, 0, 15)
        layout.setSpacing(50)
        layout.setAlignment(QtCore.Qt.AlignCenter)
        self.btn_guardar = self._crear_boton_icono("GUARDAR", get_image_path("guardar.png"))
        self.btn_deshacer = self._crear_boton_icono("DESHACER", get_image_path("deshacer.png"))
        layout.addWidget(self.btn_guardar)
        layout.addWidget(self.btn_deshacer)
        self.main_layout.addWidget(contenedor)
