from PyQt5 import QtCore
import requests

class CargarVistaThread(QtCore.QThread):
    datos_cargados = QtCore.pyqtSignal(str, list)  # clave, datos

    def __init__(self, url, clave, username, password):
        super().__init__()
        self.url = url
        self.clave = clave
        self.username = username
        self.password = password

    def run(self):
        try:
            response = requests.get(self.url, params={'username': self.username, 'password': self.password}, timeout=15)
            data = response.json()
            if data.get('success'):
                self.datos_cargados.emit(self.clave, data['data'])
            else:
                self.datos_cargados.emit(self.clave, [])
        except Exception as e:
            print(f"  Error cargando {self.clave}: {e}")
            self.datos_cargados.emit(self.clave, [])

