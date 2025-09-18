#!/usr/bin/env python3
"""
Jarvis AI Agent - Main Entry Point
A modular AI assistant with voice interaction, web search, and extensible plugin system
"""
import sys
import os
import logging
import argparse
from typing import Optional

# Setup clean environment first
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['PYTHONWARNINGS'] = 'ignore::UserWarning'

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import core components
try:
    from src.core import AICore
    from config.config import config
except ImportError as e:
    print(f"Error importing core modules: {e}")
    print("Make sure you're running from the project root directory")
    sys.exit(1)


def setup_logging(level: str = "INFO"):
    """Setup logging configuration"""
    log_level = getattr(logging, level.upper(), logging.INFO)
    
    # Create logs directory if it doesn't exist
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(os.path.join(log_dir, 'jarvis.log')),
            logging.StreamHandler(sys.stdout)
        ]
    )


def print_banner():
    """Print startup banner"""
    banner = """
    ╔═══════════════════════════════════════════════════════════════════════════╗
    ║                         🤖 JARVIS AI AGENT 🤖                           ║
    ║                                                                           ║
    ║              A modular AI assistant with voice interaction               ║
    ║                                                                           ║
    ║  Features:                                                                ║
    ║  • Voice recognition and synthesis                                        ║
    ║  • Web search and Wikipedia lookup                                        ║
    ║  • Image processing and face detection                                    ║
    ║  • Persistent memory with vector embeddings                              ║
    ║  • Extensible plugin system                                               ║
    ║                                                                           ║
    ╚═══════════════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def check_dependencies():
    """Check for critical dependencies and provide installation guidance"""
    missing_deps = []
    warnings = []
    
    # Core dependencies
    try:
        import speech_recognition
        import pyttsx3
    except ImportError as e:
        missing_deps.append(f"Speech libraries: {e}")
    
    try:
        import requests
        import beautifulsoup4
    except ImportError:
        warnings.append("Web scraping libraries missing - web search may not work fully")
    
    try:
        import numpy
        import tensorflow
    except ImportError:
        warnings.append("ML libraries missing - image processing may not work")
    
    if missing_deps:
        print("❌ Critical dependencies missing:")
        for dep in missing_deps:
            print(f"   - {dep}")
        print("\\nPlease run: pip install -r requirements.txt")
        return False
    
    if warnings:
        print("⚠️  Optional dependencies missing:")
        for warning in warnings:
            print(f"   - {warning}")
        print()
    
    return True


def run_interactive_mode(ai_core: AICore, real_time_mode: bool = True):
    """Run the AI in interactive mode with optional real-time processing"""
    if real_time_mode:
        print("\n🚀 Starting real-time interactive mode...")
        print("I'm now listening continuously for 'jarvis' followed by your commands.")
        print("Speak naturally - I'll respond as soon as I understand you!")
        print("Press Ctrl+C to stop\n")
        
        print("⚡ Initializing real-time systems...")
    else:
        print("\n🎤 Starting legacy interactive mode...")
        print("Say 'jarvis' to wake me up, or type your commands if voice is not available.")
        print("Type 'quit', 'exit', or 'bye' to stop, or press Ctrl+C\n")
    
    try:
        ai_core.run_interactive(real_time_mode=real_time_mode)
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        logging.error(f"Error in interactive mode: {e}")
        print(f"❌ An error occurred: {e}")
    finally:
        # Ensure proper cleanup
        ai_core.stop()


def run_single_command(ai_core: AICore, command: str):
    """Run a single command and exit"""
    print(f"\\n🤖 Processing command: {command}")
    response = ai_core.process_query(command)
    print(f"📢 Response: {response}")


def show_status(ai_core: AICore):
    """Show comprehensive system status and capabilities"""
    print("\n" + ai_core.get_performance_summary())
    
    # Additional detailed status
    status = ai_core.get_system_status()
    
    print("\n" + "="*50)
    print("🔌 Active Plugins:")
    plugins = status['active_plugins']
    if plugins:
        for plugin in plugins:
            print(f"   ✅ {plugin}")
    else:
        print("   ❌ No active plugins")
    
    print(f"\n🖼️  Image Processing:")
    img_caps = status['image_processing']
    print(f"   Face Detection: {'✅' if img_caps['face_detection'] else '❌'}")
    print(f"   Image Classification: {'✅' if img_caps['image_classification'] else '❌'}")
    print(f"   Video Processing: {'✅' if img_caps['video_processing'] else '❌'}")
    
    print(f"\n💾 Memory & Storage:")
    print(f"   Persistent Memory: {'✅' if status['memory_enabled'] else '❌'}")
    print(f"   Message Queue: {'✅' if status['message_queue_enabled'] else '❌'}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Jarvis AI Agent - Your personal AI assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                           # Start real-time interactive mode
  python main.py --legacy                  # Start legacy interactive mode
  python main.py --command "search for AI" # Run single command
  python main.py --status                  # Show system status
  python main.py --performance             # Show detailed performance metrics
  python main.py --test-voice              # Test voice system
  python main.py --real-time               # Explicitly enable real-time mode
        """
    )
    
    parser.add_argument(
        '--command', '-c',
        type=str,
        help='Run a single command and exit'
    )
    
    parser.add_argument(
        '--status', '-s',
        action='store_true',
        help='Show system status and capabilities'
    )
    
    parser.add_argument(
        '--test-voice', '-t',
        action='store_true',
        help='Test voice recognition and synthesis'
    )
    
    parser.add_argument(
        '--log-level', '-l',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Set logging level (default: INFO)'
    )
    
    parser.add_argument(
        '--config',
        type=str,
        help='Path to configuration file'
    )
    
    parser.add_argument(
        '--real-time', '-rt',
        action='store_true',
        help='Enable real-time continuous processing mode (default)'
    )
    
    parser.add_argument(
        '--legacy', '-lg',
        action='store_true',
        help='Use legacy interactive mode instead of real-time'
    )
    
    parser.add_argument(
        '--performance', '-p',
        action='store_true',
        help='Show detailed performance metrics'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level)
    
    # Print banner unless running a quick command
    if not (args.command or args.status):
        print_banner()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    try:
        # Initialize AI Core
        logging.info("Initializing Jarvis AI Core...")
        ai_core = AICore()
        
        if args.status:
            show_status(ai_core)
            return
        
        if args.performance:
            print("\n" + ai_core.get_performance_summary())
            print("\n🔍 Detailed Performance Analysis:")
            status = ai_core.get_system_status()
            import json
            print(json.dumps(status, indent=2, default=str))
            return
        
        if args.test_voice:
            print("\n🎤 Testing voice system...")
            if ai_core.voice.test_voice_system():
                print("✅ Voice system test passed!")
            else:
                print("❌ Voice system test failed!")
            return
        
        if args.command:
            run_single_command(ai_core, args.command)
        else:
            # Determine real-time mode
            if args.legacy:
                real_time_mode = False
            elif args.real_time:
                real_time_mode = True
            else:
                # Default to real-time if voice is available and configured
                real_time_mode = (ai_core.voice.is_available() and 
                                config.get('voice.continuous_listening', True))
            
            run_interactive_mode(ai_core, real_time_mode=real_time_mode)
            
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        print(f"\\n❌ Fatal error: {e}")
        print("Check the logs for more details.")
        sys.exit(1)


if __name__ == "__main__":
    main()