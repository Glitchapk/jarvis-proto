#!/usr/bin/env python3
"""
NumPy/OpenCV compatibility fix for Python 3.13
This script installs NumPy 2.x compatible versions of all packages.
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

def main():
    print("=" * 60)
    print("JARVIS AI AGENT - Python 3.13 NumPy/OpenCV Fix")
    print("=" * 60)
    
    print(f"\\nPython version: {sys.version}")
    
    print("\\n1. Cleaning up existing installations...")
    
    # Remove existing OpenCV installations
    packages_to_remove = [
        "opencv-python",
        "opencv-contrib-python", 
        "opencv-python-headless",
    ]
    
    for package in packages_to_remove:
        print(f"Uninstalling {package}...")
        run_pip_command(f"pip uninstall {package} -y")
    
    print("\\n2. Installing NumPy 2.x (Python 3.13 compatible)...")
    
    # Install latest NumPy 2.x which is compatible with Python 3.13
    success = run_pip_command("pip install numpy>=2.0.0")
    if not success:
        print("Failed to install NumPy 2.x")
        return False
    
    print("\\n3. Installing OpenCV built for NumPy 2.x...")
    
    # Try to install the latest OpenCV that supports NumPy 2.x
    opencv_versions = [
        "opencv-python>=4.10.0",  # Latest version with NumPy 2.x support
        "opencv-python==4.9.0.80",  # Alternative version
        "opencv-python"  # Latest available
    ]
    
    opencv_installed = False
    for opencv_version in opencv_versions:
        print(f"Trying to install {opencv_version}...")
        if run_pip_command(f"pip install {opencv_version}"):
            opencv_installed = True
            break
    
    if not opencv_installed:
        print("ERROR: Failed to install any OpenCV version!")
        return False
    
    print("\\n4. Installing additional packages with NumPy 2.x support...")
    
    # Install packages that support NumPy 2.x
    packages_py313_compatible = [
        "pillow>=10.0.0",
        "scipy>=1.13.0",  # Has NumPy 2.x support
        "scikit-image>=0.22.0",  # NumPy 2.x compatible
    ]
    
    for package in packages_py313_compatible:
        print(f"Installing {package}...")
        run_pip_command(f"pip install {package}")
    
    print("\\n5. Testing imports...")
    
    # Test imports
    try:
        import numpy
        print(f"✓ NumPy {numpy.__version__} imported successfully")
        
        # Test basic NumPy functionality
        arr = numpy.array([1, 2, 3])
        print(f"✓ NumPy array test passed: {arr}")
    except Exception as e:
        print(f"✗ NumPy test failed: {e}")
        return False
    
    try:
        import cv2
        print(f"✓ OpenCV {cv2.__version__} imported successfully")
        
        # Test basic OpenCV functionality
        img = cv2.imread("non_existent.jpg")  # This should return None without crashing
        print("✓ OpenCV basic test passed")
    except Exception as e:
        print(f"✗ OpenCV test failed: {e}")
        return False
    
    print("\\n6. Testing camera access...")
    
    try:
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"✓ Camera test passed - Frame shape: {frame.shape}")
            else:
                print("⚠ Camera opened but couldn't read frame")
            cap.release()
        else:
            print("⚠ Camera not available or in use")
    except Exception as e:
        print(f"⚠ Camera test error: {e}")
    
    print("\\n7. Creating updated requirements for Python 3.13...")
    
    py313_requirements = """# Python 3.13 compatible requirements with NumPy 2.x
numpy>=2.0.0
opencv-python>=4.10.0
scipy>=1.13.0
pillow>=10.0.0
scikit-image>=0.22.0

# GUI frameworks
PyQt5>=5.15.0
flask>=2.3.0
flask-socketio>=5.3.0
werkzeug>=2.3.0

# TensorFlow for Python 3.13 (when available)
# tensorflow>=2.17.0  # Uncomment when TF supports Python 3.13

# PyTorch (has Python 3.13 support)
torch>=2.1.0
torchvision>=0.16.0

# Audio processing
pyaudio>=0.2.11
pyttsx3>=2.90

# Utilities
requests>=2.31.0
beautifulsoup4>=4.12.0
python-dotenv>=1.0.0

# Development
pytest>=7.4.0
black>=23.0.0
"""
    
    try:
        with open("requirements_py313.txt", "w") as f:
            f.write(py313_requirements)
        print("✓ Created requirements_py313.txt")
    except Exception as e:
        print(f"⚠ Could not create requirements file: {e}")
    
    print("\\n" + "=" * 60)
    print("PYTHON 3.13 COMPATIBILITY FIX COMPLETED!")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\\nNext steps:")
        print("1. Test web GUI: python jarvis_web_gui.py")
        print("2. Test desktop GUI: python jarvis_gui.py")
        print("\\nNote: Some AI packages (TensorFlow, face-recognition, mediapipe)")
        print("may not yet support Python 3.13. Consider using Python 3.11 for full compatibility.")
    else:
        print("\\nFix failed. Consider downgrading to Python 3.11 for better package support.")
        sys.exit(1)