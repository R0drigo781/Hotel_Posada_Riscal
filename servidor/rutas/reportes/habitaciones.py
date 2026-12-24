"""Reportes del estado de las habitaciones."""
from flask import Blueprint, jsonify, request
from mysql.connector import IntegrityError

from servidor import conexiones
from servidor.consultas import consultar_sql
from servidor.validaciones import credenciales_args, leer_json

bp = Blueprint('habitaciones', __name__)


# El nombre de la columna no puede ir como parámetro SQL, por eso solo se
# aceptan los valores de esta lista.
_CAMPOS_ESTADO_REPORTE = {
    "Ocupadas": "Habitaciones_ocupadas",
    "Cambio": "Habitaciones_cambio",
    "Vacías": "Habitaciones_vacias",
    "Salida": "Habitaciones_salida"
}


@bp.route('/api/insertar_reportes_multiples', methods=['POST'])
def insertar_reportes_multiples():
    data = leer_json()
    campo_estado = _CAMPOS_ESTADO_REPORTE.get(data.get("estado"))
    if not campo_estado:
        return jsonify(success=False, message="Estado inválido")

    errores = []
    try:
        with conexiones.conexion_usuario(data.get("username"), data.get("password")) as conn:
            cursor = conn.cursor()
            for hab in data.get("habitaciones") or []:
                try:
                    cursor.execute(f"""
                        INSERT INTO Reportes_Habitaciones (Num_habitacion, Fecha, {campo_estado}, Observaciones)
                        VALUES (%s, %s, TRUE, %s)
                    """, (hab, data.get("fecha"), data.get("observaciones")))
                except IntegrityError:
                    errores.append(str(hab))
            conn.commit()
            cursor.close()

        if errores:
            return jsonify(success=False, message=f"Las habitaciones con reporte existente: {', '.join(errores)}")
        return jsonify(success=True, message="Todos los reportes fueron registrados correctamente.")
    except Exception as e:
        return jsonify(success=False, message=str(e))


@bp.route('/api/insertar_reporte', methods=['POST'])
def insertar_reporte():
    data = leer_json()
    campo_estado = _CAMPOS_ESTADO_REPORTE.get(data.get("estado"))
    if not campo_estado:
        return jsonify(success=False, message="Estado inválido")
    try:
        with conexiones.conexion_usuario(data.get("username"), data.get("password")) as conn:
            cursor = conn.cursor()
            cursor.execute(f"""
                INSERT INTO Reportes_Habitaciones (Num_habitacion, Fecha, {campo_estado}, Observaciones)
                VALUES (%s, %s, TRUE, %s)
            """, (data.get("num_habitacion"), data.get("fecha"), data.get("observaciones")))
            conn.commit()
            cursor.close()
        return jsonify(success=True)
    except IntegrityError:
        return jsonify(success=False, message="Ya existe un reporte para esta habitación en esa fecha.")
    except Exception as e:
        return jsonify(success=False, message=str(e)), 500


@bp.route('/api/actualizar_reporte', methods=['POST'])
def actualizar_reporte():
    data = leer_json()
    campo_estado = _CAMPOS_ESTADO_REPORTE.get(data.get("estado"))
    if not campo_estado:
        return jsonify(success=False, message="Estado inválido")
    try:
        with conexiones.conexion_usuario(data.get("username"), data.get("password")) as conn:
            cursor = conn.cursor()
            # Primero resetear todos los campos de estado a FALSE
            cursor.execute("""
                UPDATE Reportes_Habitaciones
                SET Habitaciones_ocupadas = FALSE,
                    Habitaciones_cambio = FALSE,
                    Habitaciones_vacias = FALSE,
                    Habitaciones_salida = FALSE,
                    Observaciones = %s
                WHERE Num_habitacion = %s AND Fecha = %s
            """, (data.get("observaciones"), data.get("num_habitacion"), data.get("fecha")))

            # Luego establecer el campo correcto a TRUE
            cursor.execute(f"""
                UPDATE Reportes_Habitaciones
                SET {campo_estado} = TRUE
                WHERE Num_habitacion = %s AND Fecha = %s
            """, (data.get("num_habitacion"), data.get("fecha")))

            if cursor.rowcount == 0:
                return jsonify(success=False, message="No se encontró el reporte para actualizar.")

            conn.commit()
            cursor.close()
        return jsonify(success=True, message="Reporte actualizado correctamente.")
    except Exception as e:
        return jsonify(success=False, message=str(e)), 500


@bp.route('/api/obtener_reporte', methods=['POST'])
def obtener_reporte():
    data = leer_json()
    try:
        with conexiones.conexion_usuario(data.get("username"), data.get("password")) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT Num_habitacion, Fecha, Habitaciones_ocupadas, Habitaciones_cambio,
                       Habitaciones_vacias, Habitaciones_salida, Observaciones
                FROM Reportes_Habitaciones
                WHERE Num_habitacion = %s AND Fecha = %s
            """, (data.get("num_habitacion"), data.get("fecha")))
            reporte = cursor.fetchone()
            cursor.close()

        if not reporte:
            return jsonify(success=False, message="No se encontró el reporte.")

        estado = ""
        if reporte["Habitaciones_ocupadas"]:
            estado = "Ocupadas"
        elif reporte["Habitaciones_cambio"]:
            estado = "Cambio"
        elif reporte["Habitaciones_vacias"]:
            estado = "Vacías"
        elif reporte["Habitaciones_salida"]:
            estado = "Salida"

        return jsonify(success=True, reporte={
            "num_habitacion": reporte["Num_habitacion"],
            "fecha": reporte["Fecha"].strftime("%Y-%m-%d"),
            "estado": estado,
            "observaciones": reporte["Observaciones"] or ""
        })
    except Exception as e:
        return jsonify(success=False, message=str(e)), 500


@bp.route('/api/resumen_estado_habitaciones')
def resumen_estado_habitaciones():
    fecha = request.args.get('fecha')
    if fecha:
        return consultar_sql("SELECT * FROM Resumen_Estado_Habitaciones WHERE Fecha = %s",
                             *credenciales_args(), params=(fecha,))
    return consultar_sql("SELECT * FROM Resumen_Estado_Habitaciones", *credenciales_args())


@bp.route('/api/observaciones_estado_habitaciones')
def observaciones_estado_habitaciones():
    fecha = request.args.get('fecha')
    if fecha:
        return consultar_sql("SELECT * FROM Observaciones_Estado_Habitaciones WHERE Fecha = %s",
                             *credenciales_args(), params=(fecha,))
    return consultar_sql("SELECT * FROM Observaciones_Estado_Habitaciones", *credenciales_args())
