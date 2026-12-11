from utils import conexion as requests
from utils.utils import API_URL
from utils.hilos_qt import en_segundo_plano
from utils.fechas import para_mostrar
from utils.texto import ajustar_texto
from PyQt5 import QtWidgets


class EntradasTablasMixin:

    def _wrap_text(self, texto, ancho=15):
        return ajustar_texto(texto, ancho)

    def ActualizarTablaGrupos(self):
        response = requests.get(f"{API_URL}/api/GruposReg")
        data = response.json()
        if data.get('success'):
            self._grupos_todos = data.get('result', [])
            for attr in ('LineEdit_BuscarNombreGrupo', 'LineEdit_BuscarResponsable'):
                w = getattr(self, attr, None)
                if w:
                    w.blockSignals(True)
                    w.clear()
                    w.blockSignals(False)
            self._mostrar_grupos(self._grupos_todos)
        else:
            QtWidgets.QMessageBox.critical(None, "Error", "Algo ocurrio con la sesion :/")

    def _mostrar_grupos(self, grupos):
        self.tabla_grupos.setRowCount(0)
        self.tabla_grupos.setRowCount(max(50, len(grupos)))
        for row, grupo in enumerate(grupos):
            self.tabla_grupos.setItem(row, 0, QtWidgets.QTableWidgetItem(str(row + 1)))
            self.tabla_grupos.setItem(row, 1, QtWidgets.QTableWidgetItem(grupo['Nombre_grupo']))
            self.tabla_grupos.setItem(row, 2, QtWidgets.QTableWidgetItem(grupo['Responsable']))

    def _filtrar_grupos(self):
        if not hasattr(self, '_grupos_todos'):
            return
        t_nombre = getattr(self, 'LineEdit_BuscarNombreGrupo', None)
        t_resp   = getattr(self, 'LineEdit_BuscarResponsable', None)
        nombre = t_nombre.text().strip().lower() if t_nombre else ''
        resp   = t_resp.text().strip().lower()   if t_resp   else ''
        filtrados = [
            g for g in self._grupos_todos
            if nombre in g.get('Nombre_grupo', '').lower()
            and resp   in g.get('Responsable',  '').lower()
        ]
        self._mostrar_grupos(filtrados)

    def LlenarTablaHistorialRegistro(self, consulta, success):
        if success:
            if not consulta:
                self.tabla_historial_registro.setRowCount(0)
                self.tabla_historial_registro.setRowCount(50)
                QtWidgets.QMessageBox.information(None, "Sin resultados", "No hay resultados para el rango seleccionado.")
                return
            # Antes la tabla se dejaba fija en 50 filas y los resultados de más
            # se perdían sin aviso.
            self.tabla_historial_registro.setRowCount(0)
            self.tabla_historial_registro.setRowCount(max(50, len(consulta)))
            for row, registro in enumerate(consulta):
                id_val = registro.get('Id_reservacion', 'N/A')
                self.tabla_historial_registro.setItem(row, 0, QtWidgets.QTableWidgetItem(self._wrap_text(id_val)))
                self.tabla_historial_registro.setItem(row, 1, QtWidgets.QTableWidgetItem(self._wrap_text(registro['Num_habitacion'])))
                self.tabla_historial_registro.setItem(row, 2, QtWidgets.QTableWidgetItem(self._wrap_text(registro['Responsable'], ancho=30)))
                grupo_val = registro.get('Nombre_grupo') or ''
                self.tabla_historial_registro.setItem(row, 3, QtWidgets.QTableWidgetItem(self._wrap_text(grupo_val, ancho=30)))
                self.tabla_historial_registro.setItem(row, 4, QtWidgets.QTableWidgetItem(self._wrap_text(registro['Tipo_habitacion'])))
                self.tabla_historial_registro.setItem(row, 5, QtWidgets.QTableWidgetItem(self._wrap_text(registro['Costo_total'])))
                self.tabla_historial_registro.setItem(row, 6, QtWidgets.QTableWidgetItem(self._wrap_text(registro['Deposito'])))

                self.tabla_historial_registro.setItem(row, 7, QtWidgets.QTableWidgetItem(para_mostrar(registro['Fecha_entrada'])))
                self.tabla_historial_registro.setItem(row, 8, QtWidgets.QTableWidgetItem(para_mostrar(registro.get('Fecha_salida'))))

            self.tabla_historial_registro.resizeRowsToContents()

    def LlenarTablaHabitaciones(self, resConsulta, success):
        if success:
            resConsulta = resConsulta or []
            self.tabla_habitaciones_disponi.setRowCount(0)
            self.tabla_habitaciones_disponi.setRowCount(max(50, len(resConsulta)))
            for row, habitacion in enumerate(resConsulta):
                self.tabla_habitaciones_disponi.setItem(row, 0, QtWidgets.QTableWidgetItem(str(habitacion['num_habitacion'])))
                self.tabla_habitaciones_disponi.setItem(row, 1, QtWidgets.QTableWidgetItem(habitacion['tipo_habitacion']))
                self.tabla_habitaciones_disponi.setItem(row, 2, QtWidgets.QTableWidgetItem(str(habitacion['costo_noche'])))
        else:
            QtWidgets.QMessageBox.critical(None, "Error", "Algo ocurrio con la sesion :/")

    def ActualizarTablasMenuEntradas(self):
        self.actualizar_tabla_habitaciones_disp()

    def actualizar_tabla_habitaciones_disp(self):
        self._mostrar_habitaciones_disp(self._descargar_habitaciones_disp())

    def actualizar_tabla_habitaciones_disp_en_segundo_plano(self):
        # La descarga va en segundo plano y la tabla se llena en el hilo
        # principal (Qt no permite tocar la interfaz desde otro hilo).
        en_segundo_plano(self._descargar_habitaciones_disp, self._mostrar_habitaciones_disp)

    def _descargar_habitaciones_disp(self):
        return requests.post(f"{API_URL}/api/HabitDisponibles", json={'no_habitacion': ""}).json()

    def _mostrar_habitaciones_disp(self, data):
        if isinstance(data, Exception):
            data = {'success': False}
        self.LlenarTablaHabitaciones(resConsulta=data.get('result'), success=data.get('success'))

    def actualizar_tabla_historial_registro(self, fecha_inicio=None, fecha_fin=None):
        if fecha_inicio and fecha_fin:
            params = {'fecha_inicio': fecha_inicio, 'fecha_fin': fecha_fin}
            response = requests.get(f"{API_URL}/api/HistorialReg", params=params)
        else:
            response = requests.get(f"{API_URL}/api/HistorialReg")
        data = response.json()
        if data['success']:
            self.LlenarTablaHistorialRegistro(consulta=data.get('result'), success=True)
            self.tabla_historial_registro.resizeRowsToContents()
