from PyQt5 import QtWidgets, QtCore
from utils.utils import API_URL
from utils import conexion as requests

class DialogoAbono(QtWidgets.QDialog):
    def __init__(self, id_reservacion, username, password, parent=None):
        super().__init__(parent)
        self.id_reservacion = id_reservacion
        self.username = username
        self.password = password

        # 👉 Primero obtenemos los datos de la reservación
        if not self.cargar_datos_previo():
            return  # Si no se pueden cargar, no abrimos nada

        # ⛔ Si ya se cubrió el monto total, mostramos mensaje y no abrimos la ventana
        if self.diferencia <= 0:
            QtCore.QTimer.singleShot(0, self.mostrar_mensaje_y_cerrar)
            return

        # ✅ Solo si hay diferencia positiva, inicializamos el diálogo
        self.setWindowTitle("Registrar Abono")
        self.setFixedSize(400, 300)
        self.setup_ui()
        self.actualizar_labels()



    def setup_ui(self):
        self.setStyleSheet("""
            QDialog {
                background-color: white;
                border-radius: 12px;
            }
            QLabel {
                font: 11pt 'Roboto';
                color: #333;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font: 11pt 'Roboto';
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QDoubleSpinBox {
                background-color: white;
                border: 1px solid #ccc;
                font: 11pt 'Roboto';
                padding: 4px 6px;
                border-radius: 6px;
            }
            QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
                subcontrol-origin: border;
            }
        """)

        self.layout = QtWidgets.QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(15)

        # 🟦 Bloque lavanda
        self.bloque_central = QtWidgets.QWidget()
        self.bloque_central.setStyleSheet("background-color: #E8EAFE; border-radius: 10px;")
        bloque_layout = QtWidgets.QVBoxLayout(self.bloque_central)
        bloque_layout.setContentsMargins(12, 12, 12, 12)
        bloque_layout.setSpacing(10)

        self.label_costo = QtWidgets.QLabel("Costo Total: $0.00")
        self.label_deposito = QtWidgets.QLabel("Depósito actual: $0.00")
        self.label_diferencia = QtWidgets.QLabel("Diferencia: $0.00")

        bloque_layout.addWidget(self.label_costo)
        bloque_layout.addWidget(self.label_deposito)
        bloque_layout.addWidget(self.label_diferencia)

        self.layout.addWidget(self.bloque_central)

        # ⚪ Campo Abono (fuera del bloque lavanda)
        self.input_abono = QtWidgets.QDoubleSpinBox()
        self.input_abono.setPrefix("Abono: $")
        # No se puede abonar más que el saldo pendiente (el servidor también
        # lo valida).
        self.input_abono.setMaximum(max(round(self.diferencia, 2), 0.0))
        self.input_abono.setMinimum(0.00)

        self.layout.addWidget(self.input_abono)

        # ✅ Botón
        self.btn_guardar = QtWidgets.QPushButton("Registrar abono")
        self.btn_guardar.setMinimumHeight(40)
        self.btn_guardar.clicked.connect(self.registrar_abono)
        self.layout.addWidget(self.btn_guardar, alignment=QtCore.Qt.AlignCenter)


    def cargar_datos_previo(self):
        try:
            url = f"{API_URL}/api/reservacion_completa/{self.id_reservacion}"
            response = requests.get(url, params={
                "username": self.username,
                "password": self.password
            })
            data = response.json()
            if data["success"]:
                res = data["data"]
                self.costo = float(res["Costo_total"])
                self.deposito = float(res["Deposito"])
                self.diferencia = self.costo - self.deposito
                return True
            else:
                QtWidgets.QMessageBox.warning(None, "Error", data.get("message", "No se pudieron obtener datos"))
                return False
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", str(e))
            return False

    def actualizar_labels(self):
        self.label_costo.setText(f"Costo Total: ${self.costo:.2f}")
        self.label_deposito.setText(f"Depósito actual: ${self.deposito:.2f}")
        self.label_diferencia.setText(f"Diferencia: ${self.diferencia:.2f}")


 
    def cargar_datos(self):
        try:
            url = f"{API_URL}/api/reservacion_completa/{self.id_reservacion}"
            response = requests.get(url, params={
                "username": self.username,
                "password": self.password
            })
            data = response.json()
            if data["success"]:
                res = data["data"]
                self.costo = float(res["Costo_total"])
                self.deposito = float(res["Deposito"])
                self.diferencia = self.costo - self.deposito

                self.label_costo.setText(f"Costo Total: ${self.costo:.2f}")
                self.label_deposito.setText(f"Depósito actual: ${self.deposito:.2f}")
                self.label_diferencia.setText(f"Diferencia: ${self.diferencia:.2f}")

                if self.diferencia <= 0:
                    self.input_abono.setDisabled(True)
                    self.btn_guardar.setDisabled(True)
                    self.deshabilitado_por_exceso = True  # ⛔ Marcar bandera
                    return


                # ✅ Si aún hay saldo pendiente, todo habilitado
                self.input_abono.setEnabled(True)
                self.btn_guardar.setEnabled(True)

            else:
                QtWidgets.QMessageBox.warning(None, "Error", data.get("message", "No se pudieron obtener datos"))

        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", str(e))


    def mostrar_mensaje_y_cerrar(self):
        msg_box = QtWidgets.QMessageBox(self)
        msg_box.setWindowTitle("Abono no permitido")
        msg_box.setIcon(QtWidgets.QMessageBox.Information)
        msg_box.setText(
            f"El cliente ya ha cubierto el monto total.\n\n"
            f"Al cliente se le debe: ${abs(self.diferencia):.2f}\n"
            f"No se puede registrar otro abono."
        )
        msg_box.setStyleSheet("""
            QMessageBox {
                background-color: #E8EAFE;
                border-radius: 12px;
            }
            QLabel {
                background-color: #E8EAFE;
                color: #333;
                font: 11pt 'Roboto';
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font: 10pt 'Roboto';
                border: none;
                padding: 6px 20px;
                border-radius: 8px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        msg_box.exec_()
        self.close()





    def registrar_abono(self):
        abono = self.input_abono.value()
        if abono <= 0:
            QtWidgets.QMessageBox.warning(None, "Valor inválido", "El abono debe ser mayor a 0")
            return

        datos = {
            "Id_reservacion": self.id_reservacion,
            "abono": abono,
            "username": self.username,
            "password": self.password
        }

        try:
            response = requests.post(f"{API_URL}/api/registrar_abono", json=datos)
            data = response.json()
            if data["success"]:
                QtWidgets.QMessageBox.information(None, "Éxito", data["message"])
                self.accept()
                for widget in QtWidgets.QApplication.topLevelWidgets():
                    if hasattr(widget, 'ActualizarTablas'):
                        widget.ActualizarTablas()
                        break
            else:
                QtWidgets.QMessageBox.critical(None, "Error", data.get("message"))
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", str(e))

    @staticmethod
    def consultar_saldo(id_reservacion, username, password):
        """Saldo pendiente (costo total - depósito) de la reservación.

        Devuelve (saldo, None) o (None, motivo) si no se pudo obtener.
        """
        url = f"{API_URL}/api/reservacion_completa/{id_reservacion}"
        data = requests.get(url, params={"username": username, "password": password}).json()
        if not data.get("success"):
            motivo = data.get("message") or "El servidor no devolvió la reservación."
            print(f"No se pudo consultar el saldo de la reservación {id_reservacion}: {motivo}")
            return None, motivo
        try:
            return float(data["data"]["Costo_total"]) - float(data["data"]["Deposito"]), None
        except (KeyError, TypeError, ValueError) as e:
            print(f"Respuesta inesperada al consultar la reservación {id_reservacion}: {e!r}")
            return None, "La respuesta del servidor no tiene el costo o el depósito."

    @staticmethod
    def verificar_diferencia(id_reservacion, username, password):
        """Saldo pendiente o None si no se pudo obtener (ver consultar_saldo)."""
        return DialogoAbono.consultar_saldo(id_reservacion, username, password)[0]
