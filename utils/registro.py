"""Archivo de registro (log) del ejecutable.

El .exe no tiene consola: el launcher manda todo print() y los errores a
hotel_posada_riscal.log, junto al programa. Este flujo:
  - pone fecha y hora al inicio de cada línea;
  - cuando el archivo pasa de TAMANO_MAXIMO, lo renombra a .log.1 (el .1 pasa
    a .2, etc.) y empieza uno nuevo, conservando COPIAS archivos viejos. Así
    nunca crece sin límite.
"""
import datetime
import io
import os
import threading

TAMANO_MAXIMO = 2 * 1024 * 1024  # 2 MB
COPIAS = 3


class ArchivoRegistro(io.TextIOBase):
    """Se usa como sys.stdout / sys.stderr."""

    def __init__(self, ruta, tamano_maximo=TAMANO_MAXIMO, copias=COPIAS):
        super().__init__()
        self.ruta = ruta
        self.tamano_maximo = tamano_maximo
        self.copias = copias
        self._lock = threading.RLock()  # escriben varios hilos (Flask, respaldo)
        self._inicio_de_linea = True
        self._archivo = self._abrir()

    def _abrir(self):
        return open(self.ruta, "a", encoding="utf-8", errors="replace")

    @property
    def encoding(self):
        return "utf-8"

    def writable(self):
        return True

    def isatty(self):
        return False

    def write(self, texto):
        # Igual que un archivo de texto real: los bytes se rechazan. click (lo
        # usa Flask al arrancar) prueba con write(b"") si la salida es binaria;
        # si aquí se aceptara, le mandaría bytes y el servidor no arrancaría.
        if not isinstance(texto, str):
            raise TypeError(f"write() argument must be str, not {type(texto).__name__}")
        if not texto:
            return 0
        with self._lock:
            for parte in texto.splitlines(keepends=True):
                if self._inicio_de_linea:
                    self._archivo.write(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S "))
                self._archivo.write(parte)
                self._inicio_de_linea = parte.endswith(("\n", "\r"))
            self._archivo.flush()
            if self._inicio_de_linea and self._tamano() > self.tamano_maximo:
                self._rotar()
        return len(texto)

    def flush(self):
        with self._lock:
            self._archivo.flush()

    def _tamano(self):
        try:
            return os.fstat(self._archivo.fileno()).st_size
        except OSError:
            return 0

    def _rotar(self):
        """Renombra log -> log.1 -> log.2 ... Si Windows no deja (otro programa
        tiene abierto el archivo), se sigue escribiendo en el mismo."""
        self._archivo.close()
        try:
            for n in range(self.copias - 1, 0, -1):
                if os.path.exists(f"{self.ruta}.{n}"):
                    os.replace(f"{self.ruta}.{n}", f"{self.ruta}.{n + 1}")
            os.replace(self.ruta, f"{self.ruta}.1")
        except OSError:
            pass
        self._archivo = self._abrir()

    def close(self):
        if self.closed:
            return
        with self._lock:
            try:
                super().close()  # llama a flush() mientras el archivo sigue abierto
            finally:
                self._archivo.close()
