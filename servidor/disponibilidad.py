"""Choques de fechas y bloqueo de habitaciones (check-in y modificar reservación)."""



# Consulta de traslape estandar de hotel: dos rangos [entrada, salida) se cruzan
# solo si Fecha_entrada < mi_salida Y mi_entrada < Fecha_salida. Si mi salida
# coincide con la entrada de otra reservacion (o viceversa) NO hay conflicto.
CONSULTA_TRASLAPE = """
    SELECT Id_reservacion, Fecha_entrada, Fecha_salida FROM reservaciones
    WHERE Fecha_entrada < %s AND %s < Fecha_salida
      AND Num_habitacion = %s
      AND Id_reservacion NOT IN (SELECT Id_reservacion FROM salidas WHERE Id_reservacion IS NOT NULL)
"""


def bloquear_habitacion(cursor, num_habitacion):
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
