# formateador_datos.py
from utils.fechas import para_mostrar


def formatear_fecha(fecha_str):
    """'Thu, 10 Apr 2025 00:00:00 GMT' (o '2025-04-10') -> '10/04/2025'.
    Vacío -> ''; si no se reconoce, se devuelve tal cual."""
    return para_mostrar(fecha_str)

def formatear_monto(monto):
    """'1500.5' -> '$1,500.50'. Vacío -> '$0.00'. Un valor que no es número se
    muestra tal cual: antes salía como $0.00 y escondía el problema."""
    if monto is None or monto == "":
        return "$0.00"
    try:
        return f"${float(monto):,.2f}"
    except (TypeError, ValueError):
        return str(monto)

def formatear_reservaciones(lista_cruda):
    resultado = []
    for r in lista_cruda:
        resultado.append({
            "Id_reservacion": r.get("Id_reservacion"),
            "Num_habitacion": r.get("Num_habitacion"),
            "Responsable": r.get("Responsable", "").title(),
            "Tipo_habitacion": r.get("Tipo_habitacion"),
            "Nombre_grupo": r.get("Nombre_grupo", ""),
            "Fecha_entrada": formatear_fecha(r.get("Fecha_entrada")),
            "Fecha_salida": formatear_fecha(r.get("Fecha_salida")),
            "Costo_total": formatear_monto(r.get("Costo_total")),
            "Observaciones": r.get("Observaciones", "")
        })
    return resultado
