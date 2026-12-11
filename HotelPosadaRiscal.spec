# -*- mode: python ; coding: utf-8 -*-
#
# Genera una carpeta (onedir) con HotelPosadaRiscal.exe + dependencias ya
# descomprimidas, para Windows 10/11. Arranca mucho mas rapido que onefile
# porque no tiene que extraerse a una carpeta temporal en cada ejecucion.
# Construir con:  pyinstaller HotelPosadaRiscal.spec --clean
#
# Distribucion: copiar/comprimir TODA la carpeta dist/HotelPosadaRiscal/,
# no solo el .exe. El usuario sigue dando doble clic al mismo .exe de siempre.
#
# Notas:
#  - El servidor Flask corre embebido (ver launcher.py), no como subproceso,
#    asi que no hace falta empaquetar server.py por separado.
#  - "Ficha de entrada" NO se incluye aqui: es una carpeta de salida que la
#    app genera junto al .exe en tiempo de ejecucion (get_writable_path).
#  - Requiere MySQL Server instalado y corriendo en la maquina destino;
#    eso no se empaqueta dentro del exe.

datas = [
    ('Images', 'Images'),
    ('Registro.docx', '.'),
]

hiddenimports = [
    'mysql.connector.locales.eng',
    # mysql-connector carga los métodos de autenticación de forma dinámica y
    # PyInstaller no los detecta. Sin ellos, un usuario que use
    # mysql_native_password (o un usuario mal escrito) da
    # "Authentication plugin ... is not supported" en vez de un error claro.
    'mysql.connector.plugins.caching_sha2_password',
    'mysql.connector.plugins.mysql_native_password',
    'mysql.connector.plugins.sha256_password',
    'mysql.connector.plugins.mysql_clear_password',
    'matplotlib.backends.backend_qt5agg',
]

a = Analysis(
    ['launcher.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # La app usa PyQt5. Si en la PC también hay PyQt6/PySide instalados,
    # PyInstaller se detiene por "multiple Qt bindings"; por eso se excluyen.
    # IPython/Jupyter/Tkinter no los usa la app; matplotlib los arrastra si
    # están instalados en la PC y solo agregan peso al ejecutable.
    excludes=['pruebas', 'PyQt6', 'PySide6', 'PySide2',
              'IPython', 'ipykernel', 'jupyter_client', 'jupyter_core', 'nbformat',
              'jedi', 'parso', 'prompt_toolkit', 'tornado', 'zmq', 'jsonschema',
              'tkinter', 'pygame'],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='HotelPosadaRiscal',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='Images/Hotel.ico',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='HotelPosadaRiscal',
)
