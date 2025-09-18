#!/usr/bin/env python3
"""
Jarvis AI Agent - Complete GUI with REAL Animated Sphere
Complete rebuild with the actual animated sphere from the GUI files, fully optimized and functional
"""
import sys
import os
import json
import time
import threading
import logging
import numpy as np
import math
import random
from typing import Optional, Dict, Any, List, Union, Tuple
from datetime import datetime

# Configure logging early
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import TensorFlow configuration first to suppress warnings (optional)
try:
    from src.tf_config import initialize as tf_initialize
    tf_initialize()
    logger.info("TensorFlow configuration initialized")
except Exception as e:
    logger.warning(f"TensorFlow configuration not applied: {e}")

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# PyQt5 imports
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QGridLayout, QSplitter, QTabWidget, QGroupBox, QFrame,
    QPushButton, QLabel, QTextEdit, QLineEdit, QProgressBar,
    QSlider, QCheckBox, QComboBox, QSpinBox, QDoubleSpinBox,
    QScrollArea, QListWidget, QTreeWidget, QTreeWidgetItem,
    QMenuBar, QToolBar, QStatusBar, QMessageBox, QDialog,
    QDialogButtonBox, QFormLayout, QPlainTextEdit, QInputDialog
)
from PyQt5.QtCore import (
    Qt, QTimer, QThread, pyqtSignal, pyqtSlot, QMutex, QSize, QPropertyAnimation, QEasingCurve
)
from PyQt5.QtGui import (
    QIcon, QFont, QPixmap, QPainter, QPen, QBrush, QColor,
    QLinearGradient, QRadialGradient, QConicalGradient, QPalette
)

# Import Jarvis components with robust fallback
SIMPLIFIED_MODE = False
try:
    from src.core import AICore, VoiceEvent, ProcessingTask
    logger.info("Loaded full AICore")
except Exception as e:
    logger.warning(f"Full AICore unavailable ({e}). Falling back to simplified core.")
    try:
        from src.core_simplified import AICore, VoiceEvent, ProcessingTask
        SIMPLIFIED_MODE = True
        logger.info("Loaded simplified AICore")
    except Exception as e2:
        logger.error(f"Failed to load simplified AICore: {e2}")
        raise

# Camera and analysis modules
try:
    from src.camera_manager import CameraManager, CameraConfig, numpy_to_qpixmap
except Exception as e:
    logger.error(f"Camera modules failed to import: {e}")
    raise

try:
    from src.face_analyzer import FaceAnalyzer, create_face_analysis_processor
except Exception as e:
    logger.warning(f"Face analyzer limited: {e}")
    FaceAnalyzer = None
    create_face_analysis_processor = None

try:
    from config.config import config
except Exception as e:
    class _DummyConfig:
        def get(self, k, default=None):
            return default
        def set(self, k, v):
            pass
        def save(self):
            pass
    logger.warning(f"Config module not available: {e}. Using defaults.")
    config = _DummyConfig()


class RealAnimatedSphereWidget(QWidget):
    """REAL Animated Sphere with exact same effects as GUI files"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(400, 400)
        self.setFixedSize(400, 400)
        
        # Animation states - exactly like the HTML versions
        self.current_state = "idle"  # idle, listening, processing
        self.audio_level = 0.0
        
        # Animation properties
        self.rotation_angle = 0.0
        self.pulse_scale = 1.0
        self.glow_intensity = 0.5
        self.waveform_heights = [0.2] * 12  # 12 bars like HTML
        self.particles = []
        self.ripple_radius = 0.0
        
        # Colors - exact same as HTML
        self.colors = {
            'blue': QColor(0, 153, 255),      # #0099ff
            'cyan': QColor(0, 255, 255),      # #00ffff  
            'silver': QColor(192, 192, 192),   # #c0c0c0
            'purple': QColor(138, 43, 226),    # #8a2be2
            'magenta': QColor(255, 0, 255),    # #ff00ff
        }
        
        # Initialize particles
        self.init_particles()
        
        # Animation timer - 60 FPS for smooth animations
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.update_animation)
        self.animation_timer.start(16)  # ~60 FPS
        
        # Waveform animation timer
        self.waveform_timer = QTimer()
        self.waveform_timer.timeout.connect(self.update_waveform)
        self.waveform_timer.start(100)  # 10 FPS for waveform
    
    def init_particles(self):
        """Initialize particles exactly like HTML version"""
        self.particles = []
        for i in range(30):
            angle = random.uniform(0, 2 * math.pi)
            radius = random.uniform(160, 200)
            particle = {
                'x': math.cos(angle) * radius,
                'y': math.sin(angle) * radius,
                'size': random.uniform(1, 3),
                'speed': random.uniform(2, 4),
                'angle': angle,
                'radius': radius,
                'opacity': random.uniform(0.3, 1.0),
                'delay': random.uniform(0, 3)
            }
            self.particles.append(particle)
    
    def set_state(self, state):
        """Set animation state - idle, listening, processing"""
        if state != self.current_state:
            self.current_state = state
            if state == "listening":
                self.glow_intensity = 1.0
            elif state == "processing":
                self.glow_intensity = 0.8
            else:  # idle
                self.glow_intensity = 0.5
    
    def set_audio_level(self, level):
        """Update audio level for waveform animation"""
        self.audio_level = max(0.0, min(1.0, float(level)))
    
    def trigger_wake_word(self):
        """Trigger wake word ripple effect"""
        self.ripple_radius = 280
    
    def update_animation(self):
        """Update all animation properties - 60 FPS"""
        # Rotation animation - exactly like HTML
        if self.current_state == "processing":
            self.rotation_angle += 4.0  # Faster for processing
        else:
            self.rotation_angle += 1.0
        
        if self.rotation_angle >= 360:
            self.rotation_angle = 0
        
        # Pulse animation based on state
        if self.current_state == "listening":
            # Breathing pulse - 4s cycle like HTML
            cycle = (time.time() % 4.0) / 4.0
            self.pulse_scale = 1.0 + 0.08 * math.sin(cycle * 2 * math.pi)
        elif self.current_state == "processing":
            # Fast pulse - 0.5s cycle like HTML
            cycle = (time.time() % 0.5) / 0.5
            self.pulse_scale = 1.0 + 0.03 * math.sin(cycle * 2 * math.pi)
        else:  # idle
            # Slow glow - 6s cycle like HTML
            cycle = (time.time() % 6.0) / 6.0
            self.pulse_scale = 1.0 + 0.02 * math.sin(cycle * 2 * math.pi)
        
        # Update particles
        for particle in self.particles:
            particle['angle'] += particle['speed'] * 0.01
            if particle['angle'] >= 2 * math.pi:
                particle['angle'] = 0
            
            particle['x'] = math.cos(particle['angle']) * particle['radius']
            particle['y'] = math.sin(particle['angle']) * particle['radius']
        
        # Update ripple effect
        if self.ripple_radius > 0:
            self.ripple_radius += 5
            if self.ripple_radius > 300:
                self.ripple_radius = 0
        
        self.update()
    
    def update_waveform(self):
        """Update waveform bars - exactly like HTML"""
        for i in range(12):
            if self.current_state == "listening" or self.current_state == "processing":
                # Animated waveform with delays
                delay = i * 0.1
                cycle_time = time.time() + delay
                
                if self.current_state == "processing":
                    # Faster animation for processing
                    height = 0.2 + 0.8 * abs(math.sin(cycle_time * 15))
                else:
                    # Normal animation for listening
                    height = 0.2 + 0.8 * abs(math.sin(cycle_time * 5))
                
                # Add audio level influence
                height *= (0.5 + 0.5 * self.audio_level)
                self.waveform_heights[i] = height
            else:
                # Idle state - minimal animation
                self.waveform_heights[i] = 0.3 + 0.1 * math.sin(time.time() + i * 0.5)
    
    def paintEvent(self, event):
        """Paint the real animated sphere with all effects"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        center_x = rect.width() / 2
        center_y = rect.height() / 2
        
        # Clear background with gradient
        gradient = QLinearGradient(0, 0, 0, rect.height())
        gradient.setColorAt(0, QColor(10, 15, 20))  # #0a0f14
        gradient.setColorAt(1, QColor(0, 0, 0))     # #000000
        painter.fillRect(rect, QBrush(gradient))
        
        # Draw particles exactly like HTML
        for particle in self.particles:
            x = center_x + particle['x']
            y = center_y + particle['y']
            size = particle['size']
            
            particle_color = QColor(255, 255, 255)
            particle_color.setAlphaF(particle['opacity'] * 0.6)
            
            painter.setBrush(QBrush(particle_color))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(int(x - size/2), int(y - size/2), int(size), int(size))
        
        # Save painter state for transformations
        painter.save()
        painter.translate(center_x, center_y)
        
        # Draw outer glow rings with rotation - exactly like HTML gradient-ring
        painter.save()
        painter.rotate(self.rotation_angle)
        
        # Multiple glow layers for depth
        for i in range(3):
            radius = (140 + i * 20) * self.pulse_scale
            alpha = self.glow_intensity * (0.6 - i * 0.15)
            
            # Create conic gradient exactly like HTML
            gradient = QConicalGradient(0, 0, 0)
            colors = [self.colors['blue'], self.colors['cyan'], self.colors['silver'], 
                     self.colors['purple'], self.colors['magenta'], self.colors['blue']]
            
            for j, color in enumerate(colors):
                pos = j / (len(colors) - 1)
                color.setAlphaF(alpha)
                gradient.setColorAt(pos, color)
            
            painter.setBrush(QBrush(gradient))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(int(-radius), int(-radius), int(radius * 2), int(radius * 2))
        
        painter.restore()
        
        # Draw main sphere center - dark with border
        sphere_radius = 112  # 224px diameter like HTML
        sphere_color = QColor(0, 0, 0, 77)  # rgba(0,0,0,0.3) like HTML
        border_color = QColor(255, 255, 255, 13)  # rgba(255,255,255,0.05) like HTML
        
        painter.setBrush(QBrush(sphere_color))
        painter.setPen(QPen(border_color, 1))
        painter.drawEllipse(int(-sphere_radius), int(-sphere_radius), 
                          int(sphere_radius * 2), int(sphere_radius * 2))
        
        # Draw waveform bars exactly like HTML
        bar_width = 3
        bar_spacing = 5
        total_width = 12 * (bar_width + bar_spacing) - bar_spacing
        start_x = -total_width / 2
        
        for i, height in enumerate(self.waveform_heights):
            x = start_x + i * (bar_width + bar_spacing)
            bar_height = height * 60  # Scale to appropriate size
            
            # Color animation like HTML - cycle through colors
            cycle = (time.time() + i * 0.1) % 1.2
            if cycle < 0.3:
                color = self.colors['blue']
            elif cycle < 0.6:
                color = self.colors['cyan']
            elif cycle < 0.9:
                color = self.colors['magenta']
            else:
                color = self.colors['purple']
            
            # Set opacity based on state
            if self.current_state == "listening" or self.current_state == "processing":
                color.setAlphaF(1.0)
            else:
                color.setAlphaF(0.3)
            
            painter.setBrush(QBrush(color))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(int(x), int(-bar_height/2), bar_width, int(bar_height), 2, 2)
        
        # Draw central ripple effect for wake word
        if self.ripple_radius > 0:
            ripple_color = QColor(255, 255, 255, 128)
            ripple_alpha = 1.0 - (self.ripple_radius / 300.0)
            ripple_color.setAlphaF(ripple_alpha)
            
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(ripple_color, 2))
            painter.drawEllipse(int(-self.ripple_radius/2), int(-self.ripple_radius/2), 
                              int(self.ripple_radius), int(self.ripple_radius))
        
        # Draw light reflection like HTML
        if self.current_state != "idle":
            reflection_color = QColor(255, 255, 255, 77)  # rgba(255,255,255,0.3)
            painter.setBrush(QBrush(reflection_color))
            painter.setPen(Qt.NoPen)
            painter.save()
            painter.rotate(-45)
            painter.drawRoundedRect(-32, -1, 64, 2, 1, 1)
            painter.restore()
        
        painter.restore()
        
        # Draw state text
        state_text = {
            "idle": "What can I help you with?",
            "listening": "Listening...",
            "processing": "Processing..."
        }.get(self.current_state, "JARVIS")
        
        painter.setPen(QColor(255, 255, 255, 179))  # rgba(255,255,255,0.7)
        font = QFont("Roboto", 18, QFont.Light)
        painter.setFont(font)
        
        text_rect = painter.fontMetrics().boundingRect(state_text)
        text_x = center_x - text_rect.width() / 2
        text_y = center_y + 150
        
        painter.drawText(int(text_x), int(text_y), state_text)


class OptimizedChatWidget(QWidget):
    """Optimized chat interface with working buttons"""
    
    messageSubmitted = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.messages = []
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)
        
        # Chat display area
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setStyleSheet("""
            QTextEdit {
                background-color: rgba(16, 25, 34, 0.8);
                border: 1px solid rgba(0, 153, 255, 0.3);
                border-radius: 10px;
                color: white;
                font-family: 'Roboto', sans-serif;
                font-size: 14px;
                padding: 15px;
            }
        """)
        layout.addWidget(self.chat_display)
        
        # Input area
        input_layout = QHBoxLayout()
        
        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("Type your message here...")
        self.message_input.setStyleSheet("""
            QLineEdit {
                background-color: rgba(16, 25, 34, 0.9);
                border: 2px solid rgba(0, 153, 255, 0.3);
                border-radius: 25px;
                color: white;
                font-size: 14px;
                padding: 12px 20px;
            }
            QLineEdit:focus {
                border-color: rgba(0, 153, 255, 0.8);
                background-color: rgba(16, 25, 34, 1.0);
            }
        """)
        self.message_input.returnPressed.connect(self.send_message)
        input_layout.addWidget(self.message_input)
        
        # Send button
        self.send_btn = QPushButton("Send")
        self.send_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(0, 153, 255, 0.8),
                    stop:1 rgba(0, 255, 255, 0.8));
                border: none;
                border-radius: 20px;
                color: white;
                font-weight: bold;
                font-size: 14px;
                padding: 12px 25px;
                min-width: 80px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(0, 153, 255, 1.0),
                    stop:1 rgba(0, 255, 255, 1.0));
            }
            QPushButton:pressed {
                transform: scale(0.95);
            }
        """)
        self.send_btn.clicked.connect(self.send_message)
        input_layout.addWidget(self.send_btn)
        
        layout.addLayout(input_layout)
    
    def send_message(self):
        """Send message with proper error handling"""
        text = self.message_input.text().strip()
        if text:
            self.add_user_message(text)
            self.message_input.clear()
            self.messageSubmitted.emit(text)
    
    def add_user_message(self, message):
        """Add user message to chat"""
        timestamp = datetime.now().strftime("%H:%M")
        self.chat_display.append(f'<div style="color: #00ffff; margin: 10px 0;"><b>[{timestamp}] You:</b> {message}</div>')
    
    def add_ai_message(self, message, processing_time=0.0):
        """Add AI response to chat"""
        timestamp = datetime.now().strftime("%H:%M")
        time_info = f" ({processing_time:.2f}s)" if processing_time > 0 else ""
        self.chat_display.append(f'<div style="color: #0099ff; margin: 10px 0;"><b>[{timestamp}] Jarvis{time_info}:</b> {message}</div>')
    
    def add_system_message(self, message, level="info"):
        """Add system message to chat"""
        timestamp = datetime.now().strftime("%H:%M")
        colors = {
            "info": "#00ffff",
            "success": "#00ff00", 
            "warning": "#ff8800",
            "error": "#ff0044"
        }
        color = colors.get(level, "#00ffff")
        self.chat_display.append(f'<div style="color: {color}; margin: 10px 0; font-style: italic;"><b>[{timestamp}] System:</b> {message}</div>')


class ControlPanelWidget(QWidget):
    """Optimized control panel with working buttons"""
    
    voiceToggled = pyqtSignal(bool)
    testVoiceClicked = pyqtSignal()
    emergencyStop = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_listening = False
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Title
        title = QLabel("Voice Controls")
        title.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 20px;
                font-weight: bold;
                margin-bottom: 10px;
            }
        """)
        layout.addWidget(title)
        
        # Voice toggle button
        self.voice_btn = QPushButton("🎤 Start Listening")
        self.voice_btn.setStyleSheet(self.get_button_style("#0099ff", "#00ffff"))
        self.voice_btn.clicked.connect(self.toggle_voice)
        layout.addWidget(self.voice_btn)
        
        # Test voice button
        test_btn = QPushButton("🔊 Test Voice")
        test_btn.setStyleSheet(self.get_button_style("#8a2be2", "#ff00ff"))
        test_btn.clicked.connect(self.test_voice)
        layout.addWidget(test_btn)
        
        # Emergency stop button
        stop_btn = QPushButton("⛔ Emergency Stop")
        stop_btn.setStyleSheet(self.get_button_style("#ff0044", "#ff4488"))
        stop_btn.clicked.connect(self.emergency_stop)
        layout.addWidget(stop_btn)
        
        # Status indicators
        self.status_label = QLabel("Status: Ready")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #00ffff;
                font-size: 14px;
                padding: 10px;
                background-color: rgba(16, 25, 34, 0.8);
                border: 1px solid rgba(0, 153, 255, 0.3);
                border-radius: 5px;
                margin-top: 10px;
            }
        """)
        layout.addWidget(self.status_label)
        
        layout.addStretch()
    
    def get_button_style(self, color1, color2):
        return f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {color1}, stop:1 {color2});
                border: none;
                border-radius: 15px;
                color: white;
                font-weight: bold;
                font-size: 16px;
                padding: 15px 25px;
                min-height: 20px;
            }}
            QPushButton:hover {{
                transform: scale(1.05);
                filter: brightness(1.2);
            }}
            QPushButton:pressed {{
                transform: scale(0.95);
            }}
        """
    
    def toggle_voice(self):
        """Toggle voice listening state"""
        self.is_listening = not self.is_listening
        if self.is_listening:
            self.voice_btn.setText("🛑 Stop Listening")
            self.voice_btn.setStyleSheet(self.get_button_style("#ff0044", "#ff4488"))
            self.status_label.setText("Status: Listening...")
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #00ff00;
                    font-size: 14px;
                    padding: 10px;
                    background-color: rgba(0, 255, 0, 0.1);
                    border: 1px solid rgba(0, 255, 0, 0.3);
                    border-radius: 5px;
                    margin-top: 10px;
                }
            """)
        else:
            self.voice_btn.setText("🎤 Start Listening")
            self.voice_btn.setStyleSheet(self.get_button_style("#0099ff", "#00ffff"))
            self.status_label.setText("Status: Ready")
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #00ffff;
                    font-size: 14px;
                    padding: 10px;
                    background-color: rgba(16, 25, 34, 0.8);
                    border: 1px solid rgba(0, 153, 255, 0.3);
                    border-radius: 5px;
                    margin-top: 10px;
                }
            """)
        
        self.voiceToggled.emit(self.is_listening)
    
    def test_voice(self):
        """Test voice system"""
        self.testVoiceClicked.emit()
        self.status_label.setText("Status: Testing voice...")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #ff8800;
                font-size: 14px;
                padding: 10px;
                background-color: rgba(255, 136, 0, 0.1);
                border: 1px solid rgba(255, 136, 0, 0.3);
                border-radius: 5px;
                margin-top: 10px;
            }
        """)
        QTimer.singleShot(3000, self.reset_status)
    
    def emergency_stop(self):
        """Emergency stop all systems"""
        self.is_listening = False
        self.voice_btn.setText("🎤 Start Listening")
        self.voice_btn.setStyleSheet(self.get_button_style("#0099ff", "#00ffff"))
        self.status_label.setText("Status: Emergency Stop!")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #ff0044;
                font-size: 14px;
                padding: 10px;
                background-color: rgba(255, 0, 68, 0.1);
                border: 1px solid rgba(255, 0, 68, 0.3);
                border-radius: 5px;
                margin-top: 10px;
            }
        """)
        self.emergencyStop.emit()
        QTimer.singleShot(5000, self.reset_status)
    
    def reset_status(self):
        """Reset status to ready"""
        if not self.is_listening:
            self.status_label.setText("Status: Ready")
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #00ffff;
                    font-size: 14px;
                    padding: 10px;
                    background-color: rgba(16, 25, 34, 0.8);
                    border: 1px solid rgba(0, 153, 255, 0.3);
                    border-radius: 5px;
                    margin-top: 10px;
                }
            """)


class AIWorkerThread(QThread):
    """Optimized AI worker thread"""
    voice_event = pyqtSignal(object)
    ai_response = pyqtSignal(str, float)
    system_message = pyqtSignal(str, str)
    audio_level = pyqtSignal(float)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ai_core = None
        self.mutex = QMutex()
        self.running = False
    
    def initialize_ai_core(self):
        try:
            self.ai_core = AICore()
            if hasattr(self.ai_core, 'voice') and self.ai_core.voice:
                self.ai_core.voice.event_callback = self.handle_voice_event
            self.system_message.emit("AI Core initialized successfully" + (" (Simplified)" if SIMPLIFIED_MODE else ""), "success")
            return True
        except Exception as e:
            self.system_message.emit(f"Failed to initialize AI Core: {e}", "error")
            return False
    
    def handle_voice_event(self, event):
        self.voice_event.emit(event)
    
    def start_real_time_mode(self):
        if self.ai_core:
            try:
                if self.ai_core.start_real_time_mode():
                    self.system_message.emit("Real-time mode started", "success")
                    self.running = True
                else:
                    self.system_message.emit("Failed to start real-time mode", "error")
            except Exception as e:
                self.system_message.emit(f"Error starting real-time mode: {e}", "error")
    
    def stop_real_time_mode(self):
        if self.ai_core:
            try:
                self.ai_core.stop_real_time_mode()
                self.system_message.emit("Real-time mode stopped", "info")
                self.running = False
            except Exception as e:
                self.system_message.emit(f"Error stopping real-time mode: {e}", "error")
    
    def process_text_query(self, query: str):
        if self.ai_core:
            try:
                start_time = time.time()
                response = self.ai_core.process_query(query, async_mode=False)
                processing_time = time.time() - start_time
                
                # Ensure the response is valid and not empty
                if response and response.strip():
                    self.ai_response.emit(response, processing_time)
                    logging.info(f"AI response generated: {response[:100]}...")
                else:
                    # Provide a default response if empty
                    default_response = "I understand, but I'm not sure how to respond to that right now."
                    self.ai_response.emit(default_response, processing_time)
                    logging.warning(f"Empty response for query: {query}")
                    
            except Exception as e:
                error_response = f"I'm sorry, I encountered an error: {str(e)}"
                self.ai_response.emit(error_response, 0.0)
                logging.error(f"Error processing query '{query}': {e}")
    
    def cleanup(self):
        if self.ai_core:
            try:
                if hasattr(self.ai_core, 'stop'):
                    self.ai_core.stop()
                self.system_message.emit("AI Core stopped", "info")
            except Exception as e:
                self.system_message.emit(f"Error during cleanup: {e}", "warning")


class JarvisCompleteMainWindow(QMainWindow):
    """Complete Jarvis GUI with real animated sphere and optimized functionality"""
    
    def __init__(self):
        super().__init__()
        self.ai_worker = None
        self.ai_core = None
        self.setup_ui()
        self.setup_ai_worker()
        self.apply_theme()
    
    def setup_ui(self):
        self.setWindowTitle("Jarvis AI Agent - Complete Interface" + (" (Simplified Mode)" if SIMPLIFIED_MODE else ""))
        self.setMinimumSize(1400, 900)
        self.resize(1600, 1000)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Left panel - Animated Sphere
        left_panel = QWidget()
        left_panel.setMinimumWidth(500)
        left_panel.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0a0f14, stop:1 #000000);
            }
        """)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(20, 20, 20, 20)
        left_layout.setAlignment(Qt.AlignCenter)
        
        # Real animated sphere
        self.animated_sphere = RealAnimatedSphereWidget()
        left_layout.addWidget(self.animated_sphere, 0, Qt.AlignCenter)
        
        # Control panel
        self.control_panel = ControlPanelWidget()
        self.control_panel.voiceToggled.connect(self.handle_voice_toggle)
        self.control_panel.testVoiceClicked.connect(self.test_voice)
        self.control_panel.emergencyStop.connect(self.emergency_stop)
        left_layout.addWidget(self.control_panel)
        
        main_layout.addWidget(left_panel)
        
        # Right panel - Chat and controls
        right_panel = QWidget()
        right_panel.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(16, 25, 34, 0.95), stop:1 rgba(0, 0, 0, 0.95));
            }
        """)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(20, 20, 20, 20)
        
        # Tab widget for chat and API management
        self.right_tabs = QTabWidget()
        
        # Chat interface tab
        self.chat_widget = OptimizedChatWidget()
        self.chat_widget.messageSubmitted.connect(self.process_text_input)
        self.right_tabs.addTab(self.chat_widget, "💬 Chat")
        
        # API Key management tab
        try:
            from src.api_key_gui import APIKeyManagementWidget
            self.api_key_widget = APIKeyManagementWidget()
            self.api_key_widget.key_added.connect(self.on_api_key_added)
            self.api_key_widget.key_removed.connect(self.on_api_key_removed)
            self.right_tabs.addTab(self.api_key_widget, "🔑 API Keys")
        except Exception as e:
            logging.warning(f"API Key management not available: {e}")
            # Add placeholder tab
            placeholder_widget = QWidget()
            placeholder_layout = QVBoxLayout(placeholder_widget)
            placeholder_layout.addWidget(QLabel("API Key management not available\nInstall required dependencies"))
            self.right_tabs.addTab(placeholder_widget, "🔑 API Keys")
        
        right_layout.addWidget(self.right_tabs)
        
        main_layout.addWidget(right_panel)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Initializing Jarvis AI Agent...")
        self.status_bar.setStyleSheet("""
            QStatusBar {
                background-color: rgba(16, 25, 34, 0.9);
                color: #00ffff;
                border-top: 1px solid rgba(0, 153, 255, 0.3);
                font-size: 12px;
            }
        """)
    
    def setup_ai_worker(self):
        self.ai_worker = AIWorkerThread()
        self.ai_worker.voice_event.connect(self.handle_voice_event)
        self.ai_worker.ai_response.connect(self.handle_ai_response)
        self.ai_worker.system_message.connect(self.handle_system_message)
        self.ai_worker.audio_level.connect(self.animated_sphere.set_audio_level)
        self.ai_worker.start()
        QTimer.singleShot(800, self.initialize_ai)
    
    def initialize_ai(self):
        if self.ai_worker.initialize_ai_core():
            self.status_bar.showMessage("Jarvis AI Agent ready - Click 'Start Listening' to begin")
            self.ai_core = self.ai_worker.ai_core
        else:
            self.status_bar.showMessage("Failed to initialize AI - running with limited features")
    
    def apply_theme(self):
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0a0f14, stop:1 #000000);
                color: white;
            }
            QWidget {
                color: white;
                font-family: 'Roboto', 'Segoe UI', sans-serif;
            }
            QTabWidget::pane {
                border: 1px solid rgba(0, 153, 255, 0.3);
                background-color: rgba(16, 25, 34, 0.95);
            }
            QTabBar::tab {
                background-color: rgba(16, 25, 34, 0.8);
                color: #00ffff;
                padding: 10px 20px;
                margin-right: 2px;
                border: 1px solid rgba(0, 153, 255, 0.3);
                border-bottom: none;
                border-radius: 5px 5px 0px 0px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #0099ff;
                color: white;
            }
            QTabBar::tab:hover {
                background-color: rgba(0, 153, 255, 0.2);
            }
        """)
    
    @pyqtSlot(object)
    def handle_voice_event(self, event):
        event_type = getattr(event, 'event_type', '')
        event_data = getattr(event, 'data', '')
        
        logging.info(f"Voice event received: {event_type} - {event_data}")
        
        if event_type == 'wake_word':
            self.animated_sphere.trigger_wake_word()
            self.animated_sphere.set_state("listening")
            self.chat_widget.add_system_message(f"Wake word detected: {event_data}", "info")
            logging.info(f"Wake word processed: {event_data}")
            
        elif event_type == 'command':
            self.animated_sphere.set_state("processing")
            self.chat_widget.add_user_message(event_data)
            
            if event_data and event_data.strip():
                logging.info(f"Processing voice command: {event_data}")
                # Process the command and ensure response will be spoken
                self.process_text_input(event_data)
            else:
                logging.warning(f"Received empty voice command: '{event_data}'")
                self.animated_sphere.set_state("listening" if self.control_panel.is_listening else "idle")
    
    @pyqtSlot(str, float)
    def handle_ai_response(self, response, processing_time):
        self.animated_sphere.set_state("speaking")
        self.chat_widget.add_ai_message(response, processing_time)
        
        # CRITICAL: Make Jarvis speak the response
        if self.ai_core and hasattr(self.ai_core, 'voice') and self.ai_core.voice and response.strip():
            try:
                self.ai_core.voice.speak(response, async_mode=True)
                logging.info(f"Speaking AI response: {response[:50]}...")
                # Set sphere back to listening after speaking
                QTimer.singleShot(len(response) * 50, lambda: self.animated_sphere.set_state("listening" if self.control_panel.is_listening else "idle"))
            except Exception as e:
                logging.error(f"Error speaking AI response: {e}")
                self.animated_sphere.set_state("listening" if self.control_panel.is_listening else "idle")
        else:
            self.animated_sphere.set_state("listening" if self.control_panel.is_listening else "idle")
    
    @pyqtSlot(str, str)
    def handle_system_message(self, message, level):
        self.chat_widget.add_system_message(message, level)
        self.status_bar.showMessage(message)
    
    def handle_voice_toggle(self, is_listening):
        """Handle voice toggle from control panel"""
        if is_listening:
            self.animated_sphere.set_state("listening")
            if self.ai_worker:
                self.ai_worker.start_real_time_mode()
        else:
            self.animated_sphere.set_state("idle")
            if self.ai_worker:
                self.ai_worker.stop_real_time_mode()
    
    def test_voice(self):
        """Test voice system"""
        self.chat_widget.add_system_message("Testing voice system...", "info")
        if self.ai_worker and self.ai_worker.ai_core:
            if hasattr(self.ai_worker.ai_core, 'voice') and self.ai_worker.ai_core.voice:
                try:
                    if self.ai_worker.ai_core.voice.test_voice_system():
                        self.chat_widget.add_system_message("Voice system test passed!", "success")
                    else:
                        self.chat_widget.add_system_message("Voice system test failed", "error")
                except Exception as e:
                    self.chat_widget.add_system_message(f"Voice test error: {e}", "error")
            else:
                self.chat_widget.add_system_message("Voice system not available", "warning")
    
    def emergency_stop(self):
        """Emergency stop all systems"""
        self.animated_sphere.set_state("idle")
        if self.ai_worker:
            self.ai_worker.stop_real_time_mode()
        self.chat_widget.add_system_message("Emergency stop activated - all systems halted", "warning")
    
    def process_text_input(self, message):
        """Process text input from user"""
        if self.ai_worker:
            self.animated_sphere.set_state("processing")
            self.ai_worker.process_text_query(message)
    
    @pyqtSlot(str)
    def on_api_key_added(self, key_id):
        """Handle API key added event"""
        self.chat_widget.add_system_message(f"API key added successfully: {key_id[:8]}...", "success")
        logging.info(f"API key added to management system: {key_id}")
    
    @pyqtSlot(str)
    def on_api_key_removed(self, key_id):
        """Handle API key removed event"""
        self.chat_widget.add_system_message(f"API key removed: {key_id[:8]}...", "info")
        logging.info(f"API key removed from management system: {key_id}")
    
    def closeEvent(self, event):
        if self.ai_worker:
            self.ai_worker.cleanup()
            self.ai_worker.quit()
            self.ai_worker.wait(3000)
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Jarvis AI Agent - Complete")
    app.setOrganizationName("Jarvis AI")
    
    try:
        app.setWindowIcon(QIcon("jarvis_icon.png"))
    except Exception:
        pass
    
    window = JarvisCompleteMainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()