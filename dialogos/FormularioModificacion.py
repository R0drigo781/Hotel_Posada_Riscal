from PyQt5 import QtWidgets, QtCore, QtGui
from utils.utils import API_URL
from utils import conexion as requests
from dateutil import parser  # al inicio del archivo


class FormularioModificacion(QtWidgets.QDialog):
    def __init__(self, reservacion, username, password, parent=None):
        super().__init__(parent)
        self.username = username
        self.password = password
        self.reservacion = reservacion
        self.bloqueo_temporal = False


        self.setWindowTitle("Modificar Reservación")
        self.setFixedSize(500, 650)
        self.costo_original = float(reservacion['Costo_total'])
        self.costo_noche = float(reservacion['Costo_Habitacion'])
        self.max_huespedes = 0  # Inicializar máximo de huéspedes

        self.setup_ui()
        self.aplicar_estilos()
        self.cargar_datos_reservacion()
        self._fecha_entrada_valida = self.fecha_entrada.date()
        self._fecha_salida_valida = self.fecha_salida.date()
        self.actualizar_costos()

    def aplicar_estilos(self):
        self.setStyleSheet("""
            QDialog {
                background-color: white;
                border-radius: 15px;
            }

            QLabel {
                font: 10pt "Segoe UI";
                color: #333;
            }

            QSpinBox, QDoubleSpinBox, QDateEdit, QTextEdit {
                font: 10pt "Segoe UI";
                padding: 6px;
                border: 1px solid #ccc;
                border-radius: 8px;
                background-color: #f9f9f9;
            }

            QPushButton {
                font: bold 10pt "Segoe UI";
                padding: 8px;
                border-radius: 10px;
                background-color: #0078D7;
                color: white;
            }

            QPushButton:hover {
                background-color: #005fa3;
            }

            QPushButton#btn_cancelar {
                background-color: #E0E0E0;
                color: black;
            }

            QPushButton#btn_cancelar:hover {
                background-color: #C8C8C8;
            }
        """)

        sombra = QtWidgets.QGraphicsDropShadowEffect(self)
        sombra.setBlurRadius(20)
        sombra.setOffset(0, 0)
        sombra.setColor(QtGui.QColor(0, 0, 0, 100))
        self.setGraphicsEffect(sombra)
    def setup_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        form_layout = QtWidgets.QFormLayout()
        form_layout.setSpacing(8)
        form_layout.setLabelAlignment(QtCore.Qt.AlignLeft)
        form_layout.setFormAlignment(QtCore.Qt.AlignTop)

        self.num_habitacion = QtWidgets.QSpinBox()
        self.num_habitacion.setMaximum(999)
        self.num_habitacion.setMinimumHeight(30)
        self.num_habitacion.editingFinished.connect(self.obtener_costo_actualizar_monto)

        self.fecha_entrada = QtWidgets.QDateEdit(calendarPopup=True)
        self.fecha_entrada.setDisplayFormat("dd-MM-yyyy")
        self.fecha_entrada.setMinimumHeight(30)
        self.fecha_entrada.dateChanged.connect(self.actualizar_costos)
        self.fecha_entrada.editingFinished.connect(self.validar_fechas_disponibilidad)

        self.fecha_salida = QtWidgets.QDateEdit(calendarPopup=True)
        self.fecha_salida.setDisplayFormat("dd-MM-yyyy")
        self.fecha_salida.setMinimumHeight(30)
        self.fecha_salida.dateChanged.connect(self.actualizar_costos)
        self.fecha_salida.editingFinished.connect(self.validar_fechas_disponibilidad)

        self.no_adultos = QtWidgets.QSpinBox(); self.no_adultos.setMinimumHeight(30)
        self.no_adultos.setMinimum(1)  # Mínimo 1 adulto
        self.no_adultos.valueChanged.connect(self.validar_capacidad_huespedes)
        
        self.no_ninios = QtWidgets.QSpinBox(); self.no_ninios.setMinimumHeight(30)
        self.no_ninios.setMinimum(0)  # Los niños pueden ser 0
        self.no_ninios.valueChanged.connect(self.validar_capacidad_huespedes)
        
        self.toallas = QtWidgets.QSpinBox(); self.toallas.setMinimumHeight(30)

        self.deposito = QtWidgets.QDoubleSpinBox()
        self.deposito.setMaximum(999999.99)
        self.deposito.setMinimumHeight(30)
        self.deposito.valueChanged.connect(self.actualizar_costos)

        self.observaciones = QtWidgets.QTextEdit()
        self.observaciones.setMinimumHeight(120)
        self.observaciones.setMaximumHeight(150)

        form_layout.addRow("Número de habitación:", self.num_habitacion)
        form_layout.addRow("Fecha entrada:", self.fecha_entrada)
        form_layout.addRow("Fecha salida:", self.fecha_salida)
        form_layout.addRow("Adultos:", self.no_adultos)
        form_layout.addRow("Niños:", self.no_ninios)
        form_layout.addRow("Toallas:", self.toallas)
        form_layout.addRow("Depósito:", self.deposito)

        observaciones_layout = QtWidgets.QVBoxLayout()
        observaciones_layout.setContentsMargins(0, 0, 0, 0)
        observaciones_layout.addWidget(self.observaciones)

        observaciones_wrapper = QtWidgets.QWidget()
        observaciones_wrapper.setLayout(observaciones_layout)
        observaciones_wrapper.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        form_layout.addRow("Observaciones:", observaciones_wrapper)

        form_container = QtWidgets.QWidget()
        form_container.setLayout(form_layout)
        layout.addWidget(form_container)

        # Evitar que la rueda del mouse cambie los valores sin querer
        for campo in (self.num_habitacion, self.fecha_entrada, self.fecha_salida,
                      self.no_adultos, self.no_ninios, self.toallas, self.deposito):
            campo.wheelEvent = lambda event: event.ignore()

        self.label_costo_original = QtWidgets.QLabel()
        self.label_costo_nuevo = QtWidgets.QLabel()
        self.label_diferencia = QtWidgets.QLabel()
        self.label_capacidad = QtWidgets.QLabel()
        self.label_capacidad.setStyleSheet("color: #0066cc; font-weight: bold; font-size: 10pt; padding: 3px; background-color: #f0f8ff; border: 1px solid #0066cc; border-radius: 5px;")

        layout.addSpacing(5)
        layout.addWidget(self.label_capacidad)
        layout.addWidget(self.label_costo_original)
        layout.addWidget(self.label_costo_nuevo)
        layout.addWidget(self.label_diferencia)

        # Botones
        self.btn_guardar = QtWidgets.QPushButton("Guardar cambios")
        self.btn_cancelar = QtWidgets.QPushButton("Cancelar")
        self.btn_guardar.setObjectName("btn_guardar")
        self.btn_cancelar.setObjectName("btn_cancelar")
        self.btn_guardar.setMinimumHeight(35)
        self.btn_cancelar.setMinimumHeight(35)

        # 🚫 Evitar que Enter dispare el botón de forma automática
        self.btn_guardar.setAutoDefault(False)
        self.btn_guardar.setDefault(False)
        self.btn_cancelar.setAutoDefault(False)
        self.btn_cancelar.setDefault(False)

        layout.addWidget(self.btn_guardar)
        layout.addWidget(self.btn_cancelar)

        self.btn_guardar.clicked.connect(self.guardar_y_validar)
        self.btn_cancelar.clicked.connect(self.reject)



    def cargar_datos_reservacion(self):
        try:
            # 🧠 Convertimos string tipo 'Tue, 06 May 2025 00:00:00 GMT' a QDate
            fecha_e_str = self.reservacion['Fecha_entrada']
            fecha_s_str = self.reservacion['Fecha_salida']

            fecha_e = QtCore.QDate(parser.parse(fecha_e_str).year,
                                parser.parse(fecha_e_str).month,
                                parser.parse(fecha_e_str).day)
            
            fecha_s = QtCore.QDate(parser.parse(fecha_s_str).year,
                                parser.parse(fecha_s_str).month,
                                parser.parse(fecha_s_str).day)

            self.fecha_entrada.setDate(fecha_e)
            self.fecha_salida.setDate(fecha_s)

        except Exception as e:
            print(f"  Error parseando fechas: {e}")
            self.fecha_entrada.setDate(QtCore.QDate.currentDate())
            self.fecha_salida.setDate(QtCore.QDate.currentDate().addDays(1))

        self.num_habitacion.setValue(int(self.reservacion['Num_habitacion']))
        self.no_adultos.setValue(int(self.reservacion['Numero_adultos']))
        self.no_ninios.setValue(int(self.reservacion['Numero_ninos']))
        self.toallas.setValue(int(self.reservacion['Cantidad_toallas']))
        self.deposito.setValue(float(self.reservacion['Deposito']))
        self.observaciones.setPlainText(self.reservacion['Observaciones'])
        
        # Obtener la capacidad inicial de la habitación
        self.obtener_capacidad_inicial()


    def actualizar_costos(self):
        entrada = self.fecha_entrada.date().toPyDate()
        salida = self.fecha_salida.date().toPyDate()
        noches = max((salida - entrada).days, 0)
        nuevo_total = noches * self.costo_noche
        diferencia = nuevo_total - self.deposito.value()

        self.label_costo_original.setText(f"Costo original: ${self.costo_original:.2f}")
        self.label_costo_nuevo.setText(f"Nuevo costo: ${nuevo_total:.2f}")

        if diferencia > 0:
            self.label_diferencia.setStyleSheet("color: red; font-weight: bold;")
            self.label_diferencia.setText(f"El cliente debe pagar una diferencia de: ${diferencia:.2f}")
        elif diferencia < 0:
            self.label_diferencia.setStyleSheet("color: green; font-weight: bold;")
            self.label_diferencia.setText(f"Al cliente se le debe una diferencia de: ${abs(diferencia):.2f}")
        else:
            self.label_diferencia.setStyleSheet("color: black; font-weight: normal;")
            self.label_diferencia.setText("No hay diferencia de costo entre la original y la modificada.")

    def validar_fechas_disponibilidad(self):
        """Valida la disponibilidad de la habitación cuando cambian las fechas"""
        try:
            num_habitacion = self.num_habitacion.value()
            entrada = self.fecha_entrada.date().toString("yyyy-MM-dd")
            salida = self.fecha_salida.date().toString("yyyy-MM-dd")
            
            # Validar que la fecha de salida sea posterior a la entrada
            if self.fecha_salida.date() <= self.fecha_entrada.date():
                return  # No validar disponibilidad si las fechas no son válidas
            
            # Validar disponibilidad de la habitación en el nuevo rango de fechas
            # Excluir la reservación actual de la validación
            validacion = requests.get(
                f"{API_URL}/api/disponible_en_rango",
                params={
                    "username": self.username,
                    "password": self.password,
                    "num_habitacion": num_habitacion,
                    "fecha_entrada": entrada,
                    "fecha_salida": salida,
                    "excluir_reservacion": int(self.reservacion['Id_reservacion'])  # Excluir la reservación actual
                }
            )
            
            validacion_data = validacion.json()
            if not validacion_data.get("success"):
                return  # Error silencioso para no molestar al usuario
                
            if validacion_data.get("ocupado"):
                # Mostrar mensaje de no disponibilidad
                msg = QtWidgets.QMessageBox(self)
                msg.setIcon(QtWidgets.QMessageBox.Warning)
                msg.setWindowTitle("Fechas no disponibles")
                msg.setText("La habitación ya tiene una reservación en el rango de fechas seleccionado.")
                msg.setInformativeText("Por favor, selecciona fechas diferentes o cambia a otra habitación.")
                msg.setStandardButtons(QtWidgets.QMessageBox.Ok)
                msg.setStyleSheet("""
                    QMessageBox {
                        background-color: white;
                        font: 10pt 'Segoe UI';
                    }
                    QLabel {
                        color: #000;
                        background-color: transparent;
                    }
                    QPushButton {
                        min-width: 80px;
                        padding: 6px;
                        font: bold 10pt 'Segoe UI';
                        border-radius: 6px;
                        background-color: #ff6b35;
                        color: white;
                    }
                    QPushButton:hover {
                        background-color: #e55a30;
                    }
                """)
                msg.exec_()

                # Revertir a las últimas fechas válidas para no dejar el conflicto a medias
                self.fecha_entrada.blockSignals(True)
                self.fecha_salida.blockSignals(True)
                self.fecha_entrada.setDate(self._fecha_entrada_valida)
                self.fecha_salida.setDate(self._fecha_salida_valida)
                self.fecha_entrada.blockSignals(False)
                self.fecha_salida.blockSignals(False)
                self.actualizar_costos()
                return

            # Fechas válidas y disponibles: quedan como nueva referencia
            self._fecha_entrada_valida = self.fecha_entrada.date()
            self._fecha_salida_valida = self.fecha_salida.date()

        except Exception as e:
            # Error silencioso para no interrumpir la edición
            print(f"Error validando fechas: {e}")

    def obtener_costo_actualizar_monto(self):
        if self.bloqueo_temporal:
            return

        self.bloqueo_temporal = True
        QtCore.QTimer.singleShot(300, lambda: setattr(self, "bloqueo_temporal", False))

        try:
            num_hab_nuevo = self.num_habitacion.value()
            num_hab_anterior = int(self.reservacion['Num_habitacion'])

            # Si no ha cambiado el número de habitación, solo actualizamos el costo
            if num_hab_nuevo == num_hab_anterior:
                response = requests.get(
                    f"{API_URL}/api/costo_habitacion/{num_hab_nuevo}",
                    params={"username": self.username, "password": self.password}
                )
                data = response.json()
                if data['success']:
                    # Misma habitación: se respeta la tarifa con la que se
                    # reservó (igual que hace el servidor al guardar).
                    self.costo_noche = float(self.reservacion['Costo_Habitacion'])
                    self.max_huespedes = int(data['numero_huespedes'])
                    self.actualizar_costos()
                    self.validar_capacidad_huespedes()  # Validar después de obtener la capacidad
                else:
                    QtWidgets.QMessageBox.warning(None, "Error", data['message'])
                return  # 🛑 Salimos de la función

            # Si sí cambió, validamos disponibilidad
            entrada = self.fecha_entrada.date().toString("yyyy-MM-dd")
            salida = self.fecha_salida.date().toString("yyyy-MM-dd")

            validacion = requests.get(
                f"{API_URL}/api/disponible_en_rango",
                params={
                    "username": self.username,
                    "password": self.password,
                    "num_habitacion": num_hab_nuevo,
                    "fecha_entrada": entrada,
                    "fecha_salida": salida
                }
            )
            validacion_data = validacion.json()
            if not validacion_data.get("success"):
                QtWidgets.QMessageBox.warning(None, "Error", f"No se pudo verificar la disponibilidad: {validacion_data.get('message')}")
                return
            if validacion_data.get("ocupado"):
                QtWidgets.QMessageBox.critical(None, "No disponible", "La habitación seleccionada ya tiene una reservación para esas fechas.")
                self.num_habitacion.setValue(num_hab_anterior)
                return

            # Si está disponible, continuamos
            response = requests.get(
                f"{API_URL}/api/costo_habitacion/{num_hab_nuevo}",
                params={"username": self.username, "password": self.password}
            )
            data = response.json()
            if data['success']:
                self.costo_noche = float(data['costo_noche'])
                self.max_huespedes = int(data['numero_huespedes'])
                self.actualizar_costos()
                self.validar_capacidad_huespedes()  # Validar después de obtener la capacidad

                hoy = QtCore.QDate.currentDate().toPyDate()
                entrada_dt = self.fecha_entrada.date().toPyDate()
                salida_dt = self.fecha_salida.date().toPyDate()

                if entrada_dt <= hoy <= salida_dt:
                    payload = {
                        "username": self.username,
                        "password": self.password,
                        "hab_anterior": num_hab_anterior,
                        "hab_nueva": num_hab_nuevo
                    }
                    actualizar = requests.put(f"{API_URL}/api/actualizar_disponibilidad", json=payload)
                    resultado = actualizar.json()
                    if not resultado.get("success"):
                        QtWidgets.QMessageBox.warning(None, "Advertencia", f"No se pudo actualizar disponibilidad: {resultado.get('message')}")
            else:
                QtWidgets.QMessageBox.warning(None, "Error", data['message'])

        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", str(e))




    def guardar_y_validar(self):
        entrada = self.fecha_entrada.date().toPyDate()
        salida = self.fecha_salida.date().toPyDate()

        if salida <= entrada:
            QtWidgets.QMessageBox.warning(None, "Fechas inválidas", "La fecha de salida debe ser posterior a la de entrada.")
            return

        # Verificación final de disponibilidad antes de guardar
        try:
            validacion = requests.get(
                f"{API_URL}/api/disponible_en_rango",
                params={
                    "username": self.username,
                    "password": self.password,
                    "num_habitacion": self.num_habitacion.value(),
                    "fecha_entrada": self.fecha_entrada.date().toString("yyyy-MM-dd"),
                    "fecha_salida": self.fecha_salida.date().toString("yyyy-MM-dd"),
                    "excluir_reservacion": int(self.reservacion['Id_reservacion'])
                }
            )
            validacion_data = validacion.json()
            if validacion_data.get("success") and validacion_data.get("ocupado"):
                QtWidgets.QMessageBox.critical(None, "No disponible",
                    "La habitación ya tiene una reservación en el rango de fechas seleccionado.\nNo se puede guardar.")
                return
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"No se pudo verificar disponibilidad: {e}")
            return

        # Confirmación con fondo blanco
        mensaje = QtWidgets.QMessageBox(self)
        mensaje.setWindowTitle("Confirmación")
        mensaje.setText("¿Estás seguro de que los datos son correctos?\n\nEsta acción actualizará la reservación.")
        mensaje.setIcon( QtWidgets.QMessageBox.Question)
        mensaje.setStandardButtons(QtWidgets.QMessageBox.Ok | QtWidgets.QMessageBox.Cancel)

        # Estilo de fondo blanco
        mensaje.setStyleSheet("""
            QMessageBox {
                background-color: white;
                font: 10pt 'Segoe UI';
            }
            QLabel {
                color: #000;
                background-color: transparent;
            }
            QPushButton {
                min-width: 80px;
                padding: 6px;
                font: bold 10pt 'Segoe UI';
                border-radius: 6px;
                background-color: #0078D7;
                color: white;
            }
            QPushButton:hover {
                background-color: #005fa3;
            }
        """)

        respuesta = mensaje.exec_()
        if respuesta == QtWidgets.QMessageBox.Ok:
            self.enviar_actualizacion()




    def enviar_actualizacion(self):
        payload = {
            "Id_reservacion": self.reservacion["Id_reservacion"],
            "Num_habitacion": self.num_habitacion.value(),
            "Fecha_entrada": self.fecha_entrada.date().toString("yyyy-MM-dd"),
            "Fecha_salida": self.fecha_salida.date().toString("yyyy-MM-dd"),
            "Numero_adultos": self.no_adultos.value(),
            "Numero_ninos": self.no_ninios.value(),
            "Cantidad_toallas": self.toallas.value(),
            "Deposito": self.deposito.value(),
            "Observaciones": self.observaciones.toPlainText(),
            "username": self.username,
            "password": self.password
        }

        try:
            r = requests.put(f"{API_URL}/api/modificar_reservacion", json=payload)
            if r.ok and r.json().get("success"):
                QtWidgets.QMessageBox.information(None, "Éxito", "Reservación actualizada.")
                self.accept()
            else:
                QtWidgets.QMessageBox.critical(None, "Error", f"No se pudo actualizar: {r.json().get('message')}")
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", str(e))

    def validar_capacidad_huespedes(self):
        """Valida que la suma de adultos + niños no exceda la capacidad de la habitación"""
        try:
            if self.max_huespedes == 0:
                # Si no tenemos la capacidad cargada, no validamos aún
                self.label_capacidad.setText("🏠 Obteniendo información de la habitación...")
                return
            
            adultos = self.no_adultos.value()
            ninios = self.no_ninios.value()
            total_huespedes = adultos + ninios
            
            # Actualizar label de capacidad SIEMPRE
            if total_huespedes <= self.max_huespedes:
                self.label_capacidad.setText(f"🏠 Capacidad: {total_huespedes}/{self.max_huespedes} huéspedes ({adultos} adultos + {ninios} niños)")
                self.label_capacidad.setStyleSheet("color: #006600; font-weight: bold; font-size: 10pt; padding: 3px; background-color: #f0fff0; border: 1px solid #006600; border-radius: 5px;")
            else:
                self.label_capacidad.setText(f"⚠️ EXCEDE CAPACIDAD: {total_huespedes}/{self.max_huespedes} huéspedes ({adultos} adultos + {ninios} niños)")
                self.label_capacidad.setStyleSheet("color: #cc0000; font-weight: bold; font-size: 10pt; padding: 3px; background-color: #fff0f0; border: 1px solid #cc0000; border-radius: 5px;")
            
            # Limpiar estilos previos
            self.no_adultos.setStyleSheet("")
            self.no_ninios.setStyleSheet("")
            
            # Ocultar mensaje de error previo si existe
            if hasattr(self, 'label_error_capacidad'):
                self.label_error_capacidad.setVisible(False)
            
            if total_huespedes > self.max_huespedes:
                # Aplicar estilo de error
                estilo_error = """
                    QSpinBox {
                        border: 2px solid red;
                        background-color: #ffeeee;
                        color: red;
                        font-weight: bold;
                    }
                """
                self.no_adultos.setStyleSheet(estilo_error)
                self.no_ninios.setStyleSheet(estilo_error)
            
            if total_huespedes > self.max_huespedes:
                # Aplicar estilo de error a los campos
                estilo_error = """
                    QSpinBox {
                        border: 2px solid red;
                        background-color: #ffeeee;
                        color: red;
                        font-weight: bold;
                    }
                """
                self.no_adultos.setStyleSheet(estilo_error)
                self.no_ninios.setStyleSheet(estilo_error)
                
                # Limitar los valores automáticamente
                if adultos > self.max_huespedes:
                    self.no_adultos.setValue(self.max_huespedes)
                    self.no_ninios.setValue(0)
                else:
                    diferencia = total_huespedes - self.max_huespedes
                    nuevo_ninios = max(0, ninios - diferencia)
                    self.no_ninios.setValue(nuevo_ninios)
            else:
                # Aplicar estilo normal
                estilo_normal = """
                    QSpinBox {
                        border: 1px solid #ccc;
                        background-color: #f9f9f9;
                        color: black;
                        font-weight: normal;
                    }
                """
                self.no_adultos.setStyleSheet(estilo_normal)
                self.no_ninios.setStyleSheet(estilo_normal)
                
        except Exception as e:
            print(f"Error en validar_capacidad_huespedes: {e}")

    def obtener_capacidad_inicial(self):
        """Obtiene la capacidad inicial de la habitación al cargar el formulario"""
        try:
            num_habitacion = int(self.reservacion['Num_habitacion'])
            response = requests.get(
                f"{API_URL}/api/costo_habitacion/{num_habitacion}",
                params={"username": self.username, "password": self.password}
            )
            data = response.json()
            if data['success']:
                self.max_huespedes = int(data['numero_huespedes'])
                self.validar_capacidad_huespedes()  # Validar con los datos cargados
            else:
                print(f"Error obteniendo capacidad inicial: {data['message']}")
        except Exception as e:
            print(f"Error en obtener_capacidad_inicial: {e}")
