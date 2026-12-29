"""Pruebas de protección de datos: validación del check-in en el servidor, bloqueo del
borrado de reservaciones con cobros, respaldo automático y esquema.

No usan MySQL: la conexión se sustituye por una base falsa en memoria, así que
se pueden correr sin respaldo (no llevan la marca `servidor`).
"""
import os
import re
import subprocess
from contextlib import contextmanager
from decimal import Decimal

import pytest

import server
from servidor import conexiones
from utils import backup_db

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ── Base falsa ──────────────────────────────────────────────────────────────

class BaseFalsa:
    def __init__(self):
        self.habitacion = {'Costo_noche': Decimal('850.50'), 'Numero_huespedes': 3}
        self.choques = []
        self.existentes = {10, 11, 12}
        self.con_salida = set()
        self.con_pagos = set()
        self.reservacion = {'Costo_total': Decimal('1000'), 'Deposito': Decimal('0')}
        self.actual = {'Num_habitacion': 5, 'Costo_Habitacion': 800, 'Deposito': Decimal('0')}
        self.consultas = []
        self.commits = 0

    def ejecutadas(self, inicio):
        return [(sql, params) for sql, params in self.consultas if sql.lower().startswith(inicio)]


class CursorFalso:
    def __init__(self, base, dictionary=False):
        self.base = base
        self.resultado = []
        self.lastrowid = None
        self.rowcount = 0

    def execute(self, sql, params=()):
        sql = " ".join(sql.split())
        self.base.consultas.append((sql, tuple(params)))
        s = sql.lower()
        b = self.base
        if s.startswith("select num_habitacion from habitaciones") and s.endswith("for update"):
            self.resultado = [(params[0],)] if b.habitacion else []
        elif "from habitaciones h left join tipo_habitacion" in s:
            self.resultado = [dict(b.habitacion)] if b.habitacion else []
        elif s.startswith("select id_reservacion, fecha_entrada, fecha_salida from reservaciones"):
            self.resultado = list(b.choques)
        elif s.startswith("insert into huespedes"):
            self.lastrowid = 77
            self.resultado = []
        elif s.startswith("select id_reservacion from reservaciones"):
            self.resultado = [(int(i),) for i in params if int(i) in b.existentes]
        elif "from salidas where id_reservacion in" in s:
            self.resultado = [(int(i),) for i in params if int(i) in b.con_salida]
        elif "from registro_pagos where id_reservacion in" in s:
            self.resultado = [(int(i),) for i in params if int(i) in b.con_pagos]
        elif s.startswith("select num_habitacion, costo_habitacion, deposito from reservaciones"):
            self.resultado = [dict(b.actual)]
        elif s.startswith("select costo_total, deposito from reservaciones"):
            self.resultado = [dict(b.reservacion)]
        elif s.startswith("delete from reservaciones"):
            self.rowcount = len(params)
            self.resultado = []
        else:
            self.resultado = []

    def fetchone(self):
        return self.resultado[0] if self.resultado else None

    def fetchall(self):
        return list(self.resultado)

    def close(self):
        pass


class ConexionFalsa:
    def __init__(self, base):
        self.base = base

    def cursor(self, dictionary=False):
        return CursorFalso(self.base, dictionary)

    def start_transaction(self):
        pass

    def commit(self):
        self.base.commits += 1


@pytest.fixture
def base(monkeypatch):
    b = BaseFalsa()

    @contextmanager
    def conexion(*_args):
        yield ConexionFalsa(b)

    monkeypatch.setattr(conexiones, "conexion_sesion", conexion)
    monkeypatch.setattr(conexiones, "conexion_usuario", conexion)
    return b


@pytest.fixture
def cliente():
    return server.app.test_client()


def datos_checkin(**cambios):
    datos = {
        'nombre': 'Ana Prueba', 'email': 'ana@correo.mx', 'telefono': '5551234', 'matricula': '',
        'NombreGrupo': '', 'noHabitacion': 5, 'fechaEntrada': '2026-12-01', 'fechaSalida': '2026-12-04',
        'no_noches': 3, 'no_adultos': 2, 'no_ninios': 0, 'toallas': 2,
        'montoCobro': 2551.5, 'costo_hab': 850.5, 'montoPago': 1000, 'Observaciones': '',
    }
    datos.update(cambios)
    return datos


# ── Check-in ────────────────────────────────────────────────────────────────

class TestCheckInServidor:
    def test_checkin_valido_usa_valores_del_servidor(self, base, cliente):
        r = cliente.post('/api/RealizarCheckIn', json=datos_checkin(costo_hab=1))
        assert r.status_code == 200 and r.get_json()['success']
        (_, params), = base.ejecutadas("insert into reservaciones")
        # grupo, huésped, hab, entrada, salida, adultos, niños, noches, tarifa, total, depósito
        assert params[0] is None and params[1] == 77 and params[2] == 5
        assert str(params[3]) == '2026-12-01' and str(params[4]) == '2026-12-04'
        assert params[7] == 3
        assert params[8] == Decimal('850.50')   # tarifa de la base, no la de la pantalla
        assert params[9] == Decimal('2551.50')
        assert params[10] == Decimal('1000')
        assert base.commits == 1

    def test_bloquea_la_habitacion_antes_de_buscar_choques(self, base, cliente):
        cliente.post('/api/RealizarCheckIn', json=datos_checkin())
        sqls = [sql.lower() for sql, _ in base.consultas]
        assert sqls[0].startswith("select num_habitacion from habitaciones") and sqls[0].endswith("for update")
        assert "left join tipo_habitacion" in sqls[1]
        assert sqls[2].startswith("select id_reservacion, fecha_entrada")

    @pytest.mark.parametrize("cambios, texto", [
        ({'fechaSalida': '2026-12-01'}, 'posterior'),
        ({'fechaSalida': '2026-11-30'}, 'posterior'),
        ({'fechaEntrada': 'mañana'}, 'no son válidas'),
        ({'no_noches': 2}, 'no coinciden'),
        ({'nombre': '   '}, 'obligatorio'),
        ({'nombre': 'x' * 51}, '50 caracteres'),
        ({'email': 'x' * 31}, '30 caracteres'),
        ({'telefono': '1' * 16}, '15 caracteres'),
        ({'matricula': 'M' * 21}, '20 caracteres'),
        ({'NombreGrupo': 'G' * 31}, '30 caracteres'),
        ({'no_adultos': 0}, 'adultos'),
        ({'no_ninios': -1}, 'adultos'),
        ({'toallas': 'dos'}, 'adultos'),
        ({'noHabitacion': 0}, 'habitación'),
        ({'montoPago': -5}, 'pago'),
        ({'montoPago': 'NaN'}, 'pago'),
    ])
    def test_rechaza_datos_invalidos_sin_tocar_la_base(self, base, cliente, cambios, texto):
        r = cliente.post('/api/RealizarCheckIn', json=datos_checkin(**cambios))
        assert r.status_code == 400
        assert texto in r.get_json()['message']
        assert base.consultas == [] and base.commits == 0

    def test_rechaza_habitacion_ocupada(self, base, cliente):
        from datetime import date
        base.choques = [{'Id_reservacion': 9, 'Fecha_entrada': date(2026, 12, 3), 'Fecha_salida': date(2026, 12, 6)}]
        r = cliente.post('/api/RealizarCheckIn', json=datos_checkin())
        assert r.status_code == 409
        assert '03/12/2026 al 06/12/2026' in r.get_json()['message']
        assert not base.ejecutadas("insert") and base.commits == 0

    def test_rechaza_si_el_precio_cambio(self, base, cliente):
        base.habitacion['Costo_noche'] = Decimal('900')
        r = cliente.post('/api/RealizarCheckIn', json=datos_checkin())
        assert r.status_code == 409
        assert '$2,700.00' in r.get_json()['message']
        assert not base.ejecutadas("insert") and base.commits == 0

    def test_tolera_redondeo_de_float_del_cliente(self, base, cliente):
        base.habitacion['Costo_noche'] = Decimal('333.33')
        r = cliente.post('/api/RealizarCheckIn', json=datos_checkin(montoCobro=333.33 * 3))
        assert r.status_code == 200

    def test_rechaza_capacidad_excedida(self, base, cliente):
        r = cliente.post('/api/RealizarCheckIn', json=datos_checkin(no_adultos=3, no_ninios=1))
        assert r.status_code == 400 and '3 huéspedes' in r.get_json()['message']
        assert not base.ejecutadas("insert")

    def test_rechaza_habitacion_inexistente(self, base, cliente):
        base.habitacion = None
        r = cliente.post('/api/RealizarCheckIn', json=datos_checkin())
        assert r.status_code == 400 and 'no existe' in r.get_json()['message']

    def test_pago_mayor_al_cobro_se_permite(self, base, cliente):
        # Flujo "No, queda pendiente" de la pantalla: el cambio queda a favor del huésped.
        r = cliente.post('/api/RealizarCheckIn', json=datos_checkin(montoPago=3000))
        assert r.status_code == 200


class TestModificarReservacion:
    def _modificar(self, cliente, **cambios):
        datos = {'username': 'u', 'password': 'p', 'Id_reservacion': 10, 'Num_habitacion': 5,
                 'Fecha_entrada': '2026-12-01', 'Fecha_salida': '2026-12-03', 'Deposito': 0,
                 'Numero_adultos': 2, 'Numero_ninos': 0, 'Cantidad_toallas': 2, 'Observaciones': ''}
        datos.update(cambios)
        return cliente.put('/api/modificar_reservacion', json=datos)

    def _update(self, base):
        (_, params), = base.ejecutadas("update reservaciones")
        return params

    def test_misma_habitacion_respeta_tarifa_de_la_reservacion(self, base, cliente):
        assert self._modificar(cliente).status_code == 200
        params = self._update(base)
        assert params[9] == 800 and params[10] == Decimal('1600')

    def test_cambio_de_habitacion_usa_tarifa_vigente(self, base, cliente):
        assert self._modificar(cliente, Num_habitacion=6).status_code == 200
        params = self._update(base)
        assert params[9] == Decimal('850.50') and params[10] == Decimal('1701.00')

    def test_bloquea_habitacion_destino_antes_de_buscar_choques(self, base, cliente):
        self._modificar(cliente, Num_habitacion=6)
        sqls = [sql.lower() for sql, _ in base.consultas]
        assert sqls[0].endswith("for update")  # la reservación
        assert sqls[1].startswith("select num_habitacion from habitaciones") and sqls[1].endswith("for update")
        assert sqls[3].startswith("select id_reservacion, fecha_entrada")

    def test_choque_no_modifica(self, base, cliente):
        from datetime import date
        base.choques = [{'Id_reservacion': 9, 'Fecha_entrada': date(2026, 12, 2), 'Fecha_salida': date(2026, 12, 5)}]
        assert self._modificar(cliente).status_code == 409
        assert not base.ejecutadas("update") and base.commits == 0


class TestOrdenDeLosPagos:
    """El trigger de registro_pagos lee el depósito de la reservación, así que
    éste debe estar actualizado antes de insertar el pago."""
    def _orden(self, base):
        return [sql.lower().split()[0] for sql, _ in base.consultas
                if sql.lower().startswith(("update reservaciones", "insert into registro_pagos"))]

    def test_abono(self, base, cliente):
        r = cliente.post('/api/registrar_abono', json={'username': 'u', 'password': 'p',
                                                       'Id_reservacion': 10, 'abono': 700})
        assert r.status_code == 200 and base.commits == 1
        assert self._orden(base) == ["update", "insert"]

    def test_modificar(self, base, cliente):
        r = cliente.put('/api/modificar_reservacion', json={
            'username': 'u', 'password': 'p', 'Id_reservacion': 10, 'Num_habitacion': 5,
            'Fecha_entrada': '2026-12-01', 'Fecha_salida': '2026-12-03', 'Deposito': 300,
            'Numero_adultos': 2, 'Numero_ninos': 0, 'Cantidad_toallas': 2, 'Observaciones': ''})
        assert r.status_code == 200 and base.commits == 1
        assert self._orden(base) == ["update", "insert"]


class TestAbonoNumeroInvalido:
    def test_abono_nan_da_error_claro(self, base, cliente):
        r = cliente.post('/api/registrar_abono', json={'username': 'u', 'password': 'p',
                                                       'Id_reservacion': 10, 'abono': 'NaN'})
        assert r.status_code == 400 and r.get_json()['success'] is False


# ── Borrado de reservaciones ────────────────────────────────────────────────

class TestBorradoProtegido:
    def _borrar(self, cliente, ids):
        return cliente.post('/api/eliminar_reservaciones_multiples',
                            json={'username': 'u', 'password': 'p', 'ids': ids})

    def test_borra_si_no_tienen_cobros(self, base, cliente):
        r = self._borrar(cliente, ['10', '11'])
        assert r.status_code == 200 and r.get_json()['success']
        assert base.ejecutadas("delete from reservaciones") and base.commits == 1

    def test_no_borra_ninguna_si_una_tiene_check_out(self, base, cliente):
        base.con_salida = {11}
        r = self._borrar(cliente, ['10', '11'])
        assert r.status_code == 409
        mensaje = r.get_json()['message']
        assert 'No se borró ninguna' in mensaje and 'check-out registrado: 11' in mensaje
        assert not base.ejecutadas("delete") and base.commits == 0

    def test_no_borra_si_tiene_abonos(self, base, cliente):
        base.con_pagos = {10, 12}
        base.con_salida = {12}
        r = self._borrar(cliente, ['10', '12'])
        mensaje = r.get_json()['message']
        assert r.status_code == 409
        assert 'check-out registrado: 12' in mensaje and 'abonos registrados: 10' in mensaje
        assert not base.ejecutadas("delete")

    def test_bloquea_las_filas_antes_de_revisar(self, base, cliente):
        self._borrar(cliente, ['10'])
        primera = base.consultas[0][0].lower()
        assert primera.startswith("select id_reservacion from reservaciones") and primera.endswith("for update")

    def test_borrado_individual_tambien_protegido(self, base, cliente):
        base.con_salida = {10}
        r = cliente.delete('/api/eliminar_reservacion/10?username=u&password=p')
        assert r.status_code == 409 and not base.ejecutadas("delete")

    def test_borrado_individual_inexistente(self, base, cliente):
        r = cliente.delete('/api/eliminar_reservacion/99?username=u&password=p')
        assert r.status_code == 404 and not base.ejecutadas("delete")


# ── Respaldo automático ─────────────────────────────────────────────────────

@pytest.fixture
def carpeta(tmp_path, monkeypatch):
    monkeypatch.setenv("CARPETA_RESPALDOS", str(tmp_path))
    monkeypatch.setenv("HOTEL_RESPALDO_AUTO", "si")
    monkeypatch.setenv("HOTEL_DB_NOMBRE", "hotel_posada_riscal")
    return tmp_path


def _dump_falso(llamadas, error=None):
    def ejecutar(usuario, contrasena, archivo, solo_esquema=False):
        llamadas.append(archivo)
        if error:
            return error
        with open(archivo, 'w') as f:
            f.write("-- Dump completed on hoy\n")
        return None
    return ejecutar


class TestRespaldoAutomatico:
    def test_hace_uno_por_dia(self, carpeta, monkeypatch):
        from datetime import date
        llamadas = []
        monkeypatch.setattr(backup_db, "ejecutar_mysqldump", _dump_falso(llamadas))
        estado, archivo = backup_db.respaldo_automatico('admin', 'x', hoy=date(2026, 11, 21))
        assert estado == 'hecho'
        assert os.path.basename(archivo) == 'hotel_posada_riscal_auto_2026-11-21.sql'
        estado, _ = backup_db.respaldo_automatico('admin', 'x', hoy=date(2026, 11, 21))
        assert estado == 'ya_existia' and len(llamadas) == 1

    def test_conserva_solo_las_ultimas_copias_y_no_toca_otros(self, carpeta, monkeypatch):
        from datetime import date
        for dia in range(1, 6):
            (carpeta / f'hotel_posada_riscal_auto_2026-11-0{dia}.sql').write_text('x')
        (carpeta / 'hotel_posada_riscal_backup_2026-10-01_1200.sql').write_text('manual')
        (carpeta / 'notas.txt').write_text('otro')
        monkeypatch.setattr(backup_db, "ejecutar_mysqldump", _dump_falso([]))
        monkeypatch.setattr(backup_db, "_copias_configuradas", lambda: 3)
        backup_db.respaldo_automatico('admin', 'x', hoy=date(2026, 11, 21))
        quedan = sorted(p.name for p in carpeta.iterdir())
        assert quedan == [
            'hotel_posada_riscal_auto_2026-11-04.sql',
            'hotel_posada_riscal_auto_2026-11-05.sql',
            'hotel_posada_riscal_auto_2026-11-21.sql',
            'hotel_posada_riscal_backup_2026-10-01_1200.sql',
            'notas.txt',
        ]

    def test_error_no_deja_archivo_ni_borra_viejos(self, carpeta, monkeypatch):
        (carpeta / 'hotel_posada_riscal_auto_2026-11-01.sql').write_text('x')
        monkeypatch.setattr(backup_db, "ejecutar_mysqldump", _dump_falso([], error="Access denied"))
        monkeypatch.setattr(backup_db, "_copias_configuradas", lambda: 1)
        estado, detalle = backup_db.respaldo_automatico('admin', 'mal')
        assert (estado, detalle) == ('error', 'Access denied')
        assert [p.name for p in carpeta.iterdir()] == ['hotel_posada_riscal_auto_2026-11-01.sql']

    def test_se_puede_desactivar(self, carpeta, monkeypatch):
        monkeypatch.setenv("HOTEL_RESPALDO_AUTO", "no")
        llamadas = []
        monkeypatch.setattr(backup_db, "ejecutar_mysqldump", _dump_falso(llamadas))
        assert backup_db.respaldo_automatico('admin', 'x')[0] == 'desactivado' and not llamadas

    def test_borra_temporales_de_un_respaldo_interrumpido(self, carpeta, monkeypatch):
        (carpeta / 'hotel_posada_riscal_auto_2026-11-20.sql.tmp').write_text('a medias')
        monkeypatch.setattr(backup_db, "ejecutar_mysqldump", _dump_falso([]))
        backup_db.respaldo_automatico('admin', 'x')
        assert not list(carpeta.glob('*.tmp'))


class TestEjecutarMysqldump:
    def _run_falso(self, contenido, codigo=0, stderr=''):
        capturado = {}

        def run(cmd, **kwargs):
            capturado['cmd'], capturado['kwargs'] = cmd, kwargs
            destino = next(a.split('=', 1)[1] for a in cmd if a.startswith('--result-file='))
            if contenido is not None:
                with open(destino, 'w') as f:
                    f.write(contenido)
            return subprocess.CompletedProcess(cmd, codigo, '', stderr)
        return run, capturado

    def test_contrasena_por_entorno_y_sin_consola(self, tmp_path, monkeypatch):
        run, capturado = self._run_falso("CREATE TABLE x;\n-- Dump completed on 2026\n")
        monkeypatch.setattr(subprocess, "run", run)
        archivo = str(tmp_path / 'r.sql')
        assert backup_db.ejecutar_mysqldump('admin', 'secreta', archivo) is None
        assert os.path.exists(archivo) and not os.path.exists(archivo + '.tmp')
        assert not any('secreta' in a for a in capturado['cmd'])
        assert capturado['kwargs']['env']['MYSQL_PWD'] == 'secreta'
        assert capturado['kwargs']['stdin'] is subprocess.DEVNULL
        assert '--no-defaults' in capturado['cmd']
        if os.name == 'nt':
            assert capturado['kwargs']['creationflags'] == subprocess.CREATE_NO_WINDOW

    def test_respaldo_incompleto_se_descarta(self, tmp_path, monkeypatch):
        run, _ = self._run_falso("CREATE TABLE x;\n")  # sin "-- Dump completed"
        monkeypatch.setattr(subprocess, "run", run)
        archivo = str(tmp_path / 'r.sql')
        assert backup_db.ejecutar_mysqldump('admin', 'x', archivo) == "El respaldo quedó incompleto."
        assert list(tmp_path.iterdir()) == []

    def test_error_de_mysqldump_se_reporta(self, tmp_path, monkeypatch):
        run, _ = self._run_falso("parcial", codigo=2, stderr="Access denied for user 'admin'")
        monkeypatch.setattr(subprocess, "run", run)
        error = backup_db.ejecutar_mysqldump('admin', 'x', str(tmp_path / 'r.sql'))
        assert 'Access denied' in error and list(tmp_path.iterdir()) == []


# ── Esquema en el repositorio ───────────────────────────────────────────────

def test_esquema_sin_datos_y_completo():
    with open(os.path.join(RAIZ, 'base_datos', 'esquema.sql'), encoding='utf-8') as f:
        texto = f.read()
    assert not re.search(r'^INSERT', texto, re.M)
    tablas = set(re.findall(r'^CREATE TABLE `(\w+)`', texto, re.M))
    assert tablas == {'grupos', 'habitaciones', 'huespedes', 'registro_pagos', 'reportes_habitaciones',
                      'reservaciones', 'salidas', 'tipo_habitacion'}
    assert len(re.findall(r'TRIGGER `\w+`', texto)) == 5
    assert 'AUTO_INCREMENT=' not in texto
