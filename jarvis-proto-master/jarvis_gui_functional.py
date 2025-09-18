#!/usr/bin/env python3
"""
Fully Functional Jarvis AI Agent GUI
Complete integration with AI core, speech synthesis, and voice recognition
"""
import sys
import os
import json
import time
import threading
import math
import random
from typing import Optional, Dict, Any, List
from datetime import datetime

# Suppress all warnings first
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from src.warning_suppressor import suppress_all_warnings, initialize_silent_mode
suppress_all_warnings()
initialize_silent_mode()

# PyQt5 imports
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QGridLayout, QSplitter, QTabWidget, QGroupBox, QFrame,
    QPushButton, QLabel, QTextEdit, QLineEdit, QProgressBar,
    QSlider, QCheckBox, QComboBox, QSpinBox, QDoubleSpinBox,
    QScrollArea, QListWidget, QTreeWidget, QTreeWidgetItem,
    QMenuBar, QToolBar, QStatusBar, QMessageBox, QDialog,
    QDialogButtonBox, QFormLayout, QPlainTextEdit, QSizePolicy
)
from PyQt5.QtCore import (
    Qt, QTimer, QThread, pyqtSignal, pyqtSlot, QMutex, QSize,
    QPropertyAnimation, QEasingCurve, QParallelAnimationGroup,
    QSequentialAnimationGroup, QRect, QPoint, QRectF, QPointF
)
from PyQt5.QtGui import (
    QIcon, QFont, QPixmap, QPainter, QPen, QBrush, QColor,
    QLinearGradient, QRadialGradient, QPalette, QPolygonF,
    QPainterPath, QTransform
)

# Import Jarvis components
try:
    from config.config import config
    from src.core import AICore
    from src.voice_controller import VoiceController, VoiceEvent
    from src.optimized_audio import OptimizedAudioHandler
    print("✅ All Jarvis components loaded successfully")
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)


class FunctionalVoiceSphere(QWidget):
    """Functional animated sphere with real voice integration"""
    
    # Signals for communication with main window
    wake_word_detected = pyqtSignal(str)
    voice_command_received = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 300)
        self.setMaximumSize(400, 400)
        
        # Animation state
        self.audio_level = 0.0
        self.is_listening = False
        self.is_speaking = False
        self.wake_word_active = False
        
        # Wave animation parameters
        self.wave_offset = 0.0
        self.wave_amplitude = 0.0
        self.wave_frequency = 2.0
        self.ripples = []
        self.particles = []
        
        # Colors
        self.idle_color = QColor(60, 80, 120)
        self.listening_color = QColor(0, 150, 255)
        self.speaking_color = QColor(0, 255, 150)
        self.wake_word_color = QColor(255, 100, 0)
        
        # Animation timer - optimized for 60 FPS
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.update_animation)
        self.animation_timer.start(16)  # ~60 FPS
        
        # Initialize particles
        self.init_particles()
    
    def init_particles(self):
        """Initialize floating particles around the sphere"""
        for _ in range(20):
            angle = random.uniform(0, 2 * math.pi)
            distance = random.uniform(80, 120)
            self.particles.append({
                'angle': angle,
                'distance': distance,
                'speed': random.uniform(0.005, 0.02),
                'size': random.uniform(2, 5),
                'opacity': random.uniform(0.3, 0.8)
            })
    
    def set_audio_level(self, level: float):
        """Set current audio input level (0.0 to 1.0)"""
        self.audio_level = max(0.0, min(1.0, level))
        self.wave_amplitude = self.audio_level * 30
        
    def set_listening_state(self, listening: bool):
        """Set listening state"""
        if listening != self.is_listening:
            self.is_listening = listening
            if listening:
                self.create_ripple_effect()
    
    def set_speaking_state(self, speaking: bool):
        """Set speaking state"""
        if speaking != self.is_speaking:
            self.is_speaking = speaking
            if speaking:
                self.create_speaking_animation()
    
    def trigger_wake_word_detection(self, wake_word: str = "jarvis"):
        """Trigger wake word detection animation"""
        self.wake_word_active = True
        self.create_explosion_effect()
        self.wake_word_detected.emit(wake_word)
        
        # Auto-reset after animation
        QTimer.singleShot(1000, lambda: setattr(self, 'wake_word_active', False))
    
    def create_ripple_effect(self):
        """Create ripple effect when starting to listen"""
        for i in range(3):
            self.ripples.append({
                'radius': 0,
                'max_radius': 150,
                'opacity': 0.8,
                'created': time.time()
            })
    
    def create_speaking_animation(self):
        """Create animation for speaking state"""
        self.wave_frequency = 4.0
    
    def create_explosion_effect(self):
        """Create explosion effect for wake word detection"""
        # Add extra particles
        for _ in range(10):
            angle = random.uniform(0, 2 * math.pi)
            self.particles.append({
                'angle': angle,
                'distance': 50,
                'speed': random.uniform(0.05, 0.1),
                'size': random.uniform(3, 8),
                'opacity': 1.0,
                'exploding': True,
                'life': 1.0
            })
    
    def update_animation(self):
        """Update all animation parameters"""
        current_time = time.time()
        
        # Update wave offset
        self.wave_offset += 0.1
        if self.wave_offset >= 2 * math.pi:
            self.wave_offset = 0
        
        # Update ripples
        self.ripples = [r for r in self.ripples if current_time - r['created'] < 2.0]
        for ripple in self.ripples:
            age = current_time - ripple['created']
            progress = age / 2.0
            ripple['radius'] = progress * ripple['max_radius']
            ripple['opacity'] = max(0, 0.8 * (1 - progress))
        
        # Update particles
        for particle in self.particles:
            particle['angle'] += particle['speed']
            if 'exploding' in particle:
                particle['distance'] += 5
                particle['life'] -= 0.02
                particle['opacity'] = max(0, particle['life'])
        
        # Remove dead particles
        self.particles = [p for p in self.particles if p.get('life', 1) > 0]
        
        # Ensure minimum particles
        while len([p for p in self.particles if 'exploding' not in p]) < 20:
            angle = random.uniform(0, 2 * math.pi)
            distance = random.uniform(80, 120)
            self.particles.append({
                'angle': angle,
                'distance': distance,
                'speed': random.uniform(0.005, 0.02),
                'size': random.uniform(2, 5),
                'opacity': random.uniform(0.3, 0.8)
            })
        
        # Trigger repaint
        self.update()
    
    def paintEvent(self, event):
        """Custom paint event for the animated sphere"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
        
        rect = self.rect()
        center = rect.center()
        
        # Background
        painter.fillRect(rect, QColor(15, 15, 20))
        
        # Determine current color based on state
        if self.wake_word_active:
            current_color = self.wake_word_color
        elif self.is_speaking:
            current_color = self.speaking_color
        elif self.is_listening:
            current_color = self.listening_color
        else:
            current_color = self.idle_color
        
        # Draw particles
        for particle in self.particles:
            x = center.x() + particle['distance'] * math.cos(particle['angle'])
            y = center.y() + particle['distance'] * math.sin(particle['angle'])
            
            alpha = int(255 * particle['opacity'])
            particle_color = QColor(current_color)
            particle_color.setAlpha(alpha)
            
            painter.setBrush(QBrush(particle_color))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QPointF(x, y), particle['size']/2, particle['size']/2)
        
        # Draw ripples
        for ripple in self.ripples:
            if ripple['opacity'] > 0:
                alpha = int(255 * ripple['opacity'])
                ripple_color = QColor(current_color)
                ripple_color.setAlpha(alpha)
                
                pen = QPen(ripple_color, 2)
                painter.setPen(pen)
                painter.setBrush(Qt.NoBrush)
                
                painter.drawEllipse(
                    int(center.x() - ripple['radius']),
                    int(center.y() - ripple['radius']),
                    int(ripple['radius'] * 2),
                    int(ripple['radius'] * 2)
                )
        
        # Draw main sphere with wave distortion
        base_radius = 60
        num_points = 64
        
        # Create wavy sphere outline
        points = []
        for i in range(num_points):
            angle = (i / num_points) * 2 * math.pi
            
            # Calculate wave distortion
            wave_intensity = 1.0
            if self.is_listening or self.is_speaking:
                wave1 = math.sin(angle * self.wave_frequency + self.wave_offset) * self.wave_amplitude * 0.3
                wave2 = math.sin(angle * self.wave_frequency * 2 + self.wave_offset * 1.5) * self.wave_amplitude * 0.2
                wave_intensity += (wave1 + wave2) / base_radius
            
            # Apply audio level influence
            if self.audio_level > 0:
                pulse = 1 + (self.audio_level * 0.5 * math.sin(self.wave_offset * 3))
                wave_intensity *= pulse
            
            radius = base_radius * wave_intensity
            x = center.x() + radius * math.cos(angle)
            y = center.y() + radius * math.sin(angle)
            points.append(QPointF(x, y))
        
        # Create gradient for sphere
        gradient = QRadialGradient(center, base_radius * 1.2)
        
        # Adjust gradient based on state
        if self.wake_word_active:
            gradient.setColorAt(0.0, QColor(255, 200, 100, 200))
            gradient.setColorAt(0.5, QColor(255, 100, 50, 150))
            gradient.setColorAt(1.0, QColor(100, 50, 0, 100))
        elif self.is_speaking:
            gradient.setColorAt(0.0, QColor(100, 255, 200, 200))
            gradient.setColorAt(0.5, QColor(0, 255, 150, 150))
            gradient.setColorAt(1.0, QColor(0, 100, 50, 100))
        elif self.is_listening:
            gradient.setColorAt(0.0, QColor(100, 200, 255, 200))
            gradient.setColorAt(0.5, QColor(0, 150, 255, 150))
            gradient.setColorAt(1.0, QColor(0, 50, 100, 100))
        else:
            gradient.setColorAt(0.0, QColor(120, 140, 180, 150))
            gradient.setColorAt(0.5, QColor(60, 80, 120, 120))
            gradient.setColorAt(1.0, QColor(30, 40, 60, 100))
        
        # Draw sphere
        polygon = QPolygonF(points)
        painter.setBrush(QBrush(gradient))
        painter.setPen(QPen(current_color, 2))
        painter.drawPolygon(polygon)
        
        # Draw inner glow
        inner_gradient = QRadialGradient(center, base_radius * 0.6)
        glow_color = QColor(current_color)
        glow_color.setAlpha(100)
        inner_gradient.setColorAt(0.0, glow_color)
        glow_color.setAlpha(0)
        inner_gradient.setColorAt(1.0, glow_color)
        
        painter.setBrush(QBrush(inner_gradient))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(
            int(center.x() - base_radius * 0.6), 
            int(center.y() - base_radius * 0.6),
            int(base_radius * 1.2), 
            int(base_radius * 1.2)
        )
        
        # Draw status text
        state_text = "WAKE WORD!" if self.wake_word_active else \
                    "SPEAKING" if self.is_speaking else \
                    "LISTENING" if self.is_listening else "IDLE"
        
        painter.setPen(QColor(255, 255, 255, 200))
        painter.setFont(QFont("Arial", 12, QFont.Bold))
        text_rect = painter.fontMetrics().boundingRect(state_text)
        painter.drawText(
            center.x() - text_rect.width() // 2,
            rect.height() - 20,
            state_text
        )


class AIWorkerThread(QThread):
    """Worker thread for AI processing with real Jarvis integration"""
    
    # Signals
    ai_response = pyqtSignal(str, float)  # response, processing_time
    system_message = pyqtSignal(str, str)  # message, level
    speech_finished = pyqtSignal()
    voice_event = pyqtSignal(object)  # VoiceEvent
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ai_core = None
        self.mutex = QMutex()
        self.running = False
        self.voice_listening = False
        
    def initialize_ai_core(self):
        """Initialize the real AI core"""
        try:
            print("🤖 Initializing Jarvis AI Core...")
            self.ai_core = AICore()
            
            # Set up voice event callback
            if hasattr(self.ai_core, 'voice'):
                self.ai_core.voice.event_callback = self.handle_voice_event
            
            self.system_message.emit("Jarvis AI Core initialized successfully", "success")
            print("✅ Jarvis AI Core ready")
            return True
            
        except Exception as e:
            error_msg = f"Failed to initialize AI Core: {e}"
            self.system_message.emit(error_msg, "error")
            print(f"❌ {error_msg}")
            return False
    
    def handle_voice_event(self, event: VoiceEvent):
        """Handle voice events from the AI core"""
        self.voice_event.emit(event)
        
        if event.event_type == 'wake_word':
            print(f"👂 Wake word detected: {event.data}")
        elif event.event_type == 'command':
            print(f"🎤 Voice command: {event.data}")
            # Process the voice command
            self.process_query(event.data)
    
    def start_voice_listening(self):
        """Start voice listening"""
        if self.ai_core and hasattr(self.ai_core, 'voice'):
            try:
                if self.ai_core.voice.start_continuous_listening():
                    self.voice_listening = True
                    self.system_message.emit("Voice listening started", "success")
                    return True
                else:
                    self.system_message.emit("Failed to start voice listening", "error")
                    return False
            except Exception as e:
                self.system_message.emit(f"Voice listening error: {e}", "error")
                return False
        return False
    
    def stop_voice_listening(self):
        """Stop voice listening"""
        if self.ai_core and hasattr(self.ai_core, 'voice'):
            try:
                self.ai_core.voice.stop_continuous_listening()
                self.voice_listening = False
                self.system_message.emit("Voice listening stopped", "info")
            except Exception as e:
                self.system_message.emit(f"Error stopping voice: {e}", "warning")
    
    def process_query(self, query: str):
        """Process a query through the AI core"""
        if not self.ai_core:
            self.ai_response.emit("AI Core not initialized", 0.0)
            return
        
        try:
            start_time = time.time()
            print(f"🧠 Processing query: {query[:50]}...")
            
            # Process query through real AI core
            response = self.ai_core.process_query(query, async_mode=False)
            
            processing_time = time.time() - start_time
            print(f"✅ Response generated in {processing_time:.2f}s")
            
            self.ai_response.emit(response, processing_time)
            
            # Speak the response
            self.speak_response(response)
            
        except Exception as e:
            error_msg = f"Error processing query: {e}"
            print(f"❌ {error_msg}")
            self.ai_response.emit(error_msg, 0.0)
    
    def speak_response(self, text: str):
        """Speak the response using TTS"""
        if not self.ai_core or not hasattr(self.ai_core, 'voice'):
            return
        
        try:
            print(f"🔊 Speaking: {text[:50]}...")
            
            # Use the AI core's TTS system
            if hasattr(self.ai_core.voice, 'speak'):
                self.ai_core.voice.speak(text)
            
            self.speech_finished.emit()
            
        except Exception as e:
            print(f"❌ TTS Error: {e}")
            self.speech_finished.emit()
    
    def cleanup(self):
        """Cleanup AI core resources"""
        if self.ai_core:
            try:
                if hasattr(self.ai_core, 'stop'):
                    self.ai_core.stop()
                self.system_message.emit("AI Core stopped", "info")
            except Exception as e:
                self.system_message.emit(f"Error during cleanup: {e}", "warning")


class FunctionalConversationWidget(QWidget):
    """Conversation widget with real AI integration"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.message_count = 0
        self.max_messages = 100
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the conversation interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # Conversation display
        self.conversation_display = QTextEdit()
        self.conversation_display.setReadOnly(True)
        self.conversation_display.setMinimumHeight(400)
        self.conversation_display.document().setMaximumBlockCount(self.max_messages)
        self.conversation_display.setStyleSheet("""
            QTextEdit {
                background-color: #1a1a1a;
                color: #ffffff;
                border: 1px solid #333333;
                border-radius: 8px;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13px;
                padding: 12px;
                line-height: 1.4;
            }
        """)
        layout.addWidget(self.conversation_display)
        
        # Input area
        input_layout = QHBoxLayout()
        
        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("Type your message here or use voice...")
        self.text_input.setStyleSheet("""
            QLineEdit {
                background-color: #2a2a2a;
                color: #ffffff;
                border: 2px solid #404040;
                border-radius: 8px;
                padding: 12px;
                font-size: 13px;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QLineEdit:focus {
                border-color: #0078d4;
            }
        """)
        self.text_input.returnPressed.connect(self.send_text_message)
        input_layout.addWidget(self.text_input)
        
        self.send_button = QPushButton("Send")
        self.send_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #0078d4, stop:1 #106ebe);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 20px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #106ebe, stop:1 #005a9e);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #005a9e, stop:1 #004578);
            }
        """)
        self.send_button.clicked.connect(self.send_text_message)
        input_layout.addWidget(self.send_button)
        
        layout.addLayout(input_layout)
        
        # Add welcome message
        self.add_system_message("Welcome to Jarvis AI Agent! I'm ready to assist you.", "success")
    
    def add_message(self, message: str, sender: str, is_voice: bool = False, processing_time: float = None):
        """Add a message to the conversation"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if sender == "user":
            prefix = "🎤" if is_voice else "💬"
            color = "#2d5aa0"
            align = "right"
            name = "You"
        elif sender == "ai":
            prefix = "🤖"
            color = "#0d7377"
            align = "left"
            name = "Jarvis"
        else:
            prefix = "ℹ️"
            color = "#404040"
            align = "center"
            name = "System"
        
        time_info = f" ({processing_time:.2f}s)" if processing_time else ""
        
        html = f"""
        <div style="margin: 8px 0; padding: 12px; background-color: {color}; 
                    border-radius: 12px; text-align: {align}; max-width: 80%;">
            <div style="font-size: 11px; color: #cccccc; margin-bottom: 6px; opacity: 0.8;">
                {prefix} {name} - {timestamp}{time_info}
            </div>
            <div style="color: white; font-size: 14px; line-height: 1.3;">{message}</div>
        </div>
        """
        
        self.conversation_display.append(html)
        self.message_count += 1
        
        # Auto-scroll to bottom
        cursor = self.conversation_display.textCursor()
        cursor.movePosition(cursor.End)
        self.conversation_display.setTextCursor(cursor)
    
    def add_system_message(self, message: str, level: str = "info"):
        """Add a system message"""
        self.add_message(message, "system")
    
    def send_text_message(self):
        """Handle text message sending"""
        message = self.text_input.text().strip()
        if message:
            self.add_message(message, "user", is_voice=False)
            self.text_input.clear()
            
            # Emit signal to parent to process the message
            if hasattr(self.parent(), 'process_text_input'):
                self.parent().process_text_input(message)


class FunctionalJarvisMainWindow(QMainWindow):
    """Fully functional main window with real AI integration"""
    
    def __init__(self):
        super().__init__()
        self.ai_worker = None
        self.audio_handler = None
        self.setup_ui()
        self.apply_theme()
        self.setup_ai_worker()
        
        print("✅ Functional Jarvis GUI initialized")
    
    def setup_ui(self):
        """Setup the main UI"""
        self.setWindowTitle("JARVIS AI Agent - Fully Functional")
        self.setMinimumSize(1400, 900)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(12)
        
        # Create main splitter
        main_splitter = QSplitter(Qt.Horizontal)
        
        # Left panel - Voice sphere and conversation
        left_panel = self.create_left_panel()
        main_splitter.addWidget(left_panel)
        
        # Right panel - Status and controls
        right_panel = self.create_right_panel()
        main_splitter.addWidget(right_panel)
        
        # Set splitter sizes
        main_splitter.setSizes([1000, 400])
        main_layout.addWidget(main_splitter)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("🤖 JARVIS AI Agent - Initializing...")
    
    def create_left_panel(self):
        """Create the left panel with voice sphere and conversation"""
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        # Voice sphere container
        sphere_container = QWidget()
        sphere_container.setFixedHeight(350)
        sphere_layout = QVBoxLayout(sphere_container)
        
        # Voice sphere
        self.voice_sphere = FunctionalVoiceSphere()
        self.voice_sphere.wake_word_detected.connect(self.handle_wake_word)
        sphere_layout.addWidget(self.voice_sphere, 0, Qt.AlignCenter)
        
        # Control buttons
        controls_layout = QHBoxLayout()
        
        self.listen_button = QPushButton("🎤 Start Listening")
        self.listen_button.setStyleSheet(self.get_button_style("#0078d4"))
        self.listen_button.clicked.connect(self.toggle_listening)
        controls_layout.addWidget(self.listen_button)
        
        self.speak_button = QPushButton("🔊 Test Speech")
        self.speak_button.setStyleSheet(self.get_button_style("#7c4dff"))
        self.speak_button.clicked.connect(self.test_speech)
        controls_layout.addWidget(self.speak_button)
        
        sphere_layout.addLayout(controls_layout)
        left_layout.addWidget(sphere_container)
        
        # Conversation widget
        self.conversation = FunctionalConversationWidget()
        left_layout.addWidget(self.conversation, 1)
        
        return left_panel
    
    def create_right_panel(self):
        """Create the right panel with status and controls"""
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        # System status
        status_group = QGroupBox("System Status")
        status_group.setStyleSheet(self.get_group_style())
        status_layout = QVBoxLayout(status_group)
        
        # Status indicators
        self.status_labels = {}
        status_items = [
            ("AI Core", "ai_core"),
            ("Voice Recognition", "voice_input"),
            ("Speech Synthesis", "voice_output"),
            ("Real-time Mode", "real_time")
        ]
        
        for label_text, key in status_items:
            item_layout = QHBoxLayout()
            
            label = QLabel(label_text)
            label.setStyleSheet("color: #ffffff; font-size: 13px;")
            item_layout.addWidget(label)
            
            indicator = QLabel("●")
            indicator.setStyleSheet("color: #ff4444; font-size: 16px; font-weight: bold;")
            item_layout.addWidget(indicator)
            
            item_layout.addStretch()
            status_layout.addLayout(item_layout)
            
            self.status_labels[key] = indicator
        
        right_layout.addWidget(status_group)
        
        # Control buttons
        control_group = QGroupBox("Controls")
        control_group.setStyleSheet(self.get_group_style())
        control_layout = QVBoxLayout(control_group)
        
        self.clear_button = QPushButton("🗑️ Clear Chat")
        self.clear_button.setStyleSheet(self.get_button_style("#dc3545"))
        self.clear_button.clicked.connect(self.clear_conversation)
        control_layout.addWidget(self.clear_button)
        
        right_layout.addWidget(control_group)
        right_layout.addStretch()
        
        return right_panel
    
    def get_button_style(self, color: str) -> str:
        """Get button style"""
        return f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 {color}, stop:1 {color}cc);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 16px;
                font-weight: bold;
                font-size: 13px;
                margin: 2px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 {color}dd, stop:1 {color}aa);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 {color}bb, stop:1 {color}88);
            }}
        """
    
    def get_group_style(self) -> str:
        """Get group box style"""
        return """
            QGroupBox {
                font-weight: bold;
                color: #ffffff;
                border: 2px solid #404040;
                border-radius: 8px;
                margin: 8px 0;
                padding-top: 12px;
                background-color: #2a2a2a;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 8px;
            }
        """
    
    def apply_theme(self):
        """Apply dark theme"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1a1a1a;
                color: #ffffff;
            }
            QWidget {
                background-color: #1a1a1a;
                color: #ffffff;
            }
            QStatusBar {
                background-color: #333333;
                color: #ffffff;
                border-top: 1px solid #555555;
            }
        """)
    
    def setup_ai_worker(self):
        """Setup the AI worker thread"""
        self.ai_worker = AIWorkerThread()
        
        # Connect signals
        self.ai_worker.ai_response.connect(self.handle_ai_response)
        self.ai_worker.system_message.connect(self.handle_system_message)
        self.ai_worker.speech_finished.connect(self.handle_speech_finished)
        self.ai_worker.voice_event.connect(self.handle_voice_event)
        
        # Start worker thread
        self.ai_worker.start()
        
        # Initialize AI core
        QTimer.singleShot(1000, self.initialize_ai)
        
        # Initialize audio handler
        self.audio_handler = OptimizedAudioHandler(callback=self.voice_sphere.set_audio_level)
    
    def initialize_ai(self):
        """Initialize the AI system"""
        if self.ai_worker.initialize_ai_core():
            self.status_bar.showMessage("🤖 Jarvis AI Agent - Ready and Functional!")
            self.update_status_indicator("ai_core", True)
            
            # Check voice capabilities
            if hasattr(self.ai_worker.ai_core, 'voice'):
                if hasattr(self.ai_worker.ai_core.voice, 'recognizer') and self.ai_worker.ai_core.voice.recognizer:
                    self.update_status_indicator("voice_input", True)
                if hasattr(self.ai_worker.ai_core.voice, 'engine') and self.ai_worker.ai_core.voice.engine:
                    self.update_status_indicator("voice_output", True)
        else:
            self.status_bar.showMessage("❌ Failed to initialize AI - Limited functionality")
    
    def update_status_indicator(self, key: str, status: bool):
        """Update status indicator"""
        if key in self.status_labels:
            indicator = self.status_labels[key]
            if status:
                indicator.setStyleSheet("color: #00ff00; font-size: 16px; font-weight: bold;")
            else:
                indicator.setStyleSheet("color: #ff4444; font-size: 16px; font-weight: bold;")
    
    def toggle_listening(self):
        """Toggle voice listening"""
        if self.voice_sphere.is_listening:
            # Stop listening
            self.voice_sphere.set_listening_state(False)
            if self.ai_worker:
                self.ai_worker.stop_voice_listening()
            if self.audio_handler:
                self.audio_handler.stop_listening()
            
            self.listen_button.setText("🎤 Start Listening")
            self.status_bar.showMessage("🔇 Voice input stopped")
            self.update_status_indicator("real_time", False)
        else:
            # Start listening
            self.voice_sphere.set_listening_state(True)
            if self.ai_worker:
                self.ai_worker.start_voice_listening()
            if self.audio_handler:
                self.audio_handler.start_listening()
            
            self.listen_button.setText("🔇 Stop Listening")
            self.status_bar.showMessage("🎤 Listening for 'Jarvis'...")
            self.update_status_indicator("real_time", True)
    
    def test_speech(self):
        """Test speech output"""
        if self.ai_worker and self.ai_worker.ai_core:
            test_message = "Hello! I am Jarvis, your AI assistant. Speech synthesis is working perfectly."
            self.voice_sphere.set_speaking_state(True)
            self.ai_worker.speak_response(test_message)
            self.status_bar.showMessage("🔊 Testing speech output...")
    
    def process_text_input(self, message: str):
        """Process text input from the conversation widget"""
        if self.ai_worker:
            self.ai_worker.process_query(message)
        else:
            self.conversation.add_message("AI system not initialized", "ai")
    
    @pyqtSlot(str)
    def handle_wake_word(self, wake_word: str):
        """Handle wake word detection"""
        self.conversation.add_system_message(f"Wake word '{wake_word}' detected!", "success")
        self.status_bar.showMessage(f"👂 Wake word '{wake_word}' detected - Listening for command...")
    
    @pyqtSlot(str, float)
    def handle_ai_response(self, response: str, processing_time: float):
        """Handle AI response"""
        self.conversation.add_message(response, "ai", processing_time=processing_time)
    
    @pyqtSlot(str, str)
    def handle_system_message(self, message: str, level: str):
        """Handle system messages"""
        self.conversation.add_system_message(message, level)
        self.status_bar.showMessage(message)
    
    @pyqtSlot()
    def handle_speech_finished(self):
        """Handle speech synthesis finished"""
        self.voice_sphere.set_speaking_state(False)
        self.status_bar.showMessage("🤖 Ready for next command")
    
    @pyqtSlot(object)
    def handle_voice_event(self, event: VoiceEvent):
        """Handle voice events"""
        if event.event_type == 'wake_word':
            self.voice_sphere.trigger_wake_word_detection(event.data)
        elif event.event_type == 'command':
            self.conversation.add_message(event.data, "user", is_voice=True)
    
    def clear_conversation(self):
        """Clear conversation history"""
        self.conversation.conversation_display.clear()
        self.conversation.add_system_message("Conversation cleared", "info")
    
    def closeEvent(self, event):
        """Handle application close event"""
        print("🛑 Shutting down Jarvis GUI...")
        
        # Cleanup audio handler
        if self.audio_handler:
            self.audio_handler.cleanup()
        
        # Cleanup AI worker
        if self.ai_worker:
            self.ai_worker.cleanup()
            self.ai_worker.quit()
            self.ai_worker.wait(3000)
        
        event.accept()
        print("👋 Goodbye!")


def main():
    """Main application entry point"""
    suppress_all_warnings()
    
    app = QApplication(sys.argv)
    app.setApplicationName("JARVIS AI Agent - Functional")
    app.setOrganizationName("JARVIS AI")
    
    # Create and show main window
    window = FunctionalJarvisMainWindow()
    window.show()
    
    print("🚀 Functional JARVIS GUI launched!")
    print("✨ Features: Real AI Integration, Speech Synthesis, Voice Recognition")
    
    # Start event loop
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()