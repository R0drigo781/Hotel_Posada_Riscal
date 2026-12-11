import requests
from utils.utils import API_URL
import numpy as np
import matplotlib.cm as cm
import matplotlib.ticker as ticker
from matplotlib.patches import Patch
from concurrent.futures import ThreadPoolExecutor, as_completed
from PyQt5.QtCore import QThread, QTimer, pyqtSignal
from utils.hilos_qt import mantener_vivo


MESES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun',
         'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']

_ENDPOINTS = {
    'ocupacion':    'ocupacion_por_mes',
    'ingresos':     'ingresos_por_mes',
    'habitaciones': 'habitaciones_mas_rentadas',
    'temporadas':   'temporadas',
}


class _PrecargadorWorker(QThread):
    """Fetches all 4 chart datasets in parallel; emits dict with results."""
    datos_listos = pyqtSignal(dict)

    def __init__(self, username, password):
        super().__init__()
        self._username = username
        self._password = password

    def run(self):
        params = {'username': self._username, 'password': self._password}
        results = {}

        def fetch_one(key, endpoint):
            try:
                r = requests.get(
                    f'{API_URL}/api/analisis/{endpoint}',
                    params=params, timeout=15
                )
                d = r.json()
                return key, (d['data'] if d.get('success') else None)
            except Exception as e:
                print(f'[Precarga] Error {endpoint}: {e}')
                return key, None

        with ThreadPoolExecutor(max_workers=4) as ex:
            futures = [ex.submit(fetch_one, k, ep) for k, ep in _ENDPOINTS.items()]
            for f in as_completed(futures):
                key, data = f.result()
                results[key] = data

        self.datos_listos.emit(results)


class AnalisisLogicaMixin:

    def set_credentials(self, username, password):
        self.username = username
        self.password = password

    def _get_params(self):
        return {'username': self.username, 'password': self.password}

    def _fetch(self, endpoint):
        try:
            r = requests.get(
                f'{API_URL}/api/analisis/{endpoint}',
                params=self._get_params(), timeout=15
            )
            d = r.json()
            return d['data'] if d.get('success') else None
        except Exception as e:
            print(f'[Analisis] Error en {endpoint}: {e}')
            return None

    # ── parallel preload ──────────────────────────────────────────────────────

    def _iniciar_precarga(self):
        """Launch background thread that fetches all 4 datasets in parallel."""
        self._worker = _PrecargadorWorker(self.username, self.password)
        self._worker.datos_listos.connect(self._on_datos_precargados)
        mantener_vivo(self._worker).start()

    def _on_datos_precargados(self, datos):
        """Called on main thread when all fetches complete; defers rendering so
        the Qt layout settles first and canvases have their real pixel sizes."""
        QTimer.singleShot(0, lambda: self._renderizar_precarga(datos))

    def _renderizar_precarga(self, datos):
        render_map = {
            'ocupacion':  (self._render_ocupacion,  self.canvas_ocupacion),
            'ingresos':   (self._render_ingresos,   self.canvas_ingresos),
            'temporadas': (self._render_temporadas, self.canvas_temporadas),
        }
        for key, (render_fn, canvas) in render_map.items():
            data = datos.get(key)
            if data is not None:
                render_fn(data)
                self._graficas_cargadas.add(key)
            else:
                self._sin_datos(canvas)

        hab_data = datos.get('habitaciones')
        if hab_data is not None:
            self._datos_habitaciones = hab_data
            self._graficas_cargadas.add('habitaciones')
        else:
            self._sin_datos(self.canvas_habitaciones)

    # ── individual loaders (used by "Actualizar" buttons) ─────────────────────

    def _cargar_ocupacion(self):
        self._render_ocupacion(self._fetch('ocupacion_por_mes'))

    def _cargar_ingresos(self):
        self._render_ingresos(self._fetch('ingresos_por_mes'))

    # ── year-filter helpers ───────────────────────────────────────────────────

    def _get_años_filtro(self, combo1, combo2):
        """Returns set of years to display based on the two combo selections."""
        try:
            año1 = int(combo1.currentText())
        except (ValueError, AttributeError):
            return set()
        try:
            txt2 = combo2.currentText().strip()
            año2 = int(txt2) if txt2 else año1
        except ValueError:
            año2 = año1
        return set(range(min(año1, año2), max(año1, año2) + 1))

    def _on_combo_ocup_changed(self):
        """Validates end year >= start year then redraws ocupacion chart."""
        try:
            año1 = int(self.combo_año1_ocup.currentText())
            txt2 = self.combo_año2_ocup.currentText().strip()
            if txt2 and int(txt2) < año1:
                self._mostrar_aviso_año()
                self.combo_año2_ocup.blockSignals(True)
                self.combo_año2_ocup.setCurrentIndex(0)
                self.combo_año2_ocup.blockSignals(False)
        except (ValueError, AttributeError):
            pass
        self._dibujar_ocupacion()

    def _on_combo_ing_changed(self):
        """Validates end year >= start year then redraws ingresos chart."""
        try:
            año1 = int(self.combo_año1_ing.currentText())
            txt2 = self.combo_año2_ing.currentText().strip()
            if txt2 and int(txt2) < año1:
                self._mostrar_aviso_año()
                self.combo_año2_ing.blockSignals(True)
                self.combo_año2_ing.setCurrentIndex(0)
                self.combo_año2_ing.blockSignals(False)
        except (ValueError, AttributeError):
            pass
        self._dibujar_ingresos()

    def _mostrar_aviso_año(self):
        from PyQt5.QtWidgets import QMessageBox
        msg = QMessageBox()           # No parent — avoids inheriting parent stylesheet
        msg.setIcon(QMessageBox.Warning)
        msg.setWindowTitle("Validación")
        msg.setText("El año final no puede ser menor al año inicial.")
        msg.setStyleSheet("QMessageBox { background-color: white; } "
                          "QLabel { background-color: white; color: #222; }")
        msg.exec_()

    def _cargar_habitaciones(self):
        self._render_habitaciones(self._fetch('habitaciones_mas_rentadas'))

    def _cargar_temporadas(self):
        self._render_temporadas(self._fetch('temporadas'))

    # ── helpers ───────────────────────────────────────────────────────────────

    def _sin_datos(self, canvas):
        fig = canvas.figure
        fig.clear()
        ax = fig.add_subplot(111)
        ax.text(0.5, 0.5,
                'Sin datos disponibles\nVerifique la conexión y presione Actualizar',
                ha='center', va='center', transform=ax.transAxes,
                fontsize=12, color='#888888', multialignment='center')
        ax.axis('off')
        fig.patch.set_facecolor('white')
        canvas.draw()

    def _estilo_ax(self, ax):
        ax.set_facecolor('#f8f9fa')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(axis='y', alpha=0.3, linestyle='--')

    # ── renderers (pure draw — no network calls) ──────────────────────────────

    def _render_ocupacion(self, data):
        self._datos_ocupacion = data
        if data:
            años = sorted(set(r['anio'] for r in data))
            self._poblar_combos_años(self.combo_año1_ocup, self.combo_año2_ocup, años)
        self._dibujar_ocupacion()

    def _dibujar_ocupacion(self):
        data = self._datos_ocupacion
        fig = self.canvas_ocupacion.figure
        fig.clear()
        dpi = fig.get_dpi()
        w, h = self.canvas_ocupacion.width(), self.canvas_ocupacion.height()
        if w > 100 and h > 100:
            fig.set_size_inches(w / dpi, h / dpi)
        if not data:
            self._sin_datos(self.canvas_ocupacion)
            return

        años_sel = self._get_años_filtro(self.combo_año1_ocup, self.combo_año2_ocup)
        if not años_sel:
            self._sin_datos(self.canvas_ocupacion)
            return

        totales = [
            sum(int(r['total_reservaciones'])
                for r in data if r['mes'] == m and r['anio'] in años_sel)
            for m in range(1, 13)
        ]

        colores = cm.viridis(np.linspace(0.3, 0.9, 12))
        ax = fig.add_subplot(111)
        bars = ax.bar(MESES, totales, color=colores, edgecolor='white', linewidth=0.5)

        max_v = max(totales) if any(totales) else 1
        for bar, v in zip(bars, totales):
            if v > 0:
                ax.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + max_v * 0.02,
                        str(v), ha='center', va='bottom', fontsize=11, fontweight='bold')

        año1, año2 = min(años_sel), max(años_sel)
        años_str = str(año1) if año1 == año2 else f'{año1} – {año2}'
        ax.set_title(f'Ocupación por Mes  ({años_str})', fontsize=14, fontweight='bold', pad=15)
        ax.set_xlabel('Mes', fontsize=11)
        ax.set_ylabel('Número de Reservaciones', fontsize=11)
        self._estilo_ax(ax)
        fig.patch.set_facecolor('white')
        fig.tight_layout()
        self.canvas_ocupacion.draw()

    def _render_ingresos(self, data):
        self._datos_ingresos = data
        if data:
            años = sorted(set(r['anio'] for r in data))
            self._poblar_combos_años(self.combo_año1_ing, self.combo_año2_ing, años)
        self._dibujar_ingresos()

    def _dibujar_ingresos(self):
        data = self._datos_ingresos
        fig = self.canvas_ingresos.figure
        fig.clear()
        dpi = fig.get_dpi()
        w, h = self.canvas_ingresos.width(), self.canvas_ingresos.height()
        if w > 100 and h > 100:
            fig.set_size_inches(w / dpi, h / dpi)
        if not data:
            self._sin_datos(self.canvas_ingresos)
            return

        años_sel = self._get_años_filtro(self.combo_año1_ing, self.combo_año2_ing)
        if not años_sel:
            self._sin_datos(self.canvas_ingresos)
            return

        totales = [
            sum(float(r['ingresos_totales'] or 0)
                for r in data if r['mes'] == m and r['anio'] in años_sel)
            for m in range(1, 13)
        ]

        x = list(range(12))
        ax = fig.add_subplot(111)
        ax.fill_between(x, totales, alpha=0.15, color='#2EC4B6')
        ax.plot(x, totales, color='#2EC4B6', linewidth=2.5, marker='o', markersize=6)

        max_v = max(totales) if any(totales) else 1
        for i, v in enumerate(totales):
            if v > 0:
                ax.annotate(f'${v:,.0f}', (i, v),
                            textcoords='offset points', xytext=(0, 8),
                            ha='center', fontsize=11, fontweight='bold')

        ax.set_xticks(x)
        ax.set_xticklabels(MESES, fontsize=9)
        año1, año2 = min(años_sel), max(años_sel)
        años_str = str(año1) if año1 == año2 else f'{año1} – {año2}'
        ax.set_title(f'Ingresos por Mes  ({años_str})', fontsize=14, fontweight='bold', pad=15)
        ax.set_xlabel('Mes', fontsize=11)
        ax.set_ylabel('Ingresos (MXN)', fontsize=11)
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f'${v:,.0f}'))
        self._estilo_ax(ax)
        fig.patch.set_facecolor('white')
        fig.tight_layout()
        self.canvas_ingresos.draw()

    def _render_habitaciones(self, data):
        self._datos_habitaciones = data   # cache for toggle re-render
        self._dibujar_habitaciones()

    def _set_hab_sort(self, key, direction):
        self._hab_sort_key = key
        self._hab_sort_dir = direction
        self._actualizar_estilos_sort()
        if self._datos_habitaciones:
            self._dibujar_habitaciones()

    def _actualizar_estilos_sort(self):
        key = getattr(self, '_hab_sort_key', 'valor')
        d   = getattr(self, '_hab_sort_dir',  'desc')
        _a = ("QComboBox { background-color: rgb(50,100,180); color: white; "
              "border-radius: 5px; font: bold 8pt 'Roboto'; "
              "padding: 3px 10px; border: none; min-width: 150px; }"
              "QComboBox::drop-down { border: none; width: 0; }"
              "QComboBox QAbstractItemView { background: white; color: #333; "
              "selection-background-color: rgb(50,100,180); selection-color: white; border: 1px solid #aaa; }")
        _i = ("QComboBox { background-color: white; color: rgb(50,100,180); "
              "border-radius: 5px; font: bold 8pt 'Roboto'; "
              "padding: 3px 10px; border: 2px solid rgb(50,100,180); min-width: 150px; }"
              "QComboBox::drop-down { border: none; width: 0; }"
              "QComboBox QAbstractItemView { background: white; color: #333; "
              "selection-background-color: rgb(50,100,180); selection-color: white; border: 1px solid #aaa; }")
        # Sync the active combo's index to match current direction (without re-triggering signal)
        active_combo = self.combo_sort_num if key == 'num' else self.combo_sort_val
        active_combo.blockSignals(True)
        active_combo.setCurrentIndex(0 if d == 'asc' else 1)
        active_combo.blockSignals(False)
        self.combo_sort_num.setStyleSheet(_a if key == 'num'   else _i)
        self.combo_sort_val.setStyleSheet(_a if key == 'valor' else _i)

    def _dibujar_habitaciones(self):
        data = list(self._datos_habitaciones) if self._datos_habitaciones else []
        fig = self.canvas_habitaciones.figure
        fig.clear()
        if not data:
            self._sin_datos(self.canvas_habitaciones)
            return

        modo     = getattr(self, '_hab_modo',      'rentas')
        sort_key = getattr(self, '_hab_sort_key',  'valor')
        sort_dir = getattr(self, '_hab_sort_dir',  'desc')
        # barh dibuja el primer elemento de la lista abajo y el último arriba,
        # por lo que el orden de la lista debe ser inverso al orden visual deseado.
        reverse  = (sort_dir == 'asc')

        if sort_key == 'num':
            data.sort(key=lambda r: int(r['Num_habitacion']), reverse=reverse)
        elif modo == 'rentas':
            data.sort(key=lambda r: int(r['total_rentas']), reverse=reverse)
        else:
            data.sort(key=lambda r: float(r['ingresos_generados'] or 0), reverse=reverse)

        n = len(data)
        fig_h = max(6.0, n * 0.38 + 1.5)
        try:
            vp_w = self.scroll_habitaciones.viewport().width()
            fig_w = max(8.0, vp_w / 100) if vp_w > 100 else 10.0
        except Exception:
            fig_w = 10.0

        dpi = int(fig.get_dpi())
        fig.set_size_inches(fig_w, fig_h)
        self.canvas_habitaciones.resize(int(fig_w * dpi), int(fig_h * dpi))

        etiquetas = [f"Hab {r['Num_habitacion']}  ({r['Tipo_habitacion']})" for r in data]
        ax = fig.add_subplot(111)

        if modo == 'rentas':
            valores = [int(r['total_rentas']) for r in data]
            colores = cm.Blues(np.linspace(0.4, 0.85, n))
            bars = ax.barh(etiquetas, valores, color=colores)
            max_v = max(valores) if valores else 1
            for bar, v in zip(bars, valores):
                ax.text(bar.get_width() + max_v * 0.01,
                        bar.get_y() + bar.get_height() / 2,
                        str(v), va='center', fontsize=11)
            ax.set_xlabel('Total de Rentas', fontsize=11)
            ax.set_title(f'Habitaciones — Veces Rentadas  ({n} hab.)',
                         fontsize=13, fontweight='bold', pad=12)
        else:
            valores = [float(r['ingresos_generados'] or 0) for r in data]
            colores = cm.Greens(np.linspace(0.4, 0.85, n))
            bars = ax.barh(etiquetas, valores, color=colores)
            max_v = max(valores) if valores else 1
            for bar, v in zip(bars, valores):
                ax.text(bar.get_width() + max_v * 0.01,
                        bar.get_y() + bar.get_height() / 2,
                        f'${v:,.0f}', va='center', fontsize=11)
            ax.set_xlabel('Total (MXN)', fontsize=11)
            ax.xaxis.set_major_formatter(
                ticker.FuncFormatter(lambda v, _: f'${v:,.0f}'))
            ax.set_title(f'Habitaciones — Ingresos Generados  ({n} hab.)',
                         fontsize=13, fontweight='bold', pad=12)

        ax.set_facecolor('#f8f9fa')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        fig.patch.set_facecolor('white')
        fig.tight_layout()
        self.canvas_habitaciones.draw()

    def _toggle_hab_modo(self, modo):
        self._hab_modo = modo
        self._actualizar_estilo_toggle()
        if self._datos_habitaciones:
            self._dibujar_habitaciones()

    def _actualizar_estilo_toggle(self):
        modo = getattr(self, '_hab_modo', 'rentas')
        _activo = ("background-color: rgb(50,120,100); color: white; "
                   "border-radius: 6px; font: bold 9pt 'Roboto'; "
                   "padding: 4px 14px; border: 2px solid rgb(40,100,80);")
        _inactivo = ("background-color: white; color: rgb(50,120,100); "
                     "border-radius: 6px; font: bold 9pt 'Roboto'; "
                     "padding: 4px 14px; border: 2px solid rgb(50,120,100);")
        self.btn_hab_rentas.setStyleSheet(
            _activo if modo == 'rentas' else _inactivo)
        self.btn_hab_ingresos.setStyleSheet(
            _activo if modo == 'ingresos' else _inactivo)

    def _render_temporadas(self, data):
        self._datos_temporadas = data
        self._dibujar_temporadas()

    def _dibujar_temporadas(self):
        data = self._datos_temporadas
        fig = self.canvas_temporadas.figure
        fig.clear()
        dpi = fig.get_dpi()
        w, h = self.canvas_temporadas.width(), self.canvas_temporadas.height()
        if w > 100 and h > 100:
            fig.set_size_inches(w / dpi, h / dpi)
        if not data:
            self._sin_datos(self.canvas_temporadas)
            return

        meses_dict = {r['mes']: r for r in data}
        totales = [int(meses_dict.get(m, {}).get('total_reservaciones', 0))
                   for m in range(1, 13)]
        max_val = max(totales) if any(totales) else 1
        colores = [
            '#E74C3C' if v >= max_val * 0.7 else
            '#F39C12' if v >= max_val * 0.4 else
            '#2ECC71'
            for v in totales
        ]

        ax = fig.add_subplot(111)
        bars = ax.bar(MESES, totales, color=colores, edgecolor='white', linewidth=0.5)

        for bar, v in zip(bars, totales):
            if v > 0:
                ax.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + max_val * 0.02,
                        str(v), ha='center', va='bottom', fontsize=11, fontweight='bold')

        leyenda = [
            Patch(color='#E74C3C', label='Temporada Alta  (top 70%)'),
            Patch(color='#F39C12', label='Temporada Media (top 40%)'),
            Patch(color='#2ECC71', label='Temporada Baja'),
        ]
        ax.legend(handles=leyenda, loc='upper right', fontsize=9)

        ax.set_title('Temporadas por Mes (Histórico acumulado)', fontsize=14, fontweight='bold', pad=15)
        ax.set_xlabel('Mes', fontsize=11)
        ax.set_ylabel('Total de Reservaciones', fontsize=11)
        self._estilo_ax(ax)

        fig.patch.set_facecolor('white')
        fig.tight_layout()
        self.canvas_temporadas.draw()
