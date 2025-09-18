#!/usr/bin/env python3
"""
Diagnostic script to test real-time mode initialization
"""
import sys
import os
import time
import logging

# Setup logging to see what's happening
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def main():
    print("🔍 Testing real-time mode initialization...")
    
    try:
        # Import core components
        from src.core import AICore
        print("✅ Core imports successful")
        
        # Initialize AI Core
        print("\n1. Initializing AI Core...")
        ai_core = AICore()
        print("✅ AI Core initialized")
        
        # Check initial status
        print("\n2. Initial system status:")
        status = ai_core.get_system_status()
        print(f"   Running: {status.get('running', False)}")
        print(f"   Real-time Mode: {status.get('real_time_mode', False)}")
        print(f"   Voice Available: {status.get('voice_available', False)}")
        
        # Test real-time processor
        print("\n3. Testing real-time processor...")
        if hasattr(ai_core, 'real_time_processor'):
            rt_processor = ai_core.real_time_processor
            print(f"   Processor exists: ✅")
            print(f"   Processing active: {rt_processor.processing}")
            
            # Try to start processor manually
            print("\n4. Starting real-time processor manually...")
            if rt_processor.start():
                print("   ✅ Real-time processor started")
                time.sleep(1)  # Give it time to start
                print(f"   Processing active: {rt_processor.processing}")
                rt_processor.stop()
            else:
                print("   ❌ Failed to start real-time processor")
        
        # Test voice controller
        print("\n5. Testing voice controller...")
        if hasattr(ai_core, 'voice'):
            voice = ai_core.voice
            print(f"   Voice controller exists: ✅")
            print(f"   Voice available: {voice.is_available()}")
            print(f"   Currently listening: {voice.is_listening()}")
            
            # Test continuous listening start
            print("\n6. Testing continuous listening...")
            if voice.is_available():
                print("   Starting continuous listening...")
                if voice.start_continuous_listening():
                    print("   ✅ Continuous listening started")
                    time.sleep(2)  # Give it time
                    print(f"   Listening active: {voice.is_listening()}")
                    voice.stop_continuous_listening()
                    print("   Stopped continuous listening")
                else:
                    print("   ❌ Failed to start continuous listening")
        
        # Test full real-time mode
        print("\n7. Testing full real-time mode...")
        success = ai_core.start_real_time_mode()
        print(f"   Real-time mode started: {'✅' if success else '❌'}")
        
        if success:
            time.sleep(3)  # Let it run for a moment
            print(f"   System running: {ai_core.running}")
            
            # Check final status
            final_status = ai_core.get_system_status()
            print("\n8. Final status after real-time start:")
            for key, value in final_status.items():
                if isinstance(value, dict):
                    print(f"   {key}:")
                    for subkey, subvalue in value.items():
                        print(f"     {subkey}: {subvalue}")
                else:
                    print(f"   {key}: {value}")
            
            ai_core.stop_real_time_mode()
            print("   Real-time mode stopped")
        
        print("\n🎉 Diagnostic complete!")
        
    except Exception as e:
        logging.error(f"Diagnostic error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()