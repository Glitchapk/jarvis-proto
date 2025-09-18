#!/usr/bin/env python3
"""
GPU Integration Module for Jarvis AI
Integrates GPU acceleration capabilities with the main Jarvis GUI system
"""

import sys
import os
import time
import threading
from typing import Optional, Dict, Any, List, Tuple
import json

# Suppress warnings
try:
    from src.warning_suppressor import suppress_all_warnings
    suppress_all_warnings()
except ImportError:
    pass

# PyQt5 imports
try:
    from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QLabel, QFrame
    from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QObject
    from PyQt5.QtGui import QFont
    PYQT5_AVAILABLE = True
except ImportError:
    PYQT5_AVAILABLE = False
    print("⚠️ PyQt5 not available for GUI integration")

# Import GPU modules
try:
    from src.gpu_ai_processor import GPUAIProcessor
    GPU_AI_AVAILABLE = True
except ImportError:
    GPU_AI_AVAILABLE = False

try:
    from src.gpu_voice_processor import GPUVoiceProcessor
    GPU_VOICE_AVAILABLE = True
except ImportError:
    GPU_VOICE_AVAILABLE = False

try:
    from src.gpu_audio_analyzer import GPUAudioAnalyzer
    GPU_AUDIO_AVAILABLE = True
except ImportError:
    GPU_AUDIO_AVAILABLE = False

try:
    from src.gpu_monitor_widget import GPUMonitorWidget
    GPU_MONITOR_AVAILABLE = True
except ImportError:
    GPU_MONITOR_AVAILABLE = False


class GPUIntegrationManager(QObject):
    """Central manager for GPU-accelerated features in Jarvis"""
    
    # Signals
    gpu_status_changed = pyqtSignal(bool, str)  # enabled, status_message
    gpu_performance_updated = pyqtSignal(dict)  # performance stats
    gpu_task_completed = pyqtSignal(str, dict)  # task_type, results
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # GPU components
        self.gpu_ai_processor = None
        self.gpu_voice_processor = None
        self.gpu_audio_analyzer = None
        self.gpu_monitor_widget = None
        
        # Status
        self.gpu_enabled = False
        self.initialization_status = {}
        
        # Performance tracking
        self.performance_stats = {
            'ai_tasks': 0,
            'voice_tasks': 0,
            'audio_tasks': 0,
            'total_gpu_time': 0.0,
            'average_gpu_utilization': 0.0,
            'memory_peak': 0.0
        }
        
        # Initialize components
        self._initialize_gpu_components()
        
        # Performance monitoring timer
        self.perf_timer = QTimer()
        self.perf_timer.timeout.connect(self._update_performance_stats)
        self.perf_timer.start(2000)  # Update every 2 seconds
    
    def _initialize_gpu_components(self):
        """Initialize all GPU components"""
        print("🚀 Initializing GPU integration components...")
        
        # GPU AI Processor
        if GPU_AI_AVAILABLE:
            try:
                self.gpu_ai_processor = GPUAIProcessor()
                self.initialization_status['ai_processor'] = True
                print("✅ GPU AI Processor initialized")
            except Exception as e:
                self.initialization_status['ai_processor'] = False
                print(f"❌ GPU AI Processor failed: {e}")
        else:
            self.initialization_status['ai_processor'] = False
            print("⚠️ GPU AI Processor not available")
        
        # GPU Voice Processor
        if GPU_VOICE_AVAILABLE:
            try:
                self.gpu_voice_processor = GPUVoiceProcessor()
                self.initialization_status['voice_processor'] = True
                print("✅ GPU Voice Processor initialized")
            except Exception as e:
                self.initialization_status['voice_processor'] = False
                print(f"❌ GPU Voice Processor failed: {e}")
        else:
            self.initialization_status['voice_processor'] = False
            print("⚠️ GPU Voice Processor not available")
        
        # GPU Audio Analyzer
        if GPU_AUDIO_AVAILABLE:
            try:
                self.gpu_audio_analyzer = GPUAudioAnalyzer()
                self.initialization_status['audio_analyzer'] = True
                print("✅ GPU Audio Analyzer initialized")
            except Exception as e:
                self.initialization_status['audio_analyzer'] = False
                print(f"❌ GPU Audio Analyzer failed: {e}")
        else:
            self.initialization_status['audio_analyzer'] = False
            print("⚠️ GPU Audio Analyzer not available")
        
        # GPU Monitor Widget
        if GPU_MONITOR_AVAILABLE and PYQT5_AVAILABLE:
            try:
                self.gpu_monitor_widget = GPUMonitorWidget()
                self.initialization_status['monitor_widget'] = True
                print("✅ GPU Monitor Widget initialized")
            except Exception as e:
                self.initialization_status['monitor_widget'] = False
                print(f"❌ GPU Monitor Widget failed: {e}")
        else:
            self.initialization_status['monitor_widget'] = False
            print("⚠️ GPU Monitor Widget not available")
        
        # Overall GPU status
        self.gpu_enabled = any(self.initialization_status.values())
        
        if self.gpu_enabled:
            status_msg = f"GPU acceleration enabled ({sum(self.initialization_status.values())}/4 components)"
            print(f"🎮 {status_msg}")
        else:
            status_msg = "GPU acceleration disabled - no components available"
            print(f"⚠️ {status_msg}")
        
        self.gpu_status_changed.emit(self.gpu_enabled, status_msg)
    
    def get_gpu_capabilities(self) -> Dict[str, bool]:
        """Get available GPU capabilities"""
        return {
            'ai_processing': self.initialization_status.get('ai_processor', False),
            'voice_processing': self.initialization_status.get('voice_processor', False),
            'audio_analysis': self.initialization_status.get('audio_analyzer', False),
            'gpu_monitoring': self.initialization_status.get('monitor_widget', False),
            'overall_enabled': self.gpu_enabled
        }
    
    def get_monitor_widget(self) -> Optional[QWidget]:
        """Get GPU monitor widget for integration into main GUI"""
        return self.gpu_monitor_widget
    
    # AI Processing Methods
    def process_ai_request(self, request_text: str, **kwargs) -> Dict[str, Any]:
        """Process AI request with GPU acceleration"""
        if not self.gpu_ai_processor:
            return {'error': 'GPU AI processor not available', 'fallback': True}
        
        try:
            start_time = time.time()
            
            # Process with GPU AI processor
            result = self.gpu_ai_processor.process_text(request_text, **kwargs)
            
            processing_time = time.time() - start_time
            self.performance_stats['ai_tasks'] += 1
            self.performance_stats['total_gpu_time'] += processing_time
            
            # Emit completion signal
            self.gpu_task_completed.emit('ai_processing', {
                'result': result,
                'processing_time': processing_time,
                'gpu_used': result.get('gpu_used', False)
            })
            
            return result
            
        except Exception as e:
            print(f"❌ GPU AI processing error: {e}")
            return {'error': str(e), 'fallback': True}
    
    def generate_text(self, prompt: str, max_length: int = 100, **kwargs) -> Dict[str, Any]:
        """Generate text using GPU-accelerated language model"""
        if not self.gpu_ai_processor:
            return {'error': 'GPU AI processor not available', 'fallback': True}
        
        try:
            start_time = time.time()
            
            result = self.gpu_ai_processor.generate_text(prompt, max_length=max_length, **kwargs)
            
            processing_time = time.time() - start_time
            self.performance_stats['ai_tasks'] += 1
            self.performance_stats['total_gpu_time'] += processing_time
            
            self.gpu_task_completed.emit('text_generation', {
                'result': result,
                'processing_time': processing_time,
                'gpu_used': result.get('gpu_used', False)
            })
            
            return result
            
        except Exception as e:
            print(f"❌ GPU text generation error: {e}")
            return {'error': str(e), 'fallback': True}
    
    # Voice Processing Methods
    def process_voice_input(self, audio_data, sample_rate: int = 16000, **kwargs) -> Dict[str, Any]:
        """Process voice input with GPU acceleration"""
        if not self.gpu_voice_processor:
            return {'error': 'GPU voice processor not available', 'fallback': True}
        
        try:
            start_time = time.time()
            
            result = self.gpu_voice_processor.transcribe_audio(audio_data, sample_rate=sample_rate, **kwargs)
            
            processing_time = time.time() - start_time
            self.performance_stats['voice_tasks'] += 1
            self.performance_stats['total_gpu_time'] += processing_time
            
            self.gpu_task_completed.emit('voice_processing', {
                'result': result,
                'processing_time': processing_time,
                'gpu_used': result.get('gpu_used', False)
            })
            
            return result
            
        except Exception as e:
            print(f"❌ GPU voice processing error: {e}")
            return {'error': str(e), 'fallback': True}
    
    def process_audio_file(self, file_path: str, **kwargs) -> Dict[str, Any]:
        """Process audio file with GPU acceleration"""
        if not self.gpu_voice_processor:
            return {'error': 'GPU voice processor not available', 'fallback': True}
        
        try:
            start_time = time.time()
            
            result = self.gpu_voice_processor.process_audio_file(file_path, **kwargs)
            
            processing_time = time.time() - start_time
            self.performance_stats['voice_tasks'] += 1
            self.performance_stats['total_gpu_time'] += processing_time
            
            self.gpu_task_completed.emit('audio_file_processing', {
                'result': result,
                'processing_time': processing_time,
                'file_path': file_path,
                'gpu_used': result.get('gpu_used', False)
            })
            
            return result
            
        except Exception as e:
            print(f"❌ GPU audio file processing error: {e}")
            return {'error': str(e), 'fallback': True}
    
    # Audio Analysis Methods
    def analyze_audio_realtime(self, audio_chunk, sample_rate: int = 16000, **kwargs) -> Dict[str, Any]:
        """Analyze audio in real-time with GPU acceleration"""
        if not self.gpu_audio_analyzer:
            return {'error': 'GPU audio analyzer not available', 'fallback': True}
        
        try:
            start_time = time.time()
            
            result = self.gpu_audio_analyzer.analyze_audio_chunk(audio_chunk, sample_rate=sample_rate, **kwargs)
            
            processing_time = time.time() - start_time
            self.performance_stats['audio_tasks'] += 1
            self.performance_stats['total_gpu_time'] += processing_time
            
            self.gpu_task_completed.emit('audio_analysis', {
                'result': result,
                'processing_time': processing_time,
                'gpu_used': result.get('gpu_used', False)
            })
            
            return result
            
        except Exception as e:
            print(f"❌ GPU audio analysis error: {e}")
            return {'error': str(e), 'fallback': True}
    
    def get_audio_features(self, audio_data, sample_rate: int = 16000, **kwargs) -> Dict[str, Any]:
        """Extract audio features with GPU acceleration"""
        if not self.gpu_audio_analyzer:
            return {'error': 'GPU audio analyzer not available', 'fallback': True}
        
        try:
            start_time = time.time()
            
            result = self.gpu_audio_analyzer.extract_features(audio_data, sample_rate=sample_rate, **kwargs)
            
            processing_time = time.time() - start_time
            self.performance_stats['audio_tasks'] += 1
            self.performance_stats['total_gpu_time'] += processing_time
            
            self.gpu_task_completed.emit('feature_extraction', {
                'result': result,
                'processing_time': processing_time,
                'gpu_used': result.get('gpu_used', False)
            })
            
            return result
            
        except Exception as e:
            print(f"❌ GPU feature extraction error: {e}")
            return {'error': str(e), 'fallback': True}
    
    # Performance and Monitoring
    def _update_performance_stats(self):
        """Update performance statistics"""
        try:
            # Collect stats from all GPU components
            if self.gpu_ai_processor:
                ai_stats = self.gpu_ai_processor.get_performance_stats()
                gpu_stats = self.gpu_ai_processor.get_gpu_stats()
                
                if gpu_stats:
                    self.performance_stats['average_gpu_utilization'] = gpu_stats.gpu_utilization
                    self.performance_stats['memory_peak'] = max(
                        self.performance_stats['memory_peak'],
                        gpu_stats.memory_used
                    )
            
            # Emit updated performance stats
            self.gpu_performance_updated.emit(self.performance_stats)
            
        except Exception as e:
            print(f"⚠️ Performance stats update error: {e}")
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get current performance statistics"""
        return self.performance_stats.copy()
    
    def reset_performance_stats(self):
        """Reset performance statistics"""
        self.performance_stats = {
            'ai_tasks': 0,
            'voice_tasks': 0,
            'audio_tasks': 0,
            'total_gpu_time': 0.0,
            'average_gpu_utilization': 0.0,
            'memory_peak': 0.0
        }
        
        # Reset component stats
        if self.gpu_ai_processor:
            self.gpu_ai_processor.processing_stats = {
                'total_requests': 0,
                'gpu_requests': 0,
                'cpu_fallbacks': 0,
                'average_gpu_time': 0.0,
                'average_cpu_time': 0.0
            }
        
        print("📊 GPU performance stats reset")
    
    def get_gpu_status_summary(self) -> Dict[str, Any]:
        """Get comprehensive GPU status summary"""
        capabilities = self.get_gpu_capabilities()
        performance = self.get_performance_stats()
        
        # Calculate efficiency
        total_tasks = performance['ai_tasks'] + performance['voice_tasks'] + performance['audio_tasks']
        avg_task_time = performance['total_gpu_time'] / max(1, total_tasks)
        
        return {
            'enabled': self.gpu_enabled,
            'capabilities': capabilities,
            'performance': performance,
            'initialization_status': self.initialization_status,
            'total_tasks_processed': total_tasks,
            'average_task_time': avg_task_time,
            'gpu_utilization': performance['average_gpu_utilization'],
            'memory_peak_gb': performance['memory_peak']
        }
    
    def enable_gpu_acceleration(self, component: str = 'all') -> bool:
        """Enable specific GPU acceleration component or all"""
        if component == 'all':
            self._initialize_gpu_components()
            return self.gpu_enabled
        
        # Enable specific component
        try:
            if component == 'ai' and not self.gpu_ai_processor and GPU_AI_AVAILABLE:
                self.gpu_ai_processor = GPUAIProcessor()
                self.initialization_status['ai_processor'] = True
                
            elif component == 'voice' and not self.gpu_voice_processor and GPU_VOICE_AVAILABLE:
                self.gpu_voice_processor = GPUVoiceProcessor()
                self.initialization_status['voice_processor'] = True
                
            elif component == 'audio' and not self.gpu_audio_analyzer and GPU_AUDIO_AVAILABLE:
                self.gpu_audio_analyzer = GPUAudioAnalyzer()
                self.initialization_status['audio_analyzer'] = True
                
            elif component == 'monitor' and not self.gpu_monitor_widget and GPU_MONITOR_AVAILABLE:
                self.gpu_monitor_widget = GPUMonitorWidget()
                self.initialization_status['monitor_widget'] = True
            
            self.gpu_enabled = any(self.initialization_status.values())
            print(f"✅ GPU {component} acceleration enabled")
            return True
            
        except Exception as e:
            print(f"❌ Failed to enable GPU {component} acceleration: {e}")
            return False
    
    def disable_gpu_acceleration(self, component: str = 'all'):
        """Disable specific GPU acceleration component or all"""
        if component == 'all':
            # Cleanup all components
            if self.gpu_ai_processor:
                self.gpu_ai_processor.cleanup()
                self.gpu_ai_processor = None
                
            if self.gpu_voice_processor:
                self.gpu_voice_processor.cleanup()
                self.gpu_voice_processor = None
                
            if self.gpu_audio_analyzer:
                self.gpu_audio_analyzer.cleanup()
                self.gpu_audio_analyzer = None
                
            if self.gpu_monitor_widget:
                self.gpu_monitor_widget.cleanup()
                self.gpu_monitor_widget = None
            
            self.initialization_status = {}
            self.gpu_enabled = False
            print("🔇 All GPU acceleration disabled")
            
        else:
            # Disable specific component
            if component == 'ai' and self.gpu_ai_processor:
                self.gpu_ai_processor.cleanup()
                self.gpu_ai_processor = None
                self.initialization_status['ai_processor'] = False
                
            elif component == 'voice' and self.gpu_voice_processor:
                self.gpu_voice_processor.cleanup()
                self.gpu_voice_processor = None
                self.initialization_status['voice_processor'] = False
                
            elif component == 'audio' and self.gpu_audio_analyzer:
                self.gpu_audio_analyzer.cleanup()
                self.gpu_audio_analyzer = None
                self.initialization_status['audio_analyzer'] = False
                
            elif component == 'monitor' and self.gpu_monitor_widget:
                self.gpu_monitor_widget.cleanup()
                self.gpu_monitor_widget = None
                self.initialization_status['monitor_widget'] = False
            
            self.gpu_enabled = any(self.initialization_status.values())
            print(f"🔇 GPU {component} acceleration disabled")
    
    def cleanup(self):
        """Cleanup all GPU resources"""
        self.perf_timer.stop()
        self.disable_gpu_acceleration('all')
        print("🧹 GPU integration cleanup completed")


class GPUIntegrationWidget(QWidget):
    """Widget for GPU integration controls and status in main GUI"""
    
    def __init__(self, gpu_manager: GPUIntegrationManager, parent=None):
        super().__init__(parent)
        self.gpu_manager = gpu_manager
        self.setup_ui()
        
        # Connect signals
        self.gpu_manager.gpu_status_changed.connect(self.on_gpu_status_changed)
        self.gpu_manager.gpu_performance_updated.connect(self.on_performance_updated)
        self.gpu_manager.gpu_task_completed.connect(self.on_task_completed)
    
    def setup_ui(self):
        """Setup GPU integration widget UI"""
        layout = QVBoxLayout(self)
        
        # Title
        title_label = QLabel("🎮 GPU Acceleration Status")
        title_label.setStyleSheet("""
            QLabel {
                color: #00ff88;
                font-size: 14px;
                font-weight: bold;
                padding: 5px;
            }
        """)
        layout.addWidget(title_label)
        
        # Status labels
        self.status_label = QLabel("Initializing...")
        self.status_label.setStyleSheet("color: #ffffff; padding: 3px;")
        layout.addWidget(self.status_label)
        
        # Capabilities frame
        caps_frame = QFrame()
        caps_frame.setFrameStyle(QFrame.Box)
        caps_layout = QVBoxLayout(caps_frame)
        
        self.ai_label = QLabel("🤖 AI Processing: Unknown")
        self.voice_label = QLabel("🎤 Voice Processing: Unknown")
        self.audio_label = QLabel("🔊 Audio Analysis: Unknown")
        self.monitor_label = QLabel("📊 GPU Monitoring: Unknown")
        
        for label in [self.ai_label, self.voice_label, self.audio_label, self.monitor_label]:
            label.setStyleSheet("color: #cccccc; font-size: 11px; padding: 2px;")
            caps_layout.addWidget(label)
        
        layout.addWidget(caps_frame)
        
        # Performance stats
        self.perf_label = QLabel("Performance: No data")
        self.perf_label.setStyleSheet("color: #ffaa00; font-size: 11px; padding: 3px;")
        layout.addWidget(self.perf_label)
        
        # Add stretch to keep compact
        layout.addStretch()
        
        # Update initial status
        self.update_status()
    
    def update_status(self):
        """Update GPU status display"""
        capabilities = self.gpu_manager.get_gpu_capabilities()
        
        # Update capability labels
        self.ai_label.setText(f"🤖 AI Processing: {'✅ Available' if capabilities['ai_processing'] else '❌ Unavailable'}")
        self.voice_label.setText(f"🎤 Voice Processing: {'✅ Available' if capabilities['voice_processing'] else '❌ Unavailable'}")
        self.audio_label.setText(f"🔊 Audio Analysis: {'✅ Available' if capabilities['audio_analysis'] else '❌ Unavailable'}")
        self.monitor_label.setText(f"📊 GPU Monitoring: {'✅ Available' if capabilities['gpu_monitoring'] else '❌ Unavailable'}")
        
        # Update colors based on availability
        for label, available in zip(
            [self.ai_label, self.voice_label, self.audio_label, self.monitor_label],
            [capabilities['ai_processing'], capabilities['voice_processing'], 
             capabilities['audio_analysis'], capabilities['gpu_monitoring']]
        ):
            color = "#00ff88" if available else "#ff6666"
            label.setStyleSheet(f"color: {color}; font-size: 11px; padding: 2px;")
    
    def on_gpu_status_changed(self, enabled: bool, status_message: str):
        """Handle GPU status change"""
        self.status_label.setText(status_message)
        color = "#00ff88" if enabled else "#ff6666"
        self.status_label.setStyleSheet(f"color: {color}; padding: 3px;")
        self.update_status()
    
    def on_performance_updated(self, performance_stats: Dict[str, Any]):
        """Handle performance update"""
        total_tasks = (performance_stats['ai_tasks'] + 
                      performance_stats['voice_tasks'] + 
                      performance_stats['audio_tasks'])
        
        gpu_util = performance_stats.get('average_gpu_utilization', 0)
        
        self.perf_label.setText(
            f"Tasks: {total_tasks} | GPU: {gpu_util:.1f}% | "
            f"Mem Peak: {performance_stats.get('memory_peak', 0):.1f}GB"
        )
    
    def on_task_completed(self, task_type: str, results: Dict[str, Any]):
        """Handle task completion"""
        # Could show brief notification or update counters
        processing_time = results.get('processing_time', 0)
        gpu_used = results.get('gpu_used', False)
        
        print(f"🎮 {task_type} completed in {processing_time:.2f}s "
              f"({'GPU' if gpu_used else 'CPU'})")


# Test function
def test_gpu_integration():
    """Test GPU integration functionality"""
    if not PYQT5_AVAILABLE:
        print("❌ PyQt5 not available for GUI testing")
        return
    
    from PyQt5.QtWidgets import QApplication, QMainWindow, QTabWidget
    import sys
    
    app = QApplication(sys.argv)
    
    # Create GPU integration manager
    gpu_manager = GPUIntegrationManager()
    
    # Create test window
    window = QMainWindow()
    window.setWindowTitle("🎮 Jarvis GPU Integration Test")
    window.setGeometry(100, 100, 1000, 700)
    
    # Create tab widget
    tab_widget = QTabWidget()
    
    # Integration status tab
    integration_widget = GPUIntegrationWidget(gpu_manager)
    tab_widget.addTab(integration_widget, "🎮 GPU Status")
    
    # GPU monitor tab (if available)
    monitor_widget = gpu_manager.get_monitor_widget()
    if monitor_widget:
        tab_widget.addTab(monitor_widget, "📊 GPU Monitor")
    
    window.setCentralWidget(tab_widget)
    
    # Test some operations
    def test_operations():
        """Test GPU operations"""
        print("\n🧪 Testing GPU operations...")
        
        # Test AI processing
        result = gpu_manager.process_ai_request("Hello, world!")
        print(f"AI Processing result: {result}")
        
        # Test text generation
        result = gpu_manager.generate_text("The future of AI is", max_length=50)
        print(f"Text generation result: {result}")
        
        # Print performance summary
        status = gpu_manager.get_gpu_status_summary()
        print(f"\n📊 GPU Status Summary:")
        print(f"   Enabled: {status['enabled']}")
        print(f"   Total tasks: {status['total_tasks_processed']}")
        print(f"   Average task time: {status['average_task_time']:.3f}s")
    
    # Run tests after 2 seconds
    QTimer.singleShot(2000, test_operations)
    
    # Cleanup on exit
    app.aboutToQuit.connect(gpu_manager.cleanup)
    
    window.show()
    return app.exec_()


if __name__ == "__main__":
    test_gpu_integration()