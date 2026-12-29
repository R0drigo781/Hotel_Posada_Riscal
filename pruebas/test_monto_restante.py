"""registro_pagos.Monto_Restante guarda lo que falta por pagar después de cada
pago, contando el depósito del check-in y los abonos anteriores.

Lo calcula un trigger de MySQL, así que se prueba con la base de pruebas. Usa una
habitación propia y al terminar borra todo lo que creó.
"""
from datetime import date, timedelta
from decimal import Decimal

import pytest
import requests

from pruebas.config import SERVER_URL, TEST_PASS, TEST_USER

pytestmark = pytest.mark.servidor

HABITACION = 9901
TIPO = "PruebaMonto"
HUESPED = "Prueba Monto Restante"
ENTRADA = date.today() + timedelta(days=400)
SALIDA = ENTRADA + timedelta(days=2)
CREDENCIALES = {"username": TEST_USER, "password": TEST_PASS}


@pytest.fixture
def sql(servidor_activo):
    import mysql.connector
    import server
    conn = mysql.connector.connect(**server.get_config(TEST_USER, TEST_PASS))
    conn.autocommit = True
    cursor = conn.cursor()

    def ejecutar(consulta, params=()):
        cursor.execute(consulta, params)
        return cursor.fetchall() if cursor.with_rows else None

    def limpiar():
        ejecutar("DELETE FROM reservaciones WHERE Num_habitacion = %s", (HABITACION,))
        ejecutar("DELETE FROM huespedes WHERE Nombre = %s", (HUESPED,))
        ejecutar("DELETE FROM habitaciones WHERE Num_habitacion = %s", (HABITACION,))
        ejecutar("DELETE FROM tipo_habitacion WHERE Tipo_habitacion = %s", (TIPO,))

    limpiar()
    ejecutar("INSERT INTO tipo_habitacion VALUES (%s, 1100, '', 4)", (TIPO,))
    ejecutar("INSERT INTO habitaciones VALUES (%s, %s, 1)", (HABITACION, TIPO))
    try:
        yield ejecutar
    finally:
        limpiar()
        conn.close()


@pytest.fixture
def reservacion(sql):
    """Dos noches de $1,100 (total $2,200) con depósito de $500."""
    r = requests.post(f"{SERVER_URL}/api/RealizarCheckIn", timeout=15, json={
        'nombre': HUESPED, 'email': '', 'telefono': '', 'matricula': '', 'NombreGrupo': '',
        'noHabitacion': HABITACION, 'fechaEntrada': ENTRADA.isoformat(), 'fechaSalida': SALIDA.isoformat(),
        'no_noches': 2, 'no_adultos': 2, 'no_ninios': 0, 'toallas': 2, 'costo_hab': 1100,
        'montoCobro': 2200, 'montoPago': 500, 'Observaciones': ''})
    assert r.json()['success'], r.text
    (id_reservacion,), = sql("SELECT Id_reservacion FROM reservaciones WHERE Num_habitacion = %s", (HABITACION,))
    return id_reservacion


def abonar(id_reservacion, abono):
    r = requests.post(f"{SERVER_URL}/api/registrar_abono", timeout=15,
                      json={**CREDENCIALES, 'Id_reservacion': id_reservacion, 'abono': abono})
    assert r.json()['success'], r.text


def modificar(id_reservacion, deposito, salida=SALIDA):
    r = requests.put(f"{SERVER_URL}/api/modificar_reservacion", timeout=15, json={
        **CREDENCIALES, 'Id_reservacion': id_reservacion, 'Num_habitacion': HABITACION,
        'Fecha_entrada': ENTRADA.isoformat(), 'Fecha_salida': salida.isoformat(), 'Deposito': deposito,
        'Numero_adultos': 2, 'Numero_ninos': 0, 'Cantidad_toallas': 2, 'Observaciones': ''})
    assert r.json()['success'], r.text


def pagos(sql, id_reservacion):
    """[(monto del pago, Monto_Restante)] en orden, y revisa que el último
    coincida con el saldo de la reservación."""
    filas = sql("SELECT Deposito, Monto_Restante FROM registro_pagos WHERE Id_reservacion = %s ORDER BY Id_pago",
                (id_reservacion,))
    (saldo,), = sql("SELECT Costo_total - Deposito FROM reservaciones WHERE Id_reservacion = %s", (id_reservacion,))
    assert filas[-1][1] == saldo
    return [(Decimal(monto), Decimal(restante)) for monto, restante in filas]


def test_abono_cuenta_el_deposito_del_checkin(sql, reservacion):
    abonar(reservacion, 700)
    assert pagos(sql, reservacion) == [(700, 1000)]


def test_varios_abonos_hasta_liquidar(sql, reservacion):
    for abono in (700, 400.50, 599.50):
        abonar(reservacion, abono)
    assert pagos(sql, reservacion) == [(700, 1000), (Decimal('400.50'), Decimal('599.50')), (Decimal('599.50'), 0)]


def test_cambiar_el_deposito_al_modificar(sql, reservacion):
    abonar(reservacion, 700)
    modificar(reservacion, deposito=1500)
    modificar(reservacion, deposito=1400)
    assert pagos(sql, reservacion) == [(700, 1000), (300, 700), (-100, 800)]


def test_modificar_noches_y_deposito_usa_el_costo_nuevo(sql, reservacion):
    modificar(reservacion, deposito=800, salida=SALIDA + timedelta(days=1))
    assert pagos(sql, reservacion) == [(300, 2500)]
