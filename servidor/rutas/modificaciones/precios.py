"""Tarifas por tipo de habitación. Cambiarlas requiere el PIN de administrador."""
import traceback

from flask import Blueprint, jsonify

from servidor import conexiones
from servidor.validaciones import credenciales_args, leer_json, pin_admin_valido

bp = Blueprint('precios', __name__)


@bp.route('/api/tipos_habitacion', methods=['GET'])
def obtener_tipos_habitacion():
    """Devuelve todos los tipos de habitación con su precio actual.
    Parámetros por query: username, password
    """
    try:
        with conexiones.conexion_usuario(*credenciales_args()) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT Tipo_habitacion, Costo_noche, Numero_huespedes FROM Tipo_Habitacion ORDER BY Tipo_habitacion")
            tipos = cursor.fetchall()
            cursor.close()
        return jsonify(success=True, tipos=tipos)
    except Exception as e:
        traceback.print_exc()
        return jsonify(success=False, message=str(e)), 500


@bp.route('/api/ActualizarPrecioTipo', methods=['POST'])
def actualizar_precio_tipo():
    """Actualiza el precio por tipo de habitación.
    Body: { username, password, tipo_habitacion, nuevo_precio, admin_pin }
    """
    data = leer_json()
    error_pin = pin_admin_valido(data.get('admin_pin'))
    if error_pin:
        return error_pin
    tipo = data.get('tipo_habitacion')
    if not tipo:
        return jsonify(success=False, message="Tipo de habitación requerido"), 400
    try:
        nuevo = float(data.get('nuevo_precio'))
    except (TypeError, ValueError):
        return jsonify(success=False, message="El precio no es válido"), 400
    if nuevo <= 0:
        return jsonify(success=False, message="El precio debe ser mayor a 0"), 400

    try:
        with conexiones.conexion_usuario(data.get('username'), data.get('password')) as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE Tipo_Habitacion SET Costo_noche = %s WHERE Tipo_habitacion = %s", (nuevo, tipo))
            conn.commit()
            cursor.close()
        return jsonify(success=True)
    except Exception as e:
        traceback.print_exc()
        return jsonify(success=False, message=str(e)), 500


@bp.route('/api/ActualizarPrecioHabi', methods=['POST'])
def actualizar_precio_habitacion():
    """Actualiza el precio por noche de una habitación dado su número.
    Importante: El precio se almacena por tipo de habitación, por lo que la actualización
    impacta todas las habitaciones del mismo tipo.
    Body esperado: { username, password, num_habitacion, nuevo_precio, admin_pin }
    """
    data = leer_json()
    error_pin = pin_admin_valido(data.get('admin_pin'))
    if error_pin:
        return error_pin
    try:
        num_habitacion = int(data.get('num_habitacion'))
        nuevo_precio = float(data.get('nuevo_precio'))
    except (TypeError, ValueError):
        return jsonify(success=False, message="Datos de precio inválidos"), 400
    if nuevo_precio <= 0:
        return jsonify(success=False, message="El precio debe ser mayor a 0"), 400

    try:
        with conexiones.conexion_usuario(data.get('username'), data.get('password')) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT h.Tipo_habitacion AS tipo, t.Costo_noche AS precio_actual
                FROM Habitaciones h
                JOIN Tipo_Habitacion t ON h.Tipo_habitacion = t.Tipo_habitacion
                WHERE h.Num_habitacion = %s
            """, (num_habitacion,))
            info = cursor.fetchone()
            if not info:
                return jsonify(success=False, message="Habitación no encontrada"), 404

            cursor.execute(
                "UPDATE Tipo_Habitacion SET Costo_noche = %s WHERE Tipo_habitacion = %s",
                (nuevo_precio, info['tipo']))
            conn.commit()
            cursor.close()

        return jsonify(success=True, tipo_habitacion=info['tipo'],
                       precio_anterior=info['precio_actual'], precio_nuevo=nuevo_precio)
    except Exception as e:
        traceback.print_exc()
        return jsonify(success=False, message=str(e)), 500
