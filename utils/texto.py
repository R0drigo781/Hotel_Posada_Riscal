"""Ajuste de texto para las celdas de las tablas."""
import textwrap


def ajustar_texto(texto, ancho=15, cortar_palabras=True):
    """Reparte `texto` en renglones de hasta `ancho` caracteres para que quepa
    en la celda.

    - None se muestra vacío (antes aparecía la palabra "None" en la tabla).
    - Con espacios se corta entre palabras; con cortar_palabras=True también
      se parten las palabras más largas que el ancho.
    - Sin espacios se corta cada `ancho` caracteres.
    """
    s = "" if texto is None else str(texto)
    if len(s) <= ancho:
        return s
    if any(ch.isspace() for ch in s):
        return textwrap.fill(s, width=ancho, break_long_words=cortar_palabras, break_on_hyphens=False)
    return "\n".join(s[i:i + ancho] for i in range(0, len(s), ancho))
