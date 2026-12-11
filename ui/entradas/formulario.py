from utils import conexion as requests
from utils.utils import API_URL
import time
from PyQt5 import QtWidgets
from ui.comun import marcar_boton_activo


class EntradasFormularioMixin:

    def mostrar_error_una_vez(self, mensaje: str, ventana: str = "Error"):
        ahora = time.time()
        if getattr(self, "_mostrando_error", False):
            return
        if getattr(self, "_ultima_error_msg", "") == mensaje and (ahora - getattr(self, "_ultima_error_ts", 0)) < 2.0:
            return
        self._mostrando_error = True
        try:
            msg = QtWidgets.QMessageBox(None)
            msg.setIcon(QtWidgets.QMessageBox.Critical)
            msg.setWindowTitle(ventana)
            msg.setText(mensaje)
            msg.setStandardButtons(QtWidgets.QMessageBox.Ok)
            msg.exec_()
        finally:
            self._ultima_error_msg = mensaje
            self._ultima_error_ts = time.time()
            self._mostrando_error = False

    def LimpiarContenidoFormulario(self):
        self.nombre_repre.setText("")
        self.email.setText("")
        self.btn_fecha_entrada.setText('....')
        self.btn_fecha_salida.setText('....')
        self.no_habita.setValue(0)
        self.monto_pago.setValue(0)
        self.monto_cobro = 0
        self.Matri_carro.setText('')
        self.costo_hab = 0
        self.max_huespedes = 0
        self.fechaEntrada = ''
        self.fechaSalida = ''
        self.num_noches.setValue(0)
        self.No_ninios.setValue(0)
        self.No_adultos.setValue(1)
        self.Telefono.setText('')
        self.Toallas.setValue(0)
        self.Observaciones.setText('')
        self.line_cobro.setText('')
        self.monto_pago.setValue(0)
        self.LineEdit_Grupo.setText('')
        self.anterior = 0

    def LimpiarContenidoFormularioGrupos(self):
        self.LineEdit_NombreGrupo.setText('')
        self.LineEdit_Responsable.setText('')

    def getDatosFormularioGrupos(self):
        nombre_responsable = self.LineEdit_Responsable.text().strip()
        nombre_grupo = self.LineEdit_NombreGrupo.text().strip()
        if nombre_responsable != '' and nombre_grupo != '':
            return {'nombre_responsable': nombre_responsable, 'nombre_grupo': nombre_grupo, 'success': True}
        return {'success': False, 'message': 'Todos los campos son obligatorios'}

    def getDatosFormularioEntradas(self):
        fe_str = self.fechaEntrada.toString("yyyy-MM-dd") if self.fechaEntrada else ''
        fs_str = self.fechaSalida.toString("yyyy-MM-dd") if self.fechaSalida else ''
        campos = {
            'nombre': self.nombre_repre.text().strip(),
            'fechaEntrada': fe_str,
            'fechaSalida': fs_str,
            'noHabitacion': self.no_habita.value(),
            'montoCobro': self.monto_cobro
        }
        mensajes = {
            'nombre': 'El campo nombre es obligatorio',
            'fechaEntrada': 'El campo fecha de entrada es obligatorio',
            'fechaSalida': 'El campo fecha de salida es obligatorio',
            'noHabitacion': 'El campo número de habitación es obligatorio',
            'montoCobro': 'El monto de cobro es obligatorio por favor elegir\n una entrada valida para el campo de habitación o fechas'
        }
        for campo, valor in campos.items():
            if valor in ['', '....', 0]:
                return {'success': False, 'message': mensajes[campo]}
        datos = campos
        datos['success'] = True
        datos['matricula'] = self.Matri_carro.text().strip()
        datos['no_adultos'] = self.No_adultos.value()
        datos['costo_hab'] = self.costo_hab
        datos['no_noches'] = self.num_noches.value()
        datos['no_ninios'] = self.No_ninios.value()
        datos['telefono'] = self.Telefono.text().strip()
        datos['toallas'] = self.Toallas.value()
        datos['email'] = self.email.text().strip()
        datos['NombreGrupo'] = self.LineEdit_Grupo.text().strip()
        datos["Observaciones"] = self.Observaciones.toPlainText()
        datos['montoPago'] = self.monto_pago.value()
        return datos

    def ObtenerCostoHabDisponible(self):
        numero_habitacion = self.no_habita.value()
        fe_str = self.fechaEntrada.toString("yyyy-MM-dd") if self.fechaEntrada else ''
        fs_str = self.fechaSalida.toString("yyyy-MM-dd") if self.fechaSalida else ''
        datos = {
            'no_habitacion': numero_habitacion,
            'fechaEntrada': fe_str,
            'fechaSalida': fs_str
        }
        if numero_habitacion != 0 and fe_str and fs_str:
            response = requests.post(f"{API_URL}/api/ObtenerCostoHabi", json=datos)
            data = response.json()
            if data['success']:
                consulta = data.get('costoHab')
                self.max_huespedes = data.get('numero_huespedes', 0)
                if consulta:
                    self.monto_cobro = float(consulta)
                    self.costo_hab = self.monto_cobro
                    if self.num_noches.value() > 0:
                        self.monto_cobro = self.monto_cobro * self.num_noches.value()
                    self.line_cobro.setText(f"${str(self.monto_cobro)}")
                else:
                    self.mostrar_error_una_vez(data['message'])
                    self.line_cobro.setText("")
                    self.monto_cobro = 0
                    self.anterior = 0
                    self.no_habita.setValue(0)
            else:
                self.mostrar_error_una_vez(data['message'])
                self.line_cobro.setText("")
                self.monto_cobro = 0
                self.anterior = 0
                self.no_habita.setValue(0)

    def RegistarGrupo(self):
        datos = self.getDatosFormularioGrupos()
        if not datos['success']:
            QtWidgets.QMessageBox.critical(None, "Error", datos['message'])
            return
        _style_normal = (
            'QPushButton { background-color: rgb(71, 130, 75); font-family: "Roboto Black"; '
            'font-size: 10pt; font-weight: 87; color: rgb(255, 255, 255); '
            'border: 2px solid rgb(50, 100, 55); border-radius: 6px; padding: 6px 12px; }'
            'QPushButton:hover { background-color: rgb(60, 115, 65); border-color: rgb(40, 90, 50); }'
            'QPushButton:pressed { background-color: rgb(50, 100, 55); border-color: rgb(30, 80, 45); }'
        )
        _style_busy = (
            'QPushButton { background-color: #cccccc; color: #666666; '
            'border: 2px solid #aaaaaa; border-radius: 6px; font-size: 10pt; padding: 6px 12px; }'
        )
        self.btn_reg_grupo.setEnabled(False)
        self.btn_reg_grupo.setText("Guardando...")
        self.btn_reg_grupo.setStyleSheet(_style_busy)
        QtWidgets.QApplication.processEvents()
        try:
            response = requests.post(f"{API_URL}/api/RegistrarGrupo", json=datos)
            data = response.json()
            if data.get('success'):
                self.LimpiarContenidoFormularioGrupos()
                self.ActualizarTablaGrupos()
                QtWidgets.QMessageBox.information(None, "Éxito", 'Registro guardado con exito')
            else:
                QtWidgets.QMessageBox.critical(None, "Error", data.get('message'))
        finally:
            self.btn_reg_grupo.setEnabled(True)
            self.btn_reg_grupo.setText("FINALIZAR")
            self.btn_reg_grupo.setStyleSheet(_style_normal)

    def Busqueda(self, event):
        try:
            nom_responsable = self.buscar_reg.text().strip()
            nom_grupo = self.buscar_grupo_hist.text().strip()
            if self.fecha_fina != '' and self.fecha_inic != '':
                fecha_inicial = self.fecha_inic.toString("yyyy-MM-dd")
                fecha_final = self.fecha_fina.toString("yyyy-MM-dd")
            else:
                if nom_responsable == '' and nom_grupo == '':
                    QtWidgets.QMessageBox.information(
                        None, "Filtro requerido",
                        "Por favor seleccione un rango de fechas para poder hacer la búsqueda.")
                    return
                fecha_inicial = ""
                fecha_final = ""
            _style_normal = (
                'QPushButton#btn_buscar { background-color: #0078D7; color: white; '
                'border: 2px solid #005A9E; border-radius: 10px; font: 10pt "Verdana"; font-weight: bold; }'
                'QPushButton#btn_buscar:hover { background-color: #005A9E; }'
                'QPushButton#btn_buscar:pressed { background-color: #003B6F; }'
            )
            _style_busy = (
                'QPushButton#btn_buscar { background-color: #cccccc; color: #666666; '
                'border: 2px solid #aaaaaa; border-radius: 10px; font: 10pt "Verdana"; font-weight: bold; }'
            )
            self.btn_buscar.setEnabled(False)
            self.btn_buscar.setText("Buscando...")
            self.btn_buscar.setStyleSheet(_style_busy)
            QtWidgets.QApplication.processEvents()
            try:
                datos = {'Fecha_i': fecha_inicial, 'Fecha_f': fecha_final, 'nom_responsable': nom_responsable, 'nombre_grupo': nom_grupo, 'campo_fecha': 'Fecha_entrada', 'vista': 'Historial_Registros'}
                response = requests.post(f"{API_URL}/api/RealizarBusqueda", json=datos)
                respuesta = response.json()
                consulta = respuesta.get('resultado')
                self.tabla_historial_registro.setRowCount(0)
                self.tabla_historial_registro.setRowCount(50)
                self.LlenarTablaHistorialRegistro(consulta=consulta, success=respuesta.get('success'))
            finally:
                self.btn_buscar.setEnabled(True)
                self.btn_buscar.setText("Buscar")
                self.btn_buscar.setStyleSheet(_style_normal)
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"Error:{str(e)}")

    def _set_active_nav(self, active_btn):
        marcar_boton_activo([self.btn_habita_dispo, self.btn_registro,
                             self.btn_historial_registro, self.btn_grupo], active_btn)

    def mousePressedHD(self, event):
        self.stackedWidget.setCurrentIndex(0)
        self.label_8.setText("HABITACIONES DISPONIBLES")
        self._set_active_nav(self.btn_habita_dispo)

    def mousePressedRg(self, event):
        self.stackedWidget.setCurrentIndex(1)
        self.label_8.setText("REGISTRO")
        self._set_active_nav(self.btn_registro)

    def mousePressedHR(self, event):
        self.stackedWidget.setCurrentIndex(2)
        self.label_8.setText("HISTORIAL DE REGISTRO")
        self._set_active_nav(self.btn_historial_registro)
        self._ajustar_columnas_historial()

    def mousePressedRegGrupo(self, event):
        self.stackedWidget.setCurrentIndex(3)
        self.label_8.setText('REGISTRAR GRUPO')
        self._set_active_nav(self.btn_grupo)

    def validar_numero_huespedes(self):
        if self.max_huespedes == 0:
            return
        total_huespedes = self.No_adultos.value() + self.No_ninios.value()
        if total_huespedes > self.max_huespedes:
            QtWidgets.QMessageBox.warning(None, "Capacidad Excedida", f"La habitación es para {self.max_huespedes} huéspedes.\n\n")
            self.No_adultos.setValue(1)
            self.No_ninios.setValue(0)

    def set_credentials(self, username, password):
        self.username = username
        self.password = password
        print(" Credenciales establecidas. Esperando acción del usuario para cargar reservaciones.")
