# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['jarvis_gui.py'],
    pathex=['.'],
    binaries=[],
    datas=[('config/config.py', 'config/'), ('config/', 'config/'), ('src/', 'src/'), ('README.md', '.'), ('WARP.md', '.'), ('GUI_README.md', '.'), ('requirements.txt', '.')],
    hiddenimports=['PyQt5.QtCore', 'PyQt5.QtGui', 'PyQt5.QtWidgets', 'PyQt5.sip', 'speech_recognition', 'pyttsx3', 'pyttsx3.drivers', 'pyttsx3.drivers.sapi5', 'pyaudio', 'requests', 'urllib3', 'certifi', 'beautifulsoup4', 'bs4', 'googlesearch', 'wikipedia', 'numpy', 'numpy.core', 'numpy.core._methods', 'numpy.lib.format', 'PIL', 'PIL.Image', 'PIL.ImageDraw', 'PIL.ImageFont', 'tensorflow', 'face_recognition', 'deepface', 'sentence_transformers', 'chromadb', 'fuzzywuzzy', 'redis', 'win32api', 'win32con', 'win32gui', 'psutil', 'threading', 'multiprocessing', 'queue', 'json', 'datetime', 'time', 'logging', 'configparser'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'scipy', 'pandas', 'sklearn', 'jupyter', 'notebook', 'IPython', 'tkinter', 'test', 'tests', 'unittest', 'pydoc', 'doctest', 'xmlrpc', 'http.server', 'socketserver', 'email'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='JarvisAI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='jarvis_icon.ico',
)
