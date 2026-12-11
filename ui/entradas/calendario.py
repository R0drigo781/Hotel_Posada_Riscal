from PyQt5 import QtWidgets

from ui.comun import FiltroFechasMixin


class EntradasCalendarioMixin(FiltroFechasMixin):
    """Fechas de entrada y salida del registro. Los filtros del historial
    (fecha inicial/final, Borrar fechas) vienen de FiltroFechasMixin."""

    def MostarCalendarioFechaEntrada(self, event):
        self._nuevo_calendario(self.getFechaEntrada)

    def getFechaEntrada(self):
        self._usar_fecha_elegida(self._aplicar_fecha_entrada, "fecha de entrada")

    def _aplicar_fecha_entrada(self, fecha):
        if self.fechaSalida and fecha >= self.fechaSalida:
            QtWidgets.QMessageBox.critical(None, "Error", "La fecha de entrada debe ser menor que la de salida")
            return
        self.fechaEntrada = fecha
        self.btn_fecha_entrada.setText(fecha.toString("dd/MM/yyyy"))
        self._recalcular_noches_y_cobro()

    def MostarCalendarioFechaSalida(self, event):
        self._nuevo_calendario(self.getFechaSalida)

    def getFechaSalida(self):
        self._usar_fecha_elegida(self._aplicar_fecha_salida, "fecha de salida")

    def _aplicar_fecha_salida(self, fecha):
        if self.fechaEntrada and fecha <= self.fechaEntrada:
            QtWidgets.QMessageBox.critical(None, "Error", "La fecha de salida debe ser mayor que la de entrada")
            return
        self.fechaSalida = fecha
        self.btn_fecha_salida.setText(fecha.toString("dd/MM/yyyy"))
        self._recalcular_noches_y_cobro()

    def _recalcular_noches_y_cobro(self):
        """Con entrada y salida elegidas, actualiza las noches y el cobro."""
        if not (self.fechaEntrada and self.fechaSalida and self.fechaEntrada < self.fechaSalida):
            return
        noches = self.fechaEntrada.daysTo(self.fechaSalida)
        self.num_noches.setValue(noches)
        self.btn_fecha_entrada.setText(self.fechaEntrada.toString("dd/MM/yyyy"))
        self.btn_fecha_salida.setText(self.fechaSalida.toString("dd/MM/yyyy"))
        if self.no_habita.value() != 0:
            self.ObtenerCostoHabDisponible()
        if self.monto_cobro != 0:
            self.monto_cobro = self.costo_hab * noches
            self.line_cobro.setText(f"${str(self.monto_cobro)}")
