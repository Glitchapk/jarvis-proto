#!/usr/bin/env python3
"""
Comprehensive fix for NumPy/OpenCV compatibility issues in Jarvis AI Agent
This script resolves the '_ARRAY_API not found' and related import errors.
"""

import subprocess
import sys
import os
import importlib.util

def run_pip_command(command):
    """Run a pip command and return the result"""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip"] + command.split()[1:], 
            capture_output=True, 
            text=True, 
            check=False
        )
        print(f"Command: pip {' '.join(command.split()[1:])}")
        print(f"Return code: {result.returncode}")
        if result.stdout:
            print(f"STDOUT: {result.stdout}")
        if result.stderr:
            print(f"STDERR: {result.stderr}")
        return result.returncode == 0
    except Exception as e:
        print(f"Error running pip command: {e}")
        return False

def check_package_installed(package_name):
    """Check if a package is installed and importable"""
    try:
        spec = importlib.util.find_spec(package_name)
        return spec is not None
    except ImportError:
        return False

def main():
    print("=" * 60)
    print("JARVIS AI AGENT - NumPy/OpenCV Compatibility Fix")
    print("=" * 60)
    
    print("\n1. Checking current package versions...")
    
    # Check current NumPy version
    try:
        import numpy
        print(f"Current NumPy version: {numpy.__version__}")
        numpy_version = numpy.__version__
    except ImportError:
        print("NumPy not installed")
        numpy_version = None
    
    # Check OpenCV status
    try:
        import cv2
        print(f"Current OpenCV version: {cv2.__version__}")
        opencv_working = True
    except Exception as e:
        print(f"OpenCV import error: {e}")
        opencv_working = False
    
    print("\n2. Uninstalling incompatible packages...")
    
    # Packages that need to be reinstalled with compatible versions
    packages_to_remove = [
        "opencv-python",
        "opencv-contrib-python", 
        "opencv-python-headless",
        "numpy"
    ]
    
    for package in packages_to_remove:
        print(f"Uninstalling {package}...")
        run_pip_command(f"pip uninstall {package} -y")
    
    print("\n3. Installing compatible NumPy version...")
    
    # Install NumPy 1.24.3 (compatible with most packages)
    success = run_pip_command("pip install numpy==1.24.3")
    if not success:
        print("Failed to install NumPy 1.24.3, trying 1.21.6...")
        success = run_pip_command("pip install numpy==1.21.6")
    
    if not success:
        print("ERROR: Failed to install compatible NumPy version!")
        return False
    
    print("\n4. Installing compatible OpenCV version...")
    
    # Install OpenCV compiled for the NumPy version we just installed
    success = run_pip_command("pip install opencv-python==4.8.0.76")
    if not success:
        print("Failed to install OpenCV 4.8.0.76, trying 4.7.1.72...")
        success = run_pip_command("pip install opencv-python==4.7.1.72")
    
    if not success:
        print("ERROR: Failed to install compatible OpenCV version!")
        return False
    
    print("\n5. Installing additional compatible packages...")
    
    # Install other packages that might have NumPy compatibility issues
    compatible_packages = [
        "scipy==1.11.4",  # Compatible with NumPy 1.24.3
        "scikit-image==0.21.0",  # For image processing
        "pillow>=9.0.0",  # Image handling
    ]
    
    for package in compatible_packages:
        print(f"Installing {package}...")
        run_pip_command(f"pip install {package}")
    
    print("\n6. Testing imports...")
    
    # Test NumPy import
    try:
        import numpy
        print(f"✓ NumPy {numpy.__version__} imported successfully")
    except Exception as e:
        print(f"✗ NumPy import failed: {e}")
        return False
    
    # Test OpenCV import
    try:
        import cv2
        print(f"✓ OpenCV {cv2.__version__} imported successfully")
    except Exception as e:
        print(f"✗ OpenCV import failed: {e}")
        return False
    
    # Test camera access
    try:
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✓ Camera access test passed")
            cap.release()
        else:
            print("⚠ Camera not accessible (may be in use or not connected)")
    except Exception as e:
        print(f"⚠ Camera test failed: {e}")
    
    print("\n7. Updating requirements.txt with compatible versions...")
    
    # Create updated requirements with compatible versions
    compatible_requirements = """# Core dependencies with NumPy 1.x compatibility
numpy==1.24.3
opencv-python==4.8.0.76
scipy==1.11.4

# GUI and web frameworks
PyQt5>=5.15.0
flask>=2.0.0
flask-socketio>=5.0.0
werkzeug>=2.0.0

# AI and ML packages (compatible with NumPy 1.24.3)
tensorflow>=2.12.0,<2.16.0
torch>=1.13.0
torchvision>=0.14.0

# Face detection and analysis
face-recognition>=1.3.0
deepface>=0.0.79
mediapipe>=0.9.0

# Audio processing
pyaudio>=0.2.11
speechrecognition>=3.8.0
pyttsx3>=2.90

# Utilities
requests>=2.28.0
beautifulsoup4>=4.11.0
python-dotenv>=0.19.0
pillow>=9.0.0
scikit-image==0.21.0

# Development and testing
pytest>=7.0.0
black>=22.0.0
flake8>=4.0.0
"""
    
    try:
        with open("requirements_compatible.txt", "w") as f:
            f.write(compatible_requirements)
        print("✓ Created requirements_compatible.txt with compatible versions")
    except Exception as e:
        print(f"⚠ Warning: Could not create requirements file: {e}")
    
    print("\n" + "=" * 60)
    print("COMPATIBILITY FIX COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Test the web GUI: python jarvis_web_gui.py")
    print("2. Test the desktop GUI: python jarvis_gui.py")
    print("3. Test the command line: python main.py")
    print("\nIf you encounter any issues, you can reinstall from:")
    print("pip install -r requirements_compatible.txt")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)