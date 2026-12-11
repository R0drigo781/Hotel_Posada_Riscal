"""Piezas de interfaz que comparten varios módulos (calendarios y barra de
navegación), para que se vean y se comporten igual en toda la app."""
from PyQt5 import QtCore, QtWidgets

ESTILO_CALENDARIO = """
    QCalendarWidget { background-color: white; font: 10pt 'Roboto'; }
    QCalendarWidget QWidget#qt_calendar_navigationbar { background-color: white; }
    QCalendarWidget QToolButton { height: 40px; font-size: 12pt; background-color: white; color: black; font-weight: bold; border: none; }
    QCalendarWidget QAbstractItemView { selection-background-color: #1CB5E0; background-color: white; }
"""

_FLAGS_VENTANA = (QtCore.Qt.Window | QtCore.Qt.CustomizeWindowHint
                  | QtCore.Qt.WindowTitleHint | QtCore.Qt.WindowCloseButtonHint)


def crear_calendario(al_elegir=None, emergente=False, fecha=None):
    """QCalendarWidget con el estilo de la app (no lo muestra).

    emergente=True: se cierra solo al hacer clic fuera (Qt.Popup).
    Si no, es una ventanita "Calendario emergente" con botón de cerrar.
    """
    cal = QtWidgets.QCalendarWidget()
    cal.setStyleSheet(ESTILO_CALENDARIO)
    if emergente:
        cal.setWindowFlags(QtCore.Qt.Popup)
    else:
        cal.setWindowFlags(_FLAGS_VENTANA)
        cal.setWindowTitle('Calendario emergente')
    if fecha is not None:
        cal.setSelectedDate(fecha)
    if al_elegir is not None:
        cal.clicked.connect(al_elegir)
    return cal


def cerrar_calendario(cal):
    """Oculta y libera un calendario (None o uno ya destruido no es error)."""
    if cal is None:
        return
    try:
        cal.hide()
        cal.deleteLater()
    except RuntimeError:
        pass  # Qt ya lo había destruido


class CalendarioEmergenteMixin:
    """Un solo calendario abierto a la vez (self.calendar) para elegir fechas."""

    def _nuevo_calendario(self, al_elegir):
        cerrar_calendario(getattr(self, 'calendar', None))
        self.calendar = crear_calendario(al_elegir)
        self.calendar.show()

    def _cerrar_calendario(self):
        cal, self.calendar = getattr(self, 'calendar', None), None
        cerrar_calendario(cal)

    def _usar_fecha_elegida(self, aplicar, que):
        """Cierra el calendario y llama aplicar(fecha elegida). Un error se
        muestra en pantalla en vez de cerrar la app."""
        cal = getattr(self, 'calendar', None)
        if cal is None:
            return
        fecha = cal.selectedDate()
        self._cerrar_calendario()
        try:
            aplicar(fecha)
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, "Error", f"Error al seleccionar {que}: {e}")


class FiltroFechasMixin(CalendarioEmergenteMixin):
    """Rango de fechas para filtrar un historial.

    Necesita btn_fecha_inicial, btn_fecha_final, fecha_inic y fecha_fina
    ('' mientras no se elige).
    """

    def MostarCalendarioFechaI(self, event):
        self._nuevo_calendario(self.getFechaI)

    def MostarCalendarioFechaF(self, event):
        self._nuevo_calendario(self.getFechaF)

    def getFechaI(self):
        self._usar_fecha_elegida(self._aplicar_fecha_inicial, "fecha inicial")

    def getFechaF(self):
        self._usar_fecha_elegida(self._aplicar_fecha_final, "fecha final")

    def _aplicar_fecha_inicial(self, fecha):
        if self.fecha_fina == '' or fecha < self.fecha_fina:
            self.fecha_inic = fecha
            self.btn_fecha_inicial.setText(fecha.toString("dd/MM/yyyy"))
        else:
            QtWidgets.QMessageBox.critical(None, "Error", "Esta fecha no es válida")

    def _aplicar_fecha_final(self, fecha):
        if self.fecha_inic == '' or self.fecha_inic < fecha:
            self.fecha_fina = fecha
            self.btn_fecha_final.setText(fecha.toString("dd/MM/yyyy"))
        else:
            QtWidgets.QMessageBox.critical(None, "Error", "Esta fecha no es válida")

    def BorrarFechas(self, event):
        self.fecha_fina = ''
        self.fecha_inic = ''
        self.btn_fecha_final.setText('Fecha final')
        self.btn_fecha_inicial.setText('Fecha inicial')


def marcar_boton_activo(botones, activo):
    """Resalta con borde negro el botón de la barra de navegación de la página
    visible; los demás solo muestran el borde al pasar el ratón."""
    for boton in botones:
        nombre = boton.objectName()
        if boton is activo:
            boton.setStyleSheet(f"""
                QWidget#{nombre} {{
                    border-radius: 10px; background-color: white;
                    border: 3px solid black;
                }}
                QWidget#{nombre} QLabel {{ background-color: transparent; border: none; }}
            """)
        else:
            boton.setStyleSheet(f"""
                QWidget#{nombre} {{
                    border-radius: 10px; background-color: white;
                    border: 2px solid transparent;
                }}
                QWidget#{nombre}:hover {{ border: 3px solid black; }}
                QWidget#{nombre} QLabel {{ background-color: transparent; border: none; }}
            """)
