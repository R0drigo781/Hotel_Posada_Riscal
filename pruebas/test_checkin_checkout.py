"""Pruebas de las piezas del check-in y check-out de main_window que no
necesitan servidor: ficha Word, cambio, desglose del cobro y resúmenes."""
from types import SimpleNamespace

import pytest

import ui.main_window as mw

DATOS = {"success": True, "nombre": "Ana López", "fechaEntrada": "2026-12-01", "fechaSalida": "2026-12-04",
         "noHabitacion": 5, "montoCobro": 2551.5, "matricula": "ABC-123", "no_adultos": 2, "costo_hab": 850.5,
         "no_noches": 3, "no_ninios": 1, "telefono": "7551234567", "toallas": 2, "email": "ana@correo.mx",
         "NombreGrupo": "Boda García", "Observaciones": "Llega tarde", "montoPago": 2551.5}


class TestFichaWord:
    def test_campos_de_la_plantilla(self):
        ficha = mw.datos_ficha_word(DATOS)
        assert ficha["fecha_entrada"] == "01-12-2026" and ficha["fecha_salida"] == "04-12-2026"
        assert ficha["nombre_huesped"] == "Ana López" and ficha["matricula_carro"] == "ABC-123"
        assert ficha["tarifa_noche"] == 850.5 and ficha["cantidad_noches"] == 3
        assert set(ficha) == {"no_habitacion", "nombre_huesped", "grupo", "no_adultos", "no_ninios", "email",
                              "telefono", "matricula_carro", "fecha_entrada", "fecha_salida", "tarifa_noche",
                              "cantidad_noches", "observaciones"}

    def test_nombre_de_archivo_seguro(self):
        # Los caracteres que Windows no permite se vuelven espacios (y se juntan).
        assert mw.nombre_archivo_seguro('Ana: "La/Jefa"?') == "Ana La Jefa"
        assert mw.nombre_archivo_seguro('...') == "sin nombre"


class TestCambio:
    def test_sin_pago_de_mas_no_pregunta(self, monkeypatch):
        preguntas = []
        monkeypatch.setattr(mw.QtWidgets.QMessageBox, "exec_", lambda self: preguntas.append(1))
        datos = dict(DATOS, montoPago=1000)
        assert mw.main_window._preguntar_cambio(None, datos) == (False, 0)
        assert preguntas == [] and datos["montoPago"] == 1000

    def test_resumen_con_cambio_regresado(self):
        html = mw.main_window._resumen_checkin_html(dict(DATOS, montoPago=2551.5), 3000, True, 0)
        assert "<td><b>Monto de pago:</b></td><td>$3000</td>" in html
        assert "<td><b>Cambio regresado:</b></td><td>$448.5</td>" in html
        assert "<td><b>Cambio pendiente:</b></td><td>$0</td>" in html

    def test_resumen_con_cambio_pendiente(self):
        html = mw.main_window._resumen_checkin_html(dict(DATOS, montoPago=3000), 3000, False, 448.5)
        assert "<td><b>Cambio regresado:</b></td><td>$0</td>" in html
        assert "<td><b>Cambio pendiente:</b></td><td>$448.5</td>" in html


class TestCobroCheckout:
    def _confirmar(self, respuesta=True):
        textos = []
        falso = SimpleNamespace(_confirmar=lambda texto: (textos.append(texto), respuesta)[1])
        return falso, textos

    def test_nada_que_cobrar_no_pregunta(self):
        falso, textos = self._confirmar()
        assert mw.main_window._confirmar_cobro_checkout(falso, 0.0, 0.0, 0, 0.0, 0.0) is True
        assert textos == []

    def test_desglose_completo(self):
        falso, textos = self._confirmar()
        assert mw.main_window._confirmar_cobro_checkout(falso, 150.0, 1000.0, 2, 200.0, 1350.0) is True
        assert textos == ["El huésped debe pagar:\n\n"
                          "Saldo pendiente de la estancia: $150.00\n"
                          "Días extra (2): $1,000.00\n"
                          "Artículos no devueltos: $200.00\n\n"
                          "Total a cobrar: $1,350.00\n\n¿Desea continuar con el Check-out?"]

    def test_cancelar_detiene_la_salida(self):
        falso, _ = self._confirmar(respuesta=False)
        assert mw.main_window._confirmar_cobro_checkout(falso, 0.0, 0.0, 0, 200.0, 200.0) is False

    @pytest.mark.parametrize("costo_total, fila", [(1500.0, "$1,500.00"), (None, None)])
    def test_resumen(self, costo_total, fila):
        html = mw.main_window._resumen_checkout_html(5, 2, 1, 2, 1, 100.0, 0.0, costo_total, 100.0)
        assert "<td><b>Cobrado al salir:</b></td><td>$100.00</td>" in html
        assert ("Costo total de la estancia" in html) == (fila is not None)
        if fila:
            assert fila in html
