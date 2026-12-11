from PyQt5 import QtCore, QtWidgets
from PyQt5.QtCore import pyqtSignal
from ui.modificaciones.ui_builder import ModificacionesUIMixin
from ui.modificaciones.logica import ModificacionesLogicaMixin
from ui.comun import crear_calendario


class Modificaciones(ModificacionesLogicaMixin, ModificacionesUIMixin, QtWidgets.QWidget):
    eliminacion_completada = pyqtSignal(bool, str)
    precios_actualizados = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.username = None
        self.password = None

        self.fecha_inicio_valor = QtCore.QDate.currentDate()
        self.fecha_fin_valor = QtCore.QDate.currentDate()

        self.calendar_inicio = crear_calendario(self.seleccionar_fecha_inicio, emergente=True)
        self.calendar_fin = crear_calendario(self.seleccionar_fecha_fin, emergente=True)

        self.reservaciones_originales = []
        self.reservaciones_actuales = []
        self.reservaciones_a_eliminar = []
        self.historial_deshacer = []

        self.resize(1026, 749)
        self.setStyleSheet("background-color: rgb(230, 230, 250);")
        self._setup_ui()

    def set_credentials(self, username, password):
        self.username = username
        self.password = password
        print(" Credenciales establecidas. Esperando acción del usuario para cargar reservaciones.")
