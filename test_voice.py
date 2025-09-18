#!/usr/bin/env python3
"""
Simple test script to verify voice functionality
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.voice_controller import VoiceController

def main():
    print("Initializing voice controller...")
    try:
        vc = VoiceController()
        print("✅ Voice controller initialized successfully")
        
        print(f"Voice available: {vc.is_available()}")
        print(f"Capabilities: {vc.get_capabilities()}")
        
        print("Testing basic TTS...")
        result = vc.speak("Voice system test completed successfully", async_mode=False)
        print(f"✅ TTS test result: {result}")
        
        print("Voice controller test completed successfully!")
        
    except Exception as e:
        print(f"❌ Error during voice controller test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()