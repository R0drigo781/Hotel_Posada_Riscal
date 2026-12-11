import requests
from PyQt5 import QtWidgets, QtCore

_MSG = (
    "No se pudo contactar con el servidor.\n\n"
    "Por favor reinicie la aplicación."
)
_MSG_TIEMPO = (
    "El servidor tardó demasiado en responder.\n\n"
    "Intente de nuevo en unos segundos."
)

# Tiempo máximo de espera por petición. Sin esto, si el servidor no responde la
# ventana se queda congelada indefinidamente.
TIMEOUT_POR_DEFECTO = 15

# Re-export so callers can do `conexion.exceptions.Timeout` etc.
exceptions = requests.exceptions


class _RespuestaFalsa:
    """Respuesta que se entrega cuando no se pudo hablar con el servidor."""
    ok = False

    def __init__(self, mensaje=_MSG, status_code=503):
        self._mensaje = mensaje
        self.status_code = status_code
        self.text = mensaje

    def json(self, **_kwargs):
        return {"success": False, "message": self._mensaje}

    def raise_for_status(self):
        pass


def _json_seguro(respuesta):
    """Si el servidor responde algo que no es JSON (p. ej. una página de error),
    .json() devuelve un error legible en lugar de lanzar una excepción que
    cerraría la aplicación."""
    original = respuesta.json

    def json(**kwargs):
        try:
            return original(**kwargs)
        except ValueError:
            return {"success": False,
                    "message": f"Respuesta inválida del servidor ({respuesta.status_code})."}

    respuesta.json = json
    return respuesta


def _mostrar_aviso(mensaje):
    app = QtWidgets.QApplication.instance()
    if app and QtCore.QThread.currentThread() is app.thread():
        QtWidgets.QMessageBox.critical(None, "Sin conexión con el servidor", mensaje)


def _peticion(metodo, url, **kwargs):
    kwargs.setdefault('timeout', TIMEOUT_POR_DEFECTO)
    try:
        return _json_seguro(metodo(url, **kwargs))
    except requests.exceptions.ConnectionError:
        _mostrar_aviso(_MSG)
        return _RespuestaFalsa(_MSG)
    except requests.exceptions.Timeout:
        _mostrar_aviso(_MSG_TIEMPO)
        return _RespuestaFalsa(_MSG_TIEMPO, status_code=504)


def get(url, **kwargs):
    return _peticion(requests.get, url, **kwargs)


def post(url, **kwargs):
    return _peticion(requests.post, url, **kwargs)


def put(url, **kwargs):
    return _peticion(requests.put, url, **kwargs)
