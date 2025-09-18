#!/usr/bin/env python3
"""
GPU-Accelerated Voice Processing for Jarvis
Uses Whisper for advanced speech recognition with GPU acceleration when available
"""

import os
import sys
import time
import threading
import queue
import tempfile
import io
from typing import Optional, Dict, Any, List, Tuple, Callable
from dataclasses import dataclass
import numpy as np

# Suppress warnings
try:
    from src.warning_suppressor import suppress_all_warnings
    suppress_all_warnings()
except ImportError:
    pass

# Audio processing libraries
try:
    import librosa
    import soundfile as sf
    import noisereduce as nr
    AUDIO_PROCESSING_AVAILABLE = True
except ImportError as e:
    AUDIO_PROCESSING_AVAILABLE = False
    print(f"⚠️ Audio processing libraries not available: {e}")

# Whisper for advanced speech recognition
try:
    import whisper
    import torch
    WHISPER_AVAILABLE = True
    CUDA_AVAILABLE = torch.cuda.is_available()
    print(f"🎙️ Whisper available, CUDA: {CUDA_AVAILABLE}")
except ImportError as e:
    WHISPER_AVAILABLE = False
    CUDA_AVAILABLE = False
    print(f"⚠️ Whisper not available: {e}")

# Traditional speech recognition fallback
try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False

# Voice Activity Detection
try:
    import webrtcvad
    VAD_AVAILABLE = True
except ImportError:
    VAD_AVAILABLE = False
    print("⚠️ WebRTC VAD not available, using basic VAD")


@dataclass
class VoiceProcessingResult:
    """Result from voice processing"""
    text: str
    confidence: float
    processing_time: float
    used_gpu: bool
    language: Optional[str] = None
    model_used: str = "unknown"
    audio_quality: float = 0.0


class AdvancedAudioProcessor:
    """Advanced audio preprocessing with noise reduction and enhancement"""
    
    def __init__(self):
        self.sample_rate = 16000  # Standard rate for speech recognition
        self.noise_reduction_enabled = AUDIO_PROCESSING_AVAILABLE
        
    def preprocess_audio(self, audio_data: np.ndarray, sample_rate: int) -> np.ndarray:
        """Advanced audio preprocessing"""
        try:
            # Resample if necessary
            if sample_rate != self.sample_rate:
                audio_data = librosa.resample(
                    audio_data, 
                    orig_sr=sample_rate, 
                    target_sr=self.sample_rate
                )
            
            # Normalize audio
            audio_data = librosa.util.normalize(audio_data)
            
            # Apply noise reduction if available
            if self.noise_reduction_enabled:
                try:
                    # Spectral gating noise reduction
                    audio_data = nr.reduce_noise(
                        y=audio_data, 
                        sr=self.sample_rate,
                        prop_decrease=0.8,
                        stationary=False
                    )
                except Exception as e:
                    print(f"⚠️ Noise reduction failed: {e}")
            
            # Apply pre-emphasis filter
            audio_data = librosa.effects.preemphasis(audio_data)
            
            return audio_data
            
        except Exception as e:
            print(f"❌ Audio preprocessing error: {e}")
            # Return normalized audio as fallback
            return audio_data / (np.max(np.abs(audio_data)) + 1e-7)
    
    def detect_voice_activity(self, audio_data: np.ndarray) -> List[Tuple[float, float]]:
        """Detect voice activity segments"""
        try:
            if VAD_AVAILABLE:
                # Use WebRTC VAD for more accurate detection
                return self._webrtc_vad(audio_data)
            else:
                # Use energy-based VAD
                return self._energy_based_vad(audio_data)
                
        except Exception as e:
            print(f"⚠️ VAD error: {e}")
            # Return entire audio as active
            return [(0.0, len(audio_data) / self.sample_rate)]
    
    def _energy_based_vad(self, audio_data: np.ndarray) -> List[Tuple[float, float]]:
        """Energy-based voice activity detection"""
        # Frame-based energy calculation
        frame_length = int(0.025 * self.sample_rate)  # 25ms frames
        hop_length = int(0.01 * self.sample_rate)     # 10ms hop
        
        # Calculate frame energy
        frames = librosa.util.frame(
            audio_data, 
            frame_length=frame_length, 
            hop_length=hop_length
        )
        energy = np.sum(frames**2, axis=0)
        
        # Threshold for voice activity
        threshold = np.mean(energy) + 0.5 * np.std(energy)
        
        # Find voice segments
        voice_frames = energy > threshold
        segments = []
        
        start = None
        for i, is_voice in enumerate(voice_frames):
            if is_voice and start is None:
                start = i * hop_length / self.sample_rate
            elif not is_voice and start is not None:
                end = i * hop_length / self.sample_rate
                if end - start > 0.1:  # Minimum 100ms segments
                    segments.append((start, end))
                start = None
        
        # Handle case where audio ends with voice
        if start is not None:
            segments.append((start, len(audio_data) / self.sample_rate))
        
        return segments if segments else [(0.0, len(audio_data) / self.sample_rate)]
    
    def calculate_audio_quality(self, audio_data: np.ndarray) -> float:
        """Calculate audio quality score (0-1)"""
        try:
            # Signal-to-noise ratio estimation
            # Calculate spectral centroid and bandwidth
            spectral_centroids = librosa.feature.spectral_centroid(
                y=audio_data, sr=self.sample_rate
            )[0]
            spectral_bandwidth = librosa.feature.spectral_bandwidth(
                y=audio_data, sr=self.sample_rate
            )[0]
            
            # Energy-based quality
            energy = np.sum(audio_data**2)
            
            # Quality score based on spectral features and energy
            quality = min(1.0, (np.mean(spectral_centroids) / 8000 + 
                              np.mean(spectral_bandwidth) / 4000 + 
                              min(energy * 10, 1.0)) / 3)
            
            return max(0.0, quality)
            
        except Exception:
            return 0.5  # Default quality score


class GPUWhisperProcessor:
    """GPU-accelerated Whisper speech recognition"""
    
    def __init__(self, model_size: str = "base"):
        self.model = None
        self.model_size = model_size
        self.device = "cuda" if CUDA_AVAILABLE else "cpu"
        self.model_loaded = False
        
        if WHISPER_AVAILABLE:
            self._load_model()
    
    def _load_model(self):
        """Load Whisper model with GPU acceleration"""
        try:
            print(f"🤖 Loading Whisper {self.model_size} model on {self.device}...")
            
            # Load Whisper model
            self.model = whisper.load_model(
                self.model_size,
                device=self.device
            )
            
            self.model_loaded = True
            
            if self.device == "cuda":
                print(f"🔥 Whisper loaded on GPU: {torch.cuda.get_device_name(0)}")
            else:
                print("💻 Whisper loaded on CPU")
                
        except Exception as e:
            print(f"❌ Failed to load Whisper model: {e}")
            self.model_loaded = False
    
    def transcribe_audio(self, 
                        audio_data: np.ndarray, 
                        language: Optional[str] = None) -> VoiceProcessingResult:
        """Transcribe audio using Whisper"""
        if not self.model_loaded:
            return VoiceProcessingResult(
                text="Whisper model not available",
                confidence=0.0,
                processing_time=0.0,
                used_gpu=False,
                model_used="none"
            )
        
        try:
            start_time = time.time()
            
            # Whisper expects float32 audio normalized to [-1, 1]
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32)
            
            # Normalize if not already
            if np.max(np.abs(audio_data)) > 1.0:
                audio_data = audio_data / (np.max(np.abs(audio_data)) + 1e-7)
            
            # Transcribe using Whisper
            result = self.model.transcribe(
                audio_data,
                language=language,
                fp16=self.device == "cuda",  # Use FP16 on GPU for speed
                verbose=False
            )
            
            processing_time = time.time() - start_time
            
            # Extract results
            text = result.get("text", "").strip()
            language_detected = result.get("language", "unknown")
            
            # Estimate confidence from Whisper segments
            segments = result.get("segments", [])
            if segments:
                confidences = []
                for segment in segments:
                    # Whisper doesn't directly provide confidence, 
                    # but we can use segment probability and other metrics
                    avg_logprob = segment.get("avg_logprob", -1.0)
                    no_speech_prob = segment.get("no_speech_prob", 1.0)
                    confidence = max(0.0, min(1.0, (np.exp(avg_logprob) * (1 - no_speech_prob))))
                    confidences.append(confidence)
                
                overall_confidence = np.mean(confidences) if confidences else 0.5
            else:
                overall_confidence = 0.5
            
            return VoiceProcessingResult(
                text=text,
                confidence=overall_confidence,
                processing_time=processing_time,
                used_gpu=self.device == "cuda",
                language=language_detected,
                model_used=f"whisper_{self.model_size}",
                audio_quality=0.8  # Whisper generally handles quality well
            )
            
        except Exception as e:
            print(f"❌ Whisper transcription error: {e}")
            return VoiceProcessingResult(
                text=f"Transcription error: {e}",
                confidence=0.0,
                processing_time=time.time() - start_time,
                used_gpu=False,
                model_used="whisper_error"
            )


class FallbackSpeechProcessor:
    """Fallback speech recognition using traditional methods"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer() if SPEECH_RECOGNITION_AVAILABLE else None
        
    def transcribe_audio(self, audio_data: np.ndarray, sample_rate: int = 16000) -> VoiceProcessingResult:
        """Transcribe using traditional speech recognition"""
        if not SPEECH_RECOGNITION_AVAILABLE:
            return VoiceProcessingResult(
                text="Speech recognition not available",
                confidence=0.0,
                processing_time=0.0,
                used_gpu=False,
                model_used="none"
            )
        
        try:
            start_time = time.time()
            
            # Convert numpy array to audio data for speech_recognition
            # Create a temporary WAV file in memory
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                sf.write(tmp_file.name, audio_data, sample_rate)
                
                # Load with speech_recognition
                with sr.AudioFile(tmp_file.name) as source:
                    audio = self.recognizer.record(source)
                
                # Clean up temp file
                os.unlink(tmp_file.name)
            
            # Recognize using Google Speech Recognition
            text = self.recognizer.recognize_google(audio, language="en-US")
            processing_time = time.time() - start_time
            
            return VoiceProcessingResult(
                text=text,
                confidence=0.7,  # Google API doesn't provide confidence
                processing_time=processing_time,
                used_gpu=False,
                language="en",
                model_used="google_speech_api"
            )
            
        except sr.UnknownValueError:
            return VoiceProcessingResult(
                text="",
                confidence=0.0,
                processing_time=time.time() - start_time,
                used_gpu=False,
                model_used="google_speech_api"
            )
        except Exception as e:
            print(f"❌ Fallback speech recognition error: {e}")
            return VoiceProcessingResult(
                text=f"Recognition error: {e}",
                confidence=0.0,
                processing_time=time.time() - start_time,
                used_gpu=False,
                model_used="fallback_error"
            )


class GPUVoiceProcessor:
    """Main GPU-accelerated voice processor combining all capabilities"""
    
    def __init__(self, 
                 whisper_model: str = "base",
                 use_noise_reduction: bool = True,
                 use_vad: bool = True):
        
        print("🚀 Initializing GPU Voice Processor...")
        
        # Initialize components
        self.audio_processor = AdvancedAudioProcessor()
        self.whisper_processor = GPUWhisperProcessor(whisper_model) if WHISPER_AVAILABLE else None
        self.fallback_processor = FallbackSpeechProcessor() if SPEECH_RECOGNITION_AVAILABLE else None
        
        # Configuration
        self.use_noise_reduction = use_noise_reduction and AUDIO_PROCESSING_AVAILABLE
        self.use_vad = use_vad
        self.prefer_whisper = WHISPER_AVAILABLE
        
        # Statistics
        self.processing_stats = {
            'total_requests': 0,
            'whisper_requests': 0,
            'fallback_requests': 0,
            'gpu_requests': 0,
            'average_processing_time': 0.0,
            'average_confidence': 0.0
        }
        
        # Report capabilities
        print(f"✅ GPU Voice Processor initialized:")
        print(f"  🎙️ Whisper: {'✅' if WHISPER_AVAILABLE else '❌'}")
        print(f"  🔥 CUDA: {'✅' if CUDA_AVAILABLE else '❌'}")
        print(f"  🎵 Audio Processing: {'✅' if AUDIO_PROCESSING_AVAILABLE else '❌'}")
        print(f"  📞 Speech Recognition Fallback: {'✅' if SPEECH_RECOGNITION_AVAILABLE else '❌'}")
        print(f"  🔇 Voice Activity Detection: {'✅' if VAD_AVAILABLE else '❌ (using energy-based)'}")
    
    def process_audio_file(self, 
                          file_path: str, 
                          language: Optional[str] = None) -> VoiceProcessingResult:
        """Process audio file with GPU acceleration"""
        try:
            # Load audio file
            audio_data, sample_rate = librosa.load(file_path, sr=None)
            return self.process_audio_data(audio_data, sample_rate, language)
            
        except Exception as e:
            print(f"❌ Error loading audio file: {e}")
            return VoiceProcessingResult(
                text=f"File loading error: {e}",
                confidence=0.0,
                processing_time=0.0,
                used_gpu=False,
                model_used="file_error"
            )
    
    def process_audio_data(self, 
                          audio_data: np.ndarray, 
                          sample_rate: int,
                          language: Optional[str] = None) -> VoiceProcessingResult:
        """Process raw audio data with GPU acceleration"""
        
        start_time = time.time()
        self.processing_stats['total_requests'] += 1
        
        try:
            # Preprocess audio
            if self.use_noise_reduction:
                audio_data = self.audio_processor.preprocess_audio(audio_data, sample_rate)
            
            # Calculate audio quality
            audio_quality = self.audio_processor.calculate_audio_quality(audio_data)
            
            # Apply Voice Activity Detection if enabled
            if self.use_vad:
                vad_segments = self.audio_processor.detect_voice_activity(audio_data)
                if not vad_segments:
                    # No voice detected
                    return VoiceProcessingResult(
                        text="",
                        confidence=0.0,
                        processing_time=time.time() - start_time,
                        used_gpu=False,
                        model_used="vad_silence",
                        audio_quality=audio_quality
                    )
                
                # Extract voice segments (for now, use the entire audio)
                # In the future, we could process only voice segments
            
            # Try Whisper first (preferred)
            if self.prefer_whisper and self.whisper_processor and self.whisper_processor.model_loaded:
                result = self.whisper_processor.transcribe_audio(audio_data, language)
                result.audio_quality = audio_quality
                self.processing_stats['whisper_requests'] += 1
                if result.used_gpu:
                    self.processing_stats['gpu_requests'] += 1
                
            # Fallback to traditional speech recognition
            elif self.fallback_processor:
                result = self.fallback_processor.transcribe_audio(audio_data, sample_rate)
                result.audio_quality = audio_quality
                self.processing_stats['fallback_requests'] += 1
                
            else:
                # No processors available
                result = VoiceProcessingResult(
                    text="No speech processors available",
                    confidence=0.0,
                    processing_time=time.time() - start_time,
                    used_gpu=False,
                    model_used="none_available",
                    audio_quality=audio_quality
                )
            
            # Update statistics
            self.processing_stats['average_processing_time'] = (
                (self.processing_stats['average_processing_time'] * (self.processing_stats['total_requests'] - 1) + result.processing_time)
                / self.processing_stats['total_requests']
            )
            
            self.processing_stats['average_confidence'] = (
                (self.processing_stats['average_confidence'] * (self.processing_stats['total_requests'] - 1) + result.confidence)
                / self.processing_stats['total_requests']
            )
            
            return result
            
        except Exception as e:
            print(f"❌ Voice processing error: {e}")
            return VoiceProcessingResult(
                text=f"Processing error: {e}",
                confidence=0.0,
                processing_time=time.time() - start_time,
                used_gpu=False,
                model_used="error"
            )
    
    def process_realtime_audio(self, 
                              audio_data: np.ndarray, 
                              sample_rate: int,
                              callback: Optional[Callable[[VoiceProcessingResult], None]] = None) -> VoiceProcessingResult:
        """Process real-time audio with optional callback"""
        result = self.process_audio_data(audio_data, sample_rate)
        
        if callback:
            try:
                callback(result)
            except Exception as e:
                print(f"⚠️ Callback error: {e}")
        
        return result
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Get voice processor capabilities"""
        return {
            'whisper_available': WHISPER_AVAILABLE,
            'cuda_available': CUDA_AVAILABLE,
            'audio_processing': AUDIO_PROCESSING_AVAILABLE,
            'speech_recognition_fallback': SPEECH_RECOGNITION_AVAILABLE,
            'voice_activity_detection': VAD_AVAILABLE,
            'noise_reduction': self.use_noise_reduction,
            'model_device': self.whisper_processor.device if self.whisper_processor else "cpu",
            'whisper_model_loaded': self.whisper_processor.model_loaded if self.whisper_processor else False
        }
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        return {
            'processing_stats': self.processing_stats.copy(),
            'gpu_efficiency': (
                self.processing_stats['gpu_requests'] / max(self.processing_stats['total_requests'], 1) * 100
            ),
            'whisper_usage': (
                self.processing_stats['whisper_requests'] / max(self.processing_stats['total_requests'], 1) * 100
            ),
            'capabilities': self.get_capabilities()
        }


# Test function
def test_gpu_voice_processor():
    """Test the GPU voice processor"""
    processor = GPUVoiceProcessor()
    
    print("🧪 Testing GPU Voice Processor...")
    
    # Test with synthetic audio data
    print("🔊 Testing with synthetic audio...")
    
    # Generate test audio (sine wave)
    sample_rate = 16000
    duration = 2.0  # seconds
    frequency = 440  # Hz (A note)
    
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    audio_data = 0.3 * np.sin(2 * np.pi * frequency * t)
    
    # Add some noise
    noise = 0.05 * np.random.normal(0, 1, audio_data.shape)
    audio_data = audio_data + noise
    
    result = processor.process_audio_data(audio_data, sample_rate)
    
    print(f"✅ Test result:")
    print(f"  Text: '{result.text}'")
    print(f"  Confidence: {result.confidence:.2f}")
    print(f"  Processing time: {result.processing_time:.3f}s")
    print(f"  Used GPU: {result.used_gpu}")
    print(f"  Model: {result.model_used}")
    print(f"  Audio quality: {result.audio_quality:.2f}")
    
    # Show capabilities
    capabilities = processor.get_capabilities()
    print(f"\n🔧 Capabilities:")
    for key, value in capabilities.items():
        status = "✅" if value else "❌"
        print(f"  {key}: {status}")
    
    # Show performance stats
    stats = processor.get_performance_stats()
    print(f"\n📊 Performance Stats:")
    for key, value in stats['processing_stats'].items():
        print(f"  {key}: {value}")
    
    print(f"GPU Efficiency: {stats['gpu_efficiency']:.1f}%")
    
    print("✅ GPU Voice Processor test complete")


if __name__ == "__main__":
    test_gpu_voice_processor()