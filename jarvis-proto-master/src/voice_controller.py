"""
Voice Controller Module for Jarvis AI Agent
Handles speech recognition, text-to-speech, and wake word detection
"""
import logging
import time
import threading
import queue
import asyncio
from typing import Optional, Callable, Dict, Any
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    logging.warning("SpeechRecognition not available. Voice input will be disabled.")

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    logging.warning("pyttsx3 not available. Voice output will be disabled.")

try:
    from fuzzywuzzy import process
    FUZZYWUZZY_AVAILABLE = True
except ImportError:
    FUZZYWUZZY_AVAILABLE = False
    logging.warning("fuzzywuzzy not available. Wake word detection accuracy may be reduced.")

from config.config import config


@dataclass
class VoiceEvent:
    """Voice event data structure"""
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


class VoiceController:
    """Real-time voice input and output controller for the Jarvis AI system"""
    
    def __init__(self, event_callback: Optional[Callable[[VoiceEvent], None]] = None):
        global TTS_AVAILABLE
        
        self.wake_word = config.get('voice.wake_word', 'jarvis')
        self.timeout = config.get('voice.timeout', 5)
        self.speech_rate = config.get('voice.speech_rate', 200)
        self.event_callback = event_callback
        
        # Real-time processing settings
        self.continuous_listening = config.get('voice.continuous_listening', True)
        self.wake_word_threshold = config.get('voice.wake_word_threshold', 0.8)
        self.audio_chunk_duration = config.get('voice.audio_chunk_duration', 1.0)
        self.silence_timeout = config.get('voice.silence_timeout', 2.0)
        
        # Threading and queue setup
        self.audio_queue = queue.Queue(maxsize=100)
        self.response_queue = queue.Queue(maxsize=10)
        self.executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="Voice")
        
        # Control flags
        self.listening = False
        self.processing = False
        self.shutdown_flag = threading.Event()
        
        # Thread references
        self.audio_thread = None
        self.processing_thread = None
        self.tts_thread = None
        
        # Initialize speech recognition
        if SPEECH_RECOGNITION_AVAILABLE:
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = config.get('voice.energy_threshold', 300)
            self.recognizer.dynamic_energy_threshold = config.get('voice.dynamic_energy_threshold', True)
            self.recognizer.pause_threshold = config.get('voice.pause_threshold', 0.8)
            self.recognizer.phrase_threshold = config.get('voice.phrase_threshold', 0.3)
            self._setup_microphone()
        else:
            self.recognizer = None
            logging.error("Speech recognition not available. Voice input disabled.")
        
        # Initialize text-to-speech
        if TTS_AVAILABLE:
            try:
                self.engine = pyttsx3.init()
                self._setup_tts()
                self.tts_lock = threading.Lock()  # Prevent concurrent TTS
            except Exception as e:
                logging.error(f"Error initializing TTS engine: {e}")
                self.engine = None
                TTS_AVAILABLE = False
        else:
            self.engine = None
    
    def _setup_microphone(self):
        """Setup microphone with error handling"""
        try:
            # Test microphone availability
            with sr.Microphone() as source:
                if config.get('voice.ambient_noise_adjustment', True):
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                    logging.info("Microphone initialized and calibrated for ambient noise")
        except Exception as e:
            logging.error(f"Error setting up microphone: {e}")
            logging.warning("Voice input may not work properly")
    
    def _setup_tts(self):
        """Setup text-to-speech engine"""
        try:
            if self.engine:
                # Set speech rate
                self.engine.setProperty('rate', self.speech_rate)
                
                # Try to set voice properties
                voices = self.engine.getProperty('voices')
                if voices:
                    # Prefer female voice if available
                    for voice in voices:
                        if 'female' in voice.name.lower():
                            self.engine.setProperty('voice', voice.id)
                            break
                    logging.info(f"TTS initialized with voice: {voice.name if 'voice' in locals() else 'default'}")
        except Exception as e:
            logging.error(f"Error setting up TTS: {e}")
    
    def start_continuous_listening(self) -> bool:
        """Start continuous listening in background threads"""
        if not SPEECH_RECOGNITION_AVAILABLE or not self.recognizer:
            logging.warning("Cannot start continuous listening - speech recognition unavailable")
            return False
        
        if self.listening:
            logging.warning("Continuous listening already active")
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
            
            logging.info("Continuous listening started")
            return True
            
        except Exception as e:
            logging.error(f"Failed to start continuous listening: {e}")
            self.listening = False
            return False
    
    def stop_continuous_listening(self):
        """Stop continuous listening and cleanup threads"""
        if not self.listening:
            return
        
        logging.info("Stopping continuous listening...")
        self.listening = False
        self.shutdown_flag.set()
        
        # Wait for threads to finish
        if self.audio_thread and self.audio_thread.is_alive():
            self.audio_thread.join(timeout=2.0)
        if self.processing_thread and self.processing_thread.is_alive():
            self.processing_thread.join(timeout=2.0)
        
        # Clear queues
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break
        
        logging.info("Continuous listening stopped")
    
    def _audio_capture_loop(self):
        """Continuous audio capture loop running in background thread"""
        logging.info("Audio capture loop started")
        
        try:
            with sr.Microphone() as source:
                # Initial calibration
                if config.get('voice.ambient_noise_adjustment', True):
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                    logging.info("Audio capture calibrated for ambient noise")
                
                while self.listening and not self.shutdown_flag.is_set():
                    try:
                        # Capture audio chunks continuously
                        audio = self.recognizer.listen(
                            source, 
                            timeout=0.5, 
                            phrase_time_limit=self.audio_chunk_duration
                        )
                        
                        # Queue audio for processing
                        if not self.audio_queue.full():
                            self.audio_queue.put(audio, timeout=0.1)
                        else:
                            # Drop oldest audio if queue is full
                            try:
                                self.audio_queue.get_nowait()
                                self.audio_queue.put(audio, timeout=0.1)
                            except queue.Empty:
                                pass
                            
                    except sr.WaitTimeoutError:
                        # No audio detected, continue listening
                        continue
                    except Exception as e:
                        if self.listening:
                            logging.warning(f"Audio capture error: {e}")
                        time.sleep(0.1)
                        
        except Exception as e:
            logging.error(f"Audio capture loop failed: {e}")
            self._emit_event(VoiceEvent(
                event_type='error',
                data=f"Audio capture failed: {e}"
            ))
        
        logging.info("Audio capture loop ended")
    
    def _audio_processing_loop(self):
        """Process captured audio chunks for wake word and commands"""
        logging.info("Audio processing loop started")
        wake_word_detected = False
        last_command_time = 0
        
        while self.listening and not self.shutdown_flag.is_set():
            try:
                # Get audio from queue
                audio = self.audio_queue.get(timeout=0.5)
                
                # Process audio in executor to avoid blocking
                future = self.executor.submit(self._process_audio_chunk, audio, wake_word_detected)
                
                try:
                    result = future.result(timeout=2.0)  # 2 second timeout for processing
                    
                    if result:
                        event_type, text, confidence = result
                        
                        if event_type == 'wake_word':
                            wake_word_detected = True
                            last_command_time = time.time()
                            self._emit_event(VoiceEvent(
                                event_type='wake_word',
                                data=text,
                                confidence=confidence
                            ))
                            logging.info(f"Wake word detected: {text} (confidence: {confidence:.2f})")
                            
                        elif event_type == 'command' and wake_word_detected:
                            # Reset wake word state after successful command
                            wake_word_detected = False
                            self._emit_event(VoiceEvent(
                                event_type='command',
                                data=text,
                                confidence=confidence
                            ))
                            logging.info(f"Command received: {text}")
                        
                        # Reset wake word state if too much time has passed
                        if wake_word_detected and (time.time() - last_command_time) > self.silence_timeout:
                            wake_word_detected = False
                            logging.debug("Wake word state reset due to timeout")
                
                except Exception as e:
                    # Suppress frequent timeout messages to avoid spam
                    if "timeout" not in str(e).lower():
                        logging.warning(f"Audio processing error: {e}")
                    future.cancel()
                    
            except queue.Empty:
                continue
            except Exception as e:
                if self.listening:
                    logging.warning(f"Audio processing error: {e}")
                time.sleep(0.1)
        
        logging.info("Audio processing loop ended")
    
    def _process_audio_chunk(self, audio, listening_for_command: bool) -> Optional[tuple]:
        """Process a single audio chunk for speech recognition"""
        try:
            # Recognize speech
            text = self.recognizer.recognize_google(audio).lower().strip()
            
            if not text:
                return None
            
            # Check for wake word if not already detected
            if not listening_for_command:
                if self._is_wake_word(text):
                    confidence = self._calculate_wake_word_confidence(text)
                    if confidence >= self.wake_word_threshold:
                        return ('wake_word', text, confidence)
            
            # If listening for command after wake word
            elif listening_for_command:
                return ('command', text, 1.0)
            
            return None
            
        except sr.UnknownValueError:
            # Speech was unintelligible
            return None
        except sr.RequestError as e:
            # Suppress frequent connection errors to avoid spam
            error_str = str(e).lower()
            if "connection" not in error_str and "timeout" not in error_str:
                logging.warning(f"Speech recognition service error: {e}")
            return None
        except Exception as e:
            logging.warning(f"Audio processing error: {e}")
            return None
    
    def _is_wake_word(self, text: str) -> bool:
        """Check if text contains the wake word"""
        if FUZZYWUZZY_AVAILABLE:
            from fuzzywuzzy import process
            # Use fuzzy matching for better accuracy
            words = text.split()
            for word in words:
                match = process.extractOne(self.wake_word, [word])
                if match and match[1] >= 80:  # 80% similarity threshold
                    return True
            return False
        else:
            # Simple substring matching
            return self.wake_word in text
    
    def _calculate_wake_word_confidence(self, text: str) -> float:
        """Calculate confidence score for wake word detection"""
        if FUZZYWUZZY_AVAILABLE:
            from fuzzywuzzy import process
            words = text.split()
            max_confidence = 0
            for word in words:
                match = process.extractOne(self.wake_word, [word])
                if match:
                    max_confidence = max(max_confidence, match[1] / 100.0)
            return max_confidence
        else:
            # Simple binary confidence
            return 1.0 if self.wake_word in text else 0.0
    
    def _emit_event(self, event: VoiceEvent):
        """Emit voice event to callback if available"""
        if self.event_callback:
            try:
                self.event_callback(event)
            except Exception as e:
                logging.error(f"Error in voice event callback: {e}")
    
    def listen_for_wake_word(self) -> bool:
        """
        Listen for the wake word
        Returns True if wake word is detected, False otherwise
        """
        if not SPEECH_RECOGNITION_AVAILABLE or not self.recognizer:
            logging.warning("Speech recognition not available")
            return False
        
        try:
            with sr.Microphone() as source:
                logging.debug("Listening for wake word...")
                
                # Adjust for ambient noise if configured
                if config.get('voice.ambient_noise_adjustment', True):
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Listen for audio
                audio = self.recognizer.listen(source, timeout=self.timeout, phrase_time_limit=3)
                
                try:
                    # Recognize speech
                    command = self.recognizer.recognize_google(audio).lower()
                    logging.debug(f"Heard: '{command}'")
                    
                    # Check for wake word
                    if FUZZYWUZZY_AVAILABLE:
                        # Use fuzzy matching for better accuracy
                        match = process.extractOne(self.wake_word, [command])
                        if match and match[1] >= 80:  # 80% similarity threshold
                            logging.info(f"Wake word detected! (confidence: {match[1]}%)")
                            return True
                    else:
                        # Simple substring matching
                        if self.wake_word in command:
                            logging.info("Wake word detected!")
                            return True
                    
                    return False
                    
                except sr.UnknownValueError:
                    # Speech was unintelligible
                    return False
                    
        except sr.WaitTimeoutError:
            # No speech detected within timeout
            return False
            
        except sr.RequestError as e:
            logging.error(f"Error with speech recognition service: {e}")
            return False
            
        except Exception as e:
            logging.error(f"Unexpected error in wake word detection: {e}")
            return False
    
    def listen(self) -> Optional[str]:
        """
        Listen for a command after wake word detection
        Returns the recognized command or None if nothing was understood
        """
        if not SPEECH_RECOGNITION_AVAILABLE or not self.recognizer:
            # Fallback to text input when voice is not available
            try:
                return input("Voice not available. Please type your command: ").strip()
            except (KeyboardInterrupt, EOFError):
                return None
        
        try:
            with sr.Microphone() as source:
                logging.info("Listening for command...")
                
                # Adjust for ambient noise
                if config.get('voice.ambient_noise_adjustment', True):
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Listen for the command with a longer timeout
                audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=5)
                
                # Recognize the command
                command = self.recognizer.recognize_google(audio)
                logging.info(f"User said: {command}")
                return command
                
        except sr.UnknownValueError:
            logging.warning("Sorry, I didn't understand that.")
            return None
            
        except sr.WaitTimeoutError:
            logging.warning("No command detected within timeout.")
            return None
            
        except sr.RequestError as e:
            logging.error(f"Error with speech recognition service: {e}")
            return None
            
        except Exception as e:
            logging.error(f"Unexpected error during listening: {e}")
            return None
    
    def speak(self, text: str, emotional_tone: str = "neutral", async_mode: bool = True) -> bool:
        """
        Convert text to speech with optional async processing
        Args:
            text: Text to speak
            emotional_tone: Emotional tone (neutral, excited, calm)
            async_mode: If True, speak asynchronously to avoid blocking
        Returns:
            True if speech was initiated successfully, False otherwise
        """
        if not text or not text.strip():
            return False
        
        # Log what we're about to say
        logging.info(f"Speaking: {text[:50]}{'...' if len(text) > 50 else ''} (tone: {emotional_tone})")
        
        if async_mode and hasattr(self, 'executor'):
            # Queue TTS for async processing
            future = self.executor.submit(self._speak_sync, text, emotional_tone)
            return True
        else:
            # Synchronous TTS
            return self._speak_sync(text, emotional_tone)
    
    def _speak_sync(self, text: str, emotional_tone: str = "neutral") -> bool:
        """Synchronous text-to-speech implementation"""
        # Try TTS first
        if TTS_AVAILABLE and self.engine:
            with self.tts_lock:
                try:
                    # Adjust speech rate based on emotional tone
                    current_rate = self.engine.getProperty('rate')
                    
                    if emotional_tone == "excited":
                        self.engine.setProperty('rate', current_rate + 30)
                    elif emotional_tone == "calm":
                        self.engine.setProperty('rate', current_rate - 20)
                    
                    # Speak the text
                    self.engine.say(text)
                    self.engine.runAndWait()
                    
                    # Reset rate to default
                    self.engine.setProperty('rate', self.speech_rate)
                    
                    return True
                    
                except Exception as e:
                    logging.error(f"Error in text-to-speech: {e}")
        
        # Fallback to console output
        print(f"Jarvis: {text}")
        return False
    
    def queue_response(self, text: str, priority: int = 0):
        """Queue a response for speaking with priority"""
        try:
            self.response_queue.put((priority, time.time(), text), timeout=0.1)
        except queue.Full:
            logging.warning("Response queue full, dropping oldest response")
            try:
                self.response_queue.get_nowait()
                self.response_queue.put((priority, time.time(), text), timeout=0.1)
            except queue.Empty:
                pass
    
    def _process_response_queue(self):
        """Process queued responses in priority order"""
        responses = []
        
        # Collect all queued responses
        while True:
            try:
                response = self.response_queue.get_nowait()
                responses.append(response)
            except queue.Empty:
                break
        
        # Sort by priority (higher priority first), then by timestamp
        responses.sort(key=lambda x: (-x[0], x[1]))
        
        # Speak responses in order
        for priority, timestamp, text in responses:
            if not self.shutdown_flag.is_set():
                self._speak_sync(text)
    
    def listen_for_wake_word(self) -> bool:
        """Legacy method for backward compatibility - single wake word detection"""
        if not SPEECH_RECOGNITION_AVAILABLE or not self.recognizer:
            logging.warning("Speech recognition not available")
            return False
        
        try:
            with sr.Microphone() as source:
                logging.debug("Listening for wake word...")
                
                # Adjust for ambient noise if configured
                if config.get('voice.ambient_noise_adjustment', True):
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Listen for audio
                audio = self.recognizer.listen(source, timeout=self.timeout, phrase_time_limit=3)
                
                try:
                    # Recognize speech
                    command = self.recognizer.recognize_google(audio).lower()
                    logging.debug(f"Heard: '{command}'")
                    
                    # Check for wake word
                    if self._is_wake_word(command):
                        confidence = self._calculate_wake_word_confidence(command)
                        if confidence >= 0.8:  # Legacy threshold
                            logging.info(f"Wake word detected! (confidence: {confidence:.2f})")
                            return True
                    
                    return False
                    
                except sr.UnknownValueError:
                    # Speech was unintelligible
                    return False
                    
        except sr.WaitTimeoutError:
            # No speech detected within timeout
            return False
            
        except sr.RequestError as e:
            logging.error(f"Error with speech recognition service: {e}")
            return False
            
        except Exception as e:
            logging.error(f"Unexpected error in wake word detection: {e}")
            return False
    
    def listen(self) -> Optional[str]:
        """
        Legacy method for backward compatibility - listen for a single command
        Returns the recognized command or None if nothing was understood
        """
        if not SPEECH_RECOGNITION_AVAILABLE or not self.recognizer:
            # Fallback to text input when voice is not available
            try:
                return input("Voice not available. Please type your command: ").strip()
            except (KeyboardInterrupt, EOFError):
                return None
        
        try:
            with sr.Microphone() as source:
                logging.info("Listening for command...")
                
                # Adjust for ambient noise
                if config.get('voice.ambient_noise_adjustment', True):
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Listen for the command with a longer timeout
                audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=5)
                
                # Recognize the command
                command = self.recognizer.recognize_google(audio)
                logging.info(f"User said: {command}")
                return command
                
        except sr.UnknownValueError:
            logging.warning("Sorry, I didn't understand that.")
            return None
            
        except sr.WaitTimeoutError:
            logging.warning("No command detected within timeout.")
            return None
            
        except sr.RequestError as e:
            logging.error(f"Error with speech recognition service: {e}")
            return None
            
        except Exception as e:
            logging.error(f"Unexpected error during listening: {e}")
            return None
    
    def is_available(self) -> bool:
        """Check if voice capabilities are available"""
        return SPEECH_RECOGNITION_AVAILABLE and TTS_AVAILABLE
    
    def is_listening(self) -> bool:
        """Check if continuous listening is active"""
        return self.listening
    
    def get_capabilities(self) -> dict:
        """Get current voice capabilities"""
        return {
            "speech_recognition": SPEECH_RECOGNITION_AVAILABLE,
            "text_to_speech": TTS_AVAILABLE,
            "fuzzy_matching": FUZZYWUZZY_AVAILABLE,
            "microphone_available": self.recognizer is not None,
            "tts_engine_available": self.engine is not None,
            "continuous_listening": self.continuous_listening,
            "listening_active": self.listening
        }
    
    def test_voice_system(self) -> bool:
        """Test the voice system components"""
        logging.info("Testing voice system...")
        
        # Test TTS
        if not self.speak("Voice system test", "neutral", async_mode=False):
            logging.error("TTS test failed")
            return False
        
        # Test microphone (basic check)
        if not self.recognizer:
            logging.error("Microphone test failed - no recognizer available")
            return False
        
        try:
            with sr.Microphone() as source:
                logging.info("Microphone test - say something...")
                audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=2)
                test_result = self.recognizer.recognize_google(audio)
                logging.info(f"Microphone test successful: heard '{test_result}'")
                return True
        except Exception as e:
            logging.error(f"Microphone test failed: {e}")
            return False
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics for monitoring"""
        return {
            "audio_queue_size": self.audio_queue.qsize(),
            "response_queue_size": self.response_queue.qsize(),
            "listening_active": self.listening,
            "processing_active": self.processing,
            "threads_alive": {
                "audio_capture": self.audio_thread.is_alive() if self.audio_thread else False,
                "audio_processing": self.processing_thread.is_alive() if self.processing_thread else False
            }
        }
    
    def cleanup(self):
        """Cleanup resources and stop all processing"""
        logging.info("Cleaning up VoiceController resources...")
        
        # Stop continuous listening
        self.stop_continuous_listening()
        
        # Shutdown executor
        if hasattr(self, 'executor'):
            self.executor.shutdown(wait=True)
        
        # Cleanup TTS engine
        if self.engine:
            try:
                self.engine.stop()
            except:
                pass
        
        logging.info("VoiceController cleanup completed")
    
    def __del__(self):
        """Destructor to ensure cleanup"""
        try:
            self.cleanup()
        except:
            pass
