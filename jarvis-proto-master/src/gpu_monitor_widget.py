#!/usr/bin/env python3
"""
GPU Monitor Widget for Jarvis AI
Real-time GPU monitoring widget showing RTX 4060 performance, memory usage, and temperatures
"""

import sys
import time
import threading
from typing import Optional, Dict, Any, List
import json

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, 
    QLabel, QProgressBar, QFrame, QGroupBox, QPushButton,
    QApplication, QMainWindow, QSizePolicy
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QColor, QPalette, QPainter, QPainterPath, QLinearGradient, QBrush, QPen

# Suppress warnings
try:
    from src.warning_suppressor import suppress_all_warnings
    suppress_all_warnings()
except ImportError:
    pass

# Import GPU processors
try:
    from src.gpu_ai_processor import GPUAIProcessor, GPUStats, GPUMonitor
    GPU_AI_AVAILABLE = True
except ImportError:
    GPU_AI_AVAILABLE = False
    # Create placeholder classes for type annotations
    class GPUStats:
        def __init__(self):
            self.gpu_utilization = 0.0
            self.memory_utilization = 0.0
            self.memory_used = 0.0
            self.memory_total = 8.0
            self.temperature = 0.0
            self.power_draw = 0.0
            self.clock_speed = 0
    
    class GPUMonitor:
        def start_monitoring(self):
            return False
        
        def stop_monitoring(self):
            pass
    
    print("⚠️ GPU AI Processor not available")

# NVIDIA monitoring
try:
    # Suppress the deprecation warning for pynvml
    import warnings
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=FutureWarning)
        import pynvml
        import nvidia_ml_py3.nvidia_ml as nvml
    NVML_AVAILABLE = True
except ImportError:
    NVML_AVAILABLE = False


class AnimatedProgressBar(QProgressBar):
    """Custom animated progress bar with GPU-themed styling"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimum(0)
        self.setMaximum(100)
        self.setValue(0)
        
        # Animation
        self.animation = QPropertyAnimation(self, b"value")
        self.animation.setDuration(500)
        self.animation.setEasingCurve(QEasingCurve.OutCubic)
        
        self.setStyleSheet(self.get_progress_style())
    
    def animated_set_value(self, value: int):
        """Set value with smooth animation"""
        current = self.value()
        self.animation.setStartValue(current)
        self.animation.setEndValue(value)
        self.animation.start()
    
    def get_progress_style(self) -> str:
        return """
            QProgressBar {
                border: 2px solid #333333;
                border-radius: 8px;
                background-color: #1a1a1a;
                text-align: center;
                font-weight: bold;
                font-size: 11px;
                color: #ffffff;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00ff88, stop:0.5 #00cc66, stop:1 #009944);
                border-radius: 6px;
                margin: 1px;
            }
        """


class GPUTemperatureWidget(QWidget):
    """GPU temperature display with color-coded visualization"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.temperature = 0.0
        self.max_temp = 90.0  # RTX 4060 safe max temp
        self.setFixedSize(120, 80)
        
    def update_temperature(self, temp: float):
        """Update temperature and trigger repaint"""
        self.temperature = temp
        self.update()
    
    def paintEvent(self, event):
        """Custom paint event for temperature visualization"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Background
        painter.fillRect(self.rect(), QColor(26, 26, 26))
        
        # Temperature arc
        center_x, center_y = self.width() // 2, self.height() // 2
        radius = min(self.width(), self.height()) // 3
        
        # Color based on temperature
        if self.temperature < 60:
            color = QColor(0, 255, 136)  # Green - cool
        elif self.temperature < 75:
            color = QColor(255, 165, 0)  # Orange - warm
        else:
            color = QColor(255, 68, 68)  # Red - hot
        
        # Draw temperature arc
        painter.setPen(QPen(color, 6))
        start_angle = 45 * 16  # Qt uses 1/16 degrees
        span_angle = int((self.temperature / self.max_temp) * 270 * 16)
        
        painter.drawArc(
            center_x - radius, center_y - radius,
            radius * 2, radius * 2,
            start_angle, span_angle
        )
        
        # Temperature text
        painter.setPen(QColor(255, 255, 255))
        painter.setFont(QFont("Arial", 12, QFont.Bold))
        painter.drawText(
            self.rect(),
            Qt.AlignCenter,
            f"{self.temperature:.1f}°C"
        )


class GPUMemoryVisualizerWidget(QWidget):
    """GPU memory usage visualizer"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.memory_used = 0.0
        self.memory_total = 8.0  # RTX 4060 8GB
        self.setFixedSize(200, 100)
        
    def update_memory(self, used: float, total: float):
        """Update memory usage"""
        self.memory_used = used
        self.memory_total = total
        self.update()
    
    def paintEvent(self, event):
        """Custom paint event for memory visualization"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Background
        painter.fillRect(self.rect(), QColor(26, 26, 26))
        
        # Memory bars
        bar_width = 16
        bar_count = 8
        bar_spacing = (self.width() - (bar_count * bar_width)) // (bar_count + 1)
        
        used_ratio = self.memory_used / self.memory_total if self.memory_total > 0 else 0
        bars_filled = int(used_ratio * bar_count)
        
        for i in range(bar_count):
            x = bar_spacing + i * (bar_width + bar_spacing)
            y = 20
            height = self.height() - 40
            
            # Color based on usage
            if i < bars_filled:
                if used_ratio < 0.7:
                    color = QColor(0, 255, 136)  # Green
                elif used_ratio < 0.9:
                    color = QColor(255, 165, 0)  # Orange
                else:
                    color = QColor(255, 68, 68)  # Red
            else:
                color = QColor(60, 60, 60)  # Dark gray
            
            # Draw bar
            painter.fillRect(x, y, bar_width, height, QBrush(color))
        
        # Memory text
        painter.setPen(QColor(255, 255, 255))
        painter.setFont(QFont("Arial", 10, QFont.Bold))
        painter.drawText(
            10, self.height() - 5,
            f"{self.memory_used:.1f} / {self.memory_total:.1f} GB"
        )


class GPUPerformanceGraph(QWidget):
    """Real-time GPU performance graph"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.history = []
        self.max_points = 60  # 60 seconds of history
        self.setFixedHeight(100)
        self.setMinimumWidth(300)
        
    def add_data_point(self, value: float):
        """Add new data point to the graph"""
        self.history.append(value)
        if len(self.history) > self.max_points:
            self.history.pop(0)
        self.update()
    
    def paintEvent(self, event):
        """Custom paint event for performance graph"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Background
        painter.fillRect(self.rect(), QColor(26, 26, 26))
        
        # Grid lines
        painter.setPen(QPen(QColor(60, 60, 60), 1))
        for i in range(0, 101, 25):  # 0%, 25%, 50%, 75%, 100%
            y = self.height() - (i / 100.0 * self.height())
            painter.drawLine(0, int(y), self.width(), int(y))
        
        # Draw graph
        if len(self.history) > 1:
            # Create gradient
            gradient = QLinearGradient(0, 0, 0, self.height())
            gradient.setColorAt(0, QColor(0, 255, 136, 180))
            gradient.setColorAt(1, QColor(0, 255, 136, 50))
            
            # Draw area under curve
            path = QPainterPath()
            x_scale = self.width() / max(1, len(self.history) - 1)
            
            path.moveTo(0, self.height())
            for i, value in enumerate(self.history):
                x = i * x_scale
                y = self.height() - (value / 100.0 * self.height())
                path.lineTo(x, y)
            
            path.lineTo(self.width(), self.height())
            path.lineTo(0, self.height())
            
            painter.fillPath(path, QBrush(gradient))
            
            # Draw line
            painter.setPen(QPen(QColor(0, 255, 136), 2))
            for i in range(len(self.history) - 1):
                x1 = i * x_scale
                y1 = self.height() - (self.history[i] / 100.0 * self.height())
                x2 = (i + 1) * x_scale
                y2 = self.height() - (self.history[i + 1] / 100.0 * self.height())
                painter.drawLine(int(x1), int(y1), int(x2), int(y2))


class GPUMonitorWidget(QWidget):
    """Main GPU monitoring widget for RTX 4060"""
    
    # Signals
    gpu_stats_updated = pyqtSignal(object)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # GPU monitoring
        self.gpu_processor = None
        self.gpu_monitor = None
        self.monitoring_active = False
        
        # Update timer
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_gpu_stats)
        
        # Initialize GPU processor
        self._initialize_gpu_components()
        
        # Setup UI
        self.setup_ui()
        
        # Start monitoring
        self.start_monitoring()
    
    def _initialize_gpu_components(self):
        """Initialize GPU monitoring components"""
        try:
            if GPU_AI_AVAILABLE:
                self.gpu_processor = GPUAIProcessor()
                self.gpu_monitor = self.gpu_processor.gpu_monitor
                print("✅ GPU monitoring components initialized")
            else:
                print("⚠️ GPU AI processor not available")
                
        except Exception as e:
            print(f"❌ Failed to initialize GPU components: {e}")
    
    def setup_ui(self):
        """Setup the GPU monitor user interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)
        
        # Header
        header_layout = QHBoxLayout()
        
        title_label = QLabel("🎮 GPU Monitor - RTX 4060")
        title_label.setStyleSheet("""
            QLabel {
                color: #00ff88;
                font-size: 16px;
                font-weight: bold;
                padding: 5px;
            }
        """)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Status indicator
        self.status_label = QLabel("●")
        self.status_label.setStyleSheet("color: #ff4444; font-size: 16px;")
        header_layout.addWidget(self.status_label)
        
        layout.addLayout(header_layout)
        
        # Main stats section
        stats_group = QGroupBox("📊 GPU Statistics")
        stats_group.setStyleSheet(self.get_group_style())
        stats_layout = QGridLayout(stats_group)
        
        # GPU Utilization
        stats_layout.addWidget(QLabel("GPU Utilization:"), 0, 0)
        self.gpu_util_bar = AnimatedProgressBar()
        stats_layout.addWidget(self.gpu_util_bar, 0, 1)
        self.gpu_util_label = QLabel("0%")
        self.gpu_util_label.setStyleSheet("color: #ffffff; font-weight: bold;")
        stats_layout.addWidget(self.gpu_util_label, 0, 2)
        
        # Memory Usage
        stats_layout.addWidget(QLabel("Memory Usage:"), 1, 0)
        self.memory_bar = AnimatedProgressBar()
        stats_layout.addWidget(self.memory_bar, 1, 1)
        self.memory_label = QLabel("0 / 8 GB")
        self.memory_label.setStyleSheet("color: #ffffff; font-weight: bold;")
        stats_layout.addWidget(self.memory_label, 1, 2)
        
        # Temperature
        stats_layout.addWidget(QLabel("Temperature:"), 2, 0)
        self.temp_widget = GPUTemperatureWidget()
        stats_layout.addWidget(self.temp_widget, 2, 1, 1, 2)
        
        layout.addWidget(stats_group)
        
        # Performance visualization
        perf_group = QGroupBox("📈 Performance Graph")
        perf_group.setStyleSheet(self.get_group_style())
        perf_layout = QVBoxLayout(perf_group)
        
        self.performance_graph = GPUPerformanceGraph()
        perf_layout.addWidget(self.performance_graph)
        
        layout.addWidget(perf_group)
        
        # Memory visualizer
        mem_group = QGroupBox("💾 Memory Visualization")
        mem_group.setStyleSheet(self.get_group_style())
        mem_layout = QHBoxLayout(mem_group)
        
        self.memory_visualizer = GPUMemoryVisualizerWidget()
        mem_layout.addWidget(self.memory_visualizer, 0, Qt.AlignCenter)
        
        layout.addWidget(mem_group)
        
        # Performance metrics
        metrics_group = QGroupBox("⚡ Performance Metrics")
        metrics_group.setStyleSheet(self.get_group_style())
        metrics_layout = QGridLayout(metrics_group)
        
        # GPU Processing Stats
        metrics_layout.addWidget(QLabel("GPU Requests:"), 0, 0)
        self.gpu_requests_label = QLabel("0")
        self.gpu_requests_label.setStyleSheet("color: #00ff88; font-weight: bold;")
        metrics_layout.addWidget(self.gpu_requests_label, 0, 1)
        
        metrics_layout.addWidget(QLabel("GPU Efficiency:"), 0, 2)
        self.gpu_efficiency_label = QLabel("0%")
        self.gpu_efficiency_label.setStyleSheet("color: #00ff88; font-weight: bold;")
        metrics_layout.addWidget(self.gpu_efficiency_label, 0, 3)
        
        # Power and Clock
        metrics_layout.addWidget(QLabel("Power Draw:"), 1, 0)
        self.power_label = QLabel("0 W")
        self.power_label.setStyleSheet("color: #ffaa00; font-weight: bold;")
        metrics_layout.addWidget(self.power_label, 1, 1)
        
        metrics_layout.addWidget(QLabel("Clock Speed:"), 1, 2)
        self.clock_label = QLabel("0 MHz")
        self.clock_label.setStyleSheet("color: #ffaa00; font-weight: bold;")
        metrics_layout.addWidget(self.clock_label, 1, 3)
        
        layout.addWidget(metrics_group)
        
        # Control buttons
        control_layout = QHBoxLayout()
        
        self.toggle_button = QPushButton("🔄 Toggle Monitoring")
        self.toggle_button.setStyleSheet(self.get_button_style("#0078d4"))
        self.toggle_button.clicked.connect(self.toggle_monitoring)
        control_layout.addWidget(self.toggle_button)
        
        self.reset_button = QPushButton("📊 Reset Stats")
        self.reset_button.setStyleSheet(self.get_button_style("#dc3545"))
        self.reset_button.clicked.connect(self.reset_stats)
        control_layout.addWidget(self.reset_button)
        
        control_layout.addStretch()
        layout.addLayout(control_layout)
        
        # Apply main widget styling
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a1a;
                color: #ffffff;
            }
        """)
    
    def start_monitoring(self):
        """Start GPU monitoring"""
        if self.gpu_monitor and not self.monitoring_active:
            try:
                if self.gpu_monitor.start_monitoring():
                    self.monitoring_active = True
                    self.update_timer.start(1000)  # Update every second
                    self.status_label.setStyleSheet("color: #00ff88; font-size: 16px;")
                    print("🔥 GPU monitoring started")
                    return True
                    
            except Exception as e:
                print(f"❌ Failed to start GPU monitoring: {e}")
                
        # Fallback: simulate monitoring for demo
        if not self.monitoring_active:
            self.monitoring_active = True
            self.update_timer.start(1000)
            self.status_label.setStyleSheet("color: #ffaa00; font-size: 16px;")
            print("🔄 GPU monitoring simulation started")
            return True
            
        return False
    
    def stop_monitoring(self):
        """Stop GPU monitoring"""
        self.monitoring_active = False
        self.update_timer.stop()
        
        if self.gpu_monitor:
            self.gpu_monitor.stop_monitoring()
        
        self.status_label.setStyleSheet("color: #ff4444; font-size: 16px;")
        print("🔇 GPU monitoring stopped")
    
    def toggle_monitoring(self):
        """Toggle GPU monitoring on/off"""
        if self.monitoring_active:
            self.stop_monitoring()
            self.toggle_button.setText("▶️ Start Monitoring")
        else:
            self.start_monitoring()
            self.toggle_button.setText("⏸️ Stop Monitoring")
    
    def update_gpu_stats(self):
        """Update GPU statistics display"""
        try:
            if self.gpu_processor:
                # Get real GPU stats
                gpu_stats = self.gpu_processor.get_gpu_stats()
                
                if gpu_stats:
                    # Update real stats
                    self._update_ui_with_stats(gpu_stats)
                    
                    # Get performance stats
                    perf_stats = self.gpu_processor.get_performance_stats()
                    self._update_performance_stats(perf_stats)
                    
                    # Emit signal
                    self.gpu_stats_updated.emit(gpu_stats)
                    return
            
            # Fallback: simulate stats for demo
            self._simulate_gpu_stats()
            
        except Exception as e:
            print(f"⚠️ GPU stats update error: {e}")
            self._simulate_gpu_stats()
    
    def _update_ui_with_stats(self, stats: GPUStats):
        """Update UI with real GPU statistics"""
        # GPU utilization
        util = int(stats.gpu_utilization)
        self.gpu_util_bar.animated_set_value(util)
        self.gpu_util_label.setText(f"{util}%")
        
        # Memory
        mem_percent = int(stats.memory_utilization)
        self.memory_bar.animated_set_value(mem_percent)
        self.memory_label.setText(f"{stats.memory_used:.1f} / {stats.memory_total:.1f} GB")
        self.memory_visualizer.update_memory(stats.memory_used, stats.memory_total)
        
        # Temperature
        self.temp_widget.update_temperature(stats.temperature)
        
        # Performance graph
        self.performance_graph.add_data_point(stats.gpu_utilization)
        
        # Metrics
        self.power_label.setText(f"{stats.power_draw:.1f} W")
        self.clock_label.setText(f"{stats.clock_speed} MHz")
    
    def _update_performance_stats(self, perf_stats: Dict[str, Any]):
        """Update performance statistics"""
        processing_stats = perf_stats.get('processing_stats', {})
        
        gpu_requests = processing_stats.get('gpu_requests', 0)
        gpu_efficiency = perf_stats.get('gpu_efficiency', 0)
        
        self.gpu_requests_label.setText(str(gpu_requests))
        self.gpu_efficiency_label.setText(f"{gpu_efficiency:.1f}%")
    
    def _simulate_gpu_stats(self):
        """Simulate GPU stats for demonstration"""
        import random
        
        # Simulate realistic RTX 4060 stats
        gpu_util = random.uniform(20, 85)
        memory_used = random.uniform(1.5, 6.5)
        memory_total = 8.0
        temperature = random.uniform(45, 75)
        power = random.uniform(80, 120)
        clock = random.randint(1800, 2500)
        
        # Update UI
        self.gpu_util_bar.animated_set_value(int(gpu_util))
        self.gpu_util_label.setText(f"{gpu_util:.1f}%")
        
        mem_percent = int((memory_used / memory_total) * 100)
        self.memory_bar.animated_set_value(mem_percent)
        self.memory_label.setText(f"{memory_used:.1f} / {memory_total:.1f} GB")
        self.memory_visualizer.update_memory(memory_used, memory_total)
        
        self.temp_widget.update_temperature(temperature)
        self.performance_graph.add_data_point(gpu_util)
        
        self.power_label.setText(f"{power:.1f} W")
        self.clock_label.setText(f"{clock} MHz")
        
        # Simulate performance stats
        self.gpu_requests_label.setText(str(random.randint(50, 200)))
        self.gpu_efficiency_label.setText(f"{random.uniform(60, 95):.1f}%")
    
    def reset_stats(self):
        """Reset performance statistics"""
        self.performance_graph.history.clear()
        self.performance_graph.update()
        
        if self.gpu_processor:
            # Reset processor stats
            self.gpu_processor.processing_stats = {
                'total_requests': 0,
                'gpu_requests': 0,
                'cpu_fallbacks': 0,
                'average_gpu_time': 0.0,
                'average_cpu_time': 0.0
            }
        
        print("📊 GPU stats reset")
    
    def get_group_style(self) -> str:
        """Get group box styling"""
        return """
            QGroupBox {
                font-weight: bold;
                color: #ffffff;
                border: 2px solid #404040;
                border-radius: 10px;
                margin: 10px 0;
                padding-top: 15px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #2a2a2a, stop:1 #1a1a1a);
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px;
                font-size: 13px;
                color: #00ff88;
            }
        """
    
    def get_button_style(self, color: str) -> str:
        """Get button styling"""
        return f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 {color}, stop:1 {color}dd);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 15px;
                font-weight: bold;
                font-size: 11px;
                margin: 2px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 {color}ee, stop:1 {color}bb);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 {color}cc, stop:1 {color}99);
            }}
        """
    
    def cleanup(self):
        """Cleanup GPU monitoring resources"""
        self.stop_monitoring()
        if self.gpu_processor:
            self.gpu_processor.cleanup()


# Test application
def test_gpu_monitor_widget():
    """Test the GPU monitor widget"""
    app = QApplication(sys.argv)
    
    # Create main window
    window = QMainWindow()
    window.setWindowTitle("🎮 RTX 4060 GPU Monitor - Jarvis AI")
    window.setGeometry(100, 100, 800, 900)
    
    # Create GPU monitor widget
    gpu_monitor = GPUMonitorWidget()
    
    # Set as central widget
    window.setCentralWidget(gpu_monitor)
    
    # Apply dark theme
    window.setStyleSheet("""
        QMainWindow {
            background-color: #0d0d0d;
        }
    """)
    
    # Connect signals
    def on_gpu_stats_updated(stats):
        if hasattr(stats, 'gpu_utilization'):
            print(f"🎮 GPU: {stats.gpu_utilization:.1f}% | "
                  f"Mem: {stats.memory_used:.1f}GB | "
                  f"Temp: {stats.temperature:.1f}°C")
    
    gpu_monitor.gpu_stats_updated.connect(on_gpu_stats_updated)
    
    # Show window
    window.show()
    
    # Cleanup on exit
    def cleanup_on_exit():
        gpu_monitor.cleanup()
    
    app.aboutToQuit.connect(cleanup_on_exit)
    
    return app.exec_()


if __name__ == "__main__":
    test_gpu_monitor_widget()