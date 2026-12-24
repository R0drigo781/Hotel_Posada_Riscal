"""Búsqueda en los historiales (la usan Entradas y Salidas)."""
import traceback

from flask import Blueprint, jsonify

from servidor import conexiones
from servidor.consultas import SELECT_HISTORIAL_REGISTROS
from servidor.validaciones import leer_json

bp = Blueprint('busqueda', __name__)


# Vistas y columnas que acepta /api/RealizarBusqueda. Los nombres de tabla y de
# columna no pueden ir como parámetros SQL, así que solo se aceptan estos.
_VISTAS_BUSQUEDA = {'Historial_Registros', 'Historial_Salidas', 'salidas_dia_info'}

_CAMPOS_FECHA_BUSQUEDA = {'Fecha', 'Fecha_entrada', 'Fecha_salida'}


@bp.route('/api/RealizarBusqueda', methods=['POST'])
def RealizarBusqueda():
    datos = leer_json()
    nombre_responsable = datos.get('nom_responsable', '')
    nombre_grupo = datos.get('nombre_grupo', '')
    fecha_inic = datos.get('Fecha_i', '')
    fecha_fina = datos.get('Fecha_f', '')
    vista = datos.get('vista')
    campo_fecha = datos.get('campo_fecha')

    if vista not in _VISTAS_BUSQUEDA:
        return jsonify({'success': False, 'Error': 'Vista no permitida'}), 400

    try:
        # Historial_Registros: query con JOIN directo para exponer Nombre_grupo
        if vista == 'Historial_Registros':
            conditions, valores = [], []
            if fecha_inic and fecha_fina:
                conditions.append("r.Fecha_entrada <= %s AND r.Fecha_salida >= %s")
                valores.extend([fecha_fina, fecha_inic])
            if nombre_responsable:
                conditions.append("h.Nombre LIKE %s")
                valores.append(f"%{nombre_responsable}%")
            if nombre_grupo:
                conditions.append("r.Nombre_grupo LIKE %s")
                valores.append(f"%{nombre_grupo}%")
            consulta = (SELECT_HISTORIAL_REGISTROS
                        + (" WHERE " + " AND ".join(conditions) if conditions else "")
                        + " ORDER BY r.Fecha_entrada ASC")
        else:
            usa_fechas = fecha_inic != '' and fecha_fina != ''
            if usa_fechas and campo_fecha not in _CAMPOS_FECHA_BUSQUEDA:
                return jsonify({'success': False, 'Error': 'Campo de fecha no permitido'}), 400
            orden = " ORDER BY Fecha ASC" if vista == 'Historial_Salidas' else ""

            valores = ()
            if nombre_responsable == '' and usa_fechas:
                if vista == 'Historial_Salidas':
                    consulta = f"select * from {vista} where {campo_fecha} between %s and %s{orden}"
                else:
                    consulta = f"select * from {vista} where {campo_fecha} between %s and %s ORDER BY {campo_fecha} ASC"
                valores = (fecha_inic, fecha_fina)
            elif nombre_responsable != '' and not usa_fechas:
                consulta = f"select * from {vista} where Responsable like %s{orden}"
                valores = (f"%{nombre_responsable}%",)
            elif nombre_responsable != '' and usa_fechas:
                if vista == 'Historial_Salidas':
                    consulta = f"select * from {vista} where {campo_fecha} between %s and %s and Responsable like %s{orden}"
                else:
                    consulta = (f"select * from {vista} where {campo_fecha} between %s and %s "
                                f"and Responsable like %s ORDER BY {campo_fecha} ASC")
                valores = (fecha_inic, fecha_fina, f"%{nombre_responsable}%")
            else:
                consulta = f"select * from {vista}{orden}"

        with conexiones.conexion_sesion() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(consulta, valores)
            resultado = cursor.fetchall()
            cursor.close()
        return jsonify({'success': True, 'resultado': resultado}), 200

    except Exception as e:
        traceback.print_exc()
        return jsonify({'success': False, 'Error': str(e)}), 500
