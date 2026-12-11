"""Utilidades para usar hilos sin romper Qt.

Dos reglas de Qt que, si no se cumplen, cierran la aplicación de golpe:
  1. La interfaz (tablas, etiquetas, mensajes) solo se toca desde el hilo
     principal.
  2. Un QThread no puede destruirse mientras sigue corriendo. Si se pierde la
     última referencia (p. ej. al reasignar self.hilo = OtroHilo()), Python lo
     destruye y Qt aborta.
"""
from PyQt5 import QtCore

_activos = set()


def mantener_vivo(hilo):
    """Guarda una referencia al QThread hasta que termine de verdad."""
    _activos.add(hilo)

    def _liberar():
        hilo.wait()
        _activos.discard(hilo)

    hilo.finished.connect(_liberar)
    return hilo


class _Tarea(QtCore.QThread):
    resultado = QtCore.pyqtSignal(object)

    def __init__(self, funcion):
        super().__init__()
        self._funcion = funcion

    def run(self):
        try:
            valor = self._funcion()
        except Exception as e:  # se entrega al hilo principal para mostrarlo
            valor = e
        self.resultado.emit(valor)


def en_segundo_plano(funcion, al_terminar):
    """Ejecuta funcion() en otro hilo y llama a al_terminar(resultado) en el
    hilo principal. Si funcion() lanza una excepción, al_terminar la recibe
    como resultado.

    funcion() NO debe tocar la interfaz; al_terminar() sí puede.
    """
    tarea = _Tarea(funcion)
    tarea.resultado.connect(al_terminar)
    mantener_vivo(tarea)
    tarea.start()
    return tarea
