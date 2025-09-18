#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.voice_controller import VoiceController

def speak_text(text):
    jarvis = VoiceController()
    if jarvis.is_available():
        print(f"🎤 JARVIS: {text}")
        jarvis.speak(text, async_mode=False)
    else:
        print("❌ Voice system not available")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        text = " ".join(sys.argv[1:])
        speak_text(text)
    else:
        speak_text("Hello, sir. JARVIS at your service.")