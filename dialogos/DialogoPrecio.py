from PyQt5 import QtWidgets, QtCore
from utils.utils import API_URL
from utils import conexion as requests

class DialogoPrecio(QtWidgets.QDialog):
    """Permite editar precios por TIPO de habitación.
    Carga los 6 tipos y sus precios actuales y permite guardar cambios.
    """
    def __init__(self, username: str, password: str, parent=None):
        super().__init__(parent)
        self.username = username
        self.password = password
        self.setWindowTitle("Modificar precios por tipo de habitación")
        self.setModal(True)
        self.resize(520, 360)

        layout = QtWidgets.QVBoxLayout(self)

        self.tabla = QtWidgets.QTableWidget(0, 3)
        self.tabla.setHorizontalHeaderLabels(["Tipo", "Precio actual", "Nuevo precio"])
        self.tabla.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
        self.tabla.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)
        self.tabla.horizontalHeader().setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeToContents)
        self.tabla.verticalHeader().setVisible(False)
        # Deshabilitar edición directa de celdas (los spin boxes siguen editables)
        self.tabla.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        layout.addWidget(self.tabla)

        self.lbl_info = QtWidgets.QLabel("Los cambios aplican a todas las habitaciones del tipo correspondiente.")
        self.lbl_info.setStyleSheet("color:#555;")
        layout.addWidget(self.lbl_info)

        # Campo de contraseña de administrador
        form_admin = QtWidgets.QFormLayout()
        self.input_admin = QtWidgets.QLineEdit()
        self.input_admin.setEchoMode(QtWidgets.QLineEdit.Password)
        self.input_admin.setPlaceholderText("Contraseña de administrador")
        form_admin.addRow("Contraseña:", self.input_admin)
        layout.addLayout(form_admin)

        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Save | QtWidgets.QDialogButtonBox.Cancel)
        btns.accepted.connect(self.guardar)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

        self.cargar_tipos()

    def cargar_tipos(self):
        try:
            params = {"username": self.username, "password": self.password}
            r = requests.get(f"{API_URL}/api/tipos_habitacion", params=params)
            data = r.json()
            if not data.get("success"):
                raise Exception(data.get("message", "No se pudo cargar tipos."))
            tipos = data.get("tipos", [])
            self.tabla.setRowCount(len(tipos))
            for row, t in enumerate(tipos):
                tipo = t.get("Tipo_habitacion")
                precio = float(t.get("Costo_noche", 0))
                item_tipo = QtWidgets.QTableWidgetItem(str(tipo))
                item_precio = QtWidgets.QTableWidgetItem(f"${precio:.2f}")
                # Marcar como solo lectura (seleccionable pero no editable)
                item_tipo.setFlags(item_tipo.flags() & ~QtCore.Qt.ItemIsEditable)
                item_precio.setFlags(item_precio.flags() & ~QtCore.Qt.ItemIsEditable)
                self.tabla.setItem(row, 0, item_tipo)
                self.tabla.setItem(row, 1, item_precio)
                spin = QtWidgets.QDoubleSpinBox()
                spin.setMinimum(0.01)
                spin.setMaximum(99999.0)
                spin.setDecimals(2)
                spin.setSingleStep(1.0)
                spin.setValue(precio)
                self.tabla.setCellWidget(row, 2, spin)
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", str(e))

    def guardar(self):
        try:
            # Validar que se haya ingresado la contraseña
            admin_pin = self.input_admin.text().strip()
            if not admin_pin:
                QtWidgets.QMessageBox.warning(None, "Contraseña requerida", "Ingresa la contraseña de administrador para guardar.")
                return
            cambios = []
            for row in range(self.tabla.rowCount()):
                tipo = self.tabla.item(row, 0).text()
                actual_txt = self.tabla.item(row, 1).text().replace("$", "")
                try:
                    actual = float(actual_txt)
                except Exception:
                    actual = 0.0
                spin = self.tabla.cellWidget(row, 2)
                nuevo = float(spin.value())
                if abs(nuevo - actual) > 1e-6:
                    payload = {
                        "username": self.username,
                        "password": self.password,
                        "tipo_habitacion": tipo,
                        "nuevo_precio": nuevo,
                        "admin_pin": admin_pin
                    }
                    try:
                        r = requests.post(f"{API_URL}/api/ActualizarPrecioTipo", json=payload, timeout=8)
                    except Exception as e:
                        raise Exception(f"No se pudo conectar al servidor: {e}")
                    # Intentar parsear JSON de forma segura
                    try:
                        data = r.json()
                    except ValueError:
                        # Respuesta no-JSON (HTML/ vacío). Mostrar texto crudo
                        raise Exception(f"Respuesta inválida del servidor ({r.status_code}).\n{r.text[:300]}")
                    if not data.get("success"):
                        raise Exception(data.get("message", f"No se pudo actualizar {tipo}"))
                    cambios.append((tipo, actual, nuevo))

            if cambios:
                QtWidgets.QMessageBox.information(None, "Precios actualizados", f"Se actualizaron {len(cambios)} tipo(s).")
            else:
                QtWidgets.QMessageBox.information(None, "Sin cambios", "No se modificó ningún precio.")
            self.accept()
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", str(e))
