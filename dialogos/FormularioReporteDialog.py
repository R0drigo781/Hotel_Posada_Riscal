from utils.utils import API_URL
from PyQt5 import QtWidgets, QtCore
from utils import conexion as requests

class FormularioReporteDialog(QtWidgets.QDialog):
    def __init__(self, parent=None, modo="registrar", username=None, password=None):
        super().__init__(parent)
        self.modo = modo  # "registrar" o "actualizar"
        self.username = username
        self.password = password
        
        if modo == "actualizar":
            self.setWindowTitle("Actualizar reporte del día")
        else:
            self.setWindowTitle("Registrar reporte del día")
        self.setFixedSize(400, 400)
        self.setStyleSheet("background-color: white;")

        layout = QtWidgets.QVBoxLayout(self)

        # Fecha
        self.fecha_edit = QtWidgets.QDateEdit(QtCore.QDate.currentDate())
        self.fecha_edit.setCalendarPopup(True)
        self.fecha_edit.calendarWidget().setStyleSheet("""
            QCalendarWidget { background-color: white; font: 10pt 'Roboto'; }
            QCalendarWidget QWidget#qt_calendar_navigationbar { background-color: white; }
            QCalendarWidget QToolButton { height: 40px; font-size: 12pt; background-color: white; color: black; font-weight: bold; border: none; }
            QCalendarWidget QAbstractItemView { selection-background-color: #1CB5E0; background-color: white; }
        """)

        # Número de habitación
        self.num_hab_edit = QtWidgets.QSpinBox()
        self.num_hab_edit.setRange(1, 9999)
        self.num_hab_edit.setSuffix("  ")

        # Estado
        self.estado_combo = QtWidgets.QComboBox()
        self.estado_combo.addItems(["Ocupadas", "Cambio", "Vacías", "Salida"])

        # Observaciones
        self.obs_edit = QtWidgets.QTextEdit()

        # Botones
        if self.modo == "actualizar":
            self.btn_cargar = QtWidgets.QPushButton("Cargar Reporte")
            self.btn_guardar = QtWidgets.QPushButton("Actualizar")
            self.btn_cargar.clicked.connect(self.cargar_reporte)
        else:
            self.btn_guardar = QtWidgets.QPushButton("Guardar")
        
        self.btn_cancelar = QtWidgets.QPushButton("Cancelar")
        self.btn_guardar.clicked.connect(self.accept)
        self.btn_cancelar.clicked.connect(self.reject)

        # Layout formulario
        form_layout = QtWidgets.QFormLayout()
        form_layout.addRow("Fecha:", self.fecha_edit)
        form_layout.addRow("No. Habitación:", self.num_hab_edit)
        form_layout.addRow("Estado:", self.estado_combo)
        form_layout.addRow("Observaciones:", self.obs_edit)
        layout.addLayout(form_layout)

        # Layout botones
        btn_layout = QtWidgets.QHBoxLayout()
        btn_layout.addStretch()
        if self.modo == "actualizar":
            btn_layout.addWidget(self.btn_cargar)
        btn_layout.addWidget(self.btn_guardar)
        btn_layout.addWidget(self.btn_cancelar)
        layout.addLayout(btn_layout)

    def cargar_reporte(self):
        """Cargar un reporte existente basado en la fecha y número de habitación"""
        if not self.username or not self.password:
            QtWidgets.QMessageBox.warning(None, "Error", "No se han configurado las credenciales.")
            return
        
        fecha = self.fecha_edit.date().toString("yyyy-MM-dd")
        num_habitacion = self.num_hab_edit.value()
        
        if num_habitacion == 0:
            QtWidgets.QMessageBox.warning(None, "Error", "Por favor selecciona un número de habitación válido.")
            return
        
        try:
            response = requests.post(f"{API_URL}/api/obtener_reporte", json={
                "username": self.username,
                "password": self.password,
                "fecha": fecha,
                "num_habitacion": num_habitacion
            })
            result = response.json()
            
            if result['success']:
                reporte = result['reporte']
                # Cargar los datos en el formulario
                self.estado_combo.setCurrentText(reporte['estado'])
                self.obs_edit.setPlainText(reporte['observaciones'])
                QtWidgets.QMessageBox.information(None, "Éxito", "Reporte cargado correctamente.")
            else:
                QtWidgets.QMessageBox.warning(None, "Error", f"No se pudo cargar el reporte: {result['message']}")
        
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"Error de conexión: {str(e)}")

    def obtener_datos(self):
        return {
            "fecha": self.fecha_edit.date().toString("yyyy-MM-dd"),
            "num_habitacion": self.num_hab_edit.value(),
            "estado": self.estado_combo.currentText(),
            "observaciones": self.obs_edit.toPlainText()
        }




