from PyQt5 import QtWidgets, QtCore

class FormularioReporteMultipleDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Registrar múltiples reportes")
        self.setFixedSize(500, 450)
        self.setStyleSheet("background-color: white;")

        layout = QtWidgets.QVBoxLayout(self)

        self.fecha_edit = QtWidgets.QDateEdit(QtCore.QDate.currentDate())
        self.fecha_edit.setCalendarPopup(True)
        self.fecha_edit.calendarWidget().setStyleSheet("""
            QCalendarWidget { background-color: white; font: 10pt 'Roboto'; }
            QCalendarWidget QWidget#qt_calendar_navigationbar { background-color: white; }
            QCalendarWidget QToolButton { height: 40px; font-size: 12pt; background-color: white; color: black; font-weight: bold; border: none; }
            QCalendarWidget QAbstractItemView { selection-background-color: #1CB5E0; background-color: white; }
        """)

        self.estado_combo = QtWidgets.QComboBox()
        self.estado_combo.addItems(["Ocupadas", "Cambio", "Vacías", "Salida"])

        self.habitaciones_edit = QtWidgets.QTextEdit()
        self.habitaciones_edit.setPlaceholderText("Ejemplo: 101, 102, 103")

        self.obs_edit = QtWidgets.QTextEdit()
        self.obs_edit.setPlaceholderText("Observaciones comunes para todas")

        form_layout = QtWidgets.QFormLayout()
        form_layout.addRow("Fecha:", self.fecha_edit)
        form_layout.addRow("Estado:", self.estado_combo)
        form_layout.addRow("Habitaciones (separadas por coma):", self.habitaciones_edit)
        form_layout.addRow("Observaciones:", self.obs_edit)
        layout.addLayout(form_layout)

        btn_layout = QtWidgets.QHBoxLayout()
        self.btn_guardar = QtWidgets.QPushButton("Guardar")
        self.btn_cancelar = QtWidgets.QPushButton("Cancelar")
        self.btn_guardar.clicked.connect(self.accept)
        self.btn_cancelar.clicked.connect(self.reject)
        btn_layout.addWidget(self.btn_guardar)
        btn_layout.addWidget(self.btn_cancelar)
        layout.addLayout(btn_layout)

    def obtener_datos(self):
        habitaciones = [int(h.strip()) for h in self.habitaciones_edit.toPlainText().split(",") if h.strip().isdigit()]
        return {
            "fecha": self.fecha_edit.date().toString("yyyy-MM-dd"),
            "estado": self.estado_combo.currentText(),
            "habitaciones": habitaciones,
            "observaciones": self.obs_edit.toPlainText()
        }
