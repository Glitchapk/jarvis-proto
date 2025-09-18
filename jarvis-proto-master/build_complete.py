#!/usr/bin/env python3
"""
Complete Build Script for Jarvis AI Agent Windows Executable
Uses PyInstaller with comprehensive configuration and error handling
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path
from pyinstaller_hooks import (
    get_pyinstaller_args, create_spec_file, 
    check_optional_dependencies, optimize_for_size
)

def create_icon():
    """Create a professional application icon"""
    icon_file = "jarvis_icon.ico"
    
    if Path(icon_file).exists():
        print(f"✅ Icon already exists: {icon_file}")
        return icon_file
    
    print("🎨 Creating professional icon...")
    
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Create multiple sizes for a proper ICO file
        sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
        images = []
        
        for size in sizes:
            # Create image with transparent background
            img = Image.new('RGBA', size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # Calculate dimensions
            width, height = size
            margin = width // 8
            
            # Draw circular background
            circle_coords = [margin, margin, width - margin, height - margin]
            draw.ellipse(circle_coords, fill=(0, 120, 212, 255), outline=(255, 255, 255, 128), width=2)
            
            # Draw "J" for Jarvis
            font_size = width // 3
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
            
            # Center the text
            text = "J"
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            x = (width - text_width) // 2
            y = (height - text_height) // 2 - font_size // 10
            
            draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)
            images.append(img)
        
        # Save as multi-resolution ICO
        images[0].save(icon_file, format='ICO', append_images=images[1:])
        print(f"✅ Professional icon created: {icon_file}")
        return icon_file
        
    except ImportError:
        print("⚠️  Pillow not available - creating simple icon...")
        # Create a simple placeholder icon
        try:
            img = Image.new('RGBA', (32, 32), (0, 120, 212, 255))
            img.save(icon_file, format='ICO')
            return icon_file
        except:
            print("⚠️  Cannot create icon - continuing without it")
            return None
    except Exception as e:
        print(f"⚠️  Error creating icon: {e}")
        return None

def install_dependencies():
    """Install required build dependencies"""
    print("📦 Checking build dependencies...")
    
    required = ["pyinstaller", "pillow"]
    missing = []
    
    for package in required:
        try:
            if package == "pyinstaller":
                import PyInstaller
                print(f"✅ PyInstaller: {PyInstaller.__version__}")
            elif package == "pillow":
                from PIL import Image
                print(f"✅ Pillow: Available")
        except ImportError:
            missing.append(package)
            print(f"❌ {package}: Missing")
    
    if missing:
        print(f"Installing missing packages: {', '.join(missing)}")
        result = subprocess.run([
            sys.executable, "-m", "pip", "install"
        ] + missing, capture_output=True, text=True)
        
        if result.returncode != 0:
            print("❌ Failed to install dependencies")
            print(result.stderr)
            return False
        else:
            print("✅ Dependencies installed successfully")
    
    return True

def prepare_build_environment():
    """Prepare the build environment"""
    print("🔧 Preparing build environment...")
    
    # Clean previous builds
    for dir_name in ["build", "dist", "__pycache__"]:
        if Path(dir_name).exists():
            shutil.rmtree(dir_name)
            print(f"   Cleaned: {dir_name}/")
    
    # Remove old spec files
    for spec_file in Path(".").glob("*.spec"):
        spec_file.unlink()
        print(f"   Removed: {spec_file}")
    
    # Set optimization environment variables
    optimize_for_size()
    
    print("✅ Build environment prepared")

def build_with_pyinstaller(use_spec_file=True):
    """Build the executable using PyInstaller"""
    print("🏗️  Building executable...")
    
    # Create icon
    icon_path = create_icon()
    
    if use_spec_file:
        # Create and use spec file for more control
        spec_file = create_spec_file("JarvisAI", "jarvis_gui.py", icon_path)
        print(f"✅ Created spec file: {spec_file}")
        
        cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", spec_file]
    else:
        # Use command line arguments
        args = get_pyinstaller_args("JarvisAI", icon_path)
        cmd = [sys.executable, "-m", "PyInstaller"] + args + ["jarvis_gui.py"]
    
    print(f"Running: {' '.join(cmd[:5])}... ({len(cmd)} total args)")
    
    # Run PyInstaller
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Build completed successfully!")
        return True
    else:
        print("❌ Build failed!")
        print("STDOUT:", result.stdout[-1000:])  # Last 1000 chars
        print("STDERR:", result.stderr[-1000:])  # Last 1000 chars
        return False

def validate_executable():
    """Validate the built executable"""
    print("🔍 Validating executable...")
    
    exe_path = Path("dist/JarvisAI.exe")
    
    if not exe_path.exists():
        print("❌ Executable not found!")
        return False
    
    # Get file info
    size_mb = exe_path.stat().st_size / (1024 * 1024)
    print(f"✅ Executable created: {exe_path}")
    print(f"   Size: {size_mb:.1f} MB")
    
    # Try to get version info (Windows only)
    try:
        import win32api
        info = win32api.GetFileVersionInfo(str(exe_path), "\\")
        version = f"{info['FileVersionMS'] >> 16}.{info['FileVersionMS'] & 0xFFFF}.{info['FileVersionLS'] >> 16}.{info['FileVersionLS'] & 0xFFFF}"
        print(f"   Version: {version}")
    except ImportError:
        print("   Version info: Not available (win32api not installed)")
    except Exception as e:
        print(f"   Version info: Error reading ({e})")
    
    return True

def create_distribution_package():
    """Create a complete distribution package"""
    print("📦 Creating distribution package...")
    
    dist_dir = Path("dist")
    
    # Create launcher script
    launcher_content = '''@echo off
title Jarvis AI Agent
echo.
echo 🤖 Starting Jarvis AI Agent...
echo.
echo First time setup:
echo - Allow microphone access when prompted
echo - Allow speaker access when prompted  
echo - Allow network access for web search features
echo.
echo Press any key to continue...
pause >nul

JarvisAI.exe

if errorlevel 1 (
    echo.
    echo ❌ Error occurred. Check that:
    echo - You have a microphone and speakers
    echo - Windows permissions are granted
    echo - No antivirus is blocking the app
    echo.
    pause
)
'''
    
    launcher_path = dist_dir / "Start_JarvisAI.bat"
    with open(launcher_path, 'w') as f:
        f.write(launcher_content)
    print(f"✅ Launcher created: {launcher_path}")
    
    # Create installer script
    installer_content = '''@echo off
echo 🤖 Jarvis AI Agent Installer
echo.

set INSTALL_DIR=%PROGRAMFILES%\\JarvisAI

echo Creating installation directory...
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

echo Copying files...
copy "JarvisAI.exe" "%INSTALL_DIR%\\"
copy "Start_JarvisAI.bat" "%INSTALL_DIR%\\"

echo Creating desktop shortcut...
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\\Desktop\\Jarvis AI.lnk'); $Shortcut.TargetPath = '%INSTALL_DIR%\\Start_JarvisAI.bat'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.IconLocation = '%INSTALL_DIR%\\JarvisAI.exe'; $Shortcut.Description = 'Jarvis AI Agent - Real-time Assistant'; $Shortcut.Save()"

echo Creating start menu entry...
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\Jarvis AI.lnk'); $Shortcut.TargetPath = '%INSTALL_DIR%\\Start_JarvisAI.bat'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.IconLocation = '%INSTALL_DIR%\\JarvisAI.exe'; $Shortcut.Description = 'Jarvis AI Agent - Real-time Assistant'; $Shortcut.Save()"

echo.
echo ✅ Installation completed!
echo.
echo You can now:
echo - Double-click the desktop shortcut
echo - Find "Jarvis AI" in your Start Menu
echo - Run from: %INSTALL_DIR%\\Start_JarvisAI.bat
echo.
pause
'''
    
    installer_path = dist_dir / "Install_JarvisAI.bat"
    with open(installer_path, 'w') as f:
        f.write(installer_content)
    print(f"✅ Installer created: {installer_path}")
    
    # Create uninstaller
    uninstaller_content = '''@echo off
echo 🤖 Jarvis AI Agent Uninstaller
echo.

set INSTALL_DIR=%PROGRAMFILES%\\JarvisAI

echo Removing shortcuts...
if exist "%USERPROFILE%\\Desktop\\Jarvis AI.lnk" del "%USERPROFILE%\\Desktop\\Jarvis AI.lnk"
if exist "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\Jarvis AI.lnk" del "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\Jarvis AI.lnk"

echo Removing installation directory...
if exist "%INSTALL_DIR%" rmdir /s /q "%INSTALL_DIR%"

echo.
echo ✅ Uninstallation completed!
pause
'''
    
    uninstaller_path = dist_dir / "Uninstall_JarvisAI.bat"
    with open(uninstaller_path, 'w') as f:
        f.write(uninstaller_content)
    print(f"✅ Uninstaller created: {uninstaller_path}")
    
    # Create README
    readme_content = '''# Jarvis AI Agent - Standalone Distribution

## 🚀 Quick Start
1. Double-click "Start_JarvisAI.bat" to run directly
2. Or run "Install_JarvisAI.bat" as Administrator for system-wide installation

## 📋 System Requirements
- Windows 10 or later (64-bit recommended)
- Microphone for voice interaction
- Speakers or headphones for audio output
- Internet connection for web search features
- ~200MB free disk space

## ✨ Features
- Real-time voice recognition and processing
- Modern GUI interface with voice visualization
- Web search and Wikipedia integration
- Extensible plugin system
- Performance monitoring and system status
- Dark theme with professional styling

## 🎯 Usage
1. Launch the application
2. Click "Start Listening" to enable voice mode
3. Say "Jarvis" followed by your command
4. Or type messages in the text input field
5. Access settings via the Settings button

## 🔧 Troubleshooting
- If microphone doesn't work: Check Windows privacy settings
- If voice recognition fails: Ensure you have an internet connection
- If app won't start: Right-click and "Run as Administrator"
- For support: Check the console output for error messages

## 📦 Files Included
- JarvisAI.exe - Main application
- Start_JarvisAI.bat - Easy launcher with setup prompts
- Install_JarvisAI.bat - System-wide installer
- Uninstall_JarvisAI.bat - Complete removal tool

## 🏗️ Version Information
Built with PyInstaller for Windows
No Python installation required!

For updates and source code:
https://github.com/jarvis-ai-agent
'''
    
    readme_path = dist_dir / "README.txt"
    with open(readme_path, 'w') as f:
        f.write(readme_content)
    print(f"✅ README created: {readme_path}")
    
    print("✅ Distribution package completed")

def main():
    """Main build process"""
    print("🤖 Jarvis AI Agent - Complete Executable Builder")
    print("=" * 55)
    
    # Check if we're in the right directory
    if not Path("jarvis_gui.py").exists():
        print("❌ jarvis_gui.py not found!")
        print("   Please run this script from the jarvis-ai-agent directory")
        return 1
    
    try:
        # Install dependencies
        if not install_dependencies():
            return 1
        
        # Check optional dependencies
        available, unavailable = check_optional_dependencies()
        print(f"📊 Optional ML libraries: {len(available)} available, {len(unavailable)} unavailable")
        
        # Prepare build environment
        prepare_build_environment()
        
        # Build executable
        if not build_with_pyinstaller():
            return 1
        
        # Validate the executable
        if not validate_executable():
            return 1
        
        # Create distribution package
        create_distribution_package()
        
        print("\n" + "=" * 55)
        print("🎉 BUILD COMPLETED SUCCESSFULLY!")
        print("=" * 55)
        print("📁 Output directory: dist/")
        print("📋 Files created:")
        print("   🚀 JarvisAI.exe - Main executable")
        print("   🎯 Start_JarvisAI.bat - Easy launcher")
        print("   📦 Install_JarvisAI.bat - System installer")
        print("   🗑️  Uninstall_JarvisAI.bat - Removal tool")
        print("   📖 README.txt - Instructions")
        print("\n💡 To test: Run 'dist\\Start_JarvisAI.bat'")
        print("📦 To distribute: Zip the entire 'dist' folder")
        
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