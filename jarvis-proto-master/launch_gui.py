#!/usr/bin/env python3
"""
Simple launcher for Jarvis AI Agent GUI
This script checks dependencies and launches the GUI application
"""
import sys
import os

def check_python_version():
    """Check if Python version is adequate"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    return True

def check_dependencies():
    """Check if required dependencies are available"""
    required_packages = [
        ('PyQt5', 'PyQt5 GUI framework'),
        ('speech_recognition', 'Speech recognition library'),
        ('pyttsx3', 'Text-to-speech library'),
    ]
    
    missing = []
    
    for package, description in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}: Available")
        except ImportError:
            print(f"❌ {package}: Missing - {description}")
            missing.append(package)
    
    if missing:
        print(f"\n📦 Missing packages: {', '.join(missing)}")
        print("Install them with: pip install PyQt5 SpeechRecognition pyttsx3")
        return False
    
    return True

def check_jarvis_modules():
    """Check if Jarvis modules are available"""
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
    
    try:
        from src.core import AICore
        from config.config import config
        print("✅ Jarvis modules: Available")
        return True
    except ImportError as e:
        print(f"❌ Jarvis modules: Error - {e}")
        print("Make sure you're running from the jarvis-ai-agent directory")
        return False

def launch_gui():
    """Launch the GUI application"""
    try:
        print("\n🚀 Launching Jarvis AI Agent GUI...")
        
        # Import and run the GUI
        from jarvis_gui import main
        main()
        
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Failed to launch GUI: {e}")
        print("Check the console output above for more details.")
        return False
    
    return True

def main():
    """Main launcher function"""
    print("🤖 Jarvis AI Agent - GUI Launcher")
    print("=" * 40)
    
    # Check prerequisites
    if not check_python_version():
        sys.exit(1)
    
    if not check_dependencies():
        print("\n💡 Tip: You can also install all dependencies with:")
        print("pip install -r requirements.txt")
        sys.exit(1)
    
    if not check_jarvis_modules():
        sys.exit(1)
    
    print("\n✅ All checks passed!")
    
    # Launch GUI
    launch_gui()

if __name__ == "__main__":
    main()