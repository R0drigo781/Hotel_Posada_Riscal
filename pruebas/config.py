"""Configuración centralizada para las pruebas.

Las pruebas marcadas `servidor` usan SIEMPRE la base de pruebas (BASE_PRUEBAS),
nunca la real. Se crea con:  python -m pruebas.base_pruebas
"""
import os

SERVER_URL = "http://127.0.0.1:5000"  # no "localhost": en Windows tarda ~2 s más
BASE_REAL = "hotel_posada_riscal"
BASE_PRUEBAS = os.environ.get("HOTEL_TEST_DB", "hotel_posada_riscal_pruebas")
TEST_USER = os.environ.get("HOTEL_TEST_USER", "admin")
# Sin valor por defecto: ninguna contraseña va en el código. Si no está
# definida, las pruebas con servidor se omiten.
TEST_PASS = os.environ.get("HOTEL_TEST_PASS", "")
WAIT_MS = 1000  # ms de espera para respuestas del servidor
