from PyQt5 import QtCore, QtGui, QtWidgets
from utils.utils import API_URL
from PyQt5.QtGui import QMovie
from ui.Menu import Ui_Menu
from ui.Loging import login
from hilos.EstadoHotelPrecargaThread import EstadoHotelPrecargaThread
from hilos.LoginThread import LoginThread
from utils.utils import get_image_path, get_root_path, get_writable_path
from utils import conexion as requests
import sys
import os
import re
import traceback
from datetime import datetime
from docxtpl import DocxTemplate
import threading
from utils.hilos_qt import mantener_vivo
from utils import backup_db
from utils.fechas import iso, para_mostrar

# Cada cuánto se revisa, con la app abierta, si ya se hizo el respaldo del día.
INTERVALO_RESPALDO_MS = 60 * 60 * 1000




class main_window(QtWidgets.QWidget):
    # Resultado de backup_db.respaldo_automatico: (estado, detalle)
    respaldo_terminado = QtCore.pyqtSignal(object)

    def __init__(self):
        super().__init__()

        self.username = None
        self.password = None

        # Configurar propiedades de la ventana para asegurar visibilidad
        self.setWindowTitle("Hotel Posada Riscal - Sistema de Gestión")
        self.setWindowIcon(QtGui.QIcon(get_image_path("Hotel.ico")))

        # Limitar el estilo al contenedor raíz para no afectar QMessageBox
        self.setObjectName("MainRoot")
        self.setStyleSheet('''
        #MainRoot {
            background: qlineargradient(
                x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 #1CB5E0,
                stop: 1 #000046
            );
        }
        ''')
        # Asegurar que el fondo estilizado se pinte desde el inicio
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        # Permitir que el stacked muestre el gradiente del contenedor
        self.setAutoFillBackground(False)

        self.lg = login()
        self.menu = Ui_Menu()
        self.resize(787, 531)
        self.verticalLayout_2 = QtWidgets.QVBoxLayout(self)
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_2.setSpacing(0)
        self.stackedWidget = QtWidgets.QStackedWidget(self)
        self.verticalLayout_2.addWidget(self.stackedWidget)

        self.stackedWidget.addWidget(self.lg)
        self.stackedWidget.addWidget(self.menu)

        self.loading_label = QtWidgets.QLabel(self)
        self.loading_label.setAlignment(QtCore.Qt.AlignCenter)
        self.loading_label.setStyleSheet("""
            background-color: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #1CB5E0, stop:1 #000046
            );
        """)
        self.loading_label.setVisible(False)
        self.movie = QMovie(get_image_path("Carga.gif"))
        self.movie.setCacheMode(QtGui.QMovie.CacheAll)
        self.movie.setSpeed(100)
        self.movie.finished.connect(self.repetir_si_visible)

        self.loading_label.setMovie(self.movie)
        self.loading_label.setGeometry(self.rect())
        self.loading_label.raise_()

        self.lg.Button_session.clicked.connect(self.sesion_activada)
        self.menu.salir_btn.clicked.connect(self.sesion_desacticada)
        self.menu.menu_Salidas.btn_finalizar.clicked.connect(self.RealizarCheckOut)
        self.menu.menu_Entradas.finalizar.clicked.connect(self.RealizarCheckIn)

        # Respaldo automático de la base: al iniciar sesión y luego cada hora
        # (hace como máximo uno por día, ver utils/backup_db.py).
        self.respaldo_terminado.connect(self._resultado_respaldo)
        self._aviso_respaldo_mostrado = False
        self._timer_respaldo = QtCore.QTimer(self)
        self._timer_respaldo.setInterval(INTERVALO_RESPALDO_MS)
        self._timer_respaldo.timeout.connect(self._revisar_respaldo)

        effect = QtWidgets.QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(effect)
        self.anim = QtCore.QPropertyAnimation(effect, b"opacity")
        self.anim.setDuration(2000)
        self.anim.setStartValue(0)
        self.anim.setEndValue(1)
        self.anim.start()


    def closeEvent(self, evento):
        # El servidor ahora es manejado por el launcher
        evento.accept()

    def repetir_si_visible(self):
        if self.loading_label.isVisible():
            self.movie.start()

    def sesion_activada(self):
        password = self.lg.enter_password.text()
        username = self.lg.Enter_name.text()

        if not password or not username:
            QtWidgets.QMessageBox.critical(None, "Error", "Por favor completa todos los campos")
            return

        self.loading_label.setGeometry(self.rect())
        self.loading_label.setVisible(True)
        self.movie.start()
        QtWidgets.QApplication.processEvents()

        self.login_thread = LoginThread(username, password)
        self.login_thread.login_result.connect(self.procesar_resultado_login)
        mantener_vivo(self.login_thread).start()

    def procesar_resultado_login(self, data, error):
        if error:
            self.movie.stop()
            self.loading_label.setVisible(False)
            QtWidgets.QMessageBox.critical(None, "Error de conexión", error)
            return

        if not data['success']:
            self.movie.stop()
            self.loading_label.setVisible(False)
            QtWidgets.QMessageBox.critical(None, "Error", data.get('message'))
            return

        self.username = self.lg.Enter_name.text()
        self.password = self.lg.enter_password.text()

        self.lg.enter_password.setText("")
        self.lg.Enter_name.setText("")

        hab_disp = data['result']
        self.menu.menu_Entradas.tabla_habitaciones_disponi.setRowCount(len(hab_disp))


        for row, habitacion in enumerate(hab_disp):
            self.menu.menu_Entradas.tabla_habitaciones_disponi.setItem(row, 0, QtWidgets.QTableWidgetItem(str(habitacion['num_habitacion'])))
            self.menu.menu_Entradas.tabla_habitaciones_disponi.setItem(row, 1, QtWidgets.QTableWidgetItem(habitacion['tipo_habitacion']))
            self.menu.menu_Entradas.tabla_habitaciones_disponi.setItem(row, 2, QtWidgets.QTableWidgetItem(str(habitacion['costo_noche'])))

        self.menu.menu_Estado_hotel.set_credentials(self.username, self.password)
        self.menu.menu_Modificaciones.set_credentials(self.username, self.password)
        self.menu.menu_Salidas.set_credentials(self.username, self.password)
        self.menu.menu_Entradas.set_credentials(self.username, self.password)
        # Analisis (widget, import de matplotlib y sus graficas) se crea y
        # carga de forma perezosa (ver Menu._asegurar_analisis /
        # mostarMenuAnalisis) la primera vez que se visita esa pestaña, en
        # vez de aqui, para no retrasar el login/arranque con eso y el
        # render de matplotlib que el usuario quiza nunca pida ver.
        self.menu.set_credenciales_analisis(self.username, self.password)
        self.menu.menu_Entradas.ActualizarTablaGrupos()
        if hasattr(self.menu.menu_Entradas, '_grupos_todos'):
            self.menu.menu_Estado_hotel.cache["grupos"] = self.menu.menu_Entradas._grupos_todos
        self.ActualizarTablas()



        self.precarga_estado_hotel_thread = EstadoHotelPrecargaThread(self.menu.menu_Estado_hotel, self.username, self.password)
        self.precarga_estado_hotel_thread.done.connect(self.finalizar_precarga)
        mantener_vivo(self.precarga_estado_hotel_thread).start()

        self._aviso_respaldo_mostrado = False
        self._revisar_respaldo()
        self._timer_respaldo.start()

    def _revisar_respaldo(self):
        """Hace en segundo plano el respaldo del día si todavía no existe."""
        if not self.username:
            return
        usuario, contrasena = self.username, self.password

        def trabajo():
            try:
                resultado = backup_db.respaldo_automatico(usuario, contrasena)
            except Exception as e:  # un respaldo fallido nunca debe cerrar la app
                resultado = ('error', str(e))
            # La señal llega al hilo principal; aquí no se toca la interfaz.
            self.respaldo_terminado.emit(resultado)

        # Hilo de Python y no QThread: si la app se cierra a medio respaldo no
        # se cae, y el .tmp que quede a medias se borra en el siguiente intento.
        threading.Thread(target=trabajo, daemon=True).start()

    def _resultado_respaldo(self, resultado):
        estado, detalle = resultado
        if estado in ('hecho', 'error'):
            print(f"Respaldo automático ({estado}): {detalle}")
        if estado == 'error' and not self._aviso_respaldo_mostrado:
            # Un aviso por sesión; se reintenta cada hora sin volver a avisar.
            self._aviso_respaldo_mostrado = True
            QtWidgets.QMessageBox.warning(
                None, "Respaldo automático",
                "No se pudo hacer el respaldo de hoy de la base de datos.\n\n"
                f"{detalle}\n\n"
                "La aplicación sigue funcionando normalmente y se volverá a intentar en una hora.")

    def finalizar_precarga(self):
        self.movie.stop()
        self.loading_label.setVisible(False)
        self.stackedWidget.setCurrentIndex(1)

    def ActualizarTablas(self):
        self.menu.menu_Salidas.ActualizarTablasMenuSalidas()
        self.menu.menu_Entradas.ActualizarTablasMenuEntradas()
        self.menu.menu_Estado_hotel.actualizar_vistas_estado()        
            
    def HilosCheckIn(self):
        # Las tablas se descargan en segundo plano y se llenan en el hilo
        # principal: Qt no permite tocar la interfaz desde otro hilo.
        self.menu.menu_Entradas.actualizar_tabla_habitaciones_disp_en_segundo_plano()
        self.menu.menu_Salidas.ActualizarTablasMenuSalidas()

    def _confirmar(self, texto):
        mensaje = QtWidgets.QMessageBox(None)
        mensaje.setWindowTitle("Confirmación")
        mensaje.setText(texto)
        mensaje.setIcon(QtWidgets.QMessageBox.Question)
        mensaje.setStandardButtons(QtWidgets.QMessageBox.Ok | QtWidgets.QMessageBox.Cancel)
        return mensaje.exec_() == QtWidgets.QMessageBox.Ok

    def RealizarCheckOut(self):
        salidas = self.menu.menu_Salidas
        no_hab = salidas.NoHabitacion.value()
        toallas = salidas.Toallas_entregadas.value()
        llaves = salidas.llaves.isChecked()
        controles = salidas.controles_entre.value()
        observaciones = salidas.observaciones.toPlainText()
        llaves_entre = 1 if llaves else 0
        fecha_hoy = datetime.now().date()   # Fecha en la que se hace el check-out

        datos = {'no_habitacion': no_hab, 'llaves': llaves, 'toallas': toallas,
                 'controles': controles, 'observaciones': observaciones}

        if not self._confirmar("¿Estás seguro de realizar esta acción?"):
            return

        try:
            data = requests.post(f"{API_URL}/api/BuscarEntrada_CheckOut", json=datos).json()
            if not data.get('success'):
                QtWidgets.QMessageBox.critical(None, "Error", data.get('message'))
                return

            fecha_salida = datetime.strptime(data['fecha_salida'], '%Y-%m-%d').date()
            diferencia_dias = (fecha_hoy - fecha_salida).days
            costo_articulos = float(data.get('costo_adi') or 0)
            costo_dias_extra = 0.0

            # Si el usuario cancela cualquiera de estos avisos, NO se hace el
            # check-out (antes el aviso de adeudo podía anular un "Cancelar").
            if diferencia_dias < 0:
                if not self._confirmar(f"Esta salida es para la fecha {fecha_salida.strftime('%d/%m/%Y')},\n"
                                       f"¿Desea realizar la salida?"):
                    return
            elif diferencia_dias > 0:
                costo_dias_extra = float(data['costo_hab']) * diferencia_dias
                if not self._confirmar(f"La salida debió ser hace {diferencia_dias} día/s, se cobrarán "
                                       f"${costo_dias_extra:,.2f}\npesos adicionales al huésped, ¿Desea continuar?"):
                    return

            adeudo = max(float(data['Adeudo']), 0.0)
            total_a_cobrar = adeudo + costo_dias_extra + costo_articulos
            if not self._confirmar_cobro_checkout(adeudo, costo_dias_extra, diferencia_dias,
                                                  costo_articulos, total_a_cobrar):
                return

            id_reservacion = list(data['valores'])[0]
            datos_check_out = {
                'valores': data['valores'],
                'datos_adeudo': (data['Adeudo'], id_reservacion),
                'fecha_salida_real': fecha_hoy.strftime('%Y-%m-%d'),
                'costo_original': float(data.get('costo_original', 0)),
                'costo_adicional': costo_dias_extra,
            }
            respuesta_check_out = requests.post(f"{API_URL}/api/ConfirmarCheck_Out", json=datos_check_out).json()
            if not respuesta_check_out.get('success'):
                QtWidgets.QMessageBox.critical(None, "Error", respuesta_check_out.get('message'))
                return

            # Actualizar las tablas de la interfaz
            self.ActualizarTablas()
            salidas.BorrarContenidoFormularioSalidas()

            mensaje = QtWidgets.QMessageBox(None)
            mensaje.setWindowTitle("Resumen de Check-out")
            mensaje.setText(self._resumen_checkout_html(
                no_hab, data.get('toallas'), toallas, controles, llaves_entre, costo_articulos,
                costo_dias_extra, respuesta_check_out.get('costo_total'),
                respuesta_check_out.get('cobro_final', total_a_cobrar)))
            mensaje.setIcon(QtWidgets.QMessageBox.Information)
            mensaje.setStandardButtons(QtWidgets.QMessageBox.Ok)
            mensaje.exec_()
        except Exception:
            traceback.print_exc()
            QtWidgets.QMessageBox.critical(None, "Error", "Problema de conexion a la Base de datos")

    def _confirmar_cobro_checkout(self, adeudo, costo_dias_extra, diferencia_dias, costo_articulos, total_a_cobrar):
        """Si hay algo que cobrar, muestra el desglose y pide confirmar.
        Devuelve False si el recepcionista cancela."""
        if adeudo <= 0 and costo_articulos <= 0:
            return True
        desglose = []
        if adeudo > 0:
            desglose.append(f"Saldo pendiente de la estancia: ${adeudo:,.2f}")
        if costo_dias_extra > 0:
            desglose.append(f"Días extra ({diferencia_dias}): ${costo_dias_extra:,.2f}")
        if costo_articulos > 0:
            desglose.append(f"Artículos no devueltos: ${costo_articulos:,.2f}")
        return self._confirmar("El huésped debe pagar:\n\n" + "\n".join(desglose)
                               + f"\n\nTotal a cobrar: ${total_a_cobrar:,.2f}"
                               + "\n\n¿Desea continuar con el Check-out?")

    @staticmethod
    def _resumen_checkout_html(no_hab, toallas_prestadas, toallas, controles, llaves_entre,
                               costo_articulos, costo_dias_extra, costo_total, cobrado):
        fila_total = (f"<tr><td><b>Costo total de la estancia:</b></td><td>${costo_total:,.2f}</td></tr>"
                      if costo_total is not None else "")
        return f"""
                <b>Resumen</b><br><br>
                <table border="0" cellpadding="5" cellspacing="0">
                    <tr><td><b>Número de habitación:</b></td><td>{no_hab}</td></tr>
                    <tr><td><b>Toallas emprestadas:</b></td><td>{toallas_prestadas}</td></tr>
                    <tr><td><b>Toallas devueltas:</b></td><td>{toallas}</td></tr>
                    <tr><td><b>Controles emprestados:</b></td><td>2</td></tr>
                    <tr><td><b>Controles devueltos:</b></td><td>{controles}</td></tr>
                    <tr><td><b>Llaves devueltas:</b></td><td>{llaves_entre}</td></tr>
                    <tr><td><b>Costo adicional (artículos):</b></td><td>${costo_articulos:,.2f}</td></tr>
                    <tr><td><b>Días extra:</b></td><td>${costo_dias_extra:,.2f}</td></tr>
                    {fila_total}
                    <tr><td><b>Cobrado al salir:</b></td><td>${cobrado:,.2f}</td></tr>
                </table>
            """


    def RealizarCheckIn(self):
        datos = self.menu.menu_Entradas.getDatosFormularioEntradas()
        if not datos['success']:
            QtWidgets.QMessageBox.critical(None, "Error", datos['message'])
            return

        confirm = QtWidgets.QMessageBox.question(None, "Confirmación",
            "¿Estás seguro de realizar esta acción?",
            QtWidgets.QMessageBox.Ok | QtWidgets.QMessageBox.Cancel)
        if confirm != QtWidgets.QMessageBox.Ok:
            return

        pago_original = datos['montoPago']
        cambio = self._preguntar_cambio(datos)
        if cambio is None:
            return  # Operación cancelada
        cambio_regresado, cambio_pendiente = cambio
        # Banderas informativas (el servidor no las usa)
        datos['cambio_regresado'] = cambio_regresado
        datos['cambio_pendiente'] = cambio_pendiente

        data = requests.post(f"{API_URL}/api/RealizarCheckIn", json=datos).json()
        if not data['success']:
            QtWidgets.QMessageBox.critical(None, "Error", data['message'])
            return

        self.menu.menu_Entradas.LimpiarContenidoFormulario()
        self.HilosCheckIn()
        self._generar_ficha_entrada(datos)
        self._mostrar_resumen_al_actualizar(
            self._resumen_checkin_html(datos, pago_original, cambio_regresado, cambio_pendiente))

    def _preguntar_cambio(self, datos):
        """Si el cliente pagó de más, pregunta si se le regresó el cambio.

        Devuelve (cambio_regresado, cambio_pendiente), o None si se canceló.
        Si se regresó, el pago que se registra queda igual al cobro.
        """
        pago, cobro = datos['montoPago'], datos['montoCobro']
        if pago <= cobro:
            return False, 0
        pregunta = QtWidgets.QMessageBox(None)
        pregunta.setWindowTitle("Pago mayor al cobro")
        pregunta.setText("El cliente pagó más que el costo de la habitación.\n¿Se regresó el cambio?")
        pregunta.setIcon(QtWidgets.QMessageBox.Question)
        btn_si = pregunta.addButton("Sí, se regresó", QtWidgets.QMessageBox.AcceptRole)
        btn_no = pregunta.addButton("No, queda pendiente", QtWidgets.QMessageBox.RejectRole)
        pregunta.addButton(QtWidgets.QMessageBox.Cancel)
        pregunta.exec_()

        elegido = pregunta.clickedButton()
        if elegido == btn_si:
            datos['montoPago'] = cobro
            return True, 0
        if elegido == btn_no:
            return False, pago - cobro
        return None

    def _generar_ficha_entrada(self, datos):
        """Llena la plantilla Registro.docx y la abre. Si falla, solo avisa: el
        check-in ya quedó registrado en el servidor."""
        try:
            carpeta_destino = get_writable_path('Ficha de entrada')
            os.makedirs(carpeta_destino, exist_ok=True)
            nombre_archivo = (f"{iso(datos['fechaEntrada'])}-{iso(datos['fechaSalida'])} "
                              f"{nombre_archivo_seguro(datos['nombre'])}.docx")
            salida = ruta_sin_sobrescribir(carpeta_destino, nombre_archivo)
            rellenar_formulario_word(datos_ficha_word(datos), get_root_path('Registro.docx'), salida)
            os.startfile(salida)
        except Exception as e:
            QtWidgets.QMessageBox.warning(None, "Advertencia", f"No se pudo generar el documento Word automáticamente.\n{e}")

    @staticmethod
    def _resumen_checkin_html(datos, pago_original, cambio_regresado, cambio_pendiente):
        cambio = pago_original - datos['montoCobro'] if cambio_regresado else 0
        return f"""
            <b>Resumen</b><br><br>
            <table border="0" cellpadding="5" cellspacing="0">
                <tr><td><b>Número de habitación:</b></td><td>{datos['noHabitacion']}</td></tr>
                <tr><td><b>Fecha de entrada:</b></td><td>{datos['fechaEntrada']}</td></tr>
                <tr><td><b>Fecha de salida:</b></td><td>{datos['fechaSalida']}</td></tr>
                <tr><td><b>Costo de la habitación:</b></td><td>${datos['costo_hab']}</td></tr>
                <tr><td><b>Cobro:</b></td><td>${datos['montoCobro']}</td></tr>
                <tr><td><b>Monto de pago:</b></td><td>${pago_original}</td></tr>
                <tr><td><b>Cambio regresado:</b></td><td>${cambio}</td></tr>
                <tr><td><b>Cambio pendiente:</b></td><td>${cambio_pendiente}</td></tr>
            </table>
        """

    def _mostrar_resumen_al_actualizar(self, resumen_html):
        """Actualiza el estado del hotel en segundo plano y, al terminar,
        muestra el resumen (así la interfaz no se congela)."""
        def mostrar_resumen_checkin():
            self.menu.menu_Estado_hotel.actualizar_vistas_estado()
            mensaje = QtWidgets.QMessageBox(None)
            mensaje.setWindowTitle("Resumen de Check-in")
            mensaje.setText(resumen_html)
            mensaje.setIcon(QtWidgets.QMessageBox.Information)
            mensaje.setStandardButtons(QtWidgets.QMessageBox.Ok)
            mensaje.exec_()

        self.precarga_thread_post_checkin = EstadoHotelPrecargaThread(
            self.menu.menu_Estado_hotel, self.username, self.password)
        self.precarga_thread_post_checkin.done.connect(mostrar_resumen_checkin)
        mantener_vivo(self.precarga_thread_post_checkin).start()

    def sesion_desacticada(self):
        confirm = QtWidgets.QMessageBox.question(
            None,
            "Confirmar salida",
            "¿Estás seguro de que deseas cerrar sesión y reiniciar todo?",
            QtWidgets.QMessageBox.Ok | QtWidgets.QMessageBox.Cancel
        )

        if confirm != QtWidgets.QMessageBox.Ok:
            return

        # 1. Cerrar sesión del backend
        try:
            requests.get(f"{API_URL}/api/CloseSession")
        except Exception as e:
            print("   Error al cerrar sesión en el backend:", e)

        # 2. Limpiar credenciales
        self._timer_respaldo.stop()
        self.username = None
        self.password = None

        # 3. Limpiar vistas de módulos
        self.menu.menu_Entradas.LimpiarContenidoFormulario()
        self.menu.menu_Entradas.LimpiarContenidoFormularioGrupos()
        self.menu.menu_Salidas.BorrarContenidoFormularioSalidas()

        # 💾 Reiniciar caché del estado del hotel
        self.menu.menu_Estado_hotel.cache = {
            "estado_hotel": None,
            "entradas_dia": None,
            "salidas_dia": None,
            "estado_habitaciones": None
        }

        # Limpiar tablas de estado del hotel si están cargadas
        if hasattr(self.menu.menu_Estado_hotel, 'tabla_hab_ocup'):
            self.menu.menu_Estado_hotel.tabla_hab_ocup.setRowCount(0)
        if hasattr(self.menu.menu_Estado_hotel, 'tabla_entra_dia'):
            self.menu.menu_Estado_hotel.tabla_entra_dia.setRowCount(0)
        if hasattr(self.menu.menu_Estado_hotel, 'tabla_salid_dia'):
            self.menu.menu_Estado_hotel.tabla_salid_dia.setRowCount(0)
        if hasattr(self.menu.menu_Estado_hotel, 'tabla_resumen_estado'):
            self.menu.menu_Estado_hotel.tabla_resumen_estado.setRowCount(0)

        # 4. Limpiar datos del módulo de modificaciones
        self.menu.menu_Modificaciones.reservaciones_originales = []
        self.menu.menu_Modificaciones.reservaciones_actuales = []
        self.menu.menu_Modificaciones.reservaciones_a_eliminar = []
        self.menu.menu_Modificaciones.historial_deshacer = []
        self.menu.menu_Modificaciones.tabla.setRowCount(0)

        # 5. Limpiar campos del login
        self.lg.enter_password.setText("")
        self.lg.Enter_name.setText("")

        # 6. Volver al login
        self.stackedWidget.setCurrentIndex(0)





    def recargar_vistas_en_cache(self):
        print(" Recargando vistas en caché...")

        # Recargar Estado del hotel
        self.precarga_estado_hotel_thread = EstadoHotelPrecargaThread(self.menu.menu_Estado_hotel, self.username, self.password)
        mantener_vivo(self.precarga_estado_hotel_thread).start()

        # Recargar Entradas, Salidas y Estado del Hotel (resumenes)
        QtCore.QTimer.singleShot(0, self.menu.menu_Salidas.ActualizarTablasMenuSalidas)
        QtCore.QTimer.singleShot(0, self.menu.menu_Entradas.ActualizarTablasMenuEntradas)


def nombre_archivo_seguro(texto, maximo=80):
    """Quita los caracteres que Windows no permite en nombres de archivo
    (< > : " / \\ | ? * y caracteres de control)."""
    limpio = re.sub(r'[<>:"/\\|?*\x00-\x1f]', ' ', str(texto))
    limpio = re.sub(r'\s+', ' ', limpio).strip(' .')
    return limpio[:maximo].strip(' .') or 'sin nombre'


def ruta_sin_sobrescribir(carpeta, nombre_archivo):
    """Si ya existe una ficha con ese nombre, agrega (2), (3)... en vez de
    reemplazarla."""
    base, extension = os.path.splitext(nombre_archivo)
    ruta = os.path.join(carpeta, nombre_archivo)
    contador = 2
    while os.path.exists(ruta):
        ruta = os.path.join(carpeta, f"{base} ({contador}){extension}")
        contador += 1
    return ruta


def datos_ficha_word(datos):
    """Campos de la plantilla Registro.docx a partir de los datos del check-in
    (las fechas van como DD-MM-AAAA)."""
    return {
        'no_habitacion': datos['noHabitacion'],
        'nombre_huesped': datos['nombre'],
        'grupo': datos['NombreGrupo'],
        'no_adultos': datos['no_adultos'],
        'no_ninios': datos['no_ninios'],
        'email': datos['email'],
        'telefono': datos['telefono'],
        'matricula_carro': datos['matricula'],
        'fecha_entrada': para_mostrar(datos['fechaEntrada'], separador='-'),
        'fecha_salida': para_mostrar(datos['fechaSalida'], separador='-'),
        'tarifa_noche': datos['costo_hab'],
        'cantidad_noches': datos['no_noches'],
        'observaciones': datos['Observaciones'],
    }


def rellenar_formulario_word(datos, plantilla_path, salida_path):
    doc = DocxTemplate(plantilla_path)
    doc.render(datos)
    doc.save(salida_path)

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    ui = main_window()
    # Mostrar maximizado y traer al frente/foco en Windows
    ui.showMaximized()
    # Asegurar que no esté minimizada y pedir activación
    try:
        ui.setWindowState(ui.windowState() & ~QtCore.Qt.WindowMinimized | QtCore.Qt.WindowActive)
        ui.raise_()
        ui.activateWindow()
        # Truco opcional: toggle "siempre al frente" para forzar enfoque y luego revertir
        ui.setWindowFlag(QtCore.Qt.WindowStaysOnTopHint, True)
        ui.show()
        QtWidgets.QApplication.processEvents()
        ui.setWindowFlag(QtCore.Qt.WindowStaysOnTopHint, False)
        ui.show()
    except Exception:
        pass
    sys.exit(app.exec_())
