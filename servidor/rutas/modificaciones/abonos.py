"""Abonos a reservaciones."""
from decimal import Decimal

from flask import Blueprint, jsonify

from servidor import conexiones
from servidor.validaciones import a_decimal, leer_json

bp = Blueprint('abonos', __name__)


@bp.route('/api/registrar_abono', methods=['POST'])
def registrar_abono():
    data = leer_json()
    abono = a_decimal(data.get("abono"))
    if abono is None or abono <= 0:
        return jsonify(success=False, message="El abono debe ser mayor a 0"), 400
    try:
        with conexiones.conexion_usuario(data.get("username"), data.get("password")) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT Costo_total, Deposito FROM Reservaciones WHERE Id_reservacion = %s FOR UPDATE",
                (data.get("Id_reservacion"),))
            reservacion = cursor.fetchone()
            if not reservacion:
                return jsonify(success=False, message="Reservación no encontrada"), 404

            saldo = Decimal(reservacion['Costo_total']) - Decimal(reservacion['Deposito'])
            if abono > saldo:
                return jsonify(success=False, message=(
                    f"El abono (${abono:,.2f}) es mayor que el saldo pendiente (${max(saldo, 0):,.2f})."
                )), 400

            # Primero el depósito y después el pago: el trigger de registro_pagos
            # calcula Monto_Restante con el depósito ya actualizado.
            cursor.execute("""
                UPDATE Reservaciones
                SET Deposito = Deposito + %s
                WHERE Id_reservacion = %s
            """, (abono, data.get("Id_reservacion")))
            cursor.execute("""
                INSERT INTO Registro_Pagos (Id_reservacion, Deposito, Fecha_pago)
                VALUES (%s, %s, CURDATE())
            """, (data.get("Id_reservacion"), abono))
            conn.commit()
            cursor.close()
        return jsonify(success=True, message="Abono registrado correctamente.")
    except Exception as e:
        return jsonify(success=False, message=str(e)), 500
