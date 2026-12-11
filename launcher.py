#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Launcher principal para Hotel Posada Riscal
Inicia el servidor Flask y luego la interfaz gráfica
"""

import sys
import os
import time
import threading
import requests
import signal
from PyQt5.QtWidgets import QApplication

# Configurar codificación para Windows
if sys.platform == "win32":
    if sys.stdout is None or sys.stderr is None:
        # Ejecutable compilado en modo "windowed" (console=False): sys.stdout
        # y sys.stderr son None. Cualquier print() en cualquier parte del
        # codigo (server.py, etc.) lanzaria AttributeError y podria tumbar
        # el hilo que este corriendo. Redirigimos a un archivo de log con
        # fecha y hora en cada línea, que se rota al pasar de 2 MB.
        if getattr(sys, 'frozen', False):
            log_dir = os.path.dirname(sys.executable)
        else:
            log_dir = os.path.dirname(os.path.abspath(__file__))
        try:
            from utils.registro import ArchivoRegistro
            log_file = ArchivoRegistro(os.path.join(log_dir, "hotel_posada_riscal.log"))
        except Exception:
            import io
            log_file = io.TextIOWrapper(open(os.devnull, "wb"), encoding="utf-8")
        sys.stdout = log_file
        sys.stderr = log_file
    else:
        try:
            import codecs
            sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
            sys.stderr = codecs.getwriter('utf-8')(sys.stderr.detach())
        except Exception:
            pass  # se queda la codificación de la consola; no impide arrancar

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(__file__))

# Variables globales para controlar procesos
hilo_servidor = None
app_qt = None

def iniciar_servidor():
    """Inicia el servidor Flask embebido en un hilo del mismo proceso.

    No se lanza como subproceso porque, una vez compilado con PyInstaller,
    sys.executable apunta al propio .exe (no a un interprete de Python),
    por lo que un subprocess.Popen([sys.executable, server_path]) no
    ejecutaria Flask sino que intentaria relanzar la aplicacion.
    """
    global hilo_servidor

    try:
        from server import app as flask_app

        def _correr_flask():
            flask_app.run(host="127.0.0.1", port=5000, debug=False,
                          use_reloader=False, threaded=True)

        hilo_servidor = threading.Thread(target=_correr_flask, daemon=True,
                                          name="FlaskServerThread")
        hilo_servidor.start()

        print("Servidor Flask iniciado en hilo embebido...")
        return True

    except Exception as e:
        print(f"Error al iniciar servidor Flask: {e}")
        import traceback
        traceback.print_exc()
        return False

def esperar_servidor(timeout=15):
    """Espera a que el servidor Flask esté disponible"""
    print("Esperando que el servidor Flask este listo...")
    inicio = time.time()
    
    while time.time() - inicio < timeout:
        try:
            response = requests.get("http://127.0.0.1:5000/", timeout=2)
            if response.status_code in (200, 404):
                print("Servidor Flask listo y disponible")
                return True
        except (requests.ConnectionError, requests.Timeout):
            pass
        time.sleep(0.5)
    
    print("Timeout: El servidor Flask no respondio a tiempo")
    return False

def iniciar_interfaz():
    """Inicia la interfaz gráfica principal"""
    global app_qt
    
    try:
        print("Iniciando interfaz grafica...")

        # Establecer variable de entorno para indicar que se ejecuta desde launcher
        os.environ['LAUNCHED_FROM_LAUNCHER'] = '1'

        # Importar y crear la aplicación Qt
        from PyQt5.QtWidgets import QApplication
        from ui.main_window import main_window

        app_qt = QApplication(sys.argv)
        instalar_manejador_errores()

        # Ensure message dialogs always have a neutral white background
        app_qt.setStyleSheet("""
            QMessageBox        { background-color: white; }
            QMessageBox QLabel { background-color: white; color: #222; }
        """)

        # Traducir el menú contextual de Qt al español
        from PyQt5.QtCore import QTranslator, QLibraryInfo
        _translator = QTranslator(app_qt)
        _trans_path = QLibraryInfo.location(QLibraryInfo.TranslationsPath)
        if _translator.load("qtbase_es", _trans_path):
            app_qt.installTranslator(_translator)

        # Configurar icono de la aplicación si existe
        icon_path = get_image_path("Hotel.ico")
        if os.path.exists(icon_path):
            from PyQt5.QtGui import QIcon
            app_qt.setWindowIcon(QIcon(icon_path))
        
        # Crear ventana principal
        MainWindow = main_window()
        MainWindow.showMaximized()
        
        print("Interfaz grafica iniciada correctamente")
        
        # Ejecutar el loop de la aplicación
        return app_qt.exec_()
        
    except Exception as e:
        print(f"Error al iniciar interfaz grafica: {e}")
        import traceback
        traceback.print_exc()
        return 1

def instalar_manejador_errores():
    """Evita que un error no atrapado cierre toda la aplicación.

    Con PyQt5, una excepción no atrapada dentro de un botón o señal termina el
    programa de golpe. Con este manejador el error se registra en el log y se
    avisa al usuario, y la aplicación sigue abierta.
    """
    import traceback
    from PyQt5 import QtCore, QtWidgets

    def manejador(tipo, valor, tb):
        texto = "".join(traceback.format_exception(tipo, valor, tb))
        print("Error no controlado:\n" + texto)
        app = QtWidgets.QApplication.instance()
        if app and QtCore.QThread.currentThread() is app.thread():
            try:
                QtWidgets.QMessageBox.critical(
                    None, "Error inesperado",
                    f"Ocurrió un error inesperado:\n\n{valor}\n\n"
                    "La aplicación sigue abierta. Si se repite, revisa el archivo "
                    "hotel_posada_riscal.log.")
            except Exception:
                pass  # el error ya quedó en el log; no se puede hacer más

    sys.excepthook = manejador


def get_image_path(nombre_archivo):
    """Obtiene la ruta de una imagen, compatible con ejecutable y desarrollo"""
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(__file__)

    return os.path.join(base_path, "Images", nombre_archivo)

def cleanup():
    """Limpia los procesos al cerrar la aplicación"""
    print("\nCerrando aplicacion...")
    # El servidor Flask corre en un hilo daemon dentro de este mismo proceso,
    # asi que termina automaticamente al salir; no requiere limpieza manual.

def signal_handler(signum, frame):
    """Maneja las señales del sistema para cerrar limpiamente"""
    cleanup()
    sys.exit(0)

def main():
    """Función principal del launcher"""
    print("HOTEL POSADA RISCAL - Iniciando aplicacion...")
    print("=" * 55)
    
    # Configurar manejo de señales
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Paso 0: crear config.ini (PIN de administrador, etc.) si no existe
        from utils import config
        config.crear_si_no_existe()

        # Paso 1: Iniciar servidor Flask
        if not iniciar_servidor():
            print("No se pudo iniciar el servidor Flask")
            return 1
        
        # Paso 2: Esperar que el servidor esté listo
        if not esperar_servidor():
            print("El servidor Flask no esta disponible")
            cleanup()
            return 1
        
        # Paso 3: Iniciar interfaz gráfica
        print("=" * 55)
        resultado = iniciar_interfaz()
        
        return resultado
        
    except KeyboardInterrupt:
        print("\nInterrupcion por teclado detectada")
        return 0
    except Exception as e:
        print(f"Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        cleanup()

if __name__ == "__main__":
    # Verificar que no haya otra instancia corriendo (solo en Windows)
    if sys.platform == "win32":
        try:
            import ctypes
            import ctypes.wintypes
            
            mutex = ctypes.windll.kernel32.CreateMutexW(
                None, 
                ctypes.wintypes.BOOL(True), 
                "PosadaRiscalLauncherMutex"  # Diferente nombre para evitar conflicto
            )
            if ctypes.GetLastError() == 183:
                print("Ya hay una instancia del launcher corriendo.")
                sys.exit(0)
        except Exception as e:
            print(f"No se pudo verificar instancia unica: {e}")
    
    # Ejecutar aplicación
    exit_code = main()
    sys.exit(exit_code)
