# Hotel Posada Riscal: sistema de recepción

Aplicación de escritorio para la recepción de un hotel: check-in, check-out, abonos, reservaciones,
reportes de habitaciones y análisis de ocupación e ingresos.

**Python · PyQt5 · Flask · MySQL · pytest · PyInstaller**

![Ingresos por mes](docs/capturas/analisis.png)

| Reservaciones | Estado del hotel | Registro de huéspedes |
|---|---|---|
| ![Reservaciones](docs/capturas/reservaciones.png) | ![Estado del hotel](docs/capturas/estado_hotel.png) | ![Registro](docs/capturas/registro.png) |

*Todos los huéspedes, tarifas e ingresos de las capturas son inventados.*

## Qué hace

- **Entradas:** registra huéspedes y grupos, consulta disponibilidad y genera la ficha de entrada en Word.
- **Salidas:** calcula el cobro final con días de retraso, artículos no devueltos y saldo pendiente.
- **Reportes:** muestra el estado de cada habitación y guarda observaciones.
- **Modificar:** cambia o borra reservaciones y registra abonos.
- **Análisis:** grafica ocupación, ingresos, habitaciones más rentadas y temporadas.

## Decisiones técnicas

- **Los cobros se calculan en el servidor.** Si el monto de la pantalla no coincide con la tarifa vigente, el
  check-in se rechaza y no se guarda nada.
- **Dos check-ins simultáneos no pueden ocupar el mismo cuarto.** La habitación se bloquea con
  `SELECT … FOR UPDATE` antes de buscar choques de fechas.
- **No se borran cobros por accidente.** Una reservación con check-out o abonos no se puede eliminar.
- **SQL siempre parametrizado.** Los nombres de tabla y columna solo salen de listas permitidas.
- **Descargas en segundo plano.** Las consultas pesadas corren en hilos y las tablas se llenan en el hilo principal.
- **Respaldo diario automático** con `mysqldump`, que descarta archivos incompletos y conserva 30 copias.

## Arquitectura

```mermaid
flowchart LR
    A["Interfaz (PyQt5)"] -->|HTTP en 127.0.0.1| B["API (Flask, 40 rutas)"]
    B -->|SQL| C[("MySQL<br/>8 tablas, 11 vistas, 5 triggers")]
```

La interfaz y la API corren en el mismo programa, que se distribuye como ejecutable de Windows.

| Ruta | Contenido |
|---|---|
| `launcher.py` | Punto de entrada: arranca la API y abre la ventana |
| `server.py` | Crea la API y registra las rutas |
| `servidor/` | Conexiones, validaciones y consultas que comparten las rutas |
| `servidor/rutas/` | Rutas de la API por sección: entradas, salidas, reportes, modificaciones, análisis y general |
| `ui/`, `dialogos/`, `hilos/` | Pantallas, ventanas emergentes y tareas en segundo plano |
| `utils/` | Configuración, respaldos, fechas, conexión y log |
| `base_datos/esquema.sql` | Estructura de la base, sin datos |
| `pruebas/` | Pruebas automatizadas |

## Instalación

Se necesita Windows, Python 3.13 y MySQL 8.0.

1. Instala las dependencias desde la carpeta del proyecto:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Crea la base de datos desde el **Símbolo del sistema (cmd)**, porque PowerShell no acepta `<`:

   ```bat
   mysql --no-defaults -u root -p -e "CREATE DATABASE hotel_posada_riscal"
   mysql --no-defaults -u root -p hotel_posada_riscal < base_datos\esquema.sql
   ```

3. Entra a MySQL con `mysql --no-defaults -u root -p hotel_posada_riscal`, crea el usuario con el que se inicia
   sesión y carga algunas habitaciones:

   ```sql
   CREATE USER 'admin'@'localhost' IDENTIFIED BY 'escribe-una-contraseña';
   GRANT ALL PRIVILEGES ON hotel_posada_riscal.* TO 'admin'@'localhost';

   -- tipo, costo por noche, descripción, máximo de huéspedes
   INSERT INTO tipo_habitacion VALUES ('Sencilla', 700, '', 2), ('Doble', 1100, '', 4);
   -- número, tipo, disponible
   INSERT INTO habitaciones VALUES (1, 'Sencilla', 1), (2, 'Doble', 1);
   ```

4. Abre la aplicación. La primera vez crea `config.ini`, donde se configuran la conexión y los respaldos:

   ```powershell
   python launcher.py
   ```

Para generar el ejecutable en `dist/HotelPosadaRiscal/`:

```powershell
pip install -r requirements-dev.txt
python -m PyInstaller HotelPosadaRiscal.spec --clean --noconfirm
```

## Pruebas

Más de 400 pruebas con pytest: unitarias, de interfaz (pytest-qt), de la API con una base simulada y de
integración con MySQL.

```powershell
pip install -r requirements-dev.txt
$env:QT_QPA_PLATFORM = "offscreen"
python -m pytest pruebas -m "not servidor"
```

Ese comando no necesita MySQL. Las pruebas marcadas como `servidor` usan una base aparte, que se crea a partir
de la instalada y solo copia el catálogo de habitaciones. Para correr todas, con la aplicación cerrada:

```powershell
python -m pruebas.base_pruebas
$env:HOTEL_TEST_PASS = Read-Host
```

`Read-Host` espera a que escribas la contraseña del usuario `admin` de MySQL. Después:

```powershell
python -m pytest pruebas -rs
```
Autor: Rodrigo Montes De la cruz