import hmac
import logging
import threading
import traceback
from contextlib import contextmanager
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

import mysql.connector
from flask import Flask, jsonify, request
from mysql.connector import Error, IntegrityError

from utils import config


app = Flask(__name__)

# Flask/Werkzeug anota cada petición con su URL completa. Varias rutas reciben
# usuario y contraseña en la URL, así que ese registro las dejaba en el log en
# texto plano. Solo se registran advertencias y errores.
logging.getLogger('werkzeug').setLevel(logging.WARNING)


DB_HOST = config.obtener('base_datos', 'host', '127.0.0.1', 'HOTEL_DB_HOST')
DB_PUERTO = int(config.obtener('base_datos', 'puerto', '3306', 'HOTEL_DB_PUERTO'))
DB_NOMBRE = config.obtener('base_datos', 'nombre', 'hotel_posada_riscal', 'HOTEL_DB_NOMBRE')


def get_config(username, password):
    return {
        'host': DB_HOST,
        'port': DB_PUERTO,
        'user': username,
        'password': password,
        'database': DB_NOMBRE,
        # La extension nativa C de mysql-connector-python provoca un
        # segmentation fault al conectar dentro del .exe compilado con
        # PyInstaller. use_pure=True fuerza la implementacion en Python puro.
        'use_pure': True,
    }


# ─────────────── Conexiones a MySQL ───────────────
#
# Abrir una conexión nueva tarda ~130 ms, así que las conexiones se reutilizan.
# Se guardan por (usuario, contraseña): una conexión solo se entrega a quien
# trae exactamente las mismas credenciales con que se abrió, así que la
# validación de usuario se conserva.

class _ReservaConexiones:
    def __init__(self, maximo_libres=8):
        self._libres = {}
        self._lock = threading.Lock()
        self._maximo_libres = maximo_libres

    def obtener(self, username, password):
        clave = (username, password)
        while True:
            with self._lock:
                libres = self._libres.get(clave)
                conn = libres.pop() if libres else None
            if conn is None:
                return mysql.connector.connect(**get_config(username, password))
            try:
                if conn.is_connected():
                    return conn
            except Exception:
                pass
            _cerrar_sin_error(conn)

    def devolver(self, username, password, conn):
        # rollback descarta lo no confirmado y libera la "foto" de lectura de
        # la transacción, para que el siguiente uso vea datos actuales.
        try:
            conn.rollback()
        except Exception:
            _cerrar_sin_error(conn)
            return
        with self._lock:
            libres = self._libres.setdefault((username, password), [])
            if len(libres) < self._maximo_libres:
                libres.append(conn)
                return
        _cerrar_sin_error(conn)

    def vaciar(self):
        with self._lock:
            todas = [c for libres in self._libres.values() for c in libres]
            self._libres.clear()
        for conn in todas:
            _cerrar_sin_error(conn)


def _cerrar_sin_error(conn):
    try:
        conn.close()
    except Exception:
        pass


_reserva = _ReservaConexiones()
_sesion = None  # (usuario, contraseña) del login activo, ver /api/conexion


@contextmanager
def conexion_usuario(username, password):
    """Conexión con las credenciales que trae la petición. Siempre se devuelve."""
    if not username or password is None:
        raise Error(msg='Faltan credenciales')
    conn = _reserva.obtener(username, password)
    try:
        yield conn
    finally:
        _reserva.devolver(username, password, conn)


@contextmanager
def conexion_sesion():
    """Conexión con las credenciales del login activo. Siempre se devuelve."""
    sesion = _sesion
    if sesion is None:
        raise Error(msg='No hay una sesión iniciada')
    with conexion_usuario(*sesion) as conn:
        yield conn


def _credenciales_args():
    return request.args.get('username'), request.args.get('password')


def _json():
    return request.get_json(silent=True) or {}


def _pin_admin_valido(pin_ingresado):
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


def _a_decimal(valor):
    """Convierte a Decimal. Devuelve None si no es un número finito
    (NaN o infinito harían fallar cualquier comparación posterior)."""
    try:
        numero = Decimal(str(valor))
    except (InvalidOperation, TypeError, ValueError):
        return None
    return numero if numero.is_finite() else None


def consultar_sql(query, username, password, params=()):
    try:
        with conexion_usuario(username, password) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params)
            datos = cursor.fetchall()
            cursor.close()
        return jsonify(success=True, data=datos)
    except Exception as e:
        print("  Error SQL:", e)
        return jsonify(success=False, message=str(e)), 500


def consultar_vista(nombre_vista, username, password):
    # nombre_vista solo llega desde este archivo, nunca del cliente.
    return consultar_sql(f"SELECT * FROM {nombre_vista}", username, password)


# Consulta de traslape estandar de hotel: dos rangos [entrada, salida) se cruzan
# solo si Fecha_entrada < mi_salida Y mi_entrada < Fecha_salida. Si mi salida
# coincide con la entrada de otra reservacion (o viceversa) NO hay conflicto.
_CONSULTA_TRASLAPE = """
    SELECT Id_reservacion, Fecha_entrada, Fecha_salida FROM reservaciones
    WHERE Fecha_entrada < %s AND %s < Fecha_salida
      AND Num_habitacion = %s
      AND Id_reservacion NOT IN (SELECT Id_reservacion FROM salidas WHERE Id_reservacion IS NOT NULL)
"""

def _bloquear_habitacion(cursor, num_habitacion):
    """Bloquea la fila de la habitación hasta el commit y devuelve su tarifa y
    capacidad ({'Costo_noche', 'Numero_huespedes'}), o None si no existe.

    Con el bloqueo, dos operaciones sobre la misma habitación no pueden
    validar choques al mismo tiempo: la segunda espera a la primera. Debe
    llamarse antes de cualquier consulta normal de la transacción (salvo otros
    FOR UPDATE): InnoDB toma la "foto" de lectura en la primera consulta
    normal, y así la búsqueda de choques ya ve lo que el otro confirmó.
    """
    cursor.execute("SELECT Num_habitacion FROM habitaciones WHERE Num_habitacion = %s FOR UPDATE",
                   (num_habitacion,))
    if not cursor.fetchall():
        return None
    cursor.execute("""
        SELECT t.Costo_noche, t.Numero_huespedes
        FROM habitaciones h
        LEFT JOIN tipo_habitacion t ON h.Tipo_habitacion = t.Tipo_habitacion
        WHERE h.Num_habitacion = %s
    """, (num_habitacion,))
    return cursor.fetchone()


def _fmt_fecha(d):
    if isinstance(d, (date, datetime)):
        return d.strftime("%d/%m/%Y")
    try:
        return datetime.strptime(str(d), "%Y-%m-%d").strftime("%d/%m/%Y")
    except Exception:
        return str(d)


#////////////////////// Reservaciones
@app.route('/api/reservacion_completa/<int:id_reservacion>', methods=['GET'])
def obtener_reservacion_completa(id_reservacion):
    try:
        with conexion_usuario(*_credenciales_args()) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT r.Id_reservacion, r.Num_habitacion, r.Id_huesped, r.Nombre_grupo,
                       r.Fecha_entrada, r.Fecha_salida, r.Numero_adultos,
                       r.Numero_ninos, r.Cantidad_toallas, r.Costo_total,
                       r.Costo_Habitacion, r.Deposito, r.Observaciones,
                       h.Nombre AS Responsable
                FROM Reservaciones r
                JOIN Huespedes h ON r.Id_huesped = h.Id_huesped
                WHERE r.Id_reservacion = %s
            """, (id_reservacion,))
            resultado = cursor.fetchone()
            cursor.close()

        if resultado:
            return jsonify({'success': True, 'data': resultado})
        return jsonify({'success': False, 'message': 'Reservación no encontrada'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/costo_habitacion/<int:num_habitacion>', methods=['GET'])
def obtener_costo_habitacion(num_habitacion):
    try:
        with conexion_usuario(*_credenciales_args()) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT t.Costo_noche, t.Numero_huespedes
                FROM Habitaciones h
                JOIN Tipo_Habitacion t ON h.Tipo_habitacion = t.Tipo_habitacion
                WHERE h.Num_habitacion = %s
            """, (num_habitacion,))
            resultado = cursor.fetchone()
            cursor.close()

        if resultado:
            return jsonify({
                'success': True,
                'costo_noche': resultado[0],
                'numero_huespedes': resultado[1]
            })
        return jsonify({'success': False, 'message': 'Habitación no encontrada'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/tiene_salida/<int:id_reservacion>', methods=['GET'])
def tiene_salida(id_reservacion):
    try:
        with conexion_usuario(*_credenciales_args()) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM Salidas WHERE Id_reservacion = %s LIMIT 1", (id_reservacion,))
            resultado = cursor.fetchone()
            cursor.close()
        return jsonify({'success': True, 'tiene_salida': resultado is not None})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/modificar_reservacion', methods=['PUT'])
def modificar_reservacion():
    datos = _json()
    try:
        id_reservacion = int(datos['Id_reservacion'])
        num_habitacion = int(datos['Num_habitacion'])
        fecha_entrada = datetime.strptime(datos['Fecha_entrada'], '%Y-%m-%d').date()
        fecha_salida = datetime.strptime(datos['Fecha_salida'], '%Y-%m-%d').date()
        deposito_nuevo = _a_decimal(datos.get('Deposito', 0))
    except (KeyError, TypeError, ValueError):
        return jsonify({'success': False, 'message': 'Datos de la reservación incompletos o inválidos'}), 400

    cantidad_noches = (fecha_salida - fecha_entrada).days
    if cantidad_noches <= 0:
        return jsonify({'success': False, 'message': 'La fecha de salida debe ser posterior a la de entrada'}), 400
    if deposito_nuevo is None or deposito_nuevo < 0:
        return jsonify({'success': False, 'message': 'El depósito no es válido'}), 400

    try:
        with conexion_usuario(datos.get('username'), datos.get('password')) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT Num_habitacion, Costo_Habitacion, Deposito FROM Reservaciones "
                "WHERE Id_reservacion = %s FOR UPDATE",
                (id_reservacion,))
            actual = cursor.fetchone()
            if not actual:
                return jsonify({'success': False, 'message': 'Reservación no encontrada'}), 404

            # Bloquea la habitación destino antes de buscar choques, igual que
            # el check-in, para que dos operaciones no puedan encimarse.
            habitacion = _bloquear_habitacion(cursor, num_habitacion)
            if not habitacion:
                return jsonify({'success': False, 'message': 'Habitación no encontrada'}), 400

            if num_habitacion == actual['Num_habitacion']:
                # Se respeta la tarifa con la que se hizo la reservación,
                # aunque el precio de la habitación haya cambiado después.
                costo_noche = actual['Costo_Habitacion']
            else:
                # Cambio de habitación: aplica la tarifa vigente de la nueva.
                costo_noche = habitacion['Costo_noche']
                if costo_noche is None:
                    return jsonify({'success': False, 'message': (
                        f'La habitación {num_habitacion} no tiene un tipo con tarifa asignada')}), 400

            cursor.execute(_CONSULTA_TRASLAPE + " AND Id_reservacion != %s",
                           (fecha_salida, fecha_entrada, num_habitacion, id_reservacion))
            choque = cursor.fetchone()
            if choque:
                return jsonify({'success': False, 'message': (
                    f"La habitación {num_habitacion} ya está reservada del "
                    f"{_fmt_fecha(choque['Fecha_entrada'])} al {_fmt_fecha(choque['Fecha_salida'])}."
                )}), 409

            costo_total = Decimal(costo_noche) * cantidad_noches

            cursor.execute("""
                UPDATE Reservaciones
                SET Num_habitacion = %s,
                    Fecha_entrada = %s,
                    Fecha_salida = %s,
                    Numero_adultos = %s,
                    Numero_ninos = %s,
                    Cantidad_toallas = %s,
                    Deposito = %s,
                    Observaciones = %s,
                    Cantidad_noches = %s,
                    Costo_Habitacion = %s,
                    Costo_total = %s
                WHERE Id_reservacion = %s
            """, (
                num_habitacion,
                fecha_entrada,
                fecha_salida,
                datos.get('Numero_adultos'),
                datos.get('Numero_ninos'),
                datos.get('Cantidad_toallas'),
                deposito_nuevo,
                datos.get('Observaciones'),
                cantidad_noches,
                costo_noche,
                costo_total,
                id_reservacion,
            ))

            # Si el depósito cambió, queda constancia en el registro de pagos.
            diferencia = deposito_nuevo - Decimal(actual['Deposito'])
            if diferencia != 0:
                cursor.execute(
                    "INSERT INTO Registro_Pagos (Id_reservacion, Deposito, Fecha_pago) VALUES (%s, %s, CURDATE())",
                    (id_reservacion, diferencia))

            conn.commit()
            cursor.close()

        return jsonify({'success': True})
    except Exception as e:
        print("  Error al actualizar la reservación:", e)
        return jsonify({'success': False, 'message': str(e)}), 500

# ////////////


@app.route('/api/estado_hotel')
def estado_hotel():
    return consultar_vista("Estado_Hotel", *_credenciales_args())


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


@app.route('/api/entradas_dia')
def entradas_dia():
    fecha = request.args.get('fecha', '').strip()
    if fecha:
        return consultar_sql(_SELECT_ENTRADAS_DIA + "WHERE r.Fecha_entrada = %s ORDER BY r.Num_habitacion",
                             *_credenciales_args(), params=(fecha,))
    return consultar_sql(_SELECT_ENTRADAS_DIA + "WHERE r.Fecha_entrada = CURDATE() ORDER BY r.Num_habitacion",
                         *_credenciales_args())


@app.route('/api/salidas_dia')
def salidas_dia():
    fecha = request.args.get('fecha', '').strip()
    if fecha:
        return consultar_sql(_SELECT_SALIDAS_DIA + "WHERE s.Fecha = %s ORDER BY r.Num_habitacion",
                             *_credenciales_args(), params=(fecha,))
    return consultar_sql(_SELECT_SALIDAS_DIA + "WHERE s.Fecha = CURDATE() ORDER BY r.Num_habitacion",
                         *_credenciales_args())


# /////////////////////////////////////////////////////

@app.route('/api/resumen_estado_habitaciones')
def resumen_estado_habitaciones():
    fecha = request.args.get('fecha')
    if fecha:
        return consultar_sql("SELECT * FROM Resumen_Estado_Habitaciones WHERE Fecha = %s",
                             *_credenciales_args(), params=(fecha,))
    return consultar_sql("SELECT * FROM Resumen_Estado_Habitaciones", *_credenciales_args())


@app.route('/api/observaciones_estado_habitaciones')
def observaciones_estado_habitaciones():
    fecha = request.args.get('fecha')
    if fecha:
        return consultar_sql("SELECT * FROM Observaciones_Estado_Habitaciones WHERE Fecha = %s",
                             *_credenciales_args(), params=(fecha,))
    return consultar_sql("SELECT * FROM Observaciones_Estado_Habitaciones", *_credenciales_args())


@app.route('/api/ActualizarPrecioHabi', methods=['POST'])
def actualizar_precio_habitacion():
    """Actualiza el precio por noche de una habitación dado su número.
    Importante: El precio se almacena por tipo de habitación, por lo que la actualización
    impacta todas las habitaciones del mismo tipo.
    Body esperado: { username, password, num_habitacion, nuevo_precio, admin_pin }
    """
    data = _json()
    error_pin = _pin_admin_valido(data.get('admin_pin'))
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
        with conexion_usuario(data.get('username'), data.get('password')) as conn:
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


@app.route('/api/tipos_habitacion', methods=['GET'])
def obtener_tipos_habitacion():
    """Devuelve todos los tipos de habitación con su precio actual.
    Parámetros por query: username, password
    """
    try:
        with conexion_usuario(*_credenciales_args()) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT Tipo_habitacion, Costo_noche, Numero_huespedes FROM Tipo_Habitacion ORDER BY Tipo_habitacion")
            tipos = cursor.fetchall()
            cursor.close()
        return jsonify(success=True, tipos=tipos)
    except Exception as e:
        traceback.print_exc()
        return jsonify(success=False, message=str(e)), 500


@app.route('/api/ActualizarPrecioTipo', methods=['POST'])
def actualizar_precio_tipo():
    """Actualiza el precio por tipo de habitación.
    Body: { username, password, tipo_habitacion, nuevo_precio, admin_pin }
    """
    data = _json()
    error_pin = _pin_admin_valido(data.get('admin_pin'))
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
        with conexion_usuario(data.get('username'), data.get('password')) as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE Tipo_Habitacion SET Costo_noche = %s WHERE Tipo_habitacion = %s", (nuevo, tipo))
            conn.commit()
            cursor.close()
        return jsonify(success=True)
    except Exception as e:
        traceback.print_exc()
        return jsonify(success=False, message=str(e)), 500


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


@app.route('/api/info_grupo')
def info_grupo():
    nombre_grupo = (request.args.get('nombre_grupo') or '').strip()
    if not nombre_grupo:
        return jsonify(success=False, message="Nombre de grupo no proporcionado.")

    try:
        with conexion_usuario(*_credenciales_args()) as conn:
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


@app.route('/api/disponible_en_rango', methods=['GET'])
def verificar_disponibilidad_en_rango():
    try:
        num_habitacion = request.args['num_habitacion']
        fecha_entrada = request.args['fecha_entrada']
        fecha_salida = request.args['fecha_salida']
        excluir_reservacion = request.args.get('excluir_reservacion')  # Opcional

        query = """
            SELECT COUNT(*) FROM Reservaciones
            WHERE Num_habitacion = %s
              AND (
                    (Fecha_entrada <= %s AND Fecha_salida > %s) OR
                    (Fecha_entrada < %s AND Fecha_salida >= %s) OR
                    (Fecha_entrada >= %s AND Fecha_salida <= %s)
                  )
        """
        params = [num_habitacion, fecha_entrada, fecha_entrada,
                  fecha_salida, fecha_salida,
                  fecha_entrada, fecha_salida]

        if excluir_reservacion:
            query += " AND Id_reservacion != %s"
            params.append(int(excluir_reservacion))

        with conexion_usuario(*_credenciales_args()) as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            resultado = cursor.fetchone()[0]
            cursor.close()

        return jsonify({"success": True, "ocupado": resultado > 0})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "message": str(e)}), 500


# El nombre de la columna no puede ir como parámetro SQL, por eso solo se
# aceptan los valores de esta lista.
_CAMPOS_ESTADO_REPORTE = {
    "Ocupadas": "Habitaciones_ocupadas",
    "Cambio": "Habitaciones_cambio",
    "Vacías": "Habitaciones_vacias",
    "Salida": "Habitaciones_salida"
}


@app.route('/api/insertar_reportes_multiples', methods=['POST'])
def insertar_reportes_multiples():
    data = _json()
    campo_estado = _CAMPOS_ESTADO_REPORTE.get(data.get("estado"))
    if not campo_estado:
        return jsonify(success=False, message="Estado inválido")

    errores = []
    try:
        with conexion_usuario(data.get("username"), data.get("password")) as conn:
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


@app.route('/api/insertar_reporte', methods=['POST'])
def insertar_reporte():
    data = _json()
    campo_estado = _CAMPOS_ESTADO_REPORTE.get(data.get("estado"))
    if not campo_estado:
        return jsonify(success=False, message="Estado inválido")
    try:
        with conexion_usuario(data.get("username"), data.get("password")) as conn:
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


@app.route('/api/reservaciones_por_fecha')
def reservaciones_por_fecha():
    return consultar_sql(
        "SELECT * FROM Reservaciones_por_fecha WHERE Fecha_entrada BETWEEN %s AND %s",
        *_credenciales_args(),
        params=(request.args.get('fecha_inicio'), request.args.get('fecha_fin')))


def _aviso_reservaciones_protegidas(cursor, ids):
    """Mensaje de error si alguna reservación ya tiene check-out o abonos
    registrados; None si todas se pueden borrar.

    Las llaves foráneas de salidas y registro_pagos tienen ON DELETE CASCADE:
    borrar la reservación borraría también su salida y sus pagos, y esos
    ingresos desaparecerían del historial y del análisis.
    """
    marcadores = ",".join(["%s"] * len(ids))
    cursor.execute(f"SELECT DISTINCT Id_reservacion FROM salidas WHERE Id_reservacion IN ({marcadores})", ids)
    con_salida = sorted({int(fila[0]) for fila in cursor.fetchall()})
    cursor.execute(f"SELECT DISTINCT Id_reservacion FROM registro_pagos WHERE Id_reservacion IN ({marcadores})", ids)
    con_pagos = sorted({int(fila[0]) for fila in cursor.fetchall()} - set(con_salida))
    if not con_salida and not con_pagos:
        return None

    partes = ["No se borró ninguna reservación."]
    if con_salida:
        partes.append("Ya tienen check-out registrado: " + ", ".join(map(str, con_salida)))
    if con_pagos:
        partes.append("Tienen abonos registrados: " + ", ".join(map(str, con_pagos)))
    partes.append("Borrarlas eliminaría también esos cobros del historial.\n"
                  "Quita la marca de esas reservaciones (botón Deshacer) e intenta de nuevo.")
    return "\n\n".join(partes)


@app.route('/api/eliminar_reservaciones_multiples', methods=['POST'])
def eliminar_reservaciones_multiples():
    try:
        data = _json()
        username = data.get("username")
        password = data.get("password")
        ids = data.get("ids", [])

        if not username or not password:
            return jsonify({"success": False, "message": "Credenciales faltantes"}), 400

        ids_validos = [str(i).strip() for i in ids if i and str(i).strip()]
        if not ids_validos:
            return jsonify({"success": False, "message": "No se especificaron IDs para eliminar"}), 400

        print(f"Solicitud de eliminación múltiple para IDs: {ids_validos}")

        with conexion_usuario(username, password) as conn:
            cursor = conn.cursor()
            marcadores = ",".join(["%s"] * len(ids_validos))
            # FOR UPDATE: si en ese momento se hace el check-out de alguna, se
            # espera a que termine y luego se revisa con datos actuales.
            cursor.execute(f"SELECT Id_reservacion FROM Reservaciones WHERE Id_reservacion IN ({marcadores}) "
                           "FOR UPDATE", ids_validos)
            reservaciones_existentes = [str(row[0]) for row in cursor.fetchall()]

            if not reservaciones_existentes:
                return jsonify({"success": False, "message": "Ninguna de las reservaciones especificadas existe en la base de datos"}), 404

            aviso = _aviso_reservaciones_protegidas(cursor, reservaciones_existentes)
            if aviso:
                return jsonify({"success": False, "message": aviso}), 409

            marcadores = ",".join(["%s"] * len(reservaciones_existentes))
            cursor.execute(f"DELETE FROM Reservaciones WHERE Id_reservacion IN ({marcadores})", reservaciones_existentes)
            filas_afectadas = cursor.rowcount
            conn.commit()
            cursor.close()

        print(f"Eliminadas {filas_afectadas} reservaciones")

        if len(reservaciones_existentes) != len(ids_validos):
            no_encontradas = set(ids_validos) - set(reservaciones_existentes)
            mensaje = f"Se eliminaron {filas_afectadas} reservaciones. No se encontraron: {', '.join(no_encontradas)}"
        else:
            mensaje = f"Se eliminaron {filas_afectadas} reservaciones correctamente"
        return jsonify({"success": True, "message": mensaje})

    except mysql.connector.Error as e:
        print(f"Error de base de datos: {e}")
        return jsonify({"success": False, "message": f"Error de base de datos: {str(e)}"}), 500
    except Exception as e:
        print(f"Error en eliminación múltiple: {e}")
        traceback.print_exc()
        return jsonify({"success": False, "message": f"Error interno del servidor: {str(e)}"}), 500


@app.route('/api/eliminar_reservacion/<int:id_reservacion>', methods=['DELETE'])
def eliminar_reservacion(id_reservacion):
    username, password = _credenciales_args()
    if not username or not password:
        return jsonify({"success": False, "message": "Faltan credenciales"}), 401
    try:
        with conexion_usuario(username, password) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT Id_reservacion FROM Reservaciones WHERE Id_reservacion = %s FOR UPDATE",
                           (id_reservacion,))
            if not cursor.fetchall():
                return jsonify({"success": False, "message": f"La reservación {id_reservacion} no existe"}), 404
            aviso = _aviso_reservaciones_protegidas(cursor, [str(id_reservacion)])
            if aviso:
                return jsonify({"success": False, "message": aviso}), 409
            cursor.execute("DELETE FROM Reservaciones WHERE Id_reservacion = %s", (id_reservacion,))
            conn.commit()
            cursor.close()
        return jsonify({"success": True, "message": f"Reservación {id_reservacion} eliminada correctamente."})
    except Exception as e:
        print(f"  Error al eliminar reservación {id_reservacion}:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/actualizar_disponibilidad', methods=['PUT'])
def actualizar_disponibilidad():
    try:
        data = _json()
        with conexion_usuario(data.get('username'), data.get('password')) as conn:
            cursor = conn.cursor()
            if 'hab_anterior' in data:
                cursor.execute("UPDATE Habitaciones SET Disponibilidad = TRUE WHERE Num_habitacion = %s",
                               (data['hab_anterior'],))
            if 'hab_nueva' in data:
                cursor.execute("UPDATE Habitaciones SET Disponibilidad = FALSE WHERE Num_habitacion = %s",
                               (data['hab_nueva'],))
            conn.commit()
            cursor.close()
        return jsonify({"success": True})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "message": str(e)}), 500


# ///////////////////////////////////////////////////////////////


@app.route('/api/registrar_abono', methods=['POST'])
def registrar_abono():
    data = _json()
    abono = _a_decimal(data.get("abono"))
    if abono is None or abono <= 0:
        return jsonify(success=False, message="El abono debe ser mayor a 0"), 400
    try:
        with conexion_usuario(data.get("username"), data.get("password")) as conn:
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

            cursor.execute("""
                INSERT INTO Registro_Pagos (Id_reservacion, Deposito, Fecha_pago)
                VALUES (%s, %s, CURDATE())
            """, (data.get("Id_reservacion"), abono))
            cursor.execute("""
                UPDATE Reservaciones
                SET Deposito = Deposito + %s
                WHERE Id_reservacion = %s
            """, (abono, data.get("Id_reservacion")))
            conn.commit()
            cursor.close()
        return jsonify(success=True, message="Abono registrado correctamente.")
    except Exception as e:
        return jsonify(success=False, message=str(e)), 500


@app.route('/api/ObtenerCostoHabi', methods=['POST'])
def ObtenerCostoHabitacion():
    datos = _json()
    num_habitacion = datos.get('no_habitacion')
    try:
        with conexion_sesion() as conn:
            cursor = conn.cursor()
            cursor.execute(_CONSULTA_TRASLAPE,
                           (datos.get('fechaSalida'), datos.get('fechaEntrada'), num_habitacion))
            resultado = cursor.fetchall()

            if resultado:
                cursor.close()
                message = (f'La habitación número {num_habitacion} esta ocupada para el\n '
                           f'{_fmt_fecha(resultado[0][1])} al {_fmt_fecha(resultado[0][2])}')
                return jsonify({"success": False, "message": message})

            # Costo de la habitacion y numero de huespedes
            cursor.execute(
                "SELECT Costo_noche, Numero_huespedes FROM tipo_habitacion WHERE Tipo_habitacion IN "
                "(SELECT Tipo_habitacion FROM habitaciones WHERE Num_habitacion = %s)",
                (num_habitacion,))
            resultado_habitacion = cursor.fetchall()
            cursor.close()

        if not resultado_habitacion:
            return jsonify({"success": False, "message": f"La habitación número {num_habitacion} no existe"})
        return jsonify({"success": True, "costoHab": resultado_habitacion[0][0],
                        "numero_huespedes": resultado_habitacion[0][1]})
    except Exception:
        traceback.print_exc()
        return jsonify({"success": False, "message": "Algo ha ocurrido con la sesión"})


@app.route('/api/conexion', methods=['POST'])
def iniciar_sesion():
    global _sesion

    datos = _json()
    username = datos.get('username')
    password = datos.get('password')

    try:
        with conexion_usuario(username, password) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM Habitaciones_Disponibles")
            consulta_res = cursor.fetchall()
            cursor.close()
        _sesion = (username, password)
        return jsonify({"success": True, "result": consulta_res}), 200

    except mysql.connector.errors.ProgrammingError:
        return jsonify({"success": False, "message": "Usuario o contraseña no válidos"}), 401

    except Exception as e:
        return jsonify({"success": False, "message": f"Ocurrió un problema: {e}"}), 500


@app.route('/api/CloseSession', methods=['GET'])
def cerrar_sesion():
    global _sesion
    _sesion = None
    _reserva.vaciar()
    return jsonify({"success": True}), 200


@app.route('/api/HabitDisponibles', methods=['POST'])
def consulta_habitaciones_disp():
    datos = _json()
    try:
        with conexion_sesion() as conn:
            cursor = conn.cursor(dictionary=True)
            if datos.get('no_habitacion') == "":
                cursor.execute("""
                    SELECT
                        h.num_habitacion,
                        h.tipo_habitacion,
                        h.costo_noche
                    FROM
                        habitaciones_disponibles h
                    WHERE
                        h.Num_habitacion NOT IN (
                            SELECT
                                r.Num_habitacion
                            FROM
                                reservaciones r
                            WHERE
                                r.Id_reservacion NOT IN (
                                    SELECT s.Id_reservacion FROM salidas s WHERE s.Id_reservacion IS NOT NULL
                                )
                                AND CURDATE() >= r.Fecha_entrada
                                AND CURDATE() <= r.Fecha_salida
                        )
                    ORDER BY h.Num_habitacion ASC
                """)
            else:
                cursor.execute("SELECT costo_noche FROM Habitaciones_Disponibles WHERE num_habitacion = %s",
                               (datos.get('no_habitacion'),))
            resultado = cursor.fetchall()
            cursor.close()
        return jsonify({"success": True, "result": resultado})
    except Exception:
        traceback.print_exc()
        return jsonify({"success": False}), 500


def _consulta_simple_sesion(consulta, params=()):
    """Ejecuta una consulta con la sesión activa y responde {"success", "result"}."""
    try:
        with conexion_sesion() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(consulta, params)
            consulta_res = cursor.fetchall()
            cursor.close()
        return jsonify({"success": True, "result": consulta_res}), 200
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/HabtOcupadas', methods=['GET'])
def consulta_HabitOcupadas():
    return _consulta_simple_sesion("select * from salidas_dia_info")


@app.route('/api/GruposReg', methods=['GET'])
def consultar_GruposRegistrados():
    return _consulta_simple_sesion("select * from grupos")


_SELECT_HISTORIAL_REGISTROS = (
    "SELECT r.Id_reservacion, r.Num_habitacion, h.Nombre AS Responsable, "
    "ha.Tipo_habitacion, r.Costo_total, r.Deposito, "
    "r.Fecha_entrada, r.Fecha_salida, r.Nombre_grupo "
    "FROM reservaciones r "
    "JOIN huespedes h  ON r.Id_huesped    = h.Id_huesped "
    "JOIN habitaciones ha ON r.Num_habitacion = ha.Num_habitacion"
)


@app.route('/api/HistorialReg', methods=['GET'])
def consulta_HistorialRegistro():
    fecha_inicio = request.args.get('fecha_inicio')
    fecha_fin = request.args.get('fecha_fin')
    if fecha_inicio and fecha_fin:
        return _consulta_simple_sesion(
            _SELECT_HISTORIAL_REGISTROS + " WHERE r.Fecha_entrada <= %s AND r.Fecha_salida >= %s ORDER BY r.Fecha_entrada ASC",
            (fecha_fin, fecha_inicio))
    return _consulta_simple_sesion(_SELECT_HISTORIAL_REGISTROS + " ORDER BY r.Fecha_entrada ASC")


@app.route('/api/HistorialSalidas', methods=['GET'])
def consulta_HistorialSalidas():
    fecha_inicio = request.args.get('fecha_inicio')
    fecha_fin = request.args.get('fecha_fin')
    if fecha_inicio and fecha_fin:
        return _consulta_simple_sesion(
            "SELECT * FROM Historial_Salidas WHERE Fecha BETWEEN %s AND %s ORDER BY Fecha ASC",
            (fecha_inicio, fecha_fin))
    return _consulta_simple_sesion("select * from Historial_Salidas ORDER BY Fecha ASC")


# Cargos por artículos no devueltos al hacer check-out
COSTO_ARTICULO_FALTANTE = 100
CONTROLES_POR_HABITACION = 2


@app.route('/api/BuscarEntrada_CheckOut', methods=['POST'])
def CheckOut():
    datos = _json()
    try:
        with conexion_sesion() as conn:
            # Reservación pendiente (sin salida) más antigua de la habitación
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT Id_reservacion, Cantidad_toallas, DATE_FORMAT(Fecha_salida,'%Y-%m-%d') as Fecha_salida, "
                "Costo_Habitacion, Costo_total, Deposito "
                "FROM Reservaciones "
                "WHERE Num_habitacion = %s "
                "AND Id_reservacion NOT IN (SELECT Id_reservacion FROM salidas WHERE Id_reservacion IS NOT NULL) "
                "ORDER BY Fecha_entrada ASC "
                "LIMIT 1 ",
                (datos.get('no_habitacion'),))
            resultado = cursor.fetchall()
            cursor.close()

        if not resultado:
            return jsonify({"success": False, "message": 'No hay reservación pendiente de salida para este cuarto'}), 200

        id_reservacion = resultado[0]['Id_reservacion']
        toallas_emprestadas = resultado[0]['Cantidad_toallas'] or 0
        fecha_salida = resultado[0]['Fecha_salida']
        costo_hab = resultado[0]['Costo_Habitacion']
        MontoCobro = resultado[0]['Costo_total']
        Deposito = resultado[0]['Deposito']

        # Valores recibidos del frontend con defaults seguros
        try:
            toallas_regresadas = int(datos.get('toallas')) if datos.get('toallas') is not None else 0
        except Exception:
            toallas_regresadas = 0
        try:
            controles_entregados = int(datos.get('controles')) if datos.get('controles') is not None else 0
        except Exception:
            controles_entregados = 0
        llaves_entregadas = bool(datos.get('llaves')) if datos.get('llaves') is not None else True

        Adeudo = float(MontoCobro - Deposito)

        # Comparaciones para evitar errores en las cosas devueltas
        if toallas_regresadas > toallas_emprestadas:
            return jsonify({"success": False, "message": f'El huesped recibió {toallas_emprestadas} toallas'})
        if controles_entregados > CONTROLES_POR_HABITACION:
            return jsonify({"success": False, "message": f'El huesped recibió {CONTROLES_POR_HABITACION} controles'})

        # Costo adicional por artículos no devueltos
        costo_adi = (toallas_emprestadas - toallas_regresadas) * COSTO_ARTICULO_FALTANTE
        costo_adi += (CONTROLES_POR_HABITACION - controles_entregados) * COSTO_ARTICULO_FALTANTE
        if llaves_entregadas is False:
            costo_adi += COSTO_ARTICULO_FALTANTE

        valores = (id_reservacion, datos.get('no_habitacion'), llaves_entregadas,
                   toallas_regresadas, controles_entregados, datos.get('observaciones'), costo_adi)

        return jsonify({"success": True, "toallas": toallas_emprestadas, "costo_hab": costo_hab, "costo_adi": costo_adi,
                        "fecha_salida": fecha_salida, 'valores': valores, "Adeudo": Adeudo, "costo_original": MontoCobro})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "message": f'Error al buscar la reservación: {str(e)}'}), 500


@app.route('/api/ConfirmarCheck_Out', methods=['POST'])
def RealizarCheck_out():
    datos = _json()
    valores = list(datos.get('valores') or [])
    if len(valores) != 7:
        return jsonify({'success': False, "message": 'Datos de salida incompletos'}), 400
    try:
        id_reservacion = int(valores[0])
    except (TypeError, ValueError):
        return jsonify({'success': False, "message": 'Reservación inválida'}), 400
    costo_articulos = _a_decimal(valores[6] or 0) or Decimal(0)

    try:
        with conexion_sesion() as conn:
            cursor = conn.cursor(dictionary=True)
            conn.start_transaction()

            cursor.execute(
                "SELECT Costo_total, Deposito, Costo_Habitacion, Fecha_salida FROM Reservaciones "
                "WHERE Id_reservacion = %s FOR UPDATE", (id_reservacion,))
            reservacion = cursor.fetchone()
            if not reservacion:
                return jsonify({'success': False, "message": 'Reservación no encontrada'}), 404

            # Evita registrar dos salidas para la misma reservación (doble clic)
            cursor.execute("SELECT 1 FROM Salidas WHERE Id_reservacion = %s LIMIT 1", (id_reservacion,))
            if cursor.fetchone():
                return jsonify({'success': False, "message": 'Esta reservación ya tiene una salida registrada'}), 409

            # Los cargos se calculan aquí, con los datos guardados, y no con
            # montos enviados por la interfaz.
            hoy = date.today()
            dias_extra = max((hoy - reservacion['Fecha_salida']).days, 0)
            costo_dias_extra = Decimal(reservacion['Costo_Habitacion']) * dias_extra
            costo_original = Decimal(reservacion['Costo_total'])
            adeudo_previo = costo_original - Decimal(reservacion['Deposito'])

            # Total final = estancia completa + días extra + artículos faltantes.
            # Una salida anticipada cobra la estancia completa.
            costo_total_final = costo_original + costo_dias_extra + costo_articulos
            # Al salir el huésped liquida lo pendiente más los cargos nuevos.
            cobro_final = max(adeudo_previo, Decimal(0)) + costo_dias_extra + costo_articulos

            # 1. Registrar la salida
            cursor.execute("insert into Salidas values(%s, %s, %s, %s, %s, %s, CURDATE(), %s)", valores)

            # 2. Fecha de salida real, costo total final y depósito
            cursor.execute("""
                UPDATE reservaciones
                SET Fecha_salida = %s,
                    Costo_total = %s,
                    Deposito = Deposito + %s
                WHERE Id_reservacion = %s
            """, (hoy, costo_total_final, cobro_final, id_reservacion))

            conn.commit()
            cursor.close()

        print(f"Reservación {id_reservacion}: salida registrada. Costo final ${costo_total_final} "
              f"(días extra: ${costo_dias_extra}, artículos: ${costo_articulos}); cobrado al salir: ${cobro_final}")
        return jsonify({'success': True, "message": 'Check-out realizado con exito',
                        'costo_total': float(costo_total_final), 'cobro_final': float(cobro_final),
                        'costo_dias_extra': float(costo_dias_extra), 'costo_articulos': float(costo_articulos)}), 200

    except Exception:
        traceback.print_exc()
        return jsonify({'success': False, "message": 'Hubo un error al realizar el Check-out\n intente nuevamente'}), 500


# Vistas y columnas que acepta /api/RealizarBusqueda. Los nombres de tabla y de
# columna no pueden ir como parámetros SQL, así que solo se aceptan estos.
_VISTAS_BUSQUEDA = {'Historial_Registros', 'Historial_Salidas', 'salidas_dia_info'}
_CAMPOS_FECHA_BUSQUEDA = {'Fecha', 'Fecha_entrada', 'Fecha_salida'}


@app.route('/api/RealizarBusqueda', methods=['POST'])
def RealizarBusqueda():
    datos = _json()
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
            consulta = (_SELECT_HISTORIAL_REGISTROS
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

        with conexion_sesion() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(consulta, valores)
            resultado = cursor.fetchall()
            cursor.close()
        return jsonify({'success': True, 'resultado': resultado}), 200

    except Exception as e:
        traceback.print_exc()
        return jsonify({'success': False, 'Error': str(e)}), 500


# Tamaño de las columnas de texto del check-in. Con sql_mode vacío MySQL
# recortaría en silencio lo que pase de aquí, así que se rechaza antes.
_LIMITES_TEXTO_CHECKIN = {
    'nombre': ('El nombre', 50),
    'email': ('El email', 30),
    'telefono': ('El teléfono', 15),
    'matricula': ('La matrícula', 20),
    'NombreGrupo': ('El nombre del grupo', 30),
}
_MAXIMO_SMALLINT = 32767
_TOLERANCIA_COBRO = Decimal('0.01')


def _entero(valor, minimo=0, maximo=_MAXIMO_SMALLINT):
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


def _validar_datos_checkin(datos):
    """Revisa lo que manda la pantalla de check-in, sin tocar la base.

    Devuelve (valores, None) si todo está bien o (None, mensaje) si no.
    Las noches se calculan aquí a partir de las fechas; el precio se toma
    después de la base (ver RealizarCheckIn).
    """
    textos = {}
    for campo, (etiqueta, maximo) in _LIMITES_TEXTO_CHECKIN.items():
        valor = datos.get(campo)
        valor = '' if valor is None else str(valor).strip()
        if len(valor) > maximo:
            return None, f'{etiqueta} no puede tener más de {maximo} caracteres.'
        textos[campo] = valor
    if not textos['nombre']:
        return None, 'El nombre del huésped es obligatorio.'

    try:
        fecha_entrada = datetime.strptime(str(datos.get('fechaEntrada')), '%Y-%m-%d').date()
        fecha_salida = datetime.strptime(str(datos.get('fechaSalida')), '%Y-%m-%d').date()
    except ValueError:
        return None, 'Las fechas de entrada y salida no son válidas.'
    noches = (fecha_salida - fecha_entrada).days
    if noches <= 0:
        return None, 'La fecha de salida debe ser posterior a la de entrada.'
    if noches > _MAXIMO_SMALLINT:
        return None, 'La estancia es demasiado larga.'
    noches_pantalla = datos.get('no_noches')
    if noches_pantalla is not None and _entero(noches_pantalla) != noches:
        return None, (f'Las noches ({noches_pantalla}) no coinciden con las fechas '
                      f'({noches} noches). Vuelve a seleccionar las fechas.')

    num_habitacion = _entero(datos.get('noHabitacion'), minimo=1, maximo=2_147_483_647)
    if num_habitacion is None:
        return None, 'El número de habitación no es válido.'
    adultos = _entero(datos.get('no_adultos'), minimo=1)
    ninos = _entero(datos.get('no_ninios'))
    toallas = _entero(datos.get('toallas'))
    if adultos is None or ninos is None or toallas is None:
        return None, 'El número de adultos, niños o toallas no es válido.'

    pago = _a_decimal(datos.get('montoPago', 0))
    if pago is None or pago < 0:
        return None, 'El monto de pago no es válido.'

    observaciones = datos.get('Observaciones')
    return {
        'nombre': textos['nombre'],
        'email': textos['email'],
        'telefono': textos['telefono'],
        'matricula': textos['matricula'],
        'nombre_grupo': textos['NombreGrupo'] or None,
        'num_habitacion': num_habitacion,
        'fecha_entrada': fecha_entrada,
        'fecha_salida': fecha_salida,
        'noches': noches,
        'adultos': adultos,
        'ninos': ninos,
        'toallas': toallas,
        'pago': pago,
        'cobro_pantalla': _a_decimal(datos.get('montoCobro')),
        'observaciones': '' if observaciones is None else str(observaciones),
    }, None


@app.route('/api/RealizarCheckIn', methods=['POST'])
def RealizarCheckIn():
    datos = _json()
    valores, error = _validar_datos_checkin(datos)
    if error:
        return jsonify({'success': False, 'message': error}), 400
    num_habitacion = valores['num_habitacion']
    try:
        with conexion_sesion() as conn:
            conn.start_transaction()
            cursor = conn.cursor(dictionary=True)

            # Si dos check-ins de la misma habitación llegan juntos, el segundo
            # espera al primero y luego ve su choque.
            habitacion = _bloquear_habitacion(cursor, num_habitacion)
            if not habitacion:
                return jsonify({'success': False,
                                'message': f'La habitación número {num_habitacion} no existe'}), 400
            if habitacion['Costo_noche'] is None:
                return jsonify({'success': False, 'message': (
                    f'La habitación {num_habitacion} no tiene un tipo con tarifa asignada')}), 400

            capacidad = habitacion['Numero_huespedes']
            if capacidad and valores['adultos'] + valores['ninos'] > capacidad:
                return jsonify({'success': False, 'message': (
                    f'La habitación {num_habitacion} es para {capacidad} huéspedes como máximo.')}), 400

            cursor.execute(_CONSULTA_TRASLAPE,
                           (valores['fecha_salida'], valores['fecha_entrada'], num_habitacion))
            choque = cursor.fetchone()
            if choque:
                return jsonify({'success': False, 'message': (
                    f"La habitación número {num_habitacion} está ocupada del "
                    f"{_fmt_fecha(choque['Fecha_entrada'])} al {_fmt_fecha(choque['Fecha_salida'])}.")}), 409

            # El cobro se calcula aquí con la tarifa vigente. Si no coincide con
            # el que vio el recepcionista (p. ej. el precio cambió mientras
            # llenaba el formulario), no se registra nada.
            tarifa = Decimal(habitacion['Costo_noche'])
            costo_total = tarifa * valores['noches']
            cobro_pantalla = valores['cobro_pantalla']
            if cobro_pantalla is None or abs(cobro_pantalla - costo_total) > _TOLERANCIA_COBRO:
                return jsonify({'success': False, 'message': (
                    f"El cobro de la pantalla (${cobro_pantalla or 0:,.2f}) no coincide con la tarifa "
                    f"vigente: {valores['noches']} noche(s) × ${tarifa:,.2f} = ${costo_total:,.2f}.\n"
                    "Vuelve a escribir el número de habitación para actualizar el cobro.")}), 409

            cursor.execute(
                'insert into huespedes(Nombre, Email, Telefono, Numero_matricula) values (%s, %s, %s, %s)',
                (valores['nombre'], valores['email'], valores['telefono'], valores['matricula']))
            id_huesped = cursor.lastrowid

            # Costo_total también lo recalcula el trigger BEFORE INSERT.
            cursor.execute(
                'insert into reservaciones(Nombre_grupo, Id_huesped, Num_habitacion, Fecha_entrada, Fecha_salida, '
                'Numero_adultos, Numero_ninos, Cantidad_noches, Costo_Habitacion, Costo_total, Deposito, '
                'Cantidad_toallas, Observaciones) '
                'values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)',
                (valores['nombre_grupo'], id_huesped, num_habitacion, valores['fecha_entrada'],
                 valores['fecha_salida'], valores['adultos'], valores['ninos'], valores['noches'], tarifa,
                 costo_total, valores['pago'], valores['toallas'], valores['observaciones']))

            conn.commit()
            cursor.close()
        return jsonify({'success': True}), 200
    except mysql.connector.Error as p:
        if p.errno == 1452:
            return jsonify({'success': False, 'message': 'El grupo que intentas insertar\n no existe'}), 500
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(p)}), 500
    except Exception as e:
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/RegistrarGrupo', methods=['POST'])
def RegistrarGrupo():
    datos = _json()
    try:
        with conexion_sesion() as conn:
            cursor = conn.cursor()
            cursor.execute('insert into grupos values (%s, %s)',
                           (datos['nombre_grupo'], datos['nombre_responsable']))
            conn.commit()
            cursor.close()
        return jsonify({'success': True})
    except mysql.connector.Error as p:
        if p.errno == 1062:
            return jsonify({'success': False, 'message': 'Nombre de grupo repetido'}), 500
        return jsonify({'success': False, 'message': str(p)}), 500
    except Exception:
        traceback.print_exc()
        return jsonify({'success': False, 'message': 'Algo ocurrio con la sesion\n'}), 500


@app.route('/api/actualizar_reporte', methods=['POST'])
def actualizar_reporte():
    data = _json()
    campo_estado = _CAMPOS_ESTADO_REPORTE.get(data.get("estado"))
    if not campo_estado:
        return jsonify(success=False, message="Estado inválido")
    try:
        with conexion_usuario(data.get("username"), data.get("password")) as conn:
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


@app.route('/api/obtener_reporte', methods=['POST'])
def obtener_reporte():
    data = _json()
    try:
        with conexion_usuario(data.get("username"), data.get("password")) as conn:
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


# ─────────────── ANÁLISIS / DASHBOARD ───────────────

def _consulta_analisis(consulta):
    try:
        with conexion_usuario(*_credenciales_args()) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(consulta)
            resultado = cursor.fetchall()
            cursor.close()
        return jsonify({'success': True, 'data': resultado})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/analisis/ocupacion_por_mes', methods=['GET'])
def analisis_ocupacion_por_mes():
    return _consulta_analisis("""
        SELECT YEAR(Fecha_entrada) AS anio,
               MONTH(Fecha_entrada) AS mes,
               COUNT(*) AS total_reservaciones
        FROM Reservaciones
        GROUP BY YEAR(Fecha_entrada), MONTH(Fecha_entrada)
        ORDER BY anio, mes
    """)


@app.route('/api/analisis/ingresos_por_mes', methods=['GET'])
def analisis_ingresos_por_mes():
    return _consulta_analisis("""
        SELECT YEAR(Fecha_entrada) AS anio,
               MONTH(Fecha_entrada) AS mes,
               SUM(Costo_total) AS ingresos_totales
        FROM Reservaciones
        GROUP BY YEAR(Fecha_entrada), MONTH(Fecha_entrada)
        ORDER BY anio, mes
    """)


@app.route('/api/analisis/habitaciones_mas_rentadas', methods=['GET'])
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


@app.route('/api/analisis/temporadas', methods=['GET'])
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


if __name__ == '__main__':
    # Nunca en modo debug: el depurador de Werkzeug permite ejecutar código.
    app.run(host='127.0.0.1', port=5000, debug=False)
