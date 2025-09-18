#!/usr/bin/env python3
"""
Automated build script for Jarvis AI Agent Windows Executable
This script handles the complete build process using PyInstaller
"""

import os
import sys
import shutil
import subprocess
import time
from pathlib import Path
import argparse


class JarvisBuildScript:
    def __init__(self):
        self.project_dir = Path(__file__).parent.absolute()
        self.dist_dir = self.project_dir / 'dist'
        self.build_dir = self.project_dir / 'build'
        self.spec_file = self.project_dir / 'jarvis_gui.spec'
        
    def print_banner(self):
        """Print build script banner"""
        print("=" * 60)
        print("🤖 JARVIS AI AGENT - EXECUTABLE BUILD SCRIPT")
        print("=" * 60)
        print(f"Project Directory: {self.project_dir}")
        print(f"Build Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
    
    def check_prerequisites(self):
        """Check if all prerequisites are met"""
        print("\n📋 Checking Prerequisites...")
        
        # Check Python version
        if sys.version_info < (3, 8):
            print(f"❌ Python 3.8+ required. Current: {sys.version}")
            return False
        print(f"✅ Python version: {sys.version}")
        
        # Check if PyInstaller is available
        try:
            import PyInstaller
            print(f"✅ PyInstaller version: {PyInstaller.__version__}")
        except ImportError:
            print("❌ PyInstaller not found. Installing...")
            try:
                subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'], 
                             check=True, capture_output=True)
                print("✅ PyInstaller installed successfully")
            except subprocess.CalledProcessError as e:
                print(f"❌ Failed to install PyInstaller: {e}")
                return False
        
        # Check if main script exists
        main_script = self.project_dir / 'launch_gui.py'
        if not main_script.exists():
            print(f"❌ Main script not found: {main_script}")
            return False
        print(f"✅ Main script found: {main_script}")
        
        # Check if spec file exists
        if not self.spec_file.exists():
            print(f"❌ Spec file not found: {self.spec_file}")
            return False
        print(f"✅ Spec file found: {self.spec_file}")
        
        # Check icon file
        icon_file = self.project_dir / 'jarvis_icon.ico'
        if icon_file.exists():
            print(f"✅ Icon file found: {icon_file}")
        else:
            print(f"⚠️  Icon file not found: {icon_file}")
            print("   Build will continue without custom icon")
        
        return True
    
    def clean_build_directories(self):
        """Clean previous build artifacts"""
        print("\n🧹 Cleaning Build Directories...")
        
        dirs_to_clean = [self.build_dir, self.dist_dir]
        
        for dir_path in dirs_to_clean:
            if dir_path.exists():
                print(f"   Removing: {dir_path}")
                shutil.rmtree(dir_path, ignore_errors=True)
            else:
                print(f"   Already clean: {dir_path}")
        
        print("✅ Build directories cleaned")
    
    def check_dependencies(self):
        """Check if critical dependencies are available"""
        print("\n📦 Checking Dependencies...")
        
        critical_deps = [
            'PyQt5',
            'speech_recognition', 
            'pyttsx3',
            'requests',
            'numpy'
        ]
        
        missing_deps = []
        
        for dep in critical_deps:
            try:
                __import__(dep)
                print(f"✅ {dep}")
            except ImportError:
                print(f"❌ {dep} - MISSING")
                missing_deps.append(dep)
        
        if missing_deps:
            print(f"\n⚠️  Missing dependencies: {', '.join(missing_deps)}")
            print("Install them with:")
            print(f"pip install {' '.join(missing_deps)}")
            
            response = input("\nContinue build anyway? (y/N): ")
            if response.lower() != 'y':
                return False
        
        return True
    
    def run_pyinstaller(self, debug=False):
        """Run PyInstaller with the spec file"""
        print("\n🏗️  Running PyInstaller...")
        
        cmd = [sys.executable, '-m', 'PyInstaller']
        
        if debug:
            cmd.append('--debug=all')
        else:
            cmd.extend(['--clean', '--noconfirm'])
        
        cmd.append(str(self.spec_file))
        
        print(f"Command: {' '.join(cmd)}")
        
        try:
            # Run PyInstaller
            process = subprocess.Popen(
                cmd, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.STDOUT,
                text=True,
                cwd=self.project_dir
            )
            
            # Print output in real-time
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    print(output.strip())
            
            return_code = process.poll()
            
            if return_code == 0:
                print("✅ PyInstaller completed successfully")
                return True
            else:
                print(f"❌ PyInstaller failed with return code: {return_code}")
                return False
                
        except Exception as e:
            print(f"❌ Error running PyInstaller: {e}")
            return False
    
    def verify_executable(self):
        """Verify the generated executable"""
        print("\n🔍 Verifying Executable...")
        
        exe_path = self.dist_dir / 'JarvisAI.exe'
        
        if not exe_path.exists():
            print(f"❌ Executable not found: {exe_path}")
            return False
        
        # Check file size
        file_size = exe_path.stat().st_size
        file_size_mb = file_size / (1024 * 1024)
        print(f"✅ Executable found: {exe_path}")
        print(f"✅ File size: {file_size_mb:.1f} MB")
        
        # Check if it's actually an executable
        if not exe_path.suffix.lower() == '.exe':
            print("❌ File is not a Windows executable")
            return False
        
        print("✅ Executable verification passed")
        return True
    
    def create_distribution_package(self):
        """Create a distribution package with the executable"""
        print("\n📦 Creating Distribution Package...")
        
        # Create distribution directory
        package_dir = self.project_dir / 'JarvisAI_Distribution'
        if package_dir.exists():
            shutil.rmtree(package_dir)
        package_dir.mkdir()
        
        # Copy executable
        exe_source = self.dist_dir / 'JarvisAI.exe'
        exe_dest = package_dir / 'JarvisAI.exe'
        shutil.copy2(exe_source, exe_dest)
        print(f"✅ Copied executable to: {exe_dest}")
        
        # Create README
        readme_content = """# Jarvis AI Agent - Standalone Executable

## Installation
1. Simply run JarvisAI.exe - no Python installation required
2. Windows may show a security warning - click "More info" then "Run anyway"
3. The application will start and initialize the AI system

## First Run
- Allow microphone access when prompted
- The application will download some AI models on first run
- Wait for "Jarvis AI Agent ready" message in the status bar

## Features
- Real-time voice interaction
- Continuous listening with wake word detection
- Text-based chat interface
- Web search capabilities
- System status monitoring
- Modern dark theme GUI

## Troubleshooting
- If voice doesn't work, check Windows microphone permissions
- For performance issues, close other applications
- Antivirus might quarantine the file - add it to exclusions if needed

## System Requirements
- Windows 10/11 (64-bit)
- 4GB RAM minimum (8GB recommended)
- Microphone for voice features
- Internet connection for AI processing and web search

Built with PyInstaller
Version: 2.0.0
"""
        
        readme_file = package_dir / 'README.txt'
        readme_file.write_text(readme_content, encoding='utf-8')
        print(f"✅ Created README: {readme_file}")
        
        # Copy license if it exists
        license_file = self.project_dir / 'LICENSE'
        if license_file.exists():
            shutil.copy2(license_file, package_dir / 'LICENSE.txt')
            print(f"✅ Copied license file")
        
        print(f"✅ Distribution package created: {package_dir}")
        return True
    
    def print_build_summary(self, success=True):
        """Print build summary"""
        print("\n" + "=" * 60)
        if success:
            print("🎉 BUILD COMPLETED SUCCESSFULLY!")
            print("=" * 60)
            print(f"📁 Executable location: {self.dist_dir / 'JarvisAI.exe'}")
            print(f"📦 Distribution package: {self.project_dir / 'JarvisAI_Distribution'}")
            print("\n🚀 Next Steps:")
            print("1. Test the executable by running it")
            print("2. Create an icon if you haven't already (see CREATE_ICON.md)")
            print("3. Consider code signing for production distribution")
            print("4. Distribute the JarvisAI_Distribution folder")
        else:
            print("❌ BUILD FAILED!")
            print("=" * 60)
            print("Check the error messages above and:")
            print("1. Install any missing dependencies")
            print("2. Fix any import errors in your code")
            print("3. Run with --debug for more detailed output")
        
        print("=" * 60)
    
    def build(self, debug=False, skip_tests=False):
        """Main build process"""
        self.print_banner()
        
        # Prerequisites check
        if not self.check_prerequisites():
            self.print_build_summary(success=False)
            return False
        
        # Dependencies check
        if not skip_tests and not self.check_dependencies():
            self.print_build_summary(success=False)
            return False
        
        # Clean build directories
        self.clean_build_directories()
        
        # Run PyInstaller
        if not self.run_pyinstaller(debug=debug):
            self.print_build_summary(success=False)
            return False
        
        # Verify executable
        if not self.verify_executable():
            self.print_build_summary(success=False)
            return False
        
        # Create distribution package
        if not self.create_distribution_package():
            self.print_build_summary(success=False)
            return False
        
        self.print_build_summary(success=True)
        return True


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Build Jarvis AI Agent executable')
    parser.add_argument('--debug', action='store_true', 
                       help='Enable debug mode for PyInstaller')
    parser.add_argument('--skip-tests', action='store_true',
                       help='Skip dependency tests')
    parser.add_argument('--clean-only', action='store_true',
                       help='Only clean build directories')
    
    args = parser.parse_args()
    
    builder = JarvisBuildScript()
    
    if args.clean_only:
        builder.clean_build_directories()
        return
    
    success = builder.build(debug=args.debug, skip_tests=args.skip_tests)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()