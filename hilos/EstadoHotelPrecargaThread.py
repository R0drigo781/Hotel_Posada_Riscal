from PyQt5.QtCore import QThread, pyqtSignal
from utils.utils import API_URL
import threading
import requests


class EstadoHotelPrecargaThread(QThread):
    done = pyqtSignal()

    def __init__(self, estado_hotel, username, password):
        super().__init__()
        self.estado_hotel = estado_hotel
        self.username = username
        self.password = password

    def run(self):
        urls = {
            "estado_hotel": f"{API_URL}/api/estado_hotel",
            "entradas_dia": f"{API_URL}/api/entradas_dia",
            "salidas_dia": f"{API_URL}/api/salidas_dia",
        }

        threads = []
        for clave, url in urls.items():
            thread = threading.Thread(target=self.descargar_y_guardar, args=(clave, url))
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

        self.done.emit()

    def descargar_y_guardar(self, clave, url):
        try:
            params = {'username': self.username, 'password': self.password}
            response = requests.get(url, params=params, timeout=8)  # Timeout de 8 segundos para no congelarse
            data = response.json()
            if data.get('success'):
                self.estado_hotel.cache[clave] = data.get('data')
            else:
                print(f"   Error cargando {clave}: {data.get('message')}")
        except Exception as e:
            print(f"  Error en descarga de {clave}: {e}")


