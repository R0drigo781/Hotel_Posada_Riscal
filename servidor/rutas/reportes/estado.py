"""Estado del hotel, entradas y salidas del día, e información de grupos."""
from flask import Blueprint, jsonify, request

from servidor import conexiones
from servidor.consultas import consultar_sql, consultar_vista
from servidor.validaciones import credenciales_args

bp = Blueprint('estado', __name__)


_SELECT_ENTRADAS_DIA = (
    "SELECT r.Id_reservacion, r.Num_habitacion, h.Nombre AS Responsable, "
    "r.Costo_total AS Costo, r.Fecha_salida, r.Cantidad_noches, "
    "r.Nombre_grupo AS Grupo, r.Observaciones "
    "FROM reservaciones r "
    "JOIN huespedes h ON r.Id_huesped = h.Id_huesped "
)


_SELECT_SALIDAS_DIA = (
    "SELECT r.Id_reservacion, r.Num_habitacion, h.Nombre AS Responsable, "
    "r.Costo_total AS Costo, r.Fecha_entrada, r.Cantidad_noches, "
    "r.Nombre_grupo AS Grupo, s.Observaciones "
    "FROM salidas s "
    "JOIN reservaciones r ON s.Id_reservacion = r.Id_reservacion "
    "JOIN huespedes h ON r.Id_huesped = h.Id_huesped "
)


_CONSULTA_INFO_GRUPO = """
    SELECT
        th.Tipo_habitacion,
        r.Costo_Habitacion AS Costo_noche,
        COUNT(r.Id_reservacion) AS Cantidad,
        SUM(r.Costo_Habitacion * r.Cantidad_noches) AS Subtotal_por_tipo,
        GROUP_CONCAT(r.Num_habitacion ORDER BY r.Num_habitacion) AS Habitaciones_por_tipo,
        g.Nombre_grupo,
        g.Responsable,
        (
            SELECT SUM(r2.Costo_total)
            FROM Reservaciones r2
            WHERE r2.Nombre_grupo = g.Nombre_grupo
        ) AS Subtotal_general,
        (
            SELECT SUM(r2.Deposito)
            FROM Reservaciones r2
            WHERE r2.Nombre_grupo = g.Nombre_grupo
        ) AS Deposito_total,
        (
            SELECT SUM(r2.Costo_total - r2.Deposito)
            FROM Reservaciones r2
            WHERE r2.Nombre_grupo = g.Nombre_grupo
        ) AS Saldo_total
    FROM
        Reservaciones r
    JOIN
        Grupos g ON r.Nombre_grupo = g.Nombre_grupo
    JOIN
        Habitaciones h ON r.Num_habitacion = h.Num_habitacion
    JOIN
        Tipo_Habitacion th ON h.Tipo_habitacion = th.Tipo_habitacion
    WHERE
        g.Nombre_grupo = %s
    GROUP BY
        th.Tipo_habitacion, r.Costo_Habitacion, g.Nombre_grupo, g.Responsable
"""


@bp.route('/api/estado_hotel')
def estado_hotel():
    return consultar_vista("Estado_Hotel", *credenciales_args())


@bp.route('/api/entradas_dia')
def entradas_dia():
    fecha = request.args.get('fecha', '').strip()
    if fecha:
        return consultar_sql(_SELECT_ENTRADAS_DIA + "WHERE r.Fecha_entrada = %s ORDER BY r.Num_habitacion",
                             *credenciales_args(), params=(fecha,))
    return consultar_sql(_SELECT_ENTRADAS_DIA + "WHERE r.Fecha_entrada = CURDATE() ORDER BY r.Num_habitacion",
                         *credenciales_args())


@bp.route('/api/salidas_dia')
def salidas_dia():
    fecha = request.args.get('fecha', '').strip()
    if fecha:
        return consultar_sql(_SELECT_SALIDAS_DIA + "WHERE s.Fecha = %s ORDER BY r.Num_habitacion",
                             *credenciales_args(), params=(fecha,))
    return consultar_sql(_SELECT_SALIDAS_DIA + "WHERE s.Fecha = CURDATE() ORDER BY r.Num_habitacion",
                         *credenciales_args())


@bp.route('/api/info_grupo')
def info_grupo():
    nombre_grupo = (request.args.get('nombre_grupo') or '').strip()
    if not nombre_grupo:
        return jsonify(success=False, message="Nombre de grupo no proporcionado.")

    try:
        with conexiones.conexion_usuario(*credenciales_args()) as conn:
            cursor = conn.cursor(dictionary=True)
            # Coincidencia exacta: con LIKE '%nombre%' se mezclaban grupos
            # cuyo nombre contiene al otro (p. ej. "Boda" y "Boda Lopez").
            cursor.execute(_CONSULTA_INFO_GRUPO, (nombre_grupo,))
            data = cursor.fetchall()
            if not data:
                # Si se escribió solo una parte del nombre y corresponde a un
                # único grupo, se usa ese grupo.
                cursor.execute("SELECT Nombre_grupo FROM Grupos WHERE Nombre_grupo LIKE %s ORDER BY Nombre_grupo",
                               (f"%{nombre_grupo}%",))
                coincidencias = [fila['Nombre_grupo'] for fila in cursor.fetchall()]
                if len(coincidencias) == 1:
                    cursor.execute(_CONSULTA_INFO_GRUPO, (coincidencias[0],))
                    data = cursor.fetchall()
                elif len(coincidencias) > 1:
                    cursor.close()
                    return jsonify(success=False, message=(
                        "Varios grupos coinciden con ese nombre:\n- " + "\n- ".join(coincidencias)
                        + "\n\nElige uno de la lista."
                    ))
            cursor.close()
        return jsonify(success=True, data=data)
    except Exception as e:
        return jsonify(success=False, message=str(e)), 500
