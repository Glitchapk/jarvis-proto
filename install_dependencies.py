#!/usr/bin/env python3
"""
Jarvis AI Agent - Dependency Installation Script
Automated installation and verification of all required dependencies
"""
import subprocess
import sys
import os
import platform
import logging
from typing import List, Dict, Any, Optional
import json

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class DependencyInstaller:
    """Automated dependency installer for Jarvis AI Agent"""
    
    def __init__(self):
        self.system = platform.system().lower()
        self.python_version = sys.version_info
        self.failed_packages = []
        self.success_packages = []
        self.optional_packages = []
        
        self.print_banner()
        self.check_python_version()
    
    def print_banner(self):
        """Print installation banner"""
        print("\n" + "="*70)
        print("🤖 JARVIS AI AGENT - DEPENDENCY INSTALLER 🤖")
        print("="*70)
        print(f"System: {platform.system()} {platform.release()}")
        print(f"Python: {sys.version}")
        print(f"Architecture: {platform.architecture()[0]}")
        print("="*70 + "\n")
    
    def check_python_version(self):
        """Check if Python version is compatible"""
        if self.python_version < (3, 8):
            print("❌ Python 3.8+ is required!")
            print("Please upgrade Python and try again.")
            sys.exit(1)
        elif self.python_version >= (3, 12):
            print("⚠️  Python 3.12+ detected - some packages may have compatibility issues")
        
        print(f"✅ Python {self.python_version.major}.{self.python_version.minor} is supported")
    
    def run_command(self, cmd: List[str], capture_output: bool = True) -> subprocess.CompletedProcess:
        """Run a system command"""
        try:
            result = subprocess.run(
                cmd, 
                capture_output=capture_output, 
                text=True, 
                check=False
            )
            return result
        except Exception as e:
            logging.error(f"Command failed: {' '.join(cmd)} - {e}")
            return subprocess.CompletedProcess(cmd, 1, "", str(e))
    
    def install_pip_package(self, package: str, optional: bool = False) -> bool:
        """Install a package using pip"""
        print(f"📦 Installing {package}...")
        
        # Try standard installation first
        result = self.run_command([sys.executable, "-m", "pip", "install", package])
        
        if result.returncode == 0:
            print(f"✅ {package} installed successfully")
            self.success_packages.append(package)
            return True
        else:
            # Try with --user flag for permission issues
            print(f"⚠️  Standard install failed, trying with --user flag...")
            result = self.run_command([sys.executable, "-m", "pip", "install", "--user", package])
            
            if result.returncode == 0:
                print(f"✅ {package} installed successfully (user)")
                self.success_packages.append(package)
                return True
            else:
                if optional:
                    print(f"⚠️  Optional package {package} failed to install: {result.stderr}")
                    self.optional_packages.append(package)
                    return False
                else:
                    print(f"❌ {package} failed to install: {result.stderr}")
                    self.failed_packages.append(package)
                    return False
    
    def install_system_dependencies(self):
        """Install system-level dependencies based on platform"""
        print(f"\n🔧 Installing system dependencies for {self.system}...")
        
        if self.system == "windows":
            print("Windows detected - most dependencies should install via pip")
            print("💡 If you encounter issues:")
            print("   - Install Visual Studio Build Tools")
            print("   - Install Microsoft Visual C++ Redistributable")
            print("   - Consider using conda instead of pip for some packages")
            
        elif self.system == "linux":
            # Try to install system dependencies for Linux
            ubuntu_packages = [
                "python3-dev", "python3-pip", "build-essential",
                "cmake", "libopenblas-dev", "liblapack-dev",
                "libx11-dev", "libgtk-3-dev", "libgstreamer1.0-dev",
                "portaudio19-dev", "ffmpeg", "libsm6", "libxext6",
                "libxrender-dev", "libgomp1", "libatlas-base-dev"
            ]
            
            # Check if apt is available (Ubuntu/Debian)
            apt_result = self.run_command(["which", "apt"])
            if apt_result.returncode == 0:
                print("📦 Installing Ubuntu/Debian system packages...")
                for package in ubuntu_packages:
                    result = self.run_command(["sudo", "apt", "install", "-y", package])
                    if result.returncode == 0:
                        print(f"✅ {package} installed")
                    else:
                        print(f"⚠️  {package} installation failed (may already be installed)")
            
            # Check for yum (RedHat/CentOS/Fedora)
            yum_result = self.run_command(["which", "yum"])
            if yum_result.returncode == 0:
                print("📦 RedHat/CentOS detected - install equivalent packages manually")
                
        elif self.system == "darwin":  # macOS
            print("macOS detected")
            print("💡 Consider installing dependencies with Homebrew:")
            print("   brew install cmake portaudio pkg-config")
    
    def upgrade_pip(self):
        """Upgrade pip to latest version"""
        print("\n🔄 Upgrading pip...")
        result = self.run_command([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        if result.returncode == 0:
            print("✅ pip upgraded successfully")
        else:
            print("⚠️  pip upgrade failed, continuing with current version")
    
    def install_core_dependencies(self):
        """Install core Python dependencies"""
        print("\n📦 Installing core dependencies...")
        
        core_packages = [
            "wheel",
            "setuptools",
            "numpy==1.26.4",
            "Pillow==10.2.0",
            "requests==2.31.0",
            "beautifulsoup4==4.12.3",
            "tqdm==4.66.1",
            "colorama==0.4.6",
            "click==8.1.7",
        ]
        
        for package in core_packages:
            self.install_pip_package(package)
    
    def install_gui_dependencies(self):
        """Install GUI dependencies"""
        print("\n🖼️  Installing GUI dependencies...")
        
        gui_packages = [
            "PyQt5==5.15.10",
            "PyQt5-Qt5==5.15.2", 
            "PyQt5-sip==12.13.0"
        ]
        
        for package in gui_packages:
            self.install_pip_package(package)
    
    def install_cv_dependencies(self):
        """Install computer vision dependencies"""
        print("\n👁️  Installing computer vision dependencies...")
        
        cv_packages = [
            "opencv-python==4.9.0.80",
            "opencv-contrib-python==4.9.0.80",
            "mediapipe==0.10.9",
            "imutils==0.5.4"
        ]
        
        for package in cv_packages:
            self.install_pip_package(package)
    
    def install_ai_dependencies(self):
        """Install AI/ML dependencies"""
        print("\n🧠 Installing AI/ML dependencies...")
        
        # TensorFlow (try GPU version first, fallback to CPU)
        print("📦 Installing TensorFlow...")
        tf_gpu_success = self.install_pip_package("tensorflow-gpu==2.15.0", optional=True)
        if not tf_gpu_success:
            print("🔄 GPU version failed, installing CPU version...")
            self.install_pip_package("tensorflow==2.15.0")
        
        # PyTorch (detect CUDA and install appropriate version)
        print("📦 Installing PyTorch...")
        try:
            import torch
            print("✅ PyTorch already installed")
            self.success_packages.append("torch")
        except ImportError:
            # Install CPU version by default - user can upgrade to GPU version later
            torch_packages = [
                "torch==2.1.2",
                "torchvision==0.16.2"
            ]
            for package in torch_packages:
                self.install_pip_package(package)
        
        # Other AI packages
        ai_packages = [
            "transformers==4.36.2",
            "sentence-transformers==2.2.2",
            "scikit-learn==1.4.0",
        ]
        
        for package in ai_packages:
            self.install_pip_package(package)
    
    def install_face_dependencies(self):
        """Install face recognition dependencies"""
        print("\n👤 Installing face recognition dependencies...")
        
        # These packages often have compilation issues
        face_packages = [
            ("dlib==19.24.2", True),  # Often problematic
            ("face-recognition==1.3.0", True),  # Depends on dlib
            ("deepface==0.0.89", False),  # Usually works
        ]
        
        for package, optional in face_packages:
            self.install_pip_package(package, optional=optional)
    
    def install_audio_dependencies(self):
        """Install audio processing dependencies"""
        print("\n🔊 Installing audio dependencies...")
        
        audio_packages = [
            ("pyaudio==0.2.14", True),  # Often has issues
            "SpeechRecognition==3.10.4",
            "pyttsx3==2.90",
            "soundfile==0.12.1",
            ("librosa==0.10.1", True),  # Large dependency
        ]
        
        for package_info in audio_packages:
            if isinstance(package_info, tuple):
                package, optional = package_info
                self.install_pip_package(package, optional=optional)
            else:
                self.install_pip_package(package_info)
    
    def install_web_dependencies(self):
        """Install web scraping and search dependencies"""
        print("\n🌐 Installing web dependencies...")
        
        web_packages = [
            "googlesearch-python==1.2.4",
            "wikipedia==1.4.0",
            "yfinance==0.2.28",
            "feedparser==6.0.11",
            ("selenium==4.17.2", True),
            ("webdriver-manager==4.0.1", True),
        ]
        
        for package_info in web_packages:
            if isinstance(package_info, tuple):
                package, optional = package_info
                self.install_pip_package(package, optional=optional)
            else:
                self.install_pip_package(package_info)
    
    def install_database_dependencies(self):
        """Install database dependencies"""
        print("\n💾 Installing database dependencies...")
        
        db_packages = [
            "chromadb==0.4.22",
            ("redis==5.0.1", True),
            ("neo4j==5.16.0", True),
        ]
        
        for package_info in db_packages:
            if isinstance(package_info, tuple):
                package, optional = package_info
                self.install_pip_package(package, optional=optional)
            else:
                self.install_pip_package(package_info)
    
    def install_utility_dependencies(self):
        """Install utility dependencies"""
        print("\n🔧 Installing utility dependencies...")
        
        utility_packages = [
            "psutil==5.9.8",
            "pygetwindow==0.0.9",
            "fuzzywuzzy==0.18.0",
            "python-Levenshtein==0.25.0",
            "schedule==1.2.1",
            "dateparser==1.2.0",
            "pyautogui==0.9.54",
            "paho-mqtt==1.6.1",
            "GPUtil==1.4.0",
            "cpuinfo==9.0.0",
        ]
        
        for package in utility_packages:
            self.install_pip_package(package)
    
    def install_development_dependencies(self):
        """Install development and testing dependencies"""
        print("\n🧪 Installing development dependencies...")
        
        dev_packages = [
            "pytest==8.0.0",
            "pytest-cov==4.0.0",
            "pytest-mock==3.12.0",
            "pytest-asyncio==0.23.4",
            ("black==24.1.1", True),
            ("flake8==7.0.0", True),
        ]
        
        for package_info in dev_packages:
            if isinstance(package_info, tuple):
                package, optional = package_info
                self.install_pip_package(package, optional=optional)
            else:
                self.install_pip_package(package_info)
    
    def verify_installation(self):
        """Verify that key packages can be imported"""
        print("\n🔍 Verifying installation...")
        
        critical_imports = [
            ("PyQt5", "PyQt5.QtWidgets"),
            ("OpenCV", "cv2"),
            ("NumPy", "numpy"),
            ("Pillow", "PIL"),
            ("Requests", "requests"),
            ("SpeechRecognition", "speech_recognition"),
            ("pyttsx3", "pyttsx3"),
        ]
        
        optional_imports = [
            ("TensorFlow", "tensorflow"),
            ("PyTorch", "torch"),
            ("DeepFace", "deepface"),
            ("MediaPipe", "mediapipe"),
            ("face_recognition", "face_recognition"),
            ("ChromaDB", "chromadb"),
        ]
        
        print("Critical packages:")
        critical_success = 0
        for name, module in critical_imports:
            try:
                __import__(module)
                print(f"✅ {name}")
                critical_success += 1
            except ImportError as e:
                print(f"❌ {name} - {e}")
        
        print(f"\nOptional packages:")
        optional_success = 0
        for name, module in optional_imports:
            try:
                __import__(module)
                print(f"✅ {name}")
                optional_success += 1
            except ImportError:
                print(f"⚠️  {name} - Not available (optional)")
        
        print(f"\nVerification Results:")
        print(f"Critical: {critical_success}/{len(critical_imports)} ✅")
        print(f"Optional: {optional_success}/{len(optional_imports)} ✅")
        
        if critical_success == len(critical_imports):
            print("\n🎉 All critical dependencies verified!")
            return True
        else:
            print(f"\n⚠️  {len(critical_imports) - critical_success} critical dependencies missing!")
            return False
    
    def print_summary(self):
        """Print installation summary"""
        print("\n" + "="*70)
        print("📊 INSTALLATION SUMMARY")
        print("="*70)
        print(f"✅ Successfully installed: {len(self.success_packages)} packages")
        print(f"⚠️  Optional failures: {len(self.optional_packages)} packages")
        print(f"❌ Critical failures: {len(self.failed_packages)} packages")
        
        if self.failed_packages:
            print(f"\n❌ Failed packages that need attention:")
            for package in self.failed_packages:
                print(f"   - {package}")
            print(f"\n💡 To fix failed packages:")
            print(f"   - Check system dependencies are installed")
            print(f"   - Try: pip install --upgrade pip setuptools wheel")
            print(f"   - Consider using conda instead of pip")
            print(f"   - Check package documentation for specific requirements")
        
        if self.optional_packages:
            print(f"\n⚠️  Optional packages that failed:")
            for package in self.optional_packages:
                print(f"   - {package}")
            print(f"\nThese packages are optional and Jarvis will work without them.")
        
        print(f"\n🚀 Next steps:")
        print(f"   1. Run: python jarvis_gui.py")
        print(f"   2. Or run: python main.py")
        print(f"   3. Check logs for any remaining issues")
        print("="*70)
    
    def run_full_installation(self):
        """Run the complete installation process"""
        try:
            # Install system dependencies
            self.install_system_dependencies()
            
            # Upgrade pip
            self.upgrade_pip()
            
            # Install dependencies in order of importance
            self.install_core_dependencies()
            self.install_gui_dependencies()
            self.install_cv_dependencies()
            self.install_ai_dependencies()
            self.install_face_dependencies()
            self.install_audio_dependencies()
            self.install_web_dependencies()
            self.install_database_dependencies()
            self.install_utility_dependencies()
            self.install_development_dependencies()
            
            # Verify installation
            verification_success = self.verify_installation()
            
            # Print summary
            self.print_summary()
            
            return verification_success and len(self.failed_packages) == 0
            
        except KeyboardInterrupt:
            print(f"\n\n⏹️  Installation cancelled by user")
            return False
        except Exception as e:
            print(f"\n\n❌ Installation failed with error: {e}")
            logging.exception("Installation error")
            return False


def main():
    """Main installation function"""
    installer = DependencyInstaller()
    success = installer.run_full_installation()
    
    if success:
        print(f"\n🎉 Installation completed successfully!")
        sys.exit(0)
    else:
        print(f"\n⚠️  Installation completed with some issues. Check the summary above.")
        sys.exit(1)


if __name__ == "__main__":
    main()