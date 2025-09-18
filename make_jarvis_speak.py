#!/usr/bin/env python3
"""
Make JARVIS speak with iconic phrases
"""
import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def main():
    print("🎤 Initializing JARVIS voice system...")
    
    try:
        from src.voice_controller import VoiceController
        
        # Initialize voice controller
        jarvis = VoiceController()
        
        if not jarvis.is_available():
            print("❌ Voice system not available")
            return
        
        print("✅ JARVIS voice system online!\n")
        
        # Iconic JARVIS phrases
        phrases = [
            "Good morning, sir. How may I assist you today?",
            "All systems operational and ready for your commands.",
            "I am JARVIS, your personal AI assistant.",
            "At your service, sir. What would you like me to do?",
            "Voice recognition system activated.",
            "Running diagnostics... All systems green.",
            "I'm here whenever you need me.",
            "Shall I continue with the demonstration?",
            "How may I be of assistance today?",
            "Welcome back. I trust you slept well?"
        ]
        
        print("🚀 JARVIS will now speak some iconic phrases:\n")
        
        for i, phrase in enumerate(phrases, 1):
            print(f"{i}. Speaking: '{phrase}'")
            
            # Make JARVIS speak (synchronous mode for demonstration)
            success = jarvis.speak(phrase, emotional_tone="neutral", async_mode=False)
            
            if success:
                print("   ✅ Spoken successfully")
            else:
                print("   ⚠️ Fallback to text display")
            
            time.sleep(1)  # Pause between phrases
            print()
        
        print("🎉 JARVIS demonstration complete!")
        
        # Interactive mode
        print("\n" + "="*50)
        print("💬 Interactive Mode - Type what you want JARVIS to say")
        print("(Type 'quit' to exit)\n")
        
        while True:
            try:
                user_input = input("Enter text for JARVIS to speak: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    jarvis.speak("Goodbye, sir. Until next time.", async_mode=False)
                    break
                
                if user_input:
                    print(f"🎤 JARVIS speaking: '{user_input}'")
                    jarvis.speak(user_input, async_mode=False)
                    print("✅ Complete\n")
                
            except KeyboardInterrupt:
                print("\n")
                jarvis.speak("Goodbye, sir.", async_mode=False)
                break
            except EOFError:
                break
        
        print("👋 JARVIS going offline...")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()