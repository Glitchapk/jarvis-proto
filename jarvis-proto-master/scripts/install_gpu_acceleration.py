#!/usr/bin/env python3
"""
GPU Acceleration Installation Script for Jarvis AI
Installs and configures GPU acceleration dependencies for RTX 4060
"""

import sys
import subprocess
import platform
import importlib
from typing import List, Tuple, Dict


def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True


def run_command(command: str, description: str = "") -> bool:
    """Run a shell command and return success status"""
    print(f"🔄 {description or f'Running: {command}'}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        if result.stdout.strip():
            print(f"   Output: {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Command failed: {e}")
        if e.stderr:
            print(f"   Error: {e.stderr.strip()}")
        return False


def check_package_installed(package_name: str) -> bool:
    """Check if a Python package is installed"""
    try:
        importlib.import_module(package_name)
        return True
    except ImportError:
        return False


def install_core_dependencies() -> List[Tuple[str, bool]]:
    """Install core dependencies for GPU acceleration"""
    print("\n🚀 Installing core GPU acceleration dependencies...")
    
    dependencies = [
        ("numpy", "pip install numpy"),
        ("scipy", "pip install scipy"),
        ("PyQt5", "pip install PyQt5"),
        ("librosa", "pip install librosa"),
        ("soundfile", "pip install soundfile"),
        ("webrtcvad", "pip install webrtcvad"),
        ("speech_recognition", "pip install SpeechRecognition"),
    ]
    
    results = []
    for package, install_cmd in dependencies:
        if check_package_installed(package):
            print(f"✅ {package} already installed")
            results.append((package, True))
        else:
            success = run_command(install_cmd, f"Installing {package}")
            results.append((package, success))
    
    return results


def install_pytorch_gpu() -> bool:
    """Install PyTorch with GPU support"""
    print("\n🎮 Installing PyTorch with GPU support...")
    
    # Check if PyTorch is already installed
    if check_package_installed("torch"):
        print("⚠️ PyTorch already installed. Checking CUDA support...")
        try:
            import torch
            if torch.cuda.is_available():
                print(f"✅ PyTorch with CUDA already available (GPU count: {torch.cuda.device_count()})")
                return True
            else:
                print("⚠️ PyTorch installed but CUDA not available. Reinstalling...")
        except Exception as e:
            print(f"⚠️ Error checking PyTorch: {e}")
    
    # Install PyTorch with CUDA support
    pytorch_cmd = "pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118"
    success = run_command(pytorch_cmd, "Installing PyTorch with CUDA 11.8 support")
    
    if success:
        try:
            import torch
            print(f"✅ PyTorch installation successful")
            print(f"   CUDA available: {torch.cuda.is_available()}")
            if torch.cuda.is_available():
                print(f"   GPU count: {torch.cuda.device_count()}")
                print(f"   GPU name: {torch.cuda.get_device_name(0)}")
        except Exception as e:
            print(f"⚠️ Error verifying PyTorch: {e}")
            return False
    
    return success


def install_cupy() -> bool:
    """Install CuPy for GPU-accelerated array operations"""
    print("\n📊 Installing CuPy for GPU array operations...")
    
    if check_package_installed("cupy"):
        print("✅ CuPy already installed")
        try:
            import cupy as cp
            print(f"   CuPy version: {cp.__version__}")
            # Test GPU availability
            cp.cuda.runtime.getDeviceCount()
            print("   GPU access: ✅ Available")
            return True
        except Exception as e:
            print(f"⚠️ CuPy installed but GPU access failed: {e}")
            return False
    
    # Try different CUDA versions
    cupy_commands = [
        ("CUDA 11.8", "pip install cupy-cuda11x"),
        ("CUDA 12.x", "pip install cupy-cuda12x"),
        ("CUDA 11.2", "pip install cupy-cuda112"),
    ]
    
    for cuda_version, cmd in cupy_commands:
        print(f"🔄 Trying CuPy for {cuda_version}")
        if run_command(cmd, f"Installing CuPy for {cuda_version}"):
            try:
                import cupy as cp
                cp.cuda.runtime.getDeviceCount()
                print(f"✅ CuPy for {cuda_version} installed successfully")
                return True
            except Exception as e:
                print(f"⚠️ CuPy installed but not working: {e}")
                continue
    
    print("❌ Failed to install working CuPy version")
    return False


def install_ai_dependencies() -> List[Tuple[str, bool]]:
    """Install AI and machine learning dependencies"""
    print("\n🤖 Installing AI/ML dependencies...")
    
    dependencies = [
        ("transformers", "pip install transformers"),
        ("accelerate", "pip install accelerate"),
        ("openai-whisper", "pip install openai-whisper"),
        ("datasets", "pip install datasets"),
    ]
    
    results = []
    for package, install_cmd in dependencies:
        if check_package_installed(package):
            print(f"✅ {package} already installed")
            results.append((package, True))
        else:
            success = run_command(install_cmd, f"Installing {package}")
            results.append((package, success))
    
    return results


def install_nvidia_tools() -> List[Tuple[str, bool]]:
    """Install NVIDIA monitoring tools"""
    print("\n📊 Installing NVIDIA monitoring tools...")
    
    dependencies = [
        ("nvidia-ml-py3", "pip install nvidia-ml-py3"),
        ("pynvml", "pip install pynvml"),
    ]
    
    results = []
    for package, install_cmd in dependencies:
        if check_package_installed(package):
            print(f"✅ {package} already installed")
            results.append((package, True))
        else:
            success = run_command(install_cmd, f"Installing {package}")
            results.append((package, success))
    
    return results


def test_gpu_functionality():
    """Test GPU functionality"""
    print("\n🧪 Testing GPU functionality...")
    
    tests = []
    
    # Test PyTorch CUDA
    try:
        import torch
        cuda_available = torch.cuda.is_available()
        tests.append(("PyTorch CUDA", cuda_available))
        if cuda_available:
            print(f"✅ PyTorch CUDA available")
            print(f"   Device: {torch.cuda.get_device_name(0)}")
            print(f"   Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
        else:
            print("❌ PyTorch CUDA not available")
    except Exception as e:
        print(f"❌ PyTorch test failed: {e}")
        tests.append(("PyTorch CUDA", False))
    
    # Test CuPy
    try:
        import cupy as cp
        device_count = cp.cuda.runtime.getDeviceCount()
        tests.append(("CuPy GPU", device_count > 0))
        if device_count > 0:
            print(f"✅ CuPy GPU available ({device_count} devices)")
        else:
            print("❌ CuPy GPU not available")
    except Exception as e:
        print(f"❌ CuPy test failed: {e}")
        tests.append(("CuPy GPU", False))
    
    # Test Transformers
    try:
        import transformers
        tests.append(("Transformers", True))
        print(f"✅ Transformers available (v{transformers.__version__})")
    except Exception as e:
        print(f"❌ Transformers test failed: {e}")
        tests.append(("Transformers", False))
    
    # Test Whisper
    try:
        import whisper
        tests.append(("Whisper", True))
        print(f"✅ Whisper available")
    except Exception as e:
        print(f"❌ Whisper test failed: {e}")
        tests.append(("Whisper", False))
    
    # Test NVIDIA ML
    try:
        import pynvml
        pynvml.nvmlInit()
        device_count = pynvml.nvmlDeviceGetCount()
        tests.append(("NVIDIA ML", device_count > 0))
        if device_count > 0:
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            name = pynvml.nvmlDeviceGetName(handle).decode('utf-8')
            print(f"✅ NVIDIA ML available - {name}")
        else:
            print("❌ NVIDIA ML - no devices found")
    except Exception as e:
        print(f"❌ NVIDIA ML test failed: {e}")
        tests.append(("NVIDIA ML", False))
    
    return tests


def create_requirements_file():
    """Create a requirements.txt file for GPU acceleration"""
    print("\n📝 Creating requirements.txt file...")
    
    requirements_content = """# Jarvis AI GPU Acceleration Dependencies

# Core numerical libraries
numpy>=1.21.0
scipy>=1.7.0

# GUI framework
PyQt5>=5.15.0

# Audio processing
librosa>=0.9.0
soundfile>=0.10.0
webrtcvad>=2.0.10

# Speech recognition
SpeechRecognition>=3.8.1
openai-whisper>=20230314

# PyTorch with CUDA support
torch>=2.0.0
torchvision>=0.15.0
torchaudio>=2.0.0

# GPU accelerated arrays
cupy-cuda11x>=12.0.0

# AI/ML libraries
transformers>=4.21.0
accelerate>=0.20.0
datasets>=2.0.0

# NVIDIA monitoring tools
nvidia-ml-py3>=7.352.0
pynvml>=11.4.1

# Optional dependencies for enhanced functionality
pillow>=9.0.0
matplotlib>=3.5.0
pandas>=1.4.0
"""
    
    try:
        with open("requirements_gpu.txt", "w") as f:
            f.write(requirements_content)
        print("✅ requirements_gpu.txt created successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to create requirements file: {e}")
        return False


def print_summary(all_results: List[List[Tuple[str, bool]]], test_results: List[Tuple[str, bool]]):
    """Print installation summary"""
    print("\n" + "="*60)
    print("🎮 GPU ACCELERATION INSTALLATION SUMMARY")
    print("="*60)
    
    # Flatten all results
    flat_results = []
    for result_group in all_results:
        flat_results.extend(result_group)
    
    successful = sum(1 for _, success in flat_results if success)
    total = len(flat_results)
    
    print(f"\n📦 Package Installation: {successful}/{total} successful")
    for package, success in flat_results:
        status = "✅" if success else "❌"
        print(f"   {status} {package}")
    
    print(f"\n🧪 Functionality Tests:")
    for test_name, success in test_results:
        status = "✅" if success else "❌"
        print(f"   {status} {test_name}")
    
    gpu_working = any(success for test_name, success in test_results 
                     if "CUDA" in test_name or "GPU" in test_name)
    
    if gpu_working:
        print("\n🎉 GPU acceleration is working!")
        print("   You can now use Jarvis with GPU acceleration.")
        print("   Run the GPU modules to test functionality.")
    else:
        print("\n⚠️  GPU acceleration setup incomplete")
        print("   Some components may work on CPU only.")
        print("   Check NVIDIA drivers and CUDA installation.")
    
    print(f"\n📝 Next steps:")
    print(f"   1. Test GPU modules: python src/gpu_integration.py")
    print(f"   2. Run GPU monitor: python src/gpu_monitor_widget.py")
    print(f"   3. Check documentation: docs/gpu_acceleration_guide.md")


def main():
    """Main installation function"""
    print("🎮 Jarvis AI GPU Acceleration Installation")
    print("=" * 50)
    print("This script will install GPU acceleration dependencies for RTX 4060")
    print()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check platform
    system = platform.system()
    print(f"✅ Operating System: {system} {platform.release()}")
    
    if system not in ["Windows", "Linux"]:
        print("⚠️ Untested platform - installation may not work correctly")
    
    # Install dependencies
    all_results = []
    
    # Core dependencies
    core_results = install_core_dependencies()
    all_results.append(core_results)
    
    # PyTorch with GPU
    pytorch_success = install_pytorch_gpu()
    all_results.append([("PyTorch GPU", pytorch_success)])
    
    # CuPy
    cupy_success = install_cupy()
    all_results.append([("CuPy", cupy_success)])
    
    # AI dependencies
    ai_results = install_ai_dependencies()
    all_results.append(ai_results)
    
    # NVIDIA tools
    nvidia_results = install_nvidia_tools()
    all_results.append(nvidia_results)
    
    # Test functionality
    test_results = test_gpu_functionality()
    
    # Create requirements file
    create_requirements_file()
    
    # Print summary
    print_summary(all_results, test_results)


if __name__ == "__main__":
    main()