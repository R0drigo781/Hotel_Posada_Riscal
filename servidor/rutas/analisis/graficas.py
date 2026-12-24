"""Datos de las gráficas de ocupación, ingresos y temporadas."""
from flask import Blueprint, jsonify

from servidor import conexiones
from servidor.validaciones import credenciales_args

bp = Blueprint('graficas', __name__)


def _consulta_analisis(consulta):
    try:
        with conexiones.conexion_usuario(*credenciales_args()) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(consulta)
            resultado = cursor.fetchall()
            cursor.close()
        return jsonify({'success': True, 'data': resultado})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@bp.route('/api/analisis/ocupacion_por_mes', methods=['GET'])
def analisis_ocupacion_por_mes():
    return _consulta_analisis("""
        SELECT YEAR(Fecha_entrada) AS anio,
               MONTH(Fecha_entrada) AS mes,
               COUNT(*) AS total_reservaciones
        FROM Reservaciones
        GROUP BY YEAR(Fecha_entrada), MONTH(Fecha_entrada)
        ORDER BY anio, mes
    """)


@bp.route('/api/analisis/ingresos_por_mes', methods=['GET'])
def analisis_ingresos_por_mes():
    return _consulta_analisis("""
        SELECT YEAR(Fecha_entrada) AS anio,
               MONTH(Fecha_entrada) AS mes,
               SUM(Costo_total) AS ingresos_totales
        FROM Reservaciones
        GROUP BY YEAR(Fecha_entrada), MONTH(Fecha_entrada)
        ORDER BY anio, mes
    """)


@bp.route('/api/analisis/habitaciones_mas_rentadas', methods=['GET'])
def analisis_habitaciones_mas_rentadas():
    return _consulta_analisis("""
        SELECT h.Num_habitacion,
               h.Tipo_habitacion,
               COALESCE(COUNT(r.Id_reservacion), 0) AS total_rentas,
               COALESCE(SUM(r.Costo_total), 0)      AS ingresos_generados
        FROM Habitaciones h
        LEFT JOIN Reservaciones r ON h.Num_habitacion = r.Num_habitacion
        GROUP BY h.Num_habitacion, h.Tipo_habitacion
        ORDER BY total_rentas DESC, h.Num_habitacion ASC
    """)


@bp.route('/api/analisis/temporadas', methods=['GET'])
def analisis_temporadas():
    return _consulta_analisis("""
        SELECT MONTH(Fecha_entrada) AS mes,
               COUNT(*) AS total_reservaciones,
               ROUND(AVG(DATEDIFF(Fecha_salida, Fecha_entrada)), 1) AS promedio_noches,
               SUM(Costo_total) AS ingresos_totales
        FROM Reservaciones
        GROUP BY MONTH(Fecha_entrada)
        ORDER BY mes
    """)
