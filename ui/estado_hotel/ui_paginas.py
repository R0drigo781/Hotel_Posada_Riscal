from PyQt5 import QtCore, QtGui, QtWidgets

from ui.comun import crear_calendario


class EstadoHotelUIPaginasMixin:

    def crear_boton_con_icono(self, texto, icono_path, object_name):
        widget = QtWidgets.QWidget()
        widget.setObjectName(object_name)
        widget.setStyleSheet(f'''
            QWidget {{
                border-radius:10px;
                background-color: white;
            }}
            QWidget#{object_name}:hover {{
                border:3px solid black;
            }}
        ''')
        layout = QtWidgets.QVBoxLayout(widget)
        label_texto = QtWidgets.QLabel(texto)
        label_texto.setFont(QtGui.QFont("Roboto", 11, QtGui.QFont.Bold))
        label_texto.setAlignment(QtCore.Qt.AlignCenter)
        label_icono = QtWidgets.QLabel()
        label_icono.setPixmap(QtGui.QPixmap(icono_path))
        label_icono.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(label_texto)
        layout.addWidget(label_icono)
        return widget

    def crear_pagina_tabla(self, nombre_tabla, columnas):
        pagina = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(pagina)
        layout.setContentsMargins(20, 45, 20, 0)

        tabla = QtWidgets.QTableWidget()
        tabla.setObjectName(nombre_tabla)
        tabla.setRowCount(50)
        tabla.setColumnCount(columnas)
        tabla.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        tabla.setStyleSheet("font: 10pt 'Roboto'; background-color: rgb(250, 255, 237); border:1px solid black;")
        tabla.verticalHeader().setVisible(False)
        tabla.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        layout.addWidget(tabla)

        if nombre_tabla == "tabla_hab_ocup":
            self.tabla_hab_ocup = tabla
        elif nombre_tabla == "tabla_entra_dia":
            self.tabla_entra_dia = tabla
        elif nombre_tabla == "tabla_salid_dia":
            self.tabla_salid_dia = tabla

        return pagina

    def crear_pagina_entradas_salidas(self):
        pagina = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(pagina)
        layout.setContentsMargins(0, 0, 0, 0)

        # ── Barra de fecha ────────────────────────────────────────────────────
        barra = QtWidgets.QWidget()
        barra.setMaximumHeight(52)
        hb = QtWidgets.QHBoxLayout(barra)
        hb.setContentsMargins(20, 6, 20, 6)
        hb.setSpacing(10)
        hb.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)

        lbl_fecha = QtWidgets.QLabel("Fecha:")
        lbl_fecha.setFont(QtGui.QFont("Roboto", 10, QtGui.QFont.Bold))
        hb.addWidget(lbl_fecha)

        self.line_fecha_reporte = QtWidgets.QLineEdit()
        self.line_fecha_reporte.setReadOnly(True)
        self.line_fecha_reporte.setText(QtCore.QDate.currentDate().toString("dd/MM/yyyy"))
        self.line_fecha_reporte.setFont(QtGui.QFont("Roboto", 10))
        self.line_fecha_reporte.setFixedHeight(34)
        self.line_fecha_reporte.setMinimumWidth(110)
        self.line_fecha_reporte.setStyleSheet(
            "QLineEdit { border:1px solid black; border-right:none;"
            " background:white; padding:3px 6px; border-radius:3px 0 0 3px; }"
        )
        hb.addWidget(self.line_fecha_reporte)

        self.btn_cal_reporte = QtWidgets.QPushButton("...")
        self.btn_cal_reporte.setFixedSize(30, 34)
        self.btn_cal_reporte.setFont(QtGui.QFont("Roboto", 11, QtGui.QFont.Bold))
        self.btn_cal_reporte.setStyleSheet(
            "QPushButton { background:white; border:1px solid black;"
            " border-radius:0 3px 3px 0; }"
            "QPushButton:hover { background:#e0e0e0; }"
            "QPushButton:pressed { background:#c8c8c8; }"
        )
        self.btn_cal_reporte.clicked.connect(self._abrir_cal_reporte)
        hb.addWidget(self.btn_cal_reporte)

        self.btn_cargar_reporte = QtWidgets.QPushButton("Cargar")
        self.btn_cargar_reporte.setFixedSize(90, 34)
        self.btn_cargar_reporte.setFont(QtGui.QFont("Roboto", 10))
        self.btn_cargar_reporte.setStyleSheet(
            "QPushButton { background:white; border:1px solid black; border-radius:4px; }"
            "QPushButton:hover { background:#e8e8e8; }"
            "QPushButton:pressed { background:#d0d0d0; }"
        )
        self.btn_cargar_reporte.clicked.connect(self._cargar_reporte_dia)
        hb.addWidget(self.btn_cargar_reporte)

        hb.addStretch()
        layout.addWidget(barra)
        # ─────────────────────────────────────────────────────────────────────

        self.tabla_entra_dia = QtWidgets.QTableWidget()
        self.tabla_entra_dia.setObjectName("tabla_entra_dia")
        self.tabla_entra_dia.setRowCount(50)
        self.tabla_entra_dia.setColumnCount(8)
        self.tabla_entra_dia.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.tabla_entra_dia.setStyleSheet("font: 10pt 'Roboto'; background-color: rgb(250, 255, 237); border:1px solid black; border-top: 0px;")
        self.tabla_entra_dia.verticalHeader().setVisible(False)
        self.tabla_entra_dia.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Interactive)
        layout.addWidget(self.tabla_entra_dia)

        spacer = QtWidgets.QSpacerItem(20, 40, QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Minimum)
        layout.addItem(spacer)

        label = QtWidgets.QLabel("SALIDAS DEL DIA")
        label.setMinimumHeight(40)
        label.setAlignment(QtCore.Qt.AlignCenter)
        label.setFont(QtGui.QFont("Roboto", 16, QtGui.QFont.Bold))
        label.setStyleSheet("border-top:2px solid black; border-bottom:2px solid black;")
        layout.addWidget(label)

        self.tabla_salid_dia = QtWidgets.QTableWidget()
        self.tabla_salid_dia.setObjectName("tabla_salid_dia")
        self.tabla_salid_dia.setRowCount(50)
        self.tabla_salid_dia.setColumnCount(8)
        self.tabla_salid_dia.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.tabla_salid_dia.setStyleSheet("font: 10pt 'Roboto'; background-color: rgb(250, 255, 237);")
        self.tabla_salid_dia.verticalHeader().setVisible(False)
        self.tabla_salid_dia.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Interactive)
        layout.addWidget(self.tabla_salid_dia)

        return pagina

    def crear_pagina_estado_doble_tabla(self):
        pagina = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(pagina)
        layout.setContentsMargins(20, 15, 20, 0)

        self.widget_fecha = QtWidgets.QWidget()
        self.widget_fecha.setMaximumHeight(50)
        self.layout_fecha = QtWidgets.QHBoxLayout(self.widget_fecha)
        self.layout_fecha.setContentsMargins(0, 0, 0, 0)
        self.layout_fecha.setAlignment(QtCore.Qt.AlignCenter)

        self.btn_filtrar_fecha = QtWidgets.QPushButton(" Filtrar por fecha")
        self.btn_filtrar_fecha.setFixedSize(180, 35)
        self.btn_filtrar_fecha.setStyleSheet(
            "font: 10pt 'Roboto'; background-color: white; border: 1px solid black;"
        )
        self.layout_fecha.addWidget(self.btn_filtrar_fecha)

        self.label_fecha_seleccionada = QtWidgets.QLabel("")
        self.label_fecha_seleccionada.setStyleSheet("font: 10pt 'Roboto'; background-color: white; border: 1px solid #1CB5E0; padding: 4px;")
        self.label_fecha_seleccionada.setFixedHeight(30)
        self.label_fecha_seleccionada.setMinimumWidth(120)
        self.layout_fecha.addWidget(self.label_fecha_seleccionada)

        self.calendar_popup = crear_calendario(self.filtrar_por_fecha_popup, emergente=True)
        self.calendar_popup.setVerticalHeaderFormat(QtWidgets.QCalendarWidget.ISOWeekNumbers)
        self.calendar_popup.setFirstDayOfWeek(QtCore.Qt.Monday)
        self.calendar_popup.hide()
        self.btn_filtrar_fecha.clicked.connect(self.mostrar_calendario)

        self.btn_filtrar_fecha = QtWidgets.QPushButton("📅+ Filtrar por fecha")
        self.btn_filtrar_fecha.setFixedSize(180, 35)
        self.btn_filtrar_fecha.setStyleSheet("font: 10pt 'Roboto'; background-color: white; border: 1px solid black;")
        self.btn_filtrar_fecha.clicked.connect(self.mostrar_calendario)

        self.btn_nuevo_reporte = QtWidgets.QPushButton("➕ Nuevo reporte")
        self.btn_nuevo_reporte.setFixedSize(140, 35)
        self.btn_nuevo_reporte.setStyleSheet("font: 10pt 'Roboto'; background-color: white; border: 1px solid black;")
        self.btn_nuevo_reporte.clicked.connect(self.abrir_formulario_reporte)

        self.btn_actualizar_reporte = QtWidgets.QPushButton("✏️ Actualizar reporte")
        self.btn_actualizar_reporte.setFixedSize(160, 35)
        self.btn_actualizar_reporte.setStyleSheet("font: 10pt 'Roboto'; background-color: white; border: 1px solid black;")
        self.btn_actualizar_reporte.clicked.connect(self.abrir_formulario_actualizar_reporte)

        self.btn_reporte_multiple = QtWidgets.QPushButton("➕ Reporte múltiple")
        self.btn_reporte_multiple.setFixedSize(160, 35)
        self.btn_reporte_multiple.setStyleSheet("font: 10pt 'Roboto'; background-color: white; border: 1px solid black;")
        self.btn_reporte_multiple.clicked.connect(self.abrir_formulario_multiple_reporte)

        self.botonera_horizontal = QtWidgets.QWidget()
        layout_botonera = QtWidgets.QHBoxLayout(self.botonera_horizontal)
        layout_botonera.setContentsMargins(0, 0, 0, 0)
        layout_botonera.setSpacing(10)
        layout_botonera.setAlignment(QtCore.Qt.AlignCenter)
        layout_botonera.addWidget(self.widget_fecha)
        layout_botonera.addWidget(self.btn_nuevo_reporte)
        layout_botonera.addWidget(self.btn_actualizar_reporte)
        layout_botonera.addWidget(self.btn_reporte_multiple)
        layout.addWidget(self.botonera_horizontal)

        self.tabla_resumen_estado = QtWidgets.QTableWidget()
        self.tabla_resumen_estado.setObjectName("tabla_resumen_estado")
        self.tabla_resumen_estado.setRowCount(30)
        self.tabla_resumen_estado.setColumnCount(4)
        self.tabla_resumen_estado.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.tabla_resumen_estado.setStyleSheet("font: 10pt 'Roboto'; background-color: rgb(237, 255, 250); border:1px solid black;")
        self.tabla_resumen_estado.verticalHeader().setVisible(False)
        self.tabla_resumen_estado.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        layout.addWidget(self.tabla_resumen_estado)

        self.tabla_observaciones_estado = QtWidgets.QTableWidget()
        self.tabla_observaciones_estado.setObjectName("tabla_observaciones_estado")
        self.tabla_observaciones_estado.setRowCount(30)
        self.tabla_observaciones_estado.setColumnCount(2)
        self.tabla_observaciones_estado.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.tabla_observaciones_estado.setStyleSheet("font: 10pt 'Roboto'; background-color: rgb(255, 255, 237); border:1px solid black;")
        self.tabla_observaciones_estado.verticalHeader().setVisible(False)
        self.tabla_observaciones_estado.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        layout.addWidget(self.tabla_observaciones_estado)

        return pagina

    def crear_pagina_info_grupo(self):
        pagina = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(pagina)
        layout.setContentsMargins(20, 45, 20, 0)

        filtros_widget = QtWidgets.QWidget()
        filtros_layout = QtWidgets.QHBoxLayout(filtros_widget)
        filtros_layout.setContentsMargins(20, 0, 20, 0)
        filtros_layout.setSpacing(15)
        filtros_layout.setAlignment(QtCore.Qt.AlignCenter)

        self.combo_grupo = QtWidgets.QComboBox()
        self.combo_grupo.setEditable(True)
        self.combo_grupo.setFixedWidth(400)
        self.combo_grupo.setStyleSheet("font: 10pt 'Roboto'; background-color: white; border: 1px solid black; padding: 5px;")

        self.btn_consultar_grupo = QtWidgets.QPushButton("Consultar grupo")
        self.btn_consultar_grupo.setFixedWidth(150)
        self.btn_consultar_grupo.setStyleSheet("font: 10pt 'Roboto'; background-color: white; border: 1px solid black; padding: 5px;")
        self.btn_consultar_grupo.clicked.connect(self.consultar_info_grupo)

        filtros_layout.addWidget(self.combo_grupo)
        filtros_layout.addWidget(self.btn_consultar_grupo)
        layout.addWidget(filtros_widget)

        self.label_nombre_grupo = QtWidgets.QLabel("")
        self.label_nombre_grupo.setAlignment(QtCore.Qt.AlignCenter)
        self.label_nombre_grupo.setFont(QtGui.QFont("Roboto", 13, QtGui.QFont.Bold))
        self.label_nombre_grupo.setStyleSheet("color: #1a5276; padding: 4px 0;")
        layout.addWidget(self.label_nombre_grupo)

        tabla = QtWidgets.QTableWidget()
        tabla.setObjectName("tabla_info_grupo")
        tabla.setRowCount(50)
        tabla.setColumnCount(5)
        tabla.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        tabla.setStyleSheet("font: 10pt 'Roboto'; background-color: rgb(250, 255, 237); border:1px solid black;")
        tabla.verticalHeader().setVisible(False)
        tabla.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        tabla.setHorizontalHeaderLabels(["Tipo de habitación", "Cantidad", "Costo por tipo", "Subtotal", "Números de habitación"])
        layout.addWidget(tabla)
        self.tabla_info_grupo = tabla

        resumen_widget = QtWidgets.QWidget()
        resumen_layout = QtWidgets.QGridLayout(resumen_widget)
        resumen_layout.setContentsMargins(0, 10, 0, 0)
        resumen_layout.setSpacing(10)

        self.label_subtotal = QtWidgets.QLabel("Subtotal: $0.00")
        self.label_deposito = QtWidgets.QLabel("Depósito: $0.00")
        self.label_saldo = QtWidgets.QLabel("Saldo a pagar: $0.00")
        self.label_responsable = QtWidgets.QLabel("Responsable: -")

        for label in [self.label_subtotal, self.label_deposito, self.label_saldo, self.label_responsable]:
            label.setStyleSheet("font: 10pt 'Roboto'; font-weight: bold;")

        resumen_layout.addWidget(self.label_subtotal, 0, 0)
        resumen_layout.addWidget(self.label_deposito, 0, 1)
        resumen_layout.addWidget(self.label_saldo, 1, 0)
        resumen_layout.addWidget(self.label_responsable, 1, 1)
        layout.addWidget(resumen_widget)

        return pagina

    def asignar_encabezados(self):
        encabezados = {
            "tabla_hab_ocup": ["ID", "Habitación", "Grupo", "Responsable", "Costo", "Entrada", "Salida", "Observaciones", "Estado"],
            "tabla_entra_dia": ["ID", "Habitación", "Responsable", "Costo", "Fecha de salida", "Noches", "Grupo", "Observaciones"],
            "tabla_estado_hab": ["No. Habitación", "Fecha", "H. Ocupadas", "H. Cambio", "H. Vacías", "H. Salida", "Observaciones"],
            "tabla_salid_dia": ["ID", "Habitación", "Responsable", "Costo", "Fecha de entrada", "Noches", "Grupo", "Observaciones"],
            "tabla_resumen_estado": ["Fecha", "Estado de habitaciones", "Número habitación", "Total habitaciones"],
            "tabla_observaciones_estado": ["No. Habitación", "Observaciones / Eventos"],
            "tabla_info_grupo": ["Tipo de habitación", "Cantidad", "Costo por tipo", "Subtotal", "Números de habitación"],
        }
        for nombre, columnas in encabezados.items():
            tabla = self.findChild(QtWidgets.QTableWidget, nombre)
            if tabla:
                tabla.setColumnCount(len(columnas))
                tabla.horizontalHeader().setDefaultAlignment(QtCore.Qt.AlignCenter)
                for i, texto in enumerate(columnas):
                    item = QtWidgets.QTableWidgetItem(texto)
                    item.setFont(QtGui.QFont("Roboto", 10, QtGui.QFont.Bold))
                    item.setTextAlignment(QtCore.Qt.AlignCenter)
                    tabla.setHorizontalHeaderItem(i, item)
