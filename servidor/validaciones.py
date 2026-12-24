"""Lectura y validación de lo que manda el cliente: credenciales, JSON, números, fechas y PIN."""
import hmac
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from flask import jsonify, request

from utils import config


MAXIMO_SMALLINT = 32767


def credenciales_args():
    return request.args.get('username'), request.args.get('password')


def leer_json():
    return request.get_json(silent=True) or {}


def pin_admin_valido(pin_ingresado):
    """Devuelve None si el PIN es correcto, o una respuesta de error."""
    pin_config = config.obtener('seguridad', 'admin_pin', '', 'ADMIN_PIN')
    if not pin_config:
        return jsonify(success=False, message=(
            "No hay PIN de administrador configurado.\n"
            "Escríbelo en el archivo config.ini (clave admin_pin)."
        )), 403
    if not hmac.compare_digest(str(pin_ingresado or ''), pin_config):
        return jsonify(success=False, message="Contraseña de administrador incorrecta"), 403
    return None


def a_decimal(valor):
    """Convierte a Decimal. Devuelve None si no es un número finito
    (NaN o infinito harían fallar cualquier comparación posterior)."""
    try:
        numero = Decimal(str(valor))
    except (InvalidOperation, TypeError, ValueError):
        return None
    return numero if numero.is_finite() else None


def entero(valor, minimo=0, maximo=MAXIMO_SMALLINT):
    """Entero dentro de [minimo, maximo], o None si no lo es."""
    if isinstance(valor, bool):
        return None
    if isinstance(valor, float):
        if not valor.is_integer():
            return None
        valor = int(valor)
    try:
        numero = int(valor)
    except (TypeError, ValueError):
        return None
    return numero if minimo <= numero <= maximo else None


def fmt_fecha(d):
    if isinstance(d, (date, datetime)):
        return d.strftime("%d/%m/%Y")
    try:
        return datetime.strptime(str(d), "%Y-%m-%d").strftime("%d/%m/%Y")
    except Exception:
        return str(d)
