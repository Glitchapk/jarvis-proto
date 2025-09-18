#!/usr/bin/env python3
"""
Optimized Audio Handler for Jarvis AI Agent
Provides smooth audio level detection for the voice sphere animation
"""
import threading
import time
import queue
import numpy as np
from typing import Optional, Callable
from src.warning_suppressor import suppress_all_warnings

suppress_all_warnings()

# Try to import audio libraries with fallbacks
try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False

try:
    import speech_recognition as sr
    SR_AVAILABLE = True
except ImportError:
    SR_AVAILABLE = False


class OptimizedAudioHandler:
    """High-performance audio handler for real-time voice visualization"""
    
    def __init__(self, callback: Optional[Callable[[float], None]] = None):
        self.callback = callback
        self.is_listening = False
        self.audio_thread = None
        self.shutdown_event = threading.Event()
        
        # Audio parameters optimized for performance
        self.sample_rate = 16000  # Lower sample rate for better performance
        self.chunk_size = 1024    # Smaller chunks for responsiveness
        self.format = pyaudio.paInt16 if PYAUDIO_AVAILABLE else None
        
        # Audio processing
        self.audio_queue = queue.Queue(maxsize=10)
        self.level_history = []
        self.max_history = 10
        
        # Initialize audio system
        self.audio = None
        self.stream = None
        self.init_audio_system()
    
    def init_audio_system(self):
        """Initialize audio system with error handling"""
        if not PYAUDIO_AVAILABLE:
            print("⚠️  PyAudio not available - using simulated audio levels")
            return
        
        try:
            self.audio = pyaudio.PyAudio()
            print("✅ Audio system initialized successfully")
        except Exception as e:
            print(f"⚠️  Audio initialization failed: {e}")
            self.audio = None
    
    def start_listening(self) -> bool:
        """Start audio level monitoring"""
        if self.is_listening:
            return True
        
        self.is_listening = True
        self.shutdown_event.clear()
        
        # Start audio monitoring thread
        self.audio_thread = threading.Thread(
            target=self._audio_monitoring_loop,
            name="AudioMonitor",
            daemon=True
        )
        self.audio_thread.start()
        
        print("🎤 Audio monitoring started")
        return True
    
    def stop_listening(self):
        """Stop audio level monitoring"""
        if not self.is_listening:
            return
        
        self.is_listening = False
        self.shutdown_event.set()
        
        # Close audio stream
        if self.stream:
            try:
                self.stream.stop_stream()
                self.stream.close()
                self.stream = None
            except Exception:
                pass
        
        # Wait for thread to finish
        if self.audio_thread and self.audio_thread.is_alive():
            self.audio_thread.join(timeout=2.0)
        
        print("🔇 Audio monitoring stopped")
    
    def _audio_monitoring_loop(self):
        """Main audio monitoring loop"""
        if self.audio and PYAUDIO_AVAILABLE:
            self._real_audio_monitoring()
        else:
            self._simulated_audio_monitoring()
    
    def _real_audio_monitoring(self):
        """Real audio monitoring using PyAudio"""
        try:
            # Open audio stream
            self.stream = self.audio.open(
                format=self.format,
                channels=1,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size,
                stream_callback=None
            )
            
            print("🎤 Real-time audio monitoring active")
            
            while self.is_listening and not self.shutdown_event.is_set():
                try:
                    # Read audio data
                    data = self.stream.read(self.chunk_size, exception_on_overflow=False)
                    
                    # Convert to numpy array
                    audio_data = np.frombuffer(data, dtype=np.int16)
                    
                    # Calculate RMS (Root Mean Square) for audio level
                    rms = np.sqrt(np.mean(audio_data**2))
                    
                    # Normalize to 0-1 range
                    level = min(1.0, rms / 3000.0)  # Adjust sensitivity
                    
                    # Apply smoothing
                    level = self._smooth_audio_level(level)
                    
                    # Send to callback
                    if self.callback:
                        self.callback(level)
                    
                    # Small delay to prevent excessive CPU usage
                    time.sleep(0.01)  # 100 FPS max
                    
                except Exception as e:
                    if self.is_listening:  # Only log if still supposed to be listening
                        print(f"⚠️  Audio read error: {e}")
                    break
                    
        except Exception as e:
            print(f"❌ Audio stream error: {e}")
            self._simulated_audio_monitoring()
    
    def _simulated_audio_monitoring(self):
        """Simulated audio monitoring for demonstration"""
        print("🎭 Using simulated audio levels")
        
        import random
        import math
        
        time_counter = 0
        
        while self.is_listening and not self.shutdown_event.is_set():
            # Generate realistic audio level patterns
            base_level = 0.1  # Background noise
            
            # Add some periodic patterns
            wave1 = 0.3 * math.sin(time_counter * 0.1)
            wave2 = 0.2 * math.sin(time_counter * 0.05)
            random_noise = random.uniform(-0.1, 0.1)
            
            # Occasional "speech" bursts
            if random.random() < 0.02:  # 2% chance per frame
                burst = random.uniform(0.5, 1.0)
            else:
                burst = 0
            
            level = max(0, min(1.0, base_level + wave1 + wave2 + random_noise + burst))
            
            # Apply smoothing
            level = self._smooth_audio_level(level)
            
            # Send to callback
            if self.callback:
                self.callback(level)
            
            time_counter += 1
            time.sleep(0.05)  # 20 FPS for simulation
    
    def _smooth_audio_level(self, level: float) -> float:
        """Apply smoothing to audio levels for better animation"""
        self.level_history.append(level)
        
        # Keep only recent history
        if len(self.level_history) > self.max_history:
            self.level_history.pop(0)
        
        # Return weighted average (more weight to recent values)
        if len(self.level_history) == 1:
            return level
        
        weights = [i + 1 for i in range(len(self.level_history))]
        weighted_sum = sum(level * weight for level, weight in zip(self.level_history, weights))
        total_weight = sum(weights)
        
        return weighted_sum / total_weight
    
    def get_current_level(self) -> float:
        """Get current audio level"""
        if self.level_history:
            return self.level_history[-1]
        return 0.0
    
    def cleanup(self):
        """Cleanup audio resources"""
        self.stop_listening()
        
        if self.audio:
            try:
                self.audio.terminate()
            except Exception:
                pass
            self.audio = None
        
        print("🧹 Audio handler cleaned up")


# Test the audio handler
def test_audio_handler():
    """Test function for the audio handler"""
    def audio_callback(level):
        bar = "█" * int(level * 20)
        print(f"\rAudio Level: {level:.2f} |{bar:<20}|", end="", flush=True)
    
    handler = OptimizedAudioHandler(callback=audio_callback)
    
    try:
        handler.start_listening()
        print("Testing audio handler for 10 seconds...")
        time.sleep(10)
    except KeyboardInterrupt:
        print("\nTest interrupted")
    finally:
        handler.cleanup()


if __name__ == "__main__":
    test_audio_handler()