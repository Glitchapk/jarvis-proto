#!/usr/bin/env python3
"""
Build Script for Jarvis AI Agent Windows Executable
This script handles the complete build process using PyInstaller
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path
import json

# Build configuration
BUILD_CONFIG = {
    "app_name": "JarvisAI",
    "main_script": "jarvis_gui.py",
    "icon_file": "jarvis_icon.ico",
    "version": "2.0.0",
    "description": "Jarvis AI Agent - Real-time Assistant",
    "company": "Jarvis AI",
    "copyright": "Copyright © 2024 Jarvis AI",
    "console": False,  # No console window for GUI
    "onefile": True,   # Single executable file
    "clean": True      # Clean build directory
}

def check_dependencies():
    """Check if all required tools are available"""
    print("🔍 Checking build dependencies...")
    
    # Check PyInstaller
    try:
        import PyInstaller
        print(f"✅ PyInstaller: {PyInstaller.__version__}")
    except ImportError:
        print("❌ PyInstaller not found. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"])
        import PyInstaller
        print(f"✅ PyInstaller: {PyInstaller.__version__}")
    
    # Check other required packages
    required_packages = [
        "PyQt5", "speech_recognition", "pyttsx3", "requests", 
        "beautifulsoup4", "numpy", "Pillow"
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.lower().replace("-", "_"))
            print(f"✅ {package}: Available")
        except ImportError:
            missing.append(package)
            print(f"❌ {package}: Missing")
    
    if missing:
        print(f"\n📦 Installing missing packages: {', '.join(missing)}")
        subprocess.run([sys.executable, "-m", "pip", "install"] + missing)
    
    return True

def create_icon():
    """Create application icon if it doesn't exist"""
    icon_path = Path(BUILD_CONFIG["icon_file"])
    
    if icon_path.exists():
        print(f"✅ Icon found: {icon_path}")
        return str(icon_path)
    
    print("🎨 Creating default application icon...")
    
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Create a simple icon
        size = (256, 256)
        img = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Draw a circle background
        margin = 20
        draw.ellipse([margin, margin, size[0]-margin, size[1]-margin], 
                    fill=(0, 120, 212), outline=(0, 100, 180), width=4)
        
        # Draw "J" for Jarvis
        try:
            font = ImageFont.truetype("arial.ttf", 120)
        except:
            font = ImageFont.load_default()
        
        # Calculate text position
        bbox = draw.textbbox((0, 0), "J", font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (size[0] - text_width) // 2
        y = (size[1] - text_height) // 2 - 10
        
        draw.text((x, y), "J", fill="white", font=font)
        
        # Save as ICO
        img.save(icon_path, format='ICO')
        print(f"✅ Icon created: {icon_path}")
        return str(icon_path)
        
    except ImportError:
        print("⚠️  Pillow not available for icon creation, using default")
        return None
    except Exception as e:
        print(f"⚠️  Could not create icon: {e}")
        return None

def create_version_file():
    """Create version info file for the executable"""
    version_file = "version_info.txt"
    
    version_info = f"""
# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=({BUILD_CONFIG['version'].replace('.', ', ')}, 0),
    prodvers=({BUILD_CONFIG['version'].replace('.', ', ')}, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x4,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
        StringTable(
          u'040904B0',
          [
            StringStruct(u'CompanyName', u'{BUILD_CONFIG["company"]}'),
            StringStruct(u'FileDescription', u'{BUILD_CONFIG["description"]}'),
            StringStruct(u'FileVersion', u'{BUILD_CONFIG["version"]}.0'),
            StringStruct(u'InternalName', u'{BUILD_CONFIG["app_name"]}'),
            StringStruct(u'LegalCopyright', u'{BUILD_CONFIG["copyright"]}'),
            StringStruct(u'OriginalFilename', u'{BUILD_CONFIG["app_name"]}.exe'),
            StringStruct(u'ProductName', u'{BUILD_CONFIG["app_name"]}'),
            StringStruct(u'ProductVersion', u'{BUILD_CONFIG["version"]}.0')
          ]
        )
      ]
    ),
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
"""
    
    with open(version_file, 'w', encoding='utf-8') as f:
        f.write(version_info)
    
    print(f"✅ Version info created: {version_file}")
    return version_file

def create_spec_file():
    """Create PyInstaller spec file with advanced configuration"""
    spec_file = f"{BUILD_CONFIG['app_name']}.spec"
    icon_path = create_icon()
    version_file = create_version_file()
    
    # Hidden imports for packages that PyInstaller might miss
    hidden_imports = [
        'PyQt5.QtCore',
        'PyQt5.QtGui', 
        'PyQt5.QtWidgets',
        'speech_recognition',
        'pyttsx3',
        'pyttsx3.drivers',
        'pyttsx3.drivers.sapi5',
        'requests',
        'beautifulsoup4',
        'bs4',
        'numpy',
        'PIL',
        'PIL.Image',
        'face_recognition',
        'deepface',
        'tensorflow',
        'chromadb',
        'sentence_transformers',
        'fuzzywuzzy',
        'wikipedia',
        'googlesearch',
        'redis'
    ]
    
    # Data files to include
    datas = [
        ('config', 'config'),
        ('src', 'src'),
        ('*.md', '.'),
        ('requirements.txt', '.')
    ]
    
    spec_content = f"""# -*- mode: python ; coding: utf-8 -*-

import sys
from pathlib import Path

block_cipher = None

# Get the directory containing this spec file
spec_root = Path(SPECPATH)

a = Analysis(
    ['{BUILD_CONFIG["main_script"]}'],
    pathex=[str(spec_root)],
    binaries=[],
    datas={datas},
    hiddenimports={hidden_imports},
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=['matplotlib', 'tkinter', 'test', 'unittest', 'pydoc'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# Remove duplicate files and optimize
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='{BUILD_CONFIG["app_name"]}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console={str(BUILD_CONFIG["console"]).lower()},
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='{icon_path or ""}',
    version='{version_file}' if '{version_file}' else None,
)
"""
    
    with open(spec_file, 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print(f"✅ Spec file created: {spec_file}")
    return spec_file

def optimize_build():
    """Apply build optimizations"""
    print("⚡ Applying build optimizations...")
    
    # Create .pyinstaller directory for caching
    cache_dir = Path.home() / ".pyinstaller"
    cache_dir.mkdir(exist_ok=True)
    
    # Set environment variables for optimization
    os.environ["PYTHONOPTIMIZE"] = "2"  # Optimize bytecode
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"  # Don't create .pyc files
    
    print("✅ Build optimizations applied")

def clean_build():
    """Clean previous build artifacts"""
    if BUILD_CONFIG["clean"]:
        print("🧹 Cleaning previous build artifacts...")
        
        dirs_to_clean = ["build", "dist", "__pycache__"]
        files_to_clean = ["*.spec"]
        
        for dir_name in dirs_to_clean:
            if os.path.exists(dir_name):
                shutil.rmtree(dir_name)
                print(f"   Removed: {dir_name}/")
        
        for file_pattern in files_to_clean:
            import glob
            for file_path in glob.glob(file_pattern):
                os.remove(file_path)
                print(f"   Removed: {file_path}")
        
        print("✅ Build cleanup completed")

def build_executable():
    """Build the executable using PyInstaller"""
    print("🏗️  Building executable...")
    
    spec_file = create_spec_file()
    
    # Run PyInstaller
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",
        "--noconfirm",
        spec_file
    ]
    
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Build completed successfully!")
        return True
    else:
        print("❌ Build failed!")
        print("STDOUT:", result.stdout)
        print("STDERR:", result.stderr)
        return False

def post_build_tasks():
    """Perform post-build tasks"""
    print("📦 Performing post-build tasks...")
    
    exe_path = Path("dist") / f"{BUILD_CONFIG['app_name']}.exe"
    
    if exe_path.exists():
        # Get file size
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"✅ Executable created: {exe_path}")
        print(f"   Size: {size_mb:.1f} MB")
        
        # Create a simple installer batch file
        installer_content = f"""@echo off
echo Installing {BUILD_CONFIG["app_name"]}...

if not exist "%PROGRAMFILES%\\{BUILD_CONFIG["app_name"]}" mkdir "%PROGRAMFILES%\\{BUILD_CONFIG["app_name"]}"

copy "{BUILD_CONFIG["app_name"]}.exe" "%PROGRAMFILES%\\{BUILD_CONFIG["app_name"]}\\"

echo Creating desktop shortcut...
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\\Desktop\\{BUILD_CONFIG["app_name"]}.lnk'); $Shortcut.TargetPath = '%PROGRAMFILES%\\{BUILD_CONFIG["app_name"]}\\{BUILD_CONFIG["app_name"]}.exe'; $Shortcut.Save()"

echo Installation completed!
pause
"""
        
        installer_path = Path("dist") / "install.bat"
        with open(installer_path, 'w') as f:
            f.write(installer_content)
        
        print(f"✅ Installer created: {installer_path}")
        
        # Create README for distribution
        readme_content = f"""# {BUILD_CONFIG["app_name"]} - Standalone Distribution

## Installation
1. Run install.bat as Administrator to install to Program Files
2. Or simply run {BUILD_CONFIG["app_name"]}.exe directly

## System Requirements
- Windows 10 or later
- Microphone and speakers for voice interaction
- Internet connection for web search features

## Features
- Real-time voice recognition and processing
- Modern GUI interface with voice visualization
- Web search and Wikipedia integration
- Extensible plugin system
- Performance monitoring

## Version: {BUILD_CONFIG["version"]}
Built on: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

For support and updates, visit: https://github.com/jarvis-ai-agent
"""
        
        readme_path = Path("dist") / "README.txt"
        with open(readme_path, 'w') as f:
            f.write(readme_content)
        
        print(f"✅ Distribution README created: {readme_path}")
        
        return True
    else:
        print("❌ Executable not found!")
        return False

def main():
    """Main build process"""
    print("🤖 Jarvis AI Agent - Executable Builder")
    print("=" * 50)
    
    try:
        # Check dependencies
        if not check_dependencies():
            print("❌ Dependency check failed")
            return 1
        
        # Clean previous builds
        clean_build()
        
        # Apply optimizations
        optimize_build()
        
        # Build executable
        if not build_executable():
            print("❌ Build process failed")
            return 1
        
        # Post-build tasks
        if not post_build_tasks():
            print("❌ Post-build tasks failed")
            return 1
        
        print("\n🎉 Build completed successfully!")
        print(f"📁 Output directory: {Path('dist').absolute()}")
        print(f"🚀 Executable: dist/{BUILD_CONFIG['app_name']}.exe")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n⏹️  Build cancelled by user")
        return 1
    except Exception as e:
        print(f"\n❌ Build failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())