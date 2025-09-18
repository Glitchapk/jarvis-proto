#!/usr/bin/env python3
"""
Simple Build Script for Jarvis AI Agent Windows Executable
Focused on core functionality with minimal dependencies
"""
import os
import sys
import subprocess
from pathlib import Path

def install_pyinstaller():
    """Install PyInstaller if not available"""
    try:
        import PyInstaller
        print(f"✅ PyInstaller already installed: {PyInstaller.__version__}")
        return True
    except ImportError:
        print("📦 Installing PyInstaller...")
        result = subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ PyInstaller installed successfully")
            return True
        else:
            print("❌ Failed to install PyInstaller")
            print(result.stderr)
            return False

def create_simple_icon():
    """Create a basic ICO file using available tools"""
    icon_file = "jarvis_icon.ico"
    
    if Path(icon_file).exists():
        print(f"✅ Icon already exists: {icon_file}")
        return icon_file
    
    print("🎨 Creating simple icon...")
    
    # Try to use Pillow if available
    try:
        from PIL import Image, ImageDraw
        
        # Create a simple 32x32 icon
        size = (32, 32)
        img = Image.new('RGBA', size, (0, 120, 212, 255))  # Blue background
        draw = ImageDraw.Draw(img)
        
        # Draw a simple "J" shape
        draw.rectangle([8, 6, 24, 10], fill=(255, 255, 255))  # Top horizontal
        draw.rectangle([20, 10, 24, 26], fill=(255, 255, 255))  # Vertical
        draw.rectangle([8, 22, 20, 26], fill=(255, 255, 255))  # Bottom horizontal
        
        img.save(icon_file, format='ICO')
        print(f"✅ Simple icon created: {icon_file}")
        return icon_file
        
    except ImportError:
        print("⚠️  Pillow not available - continuing without custom icon")
        return None
    except Exception as e:
        print(f"⚠️  Could not create icon: {e}")
        return None

def build_executable():
    """Build the executable with essential settings"""
    print("🏗️  Building Jarvis AI executable...")
    
    # Clean previous builds
    import shutil
    for dir_name in ["build", "dist"]:
        if Path(dir_name).exists():
            shutil.rmtree(dir_name)
            print(f"   Cleaned: {dir_name}/")
    
    # Create icon
    icon_file = create_simple_icon()
    
    # Build command
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=JarvisAI",
        "--onefile",
        "--windowed",  # No console window
        "--noconfirm",
        "--clean"
    ]
    
    # Add icon if available
    if icon_file:
        cmd.extend(["--icon", icon_file])
    
    # Add the main script
    cmd.append("jarvis_gui.py")
    
    print(f"Running: {' '.join(cmd)}")
    
    # Run the build
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Build completed successfully!")
        
        # Check output
        exe_path = Path("dist/JarvisAI.exe")
        if exe_path.exists():
            size_mb = exe_path.stat().st_size / (1024 * 1024)
            print(f"✅ Executable created: {exe_path}")
            print(f"   Size: {size_mb:.1f} MB")
            
            # Create simple launcher script
            launcher_content = '''@echo off
echo Starting Jarvis AI Agent...
echo.
echo If this is the first time running, please allow:
echo - Microphone access
echo - Speaker access
echo - Network access for web search
echo.
JarvisAI.exe
pause
'''
            
            launcher_path = Path("dist/Start_JarvisAI.bat")
            with open(launcher_path, 'w') as f:
                f.write(launcher_content)
            
            print(f"✅ Launcher created: {launcher_path}")
            return True
        else:
            print("❌ Executable not found after build!")
            return False
    else:
        print("❌ Build failed!")
        print("Error output:")
        print(result.stderr)
        return False

def main():
    """Main build process"""
    print("🤖 Jarvis AI - Simple Executable Builder")
    print("=" * 45)
    
    # Check if we're in the right directory
    if not Path("jarvis_gui.py").exists():
        print("❌ jarvis_gui.py not found in current directory")
        print("   Please run this script from the jarvis-ai-agent directory")
        return 1
    
    # Install PyInstaller
    if not install_pyinstaller():
        return 1
    
    # Build executable
    if build_executable():
        print("\n🎉 Build completed successfully!")
        print("📁 Output files:")
        print("   dist/JarvisAI.exe - Main executable")
        print("   dist/Start_JarvisAI.bat - Launcher script")
        print("\n🚀 You can now run JarvisAI.exe on any Windows computer!")
        return 0
    else:
        print("\n❌ Build failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())