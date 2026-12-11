from PyQt5 import QtCore
from utils.utils import API_URL
import requests

class LoginThread(QtCore.QThread):
    login_result = QtCore.pyqtSignal(dict, str)

    def __init__(self, username, password):
        super().__init__()
        self.username = username
        self.password = password

    def run(self):
        datos = {'username': self.username, 'password': self.password}
        try:
            # Usar 127.0.0.1 en lugar de localhost para mayor compatibilidad
            response = requests.post(f"{API_URL}/api/conexion", json=datos, timeout=10)
            data = response.json()
            # Emitir siempre tipos correctos: dict y str
            self.login_result.emit(data, "")
        except requests.exceptions.ConnectionError:
            self.login_result.emit({}, "No se pudo contactar con el servidor.\nPor favor reinicie la aplicación.")
        except requests.exceptions.Timeout as e:
            self.login_result.emit({}, f"Tiempo de espera agotado: {str(e)}")
        except requests.exceptions.RequestException as e:
            self.login_result.emit({}, f"Error de conexión: {str(e)}")
        except Exception as e:
            self.login_result.emit({}, f"Error inesperado: {str(e)}")