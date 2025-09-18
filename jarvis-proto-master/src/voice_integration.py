#!/usr/bin/env python3
"""
Voice Integration Module for Jarvis AI
Connects enhanced voice controller with the main GUI
"""
import time
import threading
import queue
import random
import logging
from typing import Optional, Callable, Dict, Any, List

from PyQt5.QtCore import QObject, pyqtSignal, QThread, Qt, QTimer

from src.warning_suppressor import suppress_all_warnings
suppress_all_warnings()

# Import the enhanced voice controller
from src.enhanced_voice_controller import (
    EnhancedVoiceController, 
    VoiceEvent, 
    SPEECH_RECOGNITION_AVAILABLE,
    PYTTSX3_AVAILABLE,
    GTTS_AVAILABLE,
    AZURE_SPEECH_AVAILABLE,
    FUZZYWUZZY_AVAILABLE
)


class VoiceSignals(QObject):
    """Qt signals for voice events to communicate with GUI"""
    wake_word_detected = pyqtSignal(object)  # VoiceEvent
    command_received = pyqtSignal(object)    # VoiceEvent
    speech_started = pyqtSignal()
    speech_finished = pyqtSignal()
    voice_error = pyqtSignal(str)
    voice_status = pyqtSignal(str)
    voice_level = pyqtSignal(float)  # 0.0 to 1.0 voice level for animation


class JarvisVoiceManager(QObject):
    """
    Manages the enhanced voice controller integration with the GUI
    Provides signals for GUI updates and handles voice events
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Set up signals
        self.signals = VoiceSignals()
        
        # Voice controller setup
        self.voice_controller = None
        self._initialize_voice_controller()
        
        # Voice activity simulation for GUI when no real mic data
        self._setup_voice_activity_simulation()
        
        # Status tracking
        self.is_listening = False
        self.is_speaking = False
        self.pending_command_queue = queue.Queue()
        
        # Audio level tracking for visualization
        self.current_voice_level = 0.0
        self.voice_level_timer = QTimer()
        self.voice_level_timer.timeout.connect(self._update_voice_level)
        self.voice_level_timer.start(16)  # ~60fps updates
        
        print("✅ Jarvis Voice Manager initialized")
    
    def _initialize_voice_controller(self):
        """Initialize the enhanced voice controller"""
        try:
            # Create voice controller with event callback
            self.voice_controller = EnhancedVoiceController(
                event_callback=self._handle_voice_event
            )
            
            # Check capabilities
            self.capabilities = self.voice_controller.get_capabilities()
            
            # Log available capabilities
            caps_str = ", ".join([k for k, v in self.capabilities.items() if v])
            print(f"🎤 Voice capabilities: {caps_str}")
            
            if not self.capabilities["speech_recognition"]:
                self.signals.voice_status.emit("Speech recognition not available")
                print("⚠️ Speech recognition not available")
            
        except Exception as e:
            self.voice_controller = None
            self.signals.voice_error.emit(f"Voice controller initialization failed: {e}")
            print(f"❌ Voice controller initialization failed: {e}")
    
    def _setup_voice_activity_simulation(self):
        """Set up voice activity simulation for UI when no real mic data"""
        self.simulate_voice = not (self.voice_controller and 
                                  self.voice_controller.is_available())
        self.voice_simulation_mode = False
    
    def _handle_voice_event(self, event: VoiceEvent):
        """Handle voice events from the voice controller"""
        if event.event_type == 'wake_word':
            print(f"🔔 Wake word detected: {event.data} ({event.confidence:.2f})")
            self._set_voice_level(0.8)  # Spike the visualization
            self.signals.wake_word_detected.emit(event)
            
        elif event.event_type == 'command':
            print(f"🎙️ Command received: {event.data}")
            self._set_voice_level(0.7)  # Show voice activity
            self.signals.command_received.emit(event)
            
            # Queue the command for processing
            self.pending_command_queue.put(event.data)
            
        elif event.event_type == 'error':
            self.signals.voice_error.emit(f"Voice error: {event.data}")
    
    def start_listening(self) -> bool:
        """Start voice recognition and wake word detection"""
        if not self.voice_controller:
            self.signals.voice_error.emit("Voice controller not available")
            return False
        
        if not self.is_listening:
            success = self.voice_controller.start_continuous_listening()
            if success:
                self.is_listening = True
                self.signals.voice_status.emit("Listening for wake word")
                
                # Start simulation if needed
                if self.simulate_voice:
                    self.voice_simulation_mode = True
            else:
                self.signals.voice_error.emit("Failed to start listening")
            return success
        return True
    
    def stop_listening(self):
        """Stop voice recognition"""
        if self.voice_controller and self.is_listening:
            self.voice_controller.stop_continuous_listening()
            self.is_listening = False
            self.signals.voice_status.emit("Voice recognition stopped")
            
            # Stop simulation
            self.voice_simulation_mode = False
    
    def speak(self, text: str, engine: str = None):
        """Speak text using the enhanced TTS engine"""
        if not self.voice_controller:
            self.signals.voice_error.emit("Voice controller not available")
            return
        
        try:
            # Signal that speech is starting
            self.is_speaking = True
            self.signals.speech_started.emit()
            
            # Speak in a separate thread to avoid blocking the UI
            threading.Thread(
                target=self._speak_threaded,
                args=(text, engine),
                daemon=True
            ).start()
            
        except Exception as e:
            self.signals.voice_error.emit(f"Speech error: {e}")
            self.is_speaking = False
            self.signals.speech_finished.emit()
    
    def _speak_threaded(self, text: str, engine: str = None):
        """Speak text in a separate thread"""
        try:
            # Simulate voice levels during speech
            self._start_speech_animation()
            
            # Actually speak
            self.voice_controller.speak(text, engine)
            
            # Allow animation to complete
            time.sleep(0.5)
            
        except Exception as e:
            self.signals.voice_error.emit(f"Speech error: {e}")
        finally:
            # Signal that speech is finished
            self.is_speaking = False
            self.signals.speech_finished.emit()
    
    def _start_speech_animation(self):
        """Start animation for speech visualization"""
        # This will trigger more frequent voice level updates
        self.voice_simulation_mode = True
    
    def _update_voice_level(self):
        """Update voice activity level for visualization"""
        if self.is_speaking:
            # Generate dynamic voice levels during speech
            target = random.uniform(0.3, 0.95)
            # Smooth transition
            self._set_voice_level(target)
        elif self.voice_simulation_mode:
            # Background ambient simulation (subtle movement)
            self._set_voice_level(random.uniform(0.05, 0.15))
        else:
            # Idle state - minimal movement
            self._set_voice_level(0.02)
    
    def _set_voice_level(self, level: float):
        """Set voice level with smoothing for natural animation"""
        # Smooth transition - 30% of the way to target
        self.current_voice_level = self.current_voice_level * 0.7 + level * 0.3
        self.signals.voice_level.emit(self.current_voice_level)
    
    def test_voice_system(self) -> bool:
        """Test the voice system with sample phrases"""
        if not self.voice_controller:
            self.signals.voice_error.emit("Voice controller not available")
            return False
        
        try:
            return self.voice_controller.test_voice_system()
        except Exception as e:
            self.signals.voice_error.emit(f"Voice test failed: {e}")
            return False
    
    def configure_voice(self, **kwargs):
        """Configure voice settings"""
        if not self.voice_controller:
            self.signals.voice_error.emit("Voice controller not available")
            return
        
        try:
            self.voice_controller.configure_voice_settings(**kwargs)
        except Exception as e:
            self.signals.voice_error.emit(f"Voice configuration failed: {e}")
    
    def get_next_command(self) -> Optional[str]:
        """Get the next pending voice command"""
        try:
            return self.pending_command_queue.get_nowait()
        except queue.Empty:
            return None
    
    def cleanup(self):
        """Clean up voice resources"""
        try:
            self.stop_listening()
            if self.voice_controller:
                self.voice_controller.cleanup()
            self.voice_level_timer.stop()
        except Exception as e:
            print(f"⚠️ Voice cleanup error: {e}")


class VoiceIntegrationManager:
    """
    Singleton-like manager to provide global access to the voice system
    """
    _instance = None
    
    @classmethod
    def initialize(cls, parent=None):
        """Initialize the voice manager"""
        if cls._instance is None:
            cls._instance = JarvisVoiceManager(parent)
        return cls._instance
    
    @classmethod
    def get_instance(cls):
        """Get the voice manager instance"""
        if cls._instance is None:
            raise RuntimeError("Voice manager not initialized")
        return cls._instance
    
    @classmethod
    def cleanup(cls):
        """Clean up voice resources"""
        if cls._instance:
            cls._instance.cleanup()
            cls._instance = None


# Simple test to verify the voice integration
def test_voice_integration():
    """Test the voice integration"""
    from PyQt5.QtWidgets import QApplication
    import sys
    
    # Create Qt application
    app = QApplication(sys.argv)
    
    # Initialize voice manager
    voice_manager = VoiceIntegrationManager.initialize()
    
    # Setup signal handlers
    def on_wake_word(event):
        print(f"🔔 Wake word detected in test: {event.data}")
        voice_manager.speak("Yes, I am listening.")
    
    def on_command(event):
        print(f"🎙️ Command received in test: {event.data}")
        voice_manager.speak(f"I heard you say: {event.data}")
    
    def on_status(status):
        print(f"📊 Status: {status}")
    
    def on_error(error):
        print(f"❌ Error: {error}")
    
    def on_voice_level(level):
        # Print voice level occasionally
        if random.random() < 0.01:
            print(f"🔊 Voice level: {level:.2f}")
    
    # Connect signals
    voice_manager.signals.wake_word_detected.connect(on_wake_word)
    voice_manager.signals.command_received.connect(on_command)
    voice_manager.signals.voice_status.connect(on_status)
    voice_manager.signals.voice_error.connect(on_error)
    voice_manager.signals.voice_level.connect(on_voice_level)
    
    # Test the voice system
    voice_manager.test_voice_system()
    
    # Start listening
    voice_manager.start_listening()
    
    # Run the application for 30 seconds
    timer = QTimer()
    timer.timeout.connect(app.quit)
    timer.start(30000)
    
    # Start event loop
    app.exec_()
    
    # Cleanup
    VoiceIntegrationManager.cleanup()
    print("✅ Voice integration test completed")


if __name__ == "__main__":
    test_voice_integration()