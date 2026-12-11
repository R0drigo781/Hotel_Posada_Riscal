"""Fechas: leer los formatos que llegan del servidor y mostrarlas en pantalla.

Flask manda las fechas de MySQL como 'Tue, 01 Dec 2026 00:00:00 GMT'; los
formularios y la base usan 'AAAA-MM-DD'; la pantalla muestra 'DD/MM/AAAA'.
"""
from datetime import date, datetime

# Orden de prueba. Todos los formatos con día y mes numéricos son día-mes-año
# (o año-mes-día): no hay ambigüedad con el formato de Estados Unidos.
_FORMATOS = (
    "%Y-%m-%d",
    "%a, %d %b %Y %H:%M:%S GMT",
    "%a, %d %b %Y %H:%M:%S %Z",
    "%Y-%m-%d %H:%M:%S",
    "%d/%m/%Y",
    "%d-%m-%Y",
    "%Y/%m/%d",
)


def a_fecha(valor):
    """date a partir de un date/datetime o de un texto en cualquiera de los
    formatos conocidos; None si no se reconoce."""
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    if not isinstance(valor, str):
        return None
    texto = valor.strip()
    for formato in _FORMATOS:
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            continue
    return None


def _texto_original(valor):
    return "" if valor is None else str(valor)


def para_mostrar(valor, separador="/"):
    """'DD/MM/AAAA' para la pantalla. Si no se reconoce, devuelve el texto tal
    cual ('' si viene vacío) para no esconder un dato raro."""
    fecha = a_fecha(valor)
    if fecha is None:
        return _texto_original(valor)
    return fecha.strftime(f"%d{separador}%m{separador}%Y")


def iso(valor):
    """'AAAA-MM-DD'; el texto tal cual si no se reconoce."""
    fecha = a_fecha(valor)
    return _texto_original(valor) if fecha is None else fecha.isoformat()
