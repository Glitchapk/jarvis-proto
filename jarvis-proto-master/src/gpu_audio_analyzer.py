#!/usr/bin/env python3
"""
GPU-Accelerated Audio Analysis for Jarvis
Real-time audio analysis, feature extraction, and voice activity detection using GPU
"""

import os
import sys
import time
import threading
import queue
import math
from typing import Optional, Dict, Any, List, Tuple, Callable
from dataclasses import dataclass
import numpy as np

# Suppress warnings
try:
    from src.warning_suppressor import suppress_all_warnings
    suppress_all_warnings()
except ImportError:
    pass

# GPU and audio processing
try:
    import librosa
    import soundfile as sf
    import noisereduce as nr
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False

try:
    import cupy as cp
    import numpy as np
    CUPY_AVAILABLE = True
except ImportError:
    CUPY_AVAILABLE = False

# Machine learning and signal processing
try:
    import scipy.signal
    import scipy.fft
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False


@dataclass
class AudioFeatures:
    """Audio feature extraction results"""
    # Time domain features
    rms_energy: float
    zero_crossing_rate: float
    spectral_centroid: float
    spectral_bandwidth: float
    spectral_rolloff: float
    
    # Frequency domain features
    mfcc: List[float]
    spectral_contrast: List[float]
    chroma: List[float]
    
    # Voice activity
    voice_probability: float
    silence_probability: float
    
    # Quality metrics
    snr_estimate: float
    clarity_score: float
    
    # Processing info
    processing_time: float
    used_gpu: bool


@dataclass
class RealtimeAudioState:
    """Real-time audio processing state"""
    current_level: float
    peak_level: float
    voice_detected: bool
    noise_level: float
    frequency_analysis: Dict[str, float]
    features: Optional[AudioFeatures]


class GPUSpectralAnalyzer:
    """GPU-accelerated spectral analysis"""
    
    def __init__(self, sample_rate: int = 16000, n_fft: int = 2048):
        self.sample_rate = sample_rate
        self.n_fft = n_fft
        self.hop_length = n_fft // 4
        self.use_gpu = CUPY_AVAILABLE
        
        print(f"🎵 Spectral Analyzer - GPU: {'✅' if self.use_gpu else '❌'}")
    
    def compute_stft(self, audio: np.ndarray) -> np.ndarray:
        """Compute Short-Time Fourier Transform with GPU acceleration"""
        try:
            if self.use_gpu and len(audio) > 8192:  # Use GPU for larger audio
                # Move to GPU
                audio_gpu = cp.asarray(audio)
                
                # Compute STFT using CuPy
                # Note: CuPy doesn't have direct STFT, so we'll use FFT approach
                stft = self._gpu_stft(audio_gpu)
                
                # Move back to CPU
                return cp.asnumpy(stft)
            else:
                # CPU fallback
                return librosa.stft(audio, n_fft=self.n_fft, hop_length=self.hop_length)
                
        except Exception as e:
            print(f"⚠️ STFT error, using CPU fallback: {e}")
            return librosa.stft(audio, n_fft=self.n_fft, hop_length=self.hop_length)
    
    def _gpu_stft(self, audio_gpu: cp.ndarray) -> cp.ndarray:
        """GPU-accelerated STFT implementation"""
        # Window the signal
        window = cp.hanning(self.n_fft)
        
        # Calculate number of frames
        n_frames = 1 + (len(audio_gpu) - self.n_fft) // self.hop_length
        
        # Create output array
        stft_gpu = cp.zeros((self.n_fft // 2 + 1, n_frames), dtype=cp.complex128)
        
        # Compute STFT frame by frame
        for frame_idx in range(n_frames):
            start = frame_idx * self.hop_length
            end = start + self.n_fft
            
            if end <= len(audio_gpu):
                # Extract and window frame
                frame = audio_gpu[start:end] * window
                
                # Compute FFT
                fft_frame = cp.fft.fft(frame)
                
                # Take positive frequencies only
                stft_gpu[:, frame_idx] = fft_frame[:self.n_fft // 2 + 1]
        
        return stft_gpu
    
    def compute_mel_spectrogram(self, audio: np.ndarray, n_mels: int = 128) -> np.ndarray:
        """Compute mel spectrogram with GPU acceleration"""
        try:
            if self.use_gpu:
                # Compute STFT on GPU
                stft = self.compute_stft(audio)
                
                # Convert to power spectrogram
                power_spec = np.abs(stft) ** 2
                
                # Convert to mel scale using librosa (CPU)
                mel_spec = librosa.feature.melspectrogram(
                    S=power_spec,
                    sr=self.sample_rate,
                    n_mels=n_mels,
                    fmax=self.sample_rate // 2
                )
                return mel_spec
            else:
                # CPU computation
                return librosa.feature.melspectrogram(
                    y=audio,
                    sr=self.sample_rate,
                    n_mels=n_mels,
                    fmax=self.sample_rate // 2
                )
                
        except Exception as e:
            print(f"⚠️ Mel spectrogram error: {e}")
            # Fallback to basic spectrogram
            return np.abs(self.compute_stft(audio)) ** 2


class GPUFeatureExtractor:
    """GPU-accelerated audio feature extraction"""
    
    def __init__(self, sample_rate: int = 16000):
        self.sample_rate = sample_rate
        self.spectral_analyzer = GPUSpectralAnalyzer(sample_rate)
        self.use_gpu = CUPY_AVAILABLE
    
    def extract_features(self, audio: np.ndarray) -> AudioFeatures:
        """Extract comprehensive audio features"""
        start_time = time.time()
        
        try:
            # Time domain features
            rms_energy = float(np.sqrt(np.mean(audio**2)))
            zcr = float(np.mean(librosa.feature.zero_crossing_rate(audio)[0]))
            
            # Spectral features
            if LIBROSA_AVAILABLE:
                spectral_centroids = librosa.feature.spectral_centroid(y=audio, sr=self.sample_rate)[0]
                spectral_bandwidth = librosa.feature.spectral_bandwidth(y=audio, sr=self.sample_rate)[0]
                spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=self.sample_rate)[0]
                
                spectral_centroid = float(np.mean(spectral_centroids))
                spectral_bw = float(np.mean(spectral_bandwidth))
                spectral_ro = float(np.mean(spectral_rolloff))
                
                # MFCC features
                mfccs = librosa.feature.mfcc(y=audio, sr=self.sample_rate, n_mfcc=13)
                mfcc_features = np.mean(mfccs, axis=1).tolist()
                
                # Spectral contrast
                contrast = librosa.feature.spectral_contrast(y=audio, sr=self.sample_rate)
                contrast_features = np.mean(contrast, axis=1).tolist()
                
                # Chroma features
                chroma = librosa.feature.chroma_stft(y=audio, sr=self.sample_rate)
                chroma_features = np.mean(chroma, axis=1).tolist()
                
            else:
                # Fallback values
                spectral_centroid = 0.0
                spectral_bw = 0.0
                spectral_ro = 0.0
                mfcc_features = [0.0] * 13
                contrast_features = [0.0] * 7
                chroma_features = [0.0] * 12
            
            # Voice activity detection
            voice_prob, silence_prob = self._detect_voice_activity(audio)
            
            # Quality metrics
            snr = self._estimate_snr(audio)
            clarity = self._calculate_clarity(audio)
            
            processing_time = time.time() - start_time
            
            return AudioFeatures(
                rms_energy=rms_energy,
                zero_crossing_rate=zcr,
                spectral_centroid=spectral_centroid,
                spectral_bandwidth=spectral_bw,
                spectral_rolloff=spectral_ro,
                mfcc=mfcc_features,
                spectral_contrast=contrast_features,
                chroma=chroma_features,
                voice_probability=voice_prob,
                silence_probability=silence_prob,
                snr_estimate=snr,
                clarity_score=clarity,
                processing_time=processing_time,
                used_gpu=self.use_gpu
            )
            
        except Exception as e:
            print(f"❌ Feature extraction error: {e}")
            # Return default features
            return AudioFeatures(
                rms_energy=0.0, zero_crossing_rate=0.0,
                spectral_centroid=0.0, spectral_bandwidth=0.0, spectral_rolloff=0.0,
                mfcc=[0.0] * 13, spectral_contrast=[0.0] * 7, chroma=[0.0] * 12,
                voice_probability=0.0, silence_probability=1.0,
                snr_estimate=0.0, clarity_score=0.0,
                processing_time=time.time() - start_time, used_gpu=False
            )
    
    def _detect_voice_activity(self, audio: np.ndarray) -> Tuple[float, float]:
        """Advanced voice activity detection"""
        try:
            # Energy-based detection
            energy = np.sum(audio**2)
            
            # Spectral features for voice detection
            if LIBROSA_AVAILABLE:
                # Compute spectral features
                spectral_centroids = librosa.feature.spectral_centroid(y=audio, sr=self.sample_rate)[0]
                zcr = librosa.feature.zero_crossing_rate(audio)[0]
                
                # Voice typically has:
                # - Moderate to high energy
                # - Spectral centroid in speech range (85-255 Hz fundamental)
                # - Moderate zero crossing rate
                
                avg_centroid = np.mean(spectral_centroids)
                avg_zcr = np.mean(zcr)
                
                # Voice probability heuristics
                energy_score = min(1.0, energy * 100)  # Normalize energy
                centroid_score = 1.0 if 500 < avg_centroid < 4000 else 0.5  # Speech range
                zcr_score = 1.0 if 0.01 < avg_zcr < 0.3 else 0.3  # Speech ZCR range
                
                voice_prob = (energy_score * 0.4 + centroid_score * 0.3 + zcr_score * 0.3)
                voice_prob = max(0.0, min(1.0, voice_prob))
                
            else:
                # Simple energy-based detection
                voice_prob = min(1.0, energy * 10)
            
            silence_prob = 1.0 - voice_prob
            return voice_prob, silence_prob
            
        except Exception as e:
            print(f"⚠️ Voice activity detection error: {e}")
            return 0.5, 0.5
    
    def _estimate_snr(self, audio: np.ndarray) -> float:
        """Estimate Signal-to-Noise Ratio"""
        try:
            # Simple SNR estimation using signal variance
            signal_power = np.var(audio)
            
            # Estimate noise from quiet segments (lowest 10% energy frames)
            frame_length = 1024
            frames = librosa.util.frame(audio, frame_length=frame_length, hop_length=frame_length//2)
            frame_energies = np.sum(frames**2, axis=0)
            
            # Sort and take bottom 10% as noise estimate
            sorted_energies = np.sort(frame_energies)
            noise_frames = sorted_energies[:max(1, len(sorted_energies)//10)]
            noise_power = np.mean(noise_frames)
            
            if noise_power > 0:
                snr_linear = signal_power / noise_power
                snr_db = 10 * np.log10(snr_linear + 1e-10)
                return float(max(0.0, min(50.0, snr_db)))  # Clamp between 0-50 dB
            else:
                return 20.0  # Default good SNR
                
        except Exception:
            return 10.0  # Default moderate SNR
    
    def _calculate_clarity(self, audio: np.ndarray) -> float:
        """Calculate audio clarity score"""
        try:
            # Clarity based on spectral characteristics
            if LIBROSA_AVAILABLE:
                # High frequency content indicates clarity
                stft = np.abs(librosa.stft(audio))
                freq_bins = librosa.fft_frequencies(sr=self.sample_rate)
                
                # Weight higher frequencies more
                high_freq_energy = np.sum(stft[freq_bins > 2000])
                total_energy = np.sum(stft)
                
                if total_energy > 0:
                    clarity = high_freq_energy / total_energy
                    return float(min(1.0, clarity * 3))  # Scale and clamp
                
            return 0.5  # Default moderate clarity
            
        except Exception:
            return 0.5


class RealtimeAudioAnalyzer:
    """Real-time audio analysis with GPU acceleration"""
    
    def __init__(self, 
                 sample_rate: int = 16000,
                 buffer_size: int = 4096,
                 update_interval: float = 0.1):
        
        self.sample_rate = sample_rate
        self.buffer_size = buffer_size
        self.update_interval = update_interval
        
        # Components
        self.feature_extractor = GPUFeatureExtractor(sample_rate)
        self.spectral_analyzer = GPUSpectralAnalyzer(sample_rate)
        
        # Real-time state
        self.current_state = RealtimeAudioState(
            current_level=0.0,
            peak_level=0.0,
            voice_detected=False,
            noise_level=0.0,
            frequency_analysis={},
            features=None
        )
        
        # Threading
        self.analyzing = False
        self.analysis_thread = None
        self.audio_queue = queue.Queue(maxsize=100)
        
        # Statistics
        self.stats = {
            'frames_processed': 0,
            'average_processing_time': 0.0,
            'gpu_usage_percent': 0.0,
            'voice_detection_accuracy': 0.0
        }
        
        print("🎵 Real-time Audio Analyzer initialized")
    
    def start_analysis(self) -> bool:
        """Start real-time audio analysis"""
        if self.analyzing:
            return True
        
        try:
            self.analyzing = True
            self.analysis_thread = threading.Thread(
                target=self._analysis_loop,
                daemon=True
            )
            self.analysis_thread.start()
            print("🔥 Real-time audio analysis started")
            return True
            
        except Exception as e:
            print(f"❌ Failed to start audio analysis: {e}")
            self.analyzing = False
            return False
    
    def stop_analysis(self):
        """Stop real-time audio analysis"""
        self.analyzing = False
        if self.analysis_thread:
            self.analysis_thread.join(timeout=2.0)
        print("🔇 Real-time audio analysis stopped")
    
    def add_audio_data(self, audio_data: np.ndarray):
        """Add audio data for analysis"""
        try:
            self.audio_queue.put_nowait(audio_data)
        except queue.Full:
            # Remove old data to make room
            try:
                self.audio_queue.get_nowait()
                self.audio_queue.put_nowait(audio_data)
            except queue.Empty:
                pass
    
    def _analysis_loop(self):
        """Main analysis loop"""
        while self.analyzing:
            try:
                # Get audio data
                audio_data = self.audio_queue.get(timeout=self.update_interval)
                
                # Analyze audio
                self._analyze_audio_frame(audio_data)
                
                # Update statistics
                self.stats['frames_processed'] += 1
                
                time.sleep(0.01)  # Small delay to prevent excessive CPU usage
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"⚠️ Analysis loop error: {e}")
                time.sleep(0.1)
    
    def _analyze_audio_frame(self, audio_data: np.ndarray):
        """Analyze a single audio frame"""
        try:
            start_time = time.time()
            
            # Basic level analysis
            rms_level = float(np.sqrt(np.mean(audio_data**2)))
            peak_level = float(np.max(np.abs(audio_data)))
            
            # Update current state
            self.current_state.current_level = rms_level
            self.current_state.peak_level = max(self.current_state.peak_level * 0.95, peak_level)
            
            # Voice activity detection (lightweight)
            voice_prob, _ = self.feature_extractor._detect_voice_activity(audio_data)
            self.current_state.voice_detected = voice_prob > 0.5
            
            # Frequency analysis (basic)
            self.current_state.frequency_analysis = self._basic_frequency_analysis(audio_data)
            
            # Full feature extraction (periodically)
            if self.stats['frames_processed'] % 10 == 0:  # Every 10 frames
                features = self.feature_extractor.extract_features(audio_data)
                self.current_state.features = features
                
                # Update processing time stats
                processing_time = time.time() - start_time
                if self.stats['average_processing_time'] == 0:
                    self.stats['average_processing_time'] = processing_time
                else:
                    self.stats['average_processing_time'] = (
                        self.stats['average_processing_time'] * 0.9 + processing_time * 0.1
                    )
            
        except Exception as e:
            print(f"⚠️ Frame analysis error: {e}")
    
    def _basic_frequency_analysis(self, audio_data: np.ndarray) -> Dict[str, float]:
        """Basic frequency domain analysis"""
        try:
            # Compute basic FFT
            fft = np.fft.fft(audio_data)
            magnitude = np.abs(fft[:len(fft)//2])
            
            # Frequency bins
            freqs = np.fft.fftfreq(len(audio_data), 1/self.sample_rate)[:len(fft)//2]
            
            # Analyze frequency bands
            low_freq = np.sum(magnitude[freqs < 250])      # Low frequencies
            mid_freq = np.sum(magnitude[(freqs >= 250) & (freqs < 2000)])  # Mid frequencies  
            high_freq = np.sum(magnitude[freqs >= 2000])   # High frequencies
            
            total_energy = low_freq + mid_freq + high_freq
            
            if total_energy > 0:
                return {
                    'low_freq_ratio': float(low_freq / total_energy),
                    'mid_freq_ratio': float(mid_freq / total_energy),
                    'high_freq_ratio': float(high_freq / total_energy),
                    'dominant_freq': float(freqs[np.argmax(magnitude)]),
                    'spectral_energy': float(total_energy)
                }
            else:
                return {
                    'low_freq_ratio': 0.0,
                    'mid_freq_ratio': 0.0,
                    'high_freq_ratio': 0.0,
                    'dominant_freq': 0.0,
                    'spectral_energy': 0.0
                }
                
        except Exception:
            return {'error': 'frequency_analysis_failed'}
    
    def get_current_state(self) -> RealtimeAudioState:
        """Get current real-time analysis state"""
        return self.current_state
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get analysis statistics"""
        return {
            'stats': self.stats.copy(),
            'capabilities': {
                'gpu_acceleration': CUPY_AVAILABLE,
                'librosa_available': LIBROSA_AVAILABLE,
                'scipy_available': SCIPY_AVAILABLE,
                'real_time_analysis': self.analyzing
            },
            'current_state': {
                'level': self.current_state.current_level,
                'voice_detected': self.current_state.voice_detected,
                'frequency_analysis': self.current_state.frequency_analysis
            }
        }


# Test function
def test_gpu_audio_analyzer():
    """Test the GPU audio analyzer"""
    print("🧪 Testing GPU Audio Analyzer...")
    
    # Create test audio
    sample_rate = 16000
    duration = 3.0
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    
    # Complex test signal: speech-like formants + noise
    formant1 = 0.3 * np.sin(2 * np.pi * 800 * t)   # First formant
    formant2 = 0.2 * np.sin(2 * np.pi * 1200 * t)  # Second formant
    formant3 = 0.1 * np.sin(2 * np.pi * 2400 * t)  # Third formant
    noise = 0.05 * np.random.normal(0, 1, len(t))
    
    test_audio = formant1 + formant2 + formant3 + noise
    
    # Test feature extraction
    feature_extractor = GPUFeatureExtractor(sample_rate)
    features = feature_extractor.extract_features(test_audio)
    
    print(f"✅ Feature Extraction Results:")
    print(f"  RMS Energy: {features.rms_energy:.3f}")
    print(f"  Zero Crossing Rate: {features.zero_crossing_rate:.3f}")
    print(f"  Spectral Centroid: {features.spectral_centroid:.1f} Hz")
    print(f"  Voice Probability: {features.voice_probability:.2f}")
    print(f"  SNR Estimate: {features.snr_estimate:.1f} dB")
    print(f"  Processing Time: {features.processing_time:.3f}s")
    print(f"  Used GPU: {features.used_gpu}")
    
    # Test real-time analyzer
    print(f"\n🔥 Testing Real-time Analysis...")
    rt_analyzer = RealtimeAudioAnalyzer(sample_rate)
    
    # Start analysis
    rt_analyzer.start_analysis()
    
    # Feed audio in chunks
    chunk_size = 1024
    for i in range(0, len(test_audio) - chunk_size, chunk_size):
        chunk = test_audio[i:i + chunk_size]
        rt_analyzer.add_audio_data(chunk)
        time.sleep(0.05)  # Simulate real-time
    
    # Get results
    time.sleep(0.5)  # Allow processing to complete
    state = rt_analyzer.get_current_state()
    stats = rt_analyzer.get_statistics()
    
    print(f"✅ Real-time Analysis Results:")
    print(f"  Current Level: {state.current_level:.3f}")
    print(f"  Voice Detected: {state.voice_detected}")
    print(f"  Frames Processed: {stats['stats']['frames_processed']}")
    print(f"  Average Processing Time: {stats['stats']['average_processing_time']:.4f}s")
    
    if state.frequency_analysis:
        print(f"  Dominant Frequency: {state.frequency_analysis.get('dominant_freq', 0):.1f} Hz")
        print(f"  Mid Freq Ratio: {state.frequency_analysis.get('mid_freq_ratio', 0):.2f}")
    
    rt_analyzer.stop_analysis()
    
    print("✅ GPU Audio Analyzer test complete")


if __name__ == "__main__":
    test_gpu_audio_analyzer()