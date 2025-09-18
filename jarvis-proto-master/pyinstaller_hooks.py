#!/usr/bin/env python3
"""
PyInstaller Hooks and Configuration for Jarvis AI Agent
This module contains helper functions for building the executable
"""
import os
import sys
from pathlib import Path

# Hidden imports that PyInstaller might miss
HIDDEN_IMPORTS = [
    # PyQt5 core modules
    'PyQt5.QtCore',
    'PyQt5.QtGui', 
    'PyQt5.QtWidgets',
    'PyQt5.sip',
    
    # Speech and audio
    'speech_recognition',
    'pyttsx3',
    'pyttsx3.drivers',
    'pyttsx3.drivers.sapi5',
    'pyaudio',
    
    # Web and networking
    'requests',
    'urllib3',
    'certifi',
    'beautifulsoup4',
    'bs4',
    'googlesearch',
    'wikipedia',
    
    # Scientific computing
    'numpy',
    'numpy.core',
    'numpy.core._methods',
    'numpy.lib.format',
    
    # Image processing
    'PIL',
    'PIL.Image',
    'PIL.ImageDraw',
    'PIL.ImageFont',
    
    # Optional ML libraries (if available)
    'tensorflow',
    'face_recognition',
    'deepface',
    'sentence_transformers',
    'chromadb',
    'fuzzywuzzy',
    'redis',
    
    # System libraries
    'win32api',
    'win32con',
    'win32gui',
    'psutil',
    'threading',
    'multiprocessing',
    'queue',
    'json',
    'datetime',
    'time',
    'logging',
    'configparser'
]

# Data files to include in the bundle
DATA_FILES = [
    # Configuration files
    ('config/config.py', 'config/'),
    ('config/', 'config/'),
    
    # Source code modules
    ('src/', 'src/'),
    
    # Documentation
    ('README.md', '.'),
    ('WARP.md', '.'),
    ('GUI_README.md', '.'),
    
    # Requirements
    ('requirements.txt', '.'),
]

# Files to exclude from the bundle
EXCLUDES = [
    'matplotlib',
    'scipy',
    'pandas',
    'sklearn',
    'jupyter',
    'notebook',
    'IPython',
    'tkinter',
    'test',
    'tests',
    'unittest',
    'pydoc',
    'doctest',
    'xmlrpc',
    'http.server',
    'socketserver',
    'email'
]

def get_pyinstaller_args(app_name="JarvisAI", icon_path=None):
    """Generate PyInstaller command line arguments"""
    args = [
        f"--name={app_name}",
        "--onefile",
        "--windowed",
        "--noconfirm", 
        "--clean",
        "--optimize=2"
    ]
    
    # Add icon if provided
    if icon_path and Path(icon_path).exists():
        args.extend(["--icon", icon_path])
    
    # Add hidden imports
    for module in HIDDEN_IMPORTS:
        args.extend(["--hidden-import", module])
    
    # Add data files
    for src, dst in DATA_FILES:
        if Path(src).exists():
            args.extend(["--add-data", f"{src};{dst}"])
    
    # Exclude modules
    for module in EXCLUDES:
        args.extend(["--exclude-module", module])
    
    return args

def create_spec_file(app_name="JarvisAI", main_script="jarvis_gui.py", icon_path=None):
    """Create a .spec file for PyInstaller"""
    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['{main_script}'],
    pathex=['.'],
    binaries=[],
    datas={DATA_FILES},
    hiddenimports={HIDDEN_IMPORTS},
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes={EXCLUDES},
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
    name='{app_name}',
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
    icon='{icon_path or ""}',
)
'''
    
    spec_file = f"{app_name}.spec"
    with open(spec_file, 'w') as f:
        f.write(spec_content)
    
    return spec_file

def check_optional_dependencies():
    """Check which optional dependencies are available"""
    available = []
    unavailable = []
    
    optional_deps = [
        'tensorflow', 'face_recognition', 'deepface', 
        'sentence_transformers', 'chromadb', 'redis'
    ]
    
    for dep in optional_deps:
        try:
            __import__(dep)
            available.append(dep)
        except ImportError:
            unavailable.append(dep)
    
    return available, unavailable

def optimize_for_size():
    """Set environment variables to optimize executable size"""
    os.environ["PYTHONOPTIMIZE"] = "2"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    print("✅ Size optimizations enabled")

if __name__ == "__main__":
    print("PyInstaller configuration for Jarvis AI Agent")
    print(f"Hidden imports: {len(HIDDEN_IMPORTS)} modules")
    print(f"Data files: {len(DATA_FILES)} entries")
    print(f"Excludes: {len(EXCLUDES)} modules")
    
    available, unavailable = check_optional_dependencies()
    print(f"Optional dependencies available: {len(available)}")
    print(f"Optional dependencies unavailable: {len(unavailable)}")