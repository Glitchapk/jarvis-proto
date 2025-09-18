#!/usr/bin/env python3
"""
Enhanced Voice Controller for Jarvis AI Agent
Improved wake word detection with accent handling and Jarvis-like TTS
"""
import logging
import time
import threading
import queue
import re
import os
import tempfile
import random
from typing import Optional, Callable, Dict, Any, List
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

try:
    from src.warning_suppressor import suppress_all_warnings
    suppress_all_warnings()
except ImportError:
    try:
        from warning_suppressor import suppress_all_warnings
        suppress_all_warnings()
    except ImportError:
        # Warning suppressor not available
        pass

# Import voice libraries with fallbacks
try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False

try:
    import azure.cognitiveservices.speech as speechsdk
    AZURE_SPEECH_AVAILABLE = True
except ImportError:
    AZURE_SPEECH_AVAILABLE = False

try:
    from gtts import gTTS
    import pygame
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

try:
    from fuzzywuzzy import fuzz
    FUZZYWUZZY_AVAILABLE = True
except ImportError:
    FUZZYWUZZY_AVAILABLE = False


@dataclass
class VoiceEvent:
    """Enhanced Voice event data structure"""
    event_type: str  # 'wake_word', 'command', 'silence', 'error'
    data: str = None
    confidence: float = 0.0
    timestamp: float = None
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()
        if self.metadata is None:
            self.metadata = {}


class FlexibleWakeWordDetector:
    """Advanced wake word detector that handles different accents and pronunciations"""
    
    def __init__(self, primary_wake_word: str = "jarvis", threshold: int = 80):
        self.primary_wake_word = primary_wake_word.lower()
        self.threshold = threshold  # Fuzzy matching threshold
        
        # Common variations and pronunciations of "Jarvis"
        self.wake_word_variations = [
            "jarvis", "jarves", "jervis", "jarvys", "jarwis", "jarviz",
            "jarfis", "javis", "jarviss", "jarvos", "garvis", "charvis",
            "harvis", "jarvis", "jarvis", "jarvis", "jaarviz", "jerviz",
            "jarvies", "jarvius", "jarvise", "jarvis", "jaervis", "yjarvis"
        ]
        
        # Phonetic variations
        self.phonetic_variations = [
            "jar vis", "jar-vis", "jar_vis", "j arvis", "ja rvis",
            "jarv is", "jarvi s", "jar wis", "jar vus", "jar vees"
        ]
        
        # All possible variations combined
        self.all_variations = self.wake_word_variations + self.phonetic_variations
        
        print(f"🎤 FlexibleWakeWordDetector initialized with {len(self.all_variations)} variations")
    
    def is_wake_word_detected(self, text: str) -> tuple[bool, float]:
        """
        Check if the text contains a wake word variation
        Returns: (is_detected, confidence_score)
        """
        if not text:
            return False, 0.0
        
        text_lower = text.lower().strip()
        
        # Direct exact match (highest confidence)
        if self.primary_wake_word in text_lower:
            return True, 100.0
        
        # Check variations with exact matching
        for variation in self.all_variations:
            if variation in text_lower:
                return True, 95.0
        
        # Fuzzy matching if available
        if FUZZYWUZZY_AVAILABLE:
            best_score = 0
            best_match = ""
            
            # Split text into words for individual matching
            words = re.findall(r'\w+', text_lower)
            
            for word in words:
                # Check against primary wake word
                score = fuzz.ratio(word, self.primary_wake_word)
                if score > best_score:
                    best_score = score
                    best_match = word
                
                # Check against variations
                for variation in self.wake_word_variations:
                    score = fuzz.ratio(word, variation)
                    if score > best_score:
                        best_score = score
                        best_match = word
                
                # Partial matching for compound pronunciations
                for phrase in self.phonetic_variations:
                    score = fuzz.partial_ratio(text_lower, phrase)
                    if score > best_score:
                        best_score = score
                        best_match = phrase
            
            if best_score >= self.threshold:
                print(f"👂 Wake word detected: '{best_match}' (confidence: {best_score}%)")
                return True, float(best_score)
        
        return False, 0.0


class EnhancedTTSEngine:
    """Enhanced TTS engine with multiple voice options including Jarvis-like voice"""
    
    def __init__(self):
        self.engines = {}
        self.current_engine = "pyttsx3"  # Default fallback
        self.voice_settings = {
            "rate": 190,  # Slightly slower for clarity
            "volume": 0.9,
            "voice_index": 0
        }
        
        self.initialize_engines()
    
    def initialize_engines(self):
        """Initialize all available TTS engines"""
        
        # Initialize Pyttsx3 (built-in Windows SAPI)
        if PYTTSX3_AVAILABLE:
            try:
                engine = pyttsx3.init()
                self.configure_pyttsx3_jarvis_voice(engine)
                self.engines["pyttsx3"] = engine
                print("✅ Pyttsx3 TTS engine initialized")
            except Exception as e:
                print(f"⚠️ Pyttsx3 initialization failed: {e}")
        
        # Initialize Azure Speech (premium quality)
        if AZURE_SPEECH_AVAILABLE:
            try:
                # You would need to set Azure Speech API key
                # self.engines["azure"] = self.setup_azure_speech()
                print("⚠️ Azure Speech available but requires API key")
            except Exception as e:
                print(f"⚠️ Azure Speech initialization failed: {e}")
        
        # Initialize Google TTS (good quality, requires internet)
        if GTTS_AVAILABLE:
            try:
                pygame.mixer.init()
                self.engines["gtts"] = "gtts_engine"
                print("✅ Google TTS engine initialized")
            except Exception as e:
                print(f"⚠️ Google TTS initialization failed: {e}")
    
    def configure_pyttsx3_jarvis_voice(self, engine):
        """Configure pyttsx3 to sound more like Jarvis"""
        try:
            # Get available voices
            voices = engine.getProperty('voices')
            
            # Look for the best voice (prefer male, British if available)
            best_voice = None
            for i, voice in enumerate(voices):
                voice_name = voice.name.lower() if voice.name else ""
                voice_id = voice.id.lower() if voice.id else ""
                
                # Prefer male voices
                if any(keyword in voice_name for keyword in ['male', 'david', 'james', 'mark', 'ryan']):
                    best_voice = voice.id
                    self.voice_settings["voice_index"] = i
                    print(f"🎙️ Selected voice: {voice.name}")
                    break
                
                # British voices
                elif any(keyword in voice_name for keyword in ['british', 'uk', 'english']):
                    best_voice = voice.id
                    self.voice_settings["voice_index"] = i
                    print(f"🎙️ Selected British voice: {voice.name}")
                    break
            
            # Apply voice settings
            if best_voice:
                engine.setProperty('voice', best_voice)
            
            # Jarvis-like settings
            engine.setProperty('rate', 185)  # Slightly slower, more authoritative
            engine.setProperty('volume', 0.95)  # Clear and confident
            
            print("🤖 Pyttsx3 configured for Jarvis-like voice")
            
        except Exception as e:
            print(f"⚠️ Voice configuration error: {e}")
    
    def speak(self, text: str, engine_preference: str = None):
        """Speak text using the specified or best available engine"""
        if not text or not text.strip():
            return
        
        # Clean and prepare text for Jarvis-like speech
        text = self.prepare_jarvis_text(text)
        
        engine_to_use = engine_preference or self.current_engine
        
        if engine_to_use == "pyttsx3" and "pyttsx3" in self.engines:
            self._speak_pyttsx3(text)
        elif engine_to_use == "gtts" and "gtts" in self.engines:
            self._speak_gtts(text)
        elif engine_to_use == "azure" and "azure" in self.engines:
            self._speak_azure(text)
        else:
            # Fallback to any available engine
            self._speak_fallback(text)
    
    def prepare_jarvis_text(self, text: str) -> str:
        """Prepare text to sound more like Jarvis"""
        # Add slight pauses for dramatic effect
        text = text.replace(", ", "... ")
        text = text.replace(".", "... ")
        
        # Jarvis-like phrases
        jarvis_replacements = {
            "I will": "I shall",
            "I'm": "I am",
            "can't": "cannot",
            "won't": "will not",
            "don't": "do not",
            "OK": "Very well",
            "Okay": "Very well",
            "Sure": "Certainly",
            "Yes": "Indeed",
            "Hello": "Good day"
        }
        
        for old, new in jarvis_replacements.items():
            text = text.replace(old, new)
        
        return text
    
    def _speak_pyttsx3(self, text: str):
        """Speak using pyttsx3"""
        try:
            engine = self.engines["pyttsx3"]
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"❌ Pyttsx3 speech error: {e}")
    
    def _speak_gtts(self, text: str):
        """Speak using Google TTS (more natural but requires internet)"""
        try:
            # Use British English for more Jarvis-like accent
            tts = gTTS(text=text, lang='en', tld='co.uk', slow=False)
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                tts.save(tmp_file.name)
                
                # Play the audio
                pygame.mixer.music.load(tmp_file.name)
                pygame.mixer.music.play()
                
                # Wait for playback to finish
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
                
                # Cleanup
                os.unlink(tmp_file.name)
                
        except Exception as e:
            print(f"❌ Google TTS error: {e}")
            # Fallback to pyttsx3
            self._speak_pyttsx3(text)
    
    def _speak_azure(self, text: str):
        """Speak using Azure Cognitive Services (requires API key)"""
        # Implementation would go here with Azure Speech SDK
        print("🔑 Azure Speech requires API key configuration")
        self._speak_pyttsx3(text)  # Fallback
    
    def _speak_fallback(self, text: str):
        """Fallback speech method"""
        if "pyttsx3" in self.engines:
            self._speak_pyttsx3(text)
        else:
            print(f"🔊 Would say: {text}")
    
    def set_voice_settings(self, rate: int = None, volume: float = None, voice_index: int = None):
        """Update voice settings"""
        if rate is not None:
            self.voice_settings["rate"] = rate
        if volume is not None:
            self.voice_settings["volume"] = volume
        if voice_index is not None:
            self.voice_settings["voice_index"] = voice_index
        
        # Apply settings to pyttsx3 if available
        if "pyttsx3" in self.engines:
            engine = self.engines["pyttsx3"]
            try:
                if rate is not None:
                    engine.setProperty('rate', rate)
                if volume is not None:
                    engine.setProperty('volume', volume)
                
                if voice_index is not None:
                    voices = engine.getProperty('voices')
                    if 0 <= voice_index < len(voices):
                        engine.setProperty('voice', voices[voice_index].id)
                        
                print(f"🎙️ Voice settings updated: rate={rate}, volume={volume}")
            except Exception as e:
                print(f"⚠️ Voice settings update failed: {e}")


class EnhancedVoiceController:
    """Enhanced voice controller with flexible wake word detection and better TTS"""
    
    def __init__(self, event_callback: Optional[Callable[[VoiceEvent], None]] = None):
        self.event_callback = event_callback
        
        # Enhanced wake word detection
        self.wake_word_detector = FlexibleWakeWordDetector()
        
        # Enhanced TTS
        self.tts_engine = EnhancedTTSEngine()
        
        # Voice recognition setup
        self.recognizer = None
        self.microphone = None
        self.setup_speech_recognition()
        
        # Threading and control
        self.listening = False
        self.processing = False
        self.shutdown_flag = threading.Event()
        self.audio_thread = None
        self.processing_thread = None
        
        # Audio processing queue
        self.audio_queue = queue.Queue(maxsize=50)
        self.executor = ThreadPoolExecutor(max_workers=3, thread_name_prefix="Voice")
        
        # Performance settings
        self.timeout = 2.0  # Reduced timeout for responsiveness
        self.phrase_threshold = 0.3
        self.energy_threshold = 300
        self.dynamic_energy_threshold = True
        
        print("✅ Enhanced Voice Controller initialized")
    
    def setup_speech_recognition(self):
        """Setup speech recognition with optimized settings"""
        if not SPEECH_RECOGNITION_AVAILABLE:
            print("❌ Speech recognition not available")
            return
        
        try:
            self.recognizer = sr.Recognizer()
            
            # Optimized settings for better wake word detection
            self.recognizer.energy_threshold = 300  # Fixed energy threshold
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.pause_threshold = 0.6  # Shorter pause threshold
            self.recognizer.phrase_threshold = 0.3  # Fixed phrase threshold  
            self.recognizer.non_speaking_duration = 0.5  # Faster response
            
            # Test microphone
            self.microphone = sr.Microphone()
            with self.microphone as source:
                print("🎤 Calibrating microphone for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                
            print("✅ Speech recognition configured")
            
        except Exception as e:
            print(f"❌ Speech recognition setup failed: {e}")
            self.recognizer = None
            self.microphone = None
    
    def start_continuous_listening(self) -> bool:
        """Start continuous listening with enhanced wake word detection"""
        if not self.recognizer or not self.microphone:
            print("❌ Cannot start listening - speech recognition not available")
            return False
        
        if self.listening:
            print("⚠️ Already listening")
            return True
        
        try:
            self.listening = True
            self.shutdown_flag.clear()
            
            # Start audio capture thread
            self.audio_thread = threading.Thread(
                target=self._audio_capture_loop,
                name="AudioCapture",
                daemon=True
            )
            self.audio_thread.start()
            
            # Start processing thread
            self.processing_thread = threading.Thread(
                target=self._audio_processing_loop,
                name="AudioProcessing", 
                daemon=True
            )
            self.processing_thread.start()
            
            print("🎤 Enhanced continuous listening started")
            return True
            
        except Exception as e:
            print(f"❌ Failed to start listening: {e}")
            self.listening = False
            return False
    
    def stop_continuous_listening(self):
        """Stop continuous listening"""
        if not self.listening:
            return
        
        print("🔇 Stopping continuous listening...")
        self.listening = False
        self.shutdown_flag.set()
        
        # Wait for threads to finish
        if self.audio_thread and self.audio_thread.is_alive():
            self.audio_thread.join(timeout=3.0)
        if self.processing_thread and self.processing_thread.is_alive():
            self.processing_thread.join(timeout=3.0)
        
        # Clear audio queue
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break
        
        print("🔇 Enhanced continuous listening stopped")
    
    def _audio_capture_loop(self):
        """Enhanced audio capture loop with better error handling"""
        print("🎤 Audio capture loop started")
        
        while self.listening and not self.shutdown_flag.is_set():
            try:
                # Listen for audio with shorter timeout for responsiveness
                with self.microphone as source:
                    # Quick ambient noise adjustment
                    if random.random() < 0.1:  # Occasionally re-adjust
                        self.recognizer.adjust_for_ambient_noise(source, duration=0.2)
                    
                    # Listen for audio
                    audio = self.recognizer.listen(
                        source, 
                        timeout=1.0,  # Quick timeout
                        phrase_time_limit=5.0  # Max phrase length
                    )
                    
                    # Queue audio for processing
                    try:
                        self.audio_queue.put(audio, timeout=0.1)
                    except queue.Full:
                        print("⚠️ Audio queue full, dropping audio")
                        
            except sr.WaitTimeoutError:
                # This is normal - just means no speech detected
                continue
            except Exception as e:
                if self.listening:
                    print(f"⚠️ Audio capture error: {e}")
                    time.sleep(0.5)  # Brief pause before retry
    
    def _audio_processing_loop(self):
        """Enhanced audio processing loop with flexible wake word detection"""
        print("🧠 Audio processing loop started")
        
        while self.listening and not self.shutdown_flag.is_set():
            try:
                # Get audio from queue
                audio = self.audio_queue.get(timeout=0.5)
                
                # Process audio in thread pool for performance
                self.executor.submit(self._process_audio, audio)
                
            except queue.Empty:
                continue
            except Exception as e:
                if self.listening:
                    print(f"⚠️ Audio processing error: {e}")
    
    def _process_audio(self, audio):
        """Process individual audio sample with enhanced wake word detection"""
        try:
            # Convert speech to text
            text = self.recognizer.recognize_google(audio, language="en-US")
            print(f"🎙️ Heard: '{text}'")
            
            # Check for wake word with flexible matching
            is_wake_word, confidence = self.wake_word_detector.is_wake_word_detected(text)
            
            if is_wake_word:
                # Wake word detected
                event = VoiceEvent(
                    event_type='wake_word',
                    data=self.wake_word_detector.primary_wake_word,
                    confidence=confidence/100.0,
                    metadata={'original_text': text, 'confidence': confidence}
                )
                
                if self.event_callback:
                    self.event_callback(event)
                
                # Now listen for the actual command
                self._listen_for_command()
            
        except sr.UnknownValueError:
            # No speech detected - this is normal
            pass
        except sr.RequestError as e:
            print(f"⚠️ Speech recognition service error: {e}")
        except Exception as e:
            print(f"❌ Audio processing error: {e}")
    
    def _listen_for_command(self):
        """Listen for command after wake word detection"""
        try:
            print("👂 Wake word detected! Listening for command...")
            
            with self.microphone as source:
                # Listen for the command with longer timeout
                audio = self.recognizer.listen(
                    source,
                    timeout=3.0,  # Longer timeout for command
                    phrase_time_limit=8.0
                )
                
                # Process command
                command = self.recognizer.recognize_google(audio, language="en-US")
                print(f"🎤 Command: '{command}'")
                
                # Send command event
                event = VoiceEvent(
                    event_type='command',
                    data=command,
                    confidence=1.0,
                    metadata={'wake_word_session': True}
                )
                
                if self.event_callback:
                    self.event_callback(event)
                
        except sr.WaitTimeoutError:
            print("⏰ Command timeout - no command received")
        except sr.UnknownValueError:
            print("❓ Could not understand command")
        except Exception as e:
            print(f"❌ Command processing error: {e}")
    
    def speak(self, text: str, engine: str = None):
        """Speak text using enhanced TTS"""
        if text and text.strip():
            self.tts_engine.speak(text, engine)
    
    def test_voice_system(self) -> bool:
        """Test the enhanced voice system"""
        try:
            print("🧪 Testing enhanced voice system...")
            
            # Test TTS
            self.speak("Good day. I am your enhanced Jarvis AI assistant. Voice systems are operational.")
            
            # Test wake word detection
            test_phrases = ["jarvis", "jarves", "jervis", "hey jarvis", "jarvis hello"]
            print("🔍 Testing wake word detection...")
            
            for phrase in test_phrases:
                is_detected, confidence = self.wake_word_detector.is_wake_word_detected(phrase)
                status = "✅" if is_detected else "❌"
                print(f"  {status} '{phrase}': {confidence}%")
            
            return True
            
        except Exception as e:
            print(f"❌ Voice system test failed: {e}")
            return False
    
    def is_available(self) -> bool:
        """Check if voice system is available"""
        return self.recognizer is not None and self.microphone is not None
    
    def get_capabilities(self) -> Dict[str, bool]:
        """Get voice system capabilities"""
        return {
            "speech_recognition": SPEECH_RECOGNITION_AVAILABLE and self.recognizer is not None,
            "text_to_speech": PYTTSX3_AVAILABLE or GTTS_AVAILABLE,
            "wake_word_detection": True,
            "flexible_wake_word": FUZZYWUZZY_AVAILABLE,
            "enhanced_tts": True,
            "azure_speech": AZURE_SPEECH_AVAILABLE,
            "google_tts": GTTS_AVAILABLE
        }
    
    def configure_voice_settings(self, **kwargs):
        """Configure voice settings"""
        self.tts_engine.set_voice_settings(**kwargs)
    
    def cleanup(self):
        """Cleanup voice controller resources"""
        self.stop_continuous_listening()
        self.executor.shutdown(wait=True)
        print("🧹 Enhanced voice controller cleaned up")


# Test the enhanced voice controller
def test_enhanced_voice_controller():
    """Test the enhanced voice controller"""
    def voice_event_handler(event: VoiceEvent):
        print(f"🔔 Voice Event: {event.event_type} - {event.data} (confidence: {event.confidence:.2f})")
    
    print("🧪 Testing Enhanced Voice Controller...")
    
    controller = EnhancedVoiceController(event_callback=voice_event_handler)
    
    # Test capabilities
    caps = controller.get_capabilities()
    print(f"📋 Capabilities: {caps}")
    
    # Test voice system
    controller.test_voice_system()
    
    # Test listening for 10 seconds
    if controller.is_available():
        print("🎤 Starting 10-second listening test...")
        controller.start_continuous_listening()
        time.sleep(10)
        controller.stop_continuous_listening()
    
    controller.cleanup()
    print("✅ Enhanced Voice Controller test complete")


if __name__ == "__main__":
    test_enhanced_voice_controller()