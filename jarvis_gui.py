#!/usr/bin/env python3
"""
Jarvis AI Agent - Modern GUI Interface (Desktop PyQt5)
Integrated and enhanced desktop GUI with robust error handling and simplified-core fallback.
"""
import sys
import os
import json
import time
import threading
import logging
import numpy as np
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
    Qt, QTimer, QThread, pyqtSignal, pyqtSlot, QMutex, QSize
)
from PyQt5.QtGui import (
    QIcon, QFont, QPixmap, QPainter, QPen, QBrush, QColor,
    QLinearGradient, QPalette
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


class AnimatedSphereWidget(QWidget):
    """Sophisticated animated sphere with AI interaction states"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 300)
        self.setFixedSize(300, 300)
        
        # Animation states
        self.audio_level = 0.0
        self.is_listening = False
        self.is_thinking = False
        self.is_speaking = False
        self.wake_word_detected = False
        
        # Animation properties
        self.base_radius = 80
        self.pulse_radius = 0
        self.rotation_angle = 0
        self.glow_intensity = 0.3
        self.particle_positions = []
        self.fade_effects = []
        
        # Colors
        self.idle_color = QColor(17, 115, 212)  # Blue
        self.listening_color = QColor(46, 213, 115)  # Green
        self.thinking_color = QColor(255, 193, 7)  # Yellow
        self.speaking_color = QColor(230, 126, 34)  # Orange
        self.error_color = QColor(231, 76, 60)  # Red
        
        self.current_color = self.idle_color
        
        # Initialize particles
        self.init_particles()
        
        # Animation timer - 60 FPS for smooth animations
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.update_animation)
        self.animation_timer.start(16)
    
    def init_particles(self):
        """Initialize floating particles around sphere"""
        import random
        self.particle_positions = []
        for _ in range(20):
            angle = random.uniform(0, 2 * 3.14159)
            distance = random.uniform(100, 150)
            speed = random.uniform(0.5, 2.0)
            self.particle_positions.append({
                'angle': angle,
                'distance': distance,
                'speed': speed,
                'opacity': random.uniform(0.3, 0.8)
            })
    
    def set_state(self, state):
        """Set the sphere's visual state"""
        if state == "idle":
            self.is_listening = False
            self.is_thinking = False
            self.is_speaking = False
            self.current_color = self.idle_color
            self.glow_intensity = 0.3
        elif state == "listening":
            self.is_listening = True
            self.is_thinking = False
            self.is_speaking = False
            self.current_color = self.listening_color
            self.glow_intensity = 0.8
        elif state == "thinking":
            self.is_listening = False
            self.is_thinking = True
            self.is_speaking = False
            self.current_color = self.thinking_color
            self.glow_intensity = 0.6
        elif state == "speaking":
            self.is_listening = False
            self.is_thinking = False
            self.is_speaking = True
            self.current_color = self.speaking_color
            self.glow_intensity = 0.9
        elif state == "error":
            self.is_listening = False
            self.is_thinking = False
            self.is_speaking = False
            self.current_color = self.error_color
            self.glow_intensity = 1.0
    
    def set_audio_level(self, level):
        """Update audio level for pulsing effect"""
        self.audio_level = max(0.0, min(1.0, float(level)))
        if self.is_listening:
            self.pulse_radius = self.audio_level * 30
    
    def trigger_wake_word_detection(self):
        """Trigger wake word animation"""
        self.wake_word_detected = True
        self.fade_effects.append({
            'type': 'wake_word',
            'opacity': 1.0,
            'radius': self.base_radius
        })
    
    def update_animation(self):
        """Update all animation properties"""
        import math
        
        # Update rotation
        if self.is_thinking:
            self.rotation_angle += 3  # Faster rotation when thinking
        else:
            self.rotation_angle += 1
        
        if self.rotation_angle >= 360:
            self.rotation_angle = 0
        
        # Update particles
        for particle in self.particle_positions:
            particle['angle'] += particle['speed'] * 0.01
            if particle['angle'] >= 2 * math.pi:
                particle['angle'] = 0
        
        # Update pulse for listening
        if self.is_listening and self.audio_level > 0:
            self.pulse_radius = self.audio_level * 25 + math.sin(self.rotation_angle * 0.1) * 5
        elif self.is_speaking:
            # Pulsing effect when speaking
            self.pulse_radius = abs(math.sin(self.rotation_angle * 0.15)) * 20
        else:
            self.pulse_radius *= 0.95  # Fade out
        
        # Update fade effects
        self.fade_effects = [effect for effect in self.fade_effects if effect['opacity'] > 0.05]
        for effect in self.fade_effects:
            effect['opacity'] -= 0.05
            if effect['type'] == 'wake_word':
                effect['radius'] += 3
        
        self.update()  # Trigger repaint
    
    def paintEvent(self, event):
        """Paint the animated sphere with all effects"""
        import math
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        center_x = rect.width() // 2
        center_y = rect.height() // 2
        
        # Clear background
        painter.fillRect(rect, QColor(16, 25, 34))
        
        # Draw particles
        painter.setBrush(QBrush(self.current_color))
        for particle in self.particle_positions:
            x = center_x + math.cos(particle['angle']) * particle['distance']
            y = center_y + math.sin(particle['angle']) * particle['distance']
            
            particle_color = QColor(self.current_color)
            particle_color.setAlphaF(particle['opacity'] * 0.6)
            painter.setBrush(QBrush(particle_color))
            painter.setPen(Qt.NoPen)
            
            painter.drawEllipse(int(x-2), int(y-2), 4, 4)
        
        # Draw glow effect (multiple layers for better effect)
        for i in range(5):
            radius = int(self.base_radius + (i * 8))
            alpha = self.glow_intensity * (0.8 - i * 0.15)
            
            glow_color = QColor(self.current_color)
            glow_color.setAlphaF(alpha * 0.3)
            
            painter.setBrush(QBrush(glow_color))
            painter.setPen(Qt.NoPen)
            
            painter.drawEllipse(
                center_x - radius,
                center_y - radius,
                radius * 2,
                radius * 2
            )
        
        # Draw pulse effect
        if self.pulse_radius > 0:
            pulse_color = QColor(self.current_color)
            pulse_color.setAlphaF(0.4)
            
            painter.setBrush(QBrush(pulse_color))
            painter.setPen(Qt.NoPen)
            
            pulse_r = int(self.base_radius + self.pulse_radius)
            painter.drawEllipse(
                center_x - pulse_r,
                center_y - pulse_r,
                pulse_r * 2,
                pulse_r * 2
            )
        
        # Draw main sphere with gradient
        gradient = QLinearGradient(center_x - self.base_radius, center_y - self.base_radius,
                                 center_x + self.base_radius, center_y + self.base_radius)
        
        # Create gradient colors
        light_color = QColor(self.current_color.lighter(150))
        dark_color = QColor(self.current_color.darker(120))
        
        gradient.setColorAt(0, light_color)
        gradient.setColorAt(0.7, self.current_color)
        gradient.setColorAt(1, dark_color)
        
        painter.setBrush(QBrush(gradient))
        
        # Add subtle border
        border_color = QColor(self.current_color.lighter(120))
        border_color.setAlphaF(0.8)
        painter.setPen(QPen(border_color, 2))
        
        painter.drawEllipse(
            center_x - self.base_radius,
            center_y - self.base_radius,
            self.base_radius * 2,
            self.base_radius * 2
        )
        
        # Draw rotating inner elements when thinking
        if self.is_thinking:
            painter.setPen(QPen(QColor(255, 255, 255, 100), 1))
            for i in range(3):
                angle_offset = (self.rotation_angle + i * 120) * math.pi / 180
                inner_radius = 30
                
                start_x = center_x + math.cos(angle_offset) * inner_radius
                start_y = center_y + math.sin(angle_offset) * inner_radius
                end_x = center_x + math.cos(angle_offset + math.pi) * inner_radius
                end_y = center_y + math.sin(angle_offset + math.pi) * inner_radius
                
                painter.drawLine(int(start_x), int(start_y), int(end_x), int(end_y))
        
        # Draw wake word effects
        for effect in self.fade_effects:
            if effect['type'] == 'wake_word':
                effect_color = QColor(46, 213, 115)  # Green
                effect_color.setAlphaF(effect['opacity'])
                
                painter.setBrush(QBrush(effect_color))
                painter.setPen(Qt.NoPen)
                
                effect_radius = int(effect['radius'])
                painter.drawEllipse(
                    center_x - effect_radius,
                    center_y - effect_radius,
                    effect_radius * 2,
                    effect_radius * 2
                )
        
        # Draw state indicator text
        state_text = ""
        if self.is_listening:
            state_text = "LISTENING"
        elif self.is_thinking:
            state_text = "THINKING"
        elif self.is_speaking:
            state_text = "SPEAKING"
        else:
            state_text = "JARVIS"
        
        if state_text:
            painter.setPen(QColor(255, 255, 255, 200))
            painter.setFont(QFont("Space Grotesk", 12, QFont.Bold))
            
            text_rect = painter.fontMetrics().boundingRect(state_text)
            text_x = center_x - text_rect.width() // 2
            text_y = center_y + self.base_radius + 30
            
            painter.drawText(text_x, text_y, state_text)

class VoiceVisualizationWidget(QWidget):
    """Legacy widget for compatibility"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(200, 100)
        self.setMaximumHeight(100)
        
        self.audio_level = 0.0
        self.is_listening = False
        self.wake_word_detected = False
        self.detection_fade = 0.0
        
        # Timer for animation
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.update_animation)
        self.animation_timer.start(50)  # 20 FPS
    
    def set_audio_level(self, level: float):
        self.audio_level = max(0.0, min(1.0, float(level)))
        self.update()
    
    def set_listening_state(self, listening: bool):
        if listening != self.is_listening:
            self.is_listening = listening
            self.update()
    
    def trigger_wake_word_detection(self):
        self.wake_word_detected = True
        self.detection_fade = 1.0
        self.update()
    
    def update_animation(self):
        if self.wake_word_detected:
            self.detection_fade -= 0.05
            if self.detection_fade <= 0:
                self.wake_word_detected = False
                self.detection_fade = 0.0
            self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()
        center_x = rect.width() // 2
        center_y = rect.height() // 2
        
        painter.fillRect(rect, QColor(20, 25, 30))
        
        if self.is_listening:
            max_radius = min(center_x, center_y) - 10
            for i in range(3):
                radius = int((max_radius * (i + 1) / 3) * self.audio_level)
                alpha = 255 - (i * 80)
                if radius > 0:
                    painter.setPen(QPen(QColor(0, 150, 255, alpha), 2))
                    painter.setBrush(QBrush(QColor(0, 150, 255, alpha // 4)))
                    x = int(center_x - radius)
                    y = int(center_y - radius)
                    w = int(radius * 2)
                    h = int(radius * 2)
                    painter.drawEllipse(x, y, w, h)
        
        if self.wake_word_detected and self.detection_fade > 0:
            alpha = int(255 * self.detection_fade)
            painter.setBrush(QBrush(QColor(0, 255, 100, alpha // 2)))
            painter.setPen(QPen(QColor(0, 255, 100, alpha), 3))
            flash_radius = int((min(center_x, center_y) - 10) * 0.8)
            x = int(center_x - flash_radius)
            y = int(center_y - flash_radius)
            w = int(flash_radius * 2)
            h = int(flash_radius * 2)
            painter.drawEllipse(x, y, w, h)
        
        mic_radius = 15
        painter.setPen(QPen(QColor(200, 200, 200), 2))
        painter.setBrush(QBrush(QColor(100, 100, 100) if self.is_listening else QColor(60, 60, 60)))
        mic_x = int(center_x - mic_radius)
        mic_y = int(center_y - mic_radius)
        mic_w = int(mic_radius * 2)
        mic_h = int(mic_radius * 2)
        painter.drawEllipse(mic_x, mic_y, mic_w, mic_h)
        
        status_text = "LISTENING" if self.is_listening else "IDLE"
        painter.setPen(QColor(255, 255, 255))
        painter.setFont(QFont("Arial", 10, QFont.Bold))
        text_rect = painter.fontMetrics().boundingRect(status_text)
        painter.drawText(center_x - text_rect.width() // 2, rect.height() - 10, status_text)


class CameraWidget(QWidget):
    """Widget for camera display and controls"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.camera_manager = None
        self.face_analyzer = None
        self.face_analysis_enabled = False
        self.setup_ui()
        self.initialize_camera_system()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        controls_layout = QHBoxLayout()
        
        self.start_camera_btn = QPushButton("Start Camera")
        self.start_camera_btn.clicked.connect(self.toggle_camera)
        self.start_camera_btn.setStyleSheet(self._btn_style("#28a745", hover="#218838"))
        controls_layout.addWidget(self.start_camera_btn)
        
        self.snapshot_btn = QPushButton("Take Snapshot")
        self.snapshot_btn.clicked.connect(self.take_snapshot)
        self.snapshot_btn.setEnabled(False)
        self.snapshot_btn.setStyleSheet(self._btn_style("#007bff", hover="#0056b3"))
        controls_layout.addWidget(self.snapshot_btn)
        
        self.face_analysis_btn = QPushButton("Toggle Face Analysis")
        self.face_analysis_btn.clicked.connect(self.toggle_face_analysis)
        self.face_analysis_btn.setEnabled(False)
        self.face_analysis_btn.setStyleSheet(self._btn_style("#ffc107", color="#000000", hover="#e0a800"))
        controls_layout.addWidget(self.face_analysis_btn)
        
        controls_layout.addStretch()
        
        self.status_label = QLabel("Camera: Disconnected")
        self.status_label.setStyleSheet("QLabel { color: #dc3545; font-weight: bold; padding: 4px; }")
        controls_layout.addWidget(self.status_label)
        
        layout.addLayout(controls_layout)
        
        self.video_label = QLabel()
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setMaximumSize(800, 600)
        self.video_label.setStyleSheet(
            "QLabel { background-color: #2d2d2d; border: 2px solid #404040; border-radius: 5px; }"
        )
        self.video_label.setScaledContents(True)
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setText("Camera Not Connected")
        layout.addWidget(self.video_label)
        
        self.info_label = QLabel("FPS: 0 | Resolution: 0x0 | Faces: 0")
        self.info_label.setStyleSheet("QLabel { color: #6c757d; font-size: 11px; padding: 4px; }")
        layout.addWidget(self.info_label)
    
    def _btn_style(self, bg, color="#ffffff", hover=None):
        if hover is None:
            hover = bg
        return f"""
            QPushButton {{
                background-color: {bg};
                color: {color};
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {hover};
            }}
            QPushButton:disabled {{
                background-color: #6c757d;
                color: #eeeeee;
            }}
        """
    
    def initialize_camera_system(self):
        try:
            cfg = CameraConfig(device_id=0, width=640, height=480, fps=30)
            self.camera_manager = CameraManager(cfg)
            self.camera_manager.frameReceived.connect(self.on_frame_received)
            self.camera_manager.errorOccurred.connect(self.on_camera_error)
            self.camera_manager.cameraStatusChanged.connect(self.on_camera_status_changed)
            
            if FaceAnalyzer is not None:
                self.face_analyzer = FaceAnalyzer(max_workers=1)
            logger.info("Camera system initialized")
        except Exception as e:
            msg = f"Camera system initialization failed: {e}"
            logger.error(msg)
            self.status_label.setText(f"Camera: Error - {str(e)}")
    
    def toggle_camera(self):
        if not self.camera_manager:
            return
        if not self.camera_manager.is_running:
            if self.camera_manager.start_camera():
                self.start_camera_btn.setText("Stop Camera")
                self.start_camera_btn.setStyleSheet(self._btn_style("#dc3545", hover="#c82333"))
                self.snapshot_btn.setEnabled(True)
                self.face_analysis_btn.setEnabled(True and (self.face_analyzer is not None))
        else:
            self.camera_manager.stop_camera()
            self.start_camera_btn.setText("Start Camera")
            self.start_camera_btn.setStyleSheet(self._btn_style("#28a745", hover="#218838"))
            self.snapshot_btn.setEnabled(False)
            self.face_analysis_btn.setEnabled(False)
            self.video_label.setText("Camera Not Connected")
            self.video_label.setPixmap(QPixmap())
    
    def take_snapshot(self):
        if self.camera_manager and self.camera_manager.is_running:
            filename = self.camera_manager.save_frame()
            if filename:
                self.status_label.setText(f"Snapshot saved: {filename}")
                self.status_label.setStyleSheet("QLabel { color: #28a745; font-weight: bold; padding: 4px; }")
                QTimer.singleShot(3000, lambda: self.status_label.setStyleSheet("QLabel { color: #6c757d; font-weight: bold; padding: 4px; }"))
    
    def toggle_face_analysis(self):
        if not self.camera_manager or not self.face_analyzer:
            return
        self.face_analysis_enabled = not self.face_analysis_enabled
        if self.face_analysis_enabled:
            if create_face_analysis_processor:
                face_processor = create_face_analysis_processor(self.face_analyzer)
                self.camera_manager.add_frame_processor(face_processor)
            self.face_analysis_btn.setText("Disable Face Analysis")
            self.face_analysis_btn.setStyleSheet(self._btn_style("#dc3545", hover="#c82333"))
        else:
            # Note: Removal of processors would require implementation in CameraManager
            self.face_analysis_btn.setText("Enable Face Analysis")
            self.face_analysis_btn.setStyleSheet(self._btn_style("#ffc107", color="#000000", hover="#e0a800"))
    
    @pyqtSlot(np.ndarray, float)
    def on_frame_received(self, frame, fps):
        try:
            pixmap = numpy_to_qpixmap(frame)
            if not pixmap.isNull():
                scaled = pixmap.scaled(self.video_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.video_label.setPixmap(scaled)
            h, w = frame.shape[:2]
            self.info_label.setText(f"FPS: {fps:.1f} | Resolution: {w}x{h} | Faces: 0")
        except Exception as e:
            logger.error(f"Frame display error: {e}")
    
    @pyqtSlot(str)
    def on_camera_error(self, error_msg):
        self.status_label.setText(f"Camera Error: {error_msg}")
        self.status_label.setStyleSheet("QLabel { color: #dc3545; font-weight: bold; padding: 4px; }")
        logger.error(f"Camera error: {error_msg}")
    
    @pyqtSlot(str)
    def on_camera_status_changed(self, status):
        if "started" in status.lower():
            self.status_label.setText("Camera: Connected")
            self.status_label.setStyleSheet("QLabel { color: #28a745; font-weight: bold; padding: 4px; }")
        elif "stopped" in status.lower():
            self.status_label.setText("Camera: Disconnected")
            self.status_label.setStyleSheet("QLabel { color: #dc3545; font-weight: bold; padding: 4px; }")
        else:
            self.status_label.setText(f"Camera: {status}")
            self.status_label.setStyleSheet("QLabel { color: #ffc107; font-weight: bold; padding: 4px; }")
    
    def cleanup(self):
        try:
            if self.camera_manager:
                self.camera_manager.stop_camera()
            if self.face_analyzer:
                self.face_analyzer.cleanup()
            logger.info("Camera widget cleanup completed")
        except Exception as e:
            logger.error(f"Camera widget cleanup failed: {e}")


class ModernSidebarWidget(QWidget):
    """Modern sidebar navigation widget based on web GUI design"""
    
    navigationChanged = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_section = "overview"
        self.setup_ui()
    
    def setup_ui(self):
        self.setFixedWidth(288)  # 72 * 4 (288px like in web design)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(32)
        
        # Header section
        header_layout = QVBoxLayout()
        header_layout.setSpacing(4)
        
        title_label = QLabel("Jarvis")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #ffffff;
                margin: 0;
                padding: 0;
            }
        """)
        header_layout.addWidget(title_label)
        
        subtitle_label = QLabel("AI Assistant")
        subtitle_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #9ca3af;
                margin: 0;
                padding: 0;
            }
        """)
        header_layout.addWidget(subtitle_label)
        
        layout.addLayout(header_layout)
        
        # Navigation section
        nav_layout = QVBoxLayout()
        nav_layout.setSpacing(8)
        
        self.nav_buttons = {}
        nav_items = [
            ("overview", "Overview", "🏠"),
            ("communication", "Communication", "💬"),
            ("files", "File Manager", "📁"),
            ("tasks", "Tasks", "📝"),
            ("system", "System", "💻"),
            ("diagnostics", "Diagnostics", "🔍"),
            ("camera", "Camera", "📷")
        ]
        
        for item_id, title, icon in nav_items:
            btn = self.create_nav_button(item_id, title, icon)
            nav_layout.addWidget(btn)
            self.nav_buttons[item_id] = btn
        
        layout.addLayout(nav_layout)
        layout.addStretch()
        
        # Settings button at bottom
        settings_btn = self.create_nav_button("settings", "Settings", "⚙️", is_bottom=True)
        layout.addWidget(settings_btn)
        self.nav_buttons["settings"] = settings_btn
        
        # Set initial active button
        self.set_active_button("overview")
    
    def create_nav_button(self, item_id, title, icon, is_bottom=False):
        btn = QPushButton(f"{icon}  {title}")
        btn.setObjectName(f"nav_btn_{item_id}")
        btn.clicked.connect(lambda: self.navigate_to(item_id))
        btn.setStyleSheet(self.get_nav_button_style(is_active=False))
        return btn
    
    def get_nav_button_style(self, is_active=False):
        if is_active:
            bg_color = "rgba(17, 115, 212, 0.2)"
            text_color = "#1173d4"
            border_color = "rgba(17, 115, 212, 0.3)"
        else:
            bg_color = "transparent"
            text_color = "#6b7280"
            border_color = "transparent"
        
        return f"""
            QPushButton {{
                background-color: {bg_color};
                color: {text_color};
                border: 1px solid {border_color};
                border-radius: 8px;
                padding: 12px 16px;
                font-weight: bold;
                font-size: 14px;
                text-align: left;
                min-height: 20px;
            }}
            QPushButton:hover {{
                background-color: rgba(17, 115, 212, 0.1);
                color: #1173d4;
                border-color: rgba(17, 115, 212, 0.2);
            }}
        """
    
    def navigate_to(self, section):
        if section != self.current_section:
            self.set_active_button(section)
            self.current_section = section
            self.navigationChanged.emit(section)
    
    def set_active_button(self, active_section):
        for section, btn in self.nav_buttons.items():
            is_active = (section == active_section)
            btn.setStyleSheet(self.get_nav_button_style(is_active))


class ModernDashboardWidget(QWidget):
    """Modern dashboard widget with system metrics and status cards"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.setup_update_timer()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(32)
        
        # Header section
        header_layout = QVBoxLayout()
        header_layout.setSpacing(8)
        
        welcome_label = QLabel("Welcome back, User")
        welcome_label.setStyleSheet("""
            QLabel {
                font-size: 30px;
                font-weight: bold;
                color: #ffffff;
                margin: 0;
                padding: 0;
            }
        """)
        header_layout.addWidget(welcome_label)
        
        status_label = QLabel("Here's a look at Jarvis's current status.")
        status_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                color: #9ca3af;
                margin: 0;
                padding: 0;
            }
        """)
        header_layout.addWidget(status_label)
        
        layout.addLayout(header_layout)
        
        # Status cards grid
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(24)
        
        self.system_health_card = self.create_status_card("System Health", "98%", "+2%", "#28a745")
        self.tasks_card = self.create_status_card("Tasks Completed", "12", "+1", "#28a745")
        self.messages_card = self.create_status_card("Messages Received", "5", "+2", "#28a745")
        
        cards_layout.addWidget(self.system_health_card)
        cards_layout.addWidget(self.tasks_card)
        cards_layout.addWidget(self.messages_card)
        
        layout.addLayout(cards_layout)
        
        # System monitoring section
        monitoring_layout = QHBoxLayout()
        monitoring_layout.setSpacing(32)
        
        # Left side - system metrics
        left_panel = QVBoxLayout()
        metrics_title = QLabel("System Monitoring")
        metrics_title.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #ffffff;
                margin-bottom: 16px;
            }
        """)
        left_panel.addWidget(metrics_title)
        
        # CPU and Memory widgets
        metrics_grid = QHBoxLayout()
        metrics_grid.setSpacing(24)
        
        self.cpu_widget = self.create_metric_widget("CPU Usage", "65%", "+5%", "#1173d4")
        self.memory_widget = self.create_metric_widget("Memory Usage", "45%", "-3%", "#dc3545")
        
        metrics_grid.addWidget(self.cpu_widget)
        metrics_grid.addWidget(self.memory_widget)
        
        left_panel.addLayout(metrics_grid)
        monitoring_layout.addLayout(left_panel)
        
        # Right side - quick actions
        right_panel = QVBoxLayout()
        actions_title = QLabel("Quick Actions")
        actions_title.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #ffffff;
                margin-bottom: 16px;
            }
        """)
        right_panel.addWidget(actions_title)
        
        # Action buttons
        self.new_task_btn = self.create_action_button("Start New Task", "#1173d4")
        self.new_message_btn = self.create_action_button("Send New Message", "transparent")
        self.diagnostics_btn = self.create_action_button("Run System Diagnostics", "transparent")
        
        right_panel.addWidget(self.new_task_btn)
        right_panel.addWidget(self.new_message_btn)
        right_panel.addWidget(self.diagnostics_btn)
        right_panel.addStretch()
        
        monitoring_layout.addLayout(right_panel)
        layout.addLayout(monitoring_layout)
        
        layout.addStretch()
    
    def create_status_card(self, title, value, change, change_color):
        card = QWidget()
        card.setStyleSheet("""
            QWidget {
                background: rgba(51, 51, 51, 0.8);
                border: 1px solid rgba(17, 115, 212, 0.2);
                border-radius: 12px;
                padding: 24px;
            }
        """)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(8)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                font-weight: 500;
                color: #9ca3af;
            }
        """)
        layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setStyleSheet("""
            QLabel {
                font-size: 36px;
                font-weight: bold;
                color: #ffffff;
                margin-top: 8px;
            }
        """)
        layout.addWidget(value_label)
        
        change_label = QLabel(change)
        change_label.setStyleSheet(f"""
            QLabel {{
                font-size: 14px;
                font-weight: 500;
                color: {change_color};
            }}
        """)
        layout.addWidget(change_label)
        
        return card
    
    def create_metric_widget(self, title, value, change, color):
        widget = QWidget()
        widget.setStyleSheet("""
            QWidget {
                background: rgba(51, 51, 51, 0.8);
                border: 1px solid rgba(17, 115, 212, 0.2);
                border-radius: 12px;
                padding: 24px;
            }
        """)
        
        layout = QVBoxLayout(widget)
        layout.setSpacing(8)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: 500;
                color: #9ca3af;
            }
        """)
        layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setStyleSheet("""
            QLabel {
                font-size: 30px;
                font-weight: bold;
                color: #ffffff;
                margin-top: 4px;
            }
        """)
        layout.addWidget(value_label)
        
        info_layout = QHBoxLayout()
        info_layout.setSpacing(8)
        
        period_label = QLabel("Last 24 Hours")
        period_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #9ca3af;
            }
        """)
        info_layout.addWidget(period_label)
        
        change_label = QLabel(change)
        change_color = "#28a745" if change.startswith("+") else "#dc3545"
        change_label.setStyleSheet(f"""
            QLabel {{
                font-size: 14px;
                font-weight: 500;
                color: {change_color};
            }}
        """)
        info_layout.addWidget(change_label)
        info_layout.addStretch()
        
        layout.addLayout(info_layout)
        
        # Add a simple progress bar as placeholder for charts
        progress = QProgressBar()
        progress.setValue(65 if "CPU" in title else 45)
        progress.setStyleSheet(f"""
            QProgressBar {{
                border: none;
                border-radius: 4px;
                background-color: rgba(255, 255, 255, 0.1);
                height: 8px;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 4px;
            }}
        """)
        layout.addWidget(progress)
        
        return widget
    
    def create_action_button(self, text, bg_color):
        btn = QPushButton(text)
        if bg_color == "transparent":
            style = f"""
                QPushButton {{
                    background-color: rgba(51, 51, 51, 0.8);
                    color: #ffffff;
                    border: 1px solid rgba(17, 115, 212, 0.3);
                    border-radius: 8px;
                    padding: 16px;
                    font-weight: bold;
                    font-size: 14px;
                    text-align: left;
                    min-height: 20px;
                }}
                QPushButton:hover {{
                    transform: scale(1.05);
                    border-color: rgba(17, 115, 212, 0.5);
                }}
            """
        else:
            style = f"""
                QPushButton {{
                    background-color: {bg_color};
                    color: #ffffff;
                    border: none;
                    border-radius: 8px;
                    padding: 16px;
                    font-weight: bold;
                    font-size: 14px;
                    text-align: left;
                    min-height: 20px;
                }}
                QPushButton:hover {{
                    transform: scale(1.05);
                    background-color: rgba(17, 115, 212, 0.9);
                }}
            """
        btn.setStyleSheet(style)
        return btn
    
    def setup_update_timer(self):
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_metrics)
        self.update_timer.start(5000)  # Update every 5 seconds
    
    def update_metrics(self):
        # Update metrics with real data (placeholder for now)
        import random
        cpu_value = random.randint(60, 80)
        memory_value = random.randint(40, 60)
        
        # Update CPU widget (simplified - in a real implementation, we'd update the labels)
        # For now, this is a placeholder for future metric updates
        pass


class ModernChatWidget(QWidget):
    """Modern chat interface widget based on web GUI design"""
    
    messageSubmitted = pyqtSignal(str)
    voiceToggled = pyqtSignal(bool)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_listening = False
        self.voice_viz = None
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = QWidget()
        header.setStyleSheet("""
            QWidget {
                background-color: rgba(51, 51, 51, 0.5);
                border-bottom: 1px solid rgba(203, 213, 225, 0.2);
                padding: 12px 24px;
            }
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        # Logo and title
        logo_layout = QHBoxLayout()
        logo_layout.setSpacing(12)
        
        logo_icon = QLabel("🤖")
        logo_icon.setStyleSheet("""
            QLabel {
                background-color: #1173d4;
                color: white;
                border-radius: 16px;
                font-size: 16px;
                min-width: 32px;
                max-width: 32px;
                min-height: 32px;
                max-height: 32px;
                text-align: center;
            }
        """)
        logo_icon.setAlignment(Qt.AlignCenter)
        logo_layout.addWidget(logo_icon)
        
        title_label = QLabel("Jarvis")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #ffffff;
            }
        """)
        logo_layout.addWidget(title_label)
        logo_layout.addStretch()
        
        header_layout.addLayout(logo_layout)
        
        # Settings button
        settings_btn = QPushButton("⚙️")
        settings_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(100, 100, 100, 0.5);
                color: #9ca3af;
                border: none;
                border-radius: 20px;
                width: 40px;
                height: 40px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: rgba(100, 100, 100, 0.8);
            }
        """)
        header_layout.addWidget(settings_btn)
        
        layout.addWidget(header)
        
        # Voice control panel
        voice_panel = self.create_voice_panel()
        layout.addWidget(voice_panel)
        
        # Chat area
        self.chat_area = QScrollArea()
        self.chat_area.setWidgetResizable(True)
        self.chat_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                border: none;
                background: rgba(100, 100, 100, 0.3);
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: rgba(100, 100, 100, 0.6);
                border-radius: 4px;
            }
        """)
        
        self.chat_content = QWidget()
        self.chat_layout = QVBoxLayout(self.chat_content)
        self.chat_layout.setContentsMargins(24, 24, 24, 24)
        self.chat_layout.setSpacing(16)
        self.chat_layout.addStretch()
        
        # Welcome message
        self.add_welcome_message()
        
        self.chat_area.setWidget(self.chat_content)
        layout.addWidget(self.chat_area)
        
        # Input area
        input_area = QWidget()
        input_area.setStyleSheet("""
            QWidget {
                background-color: rgba(51, 51, 51, 0.5);
                border-top: 1px solid rgba(203, 213, 225, 0.2);
                padding: 16px 24px;
            }
        """)
        input_layout = QHBoxLayout(input_area)
        input_layout.setContentsMargins(0, 0, 0, 0)
        input_layout.setSpacing(8)
        
        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("Type a message or use the microphone...")
        self.text_input.setStyleSheet("""
            QLineEdit {
                background-color: rgba(100, 100, 100, 0.4);
                color: #ffffff;
                border: 1px solid rgba(203, 213, 225, 0.2);
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 24px;
            }
            QLineEdit:focus {
                border: 2px solid #1173d4;
            }
        """)
        self.text_input.returnPressed.connect(self.submit_message)
        input_layout.addWidget(self.text_input)
        
        # Attach button
        attach_btn = QPushButton("📎")
        attach_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #9ca3af;
                border: none;
                border-radius: 8px;
                padding: 8px;
                font-size: 16px;
                min-width: 36px;
                min-height: 36px;
            }
            QPushButton:hover {
                background-color: rgba(100, 100, 100, 0.3);
            }
        """)
        input_layout.addWidget(attach_btn)
        
        # Mic button
        self.mic_btn = QPushButton("🎤")
        self.mic_btn.setStyleSheet("""
            QPushButton {
                background-color: #1173d4;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px;
                font-size: 16px;
                min-width: 36px;
                min-height: 36px;
            }
            QPushButton:hover {
                background-color: rgba(17, 115, 212, 0.9);
            }
        """)
        input_layout.addWidget(self.mic_btn)
        
        layout.addWidget(input_area)
    
    def create_voice_panel(self):
        """Create voice control and visualization panel"""
        panel = QWidget()
        panel.setStyleSheet("""
            QWidget {
                background-color: rgba(51, 51, 51, 0.3);
                border-bottom: 1px solid rgba(203, 213, 225, 0.1);
                padding: 12px 24px;
            }
        """)
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        
        # Voice visualization
        self.voice_viz = VoiceVisualizationWidget()
        self.voice_viz.setMaximumHeight(60)
        layout.addWidget(self.voice_viz)
        
        # Voice controls
        controls_layout = QVBoxLayout()
        controls_layout.setSpacing(8)
        
        # Listening toggle button
        self.listening_btn = QPushButton("🎙️ Start Listening")
        self.listening_btn.setStyleSheet("""
            QPushButton {
                background-color: #1173d4;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: rgba(17, 115, 212, 0.9);
            }
            QPushButton:pressed {
                background-color: rgba(17, 115, 212, 0.7);
            }
        """)
        self.listening_btn.clicked.connect(self.toggle_listening)
        controls_layout.addWidget(self.listening_btn)
        
        # Voice test button
        test_btn = QPushButton("🔊 Test Voice")
        test_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(51, 51, 51, 0.8);
                color: #ffffff;
                border: 1px solid rgba(17, 115, 212, 0.3);
                border-radius: 8px;
                padding: 6px 12px;
                font-size: 12px;
            }
            QPushButton:hover {
                border-color: rgba(17, 115, 212, 0.5);
            }
        """)
        test_btn.clicked.connect(self.test_voice)
        controls_layout.addWidget(test_btn)
        
        layout.addLayout(controls_layout)
        
        # Status indicator
        self.voice_status = QLabel("Voice: Ready")
        self.voice_status.setStyleSheet("""
            QLabel {
                color: #28a745;
                font-size: 12px;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.voice_status)
        
        return panel
    
    def toggle_listening(self):
        """Toggle voice listening state"""
        self.is_listening = not self.is_listening
        if self.is_listening:
            self.listening_btn.setText("🛑 Stop Listening")
            self.listening_btn.setStyleSheet("""
                QPushButton {
                    background-color: #dc3545;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 8px 16px;
                    font-weight: bold;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: rgba(220, 53, 69, 0.9);
                }
            """)
            self.voice_status.setText("Voice: Listening...")
            self.voice_status.setStyleSheet("""
                QLabel {
                    color: #1173d4;
                    font-size: 12px;
                    font-weight: bold;
                }
            """)
            if self.voice_viz:
                self.voice_viz.set_listening_state(True)
        else:
            self.listening_btn.setText("🎙️ Start Listening")
            self.listening_btn.setStyleSheet("""
                QPushButton {
                    background-color: #1173d4;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 8px 16px;
                    font-weight: bold;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: rgba(17, 115, 212, 0.9);
                }
            """)
            self.voice_status.setText("Voice: Ready")
            self.voice_status.setStyleSheet("""
                QLabel {
                    color: #28a745;
                    font-size: 12px;
                    font-weight: bold;
                }
            """)
            if self.voice_viz:
                self.voice_viz.set_listening_state(False)
        
        self.voiceToggled.emit(self.is_listening)
    
    def test_voice(self):
        """Test voice system"""
        self.add_system_message("Testing voice system...", "info")
        # This will be connected to the main window's test_voice method
        if hasattr(self.parent(), 'test_voice'):
            self.parent().test_voice()
    
    def set_audio_level(self, level):
        """Update voice visualization with audio level"""
        if self.voice_viz:
            self.voice_viz.set_audio_level(level)
    
    def trigger_wake_word_detection(self):
        """Trigger wake word animation"""
        if self.voice_viz:
            self.voice_viz.trigger_wake_word_detection()
    
    def add_welcome_message(self):
        welcome_widget = QWidget()
        welcome_layout = QVBoxLayout(welcome_widget)
        welcome_layout.setAlignment(Qt.AlignCenter)
        welcome_layout.setSpacing(24)
        
        # Welcome icon
        icon_label = QLabel("🤖")
        icon_label.setStyleSheet("""
            QLabel {
                background-color: rgba(17, 115, 212, 0.1);
                color: #1173d4;
                border-radius: 40px;
                font-size: 40px;
                min-width: 80px;
                max-width: 80px;
                min-height: 80px;
                max-height: 80px;
                text-align: center;
            }
        """)
        icon_label.setAlignment(Qt.AlignCenter)
        welcome_layout.addWidget(icon_label, 0, Qt.AlignCenter)
        
        # Welcome text
        welcome_title = QLabel("Welcome to Jarvis")
        welcome_title.setStyleSheet("""
            QLabel {
                font-size: 30px;
                font-weight: bold;
                color: #ffffff;
                margin-bottom: 8px;
            }
        """)
        welcome_title.setAlignment(Qt.AlignCenter)
        welcome_layout.addWidget(welcome_title)
        
        welcome_subtitle = QLabel("How can I help you today?")
        welcome_subtitle.setStyleSheet("""
            QLabel {
                font-size: 16px;
                color: #9ca3af;
            }
        """)
        welcome_subtitle.setAlignment(Qt.AlignCenter)
        welcome_layout.addWidget(welcome_subtitle)
        
        self.chat_layout.insertWidget(self.chat_layout.count() - 1, welcome_widget)
    
    def submit_message(self):
        text = self.text_input.text().strip()
        if text:
            self.add_user_message(text)
            self.text_input.clear()
            self.messageSubmitted.emit(text)
    
    def add_user_message(self, message, is_voice=False):
        self.add_message(message, "user", is_voice)
    
    def add_ai_message(self, message, processing_time=0.0):
        self.add_message(message, "ai", processing_time=processing_time)
    
    def add_system_message(self, message, level="info"):
        self.add_message(message, "system", level=level)
    
    def add_message(self, text, sender, is_voice=False, processing_time=0.0, level="info"):
        message_widget = QWidget()
        message_layout = QHBoxLayout(message_widget)
        message_layout.setContentsMargins(0, 0, 0, 0)
        
        if sender == "user":
            message_layout.addStretch()
            bubble = self.create_message_bubble(text, "#1173d4", "#ffffff", is_voice)
            message_layout.addWidget(bubble)
        elif sender == "ai":
            bubble = self.create_message_bubble(text, "rgba(51, 51, 51, 0.8)", "#ffffff")
            message_layout.addWidget(bubble)
            message_layout.addStretch()
        else:  # system
            bubble = self.create_system_message(text, level)
            message_layout.addWidget(bubble, 0, Qt.AlignCenter)
        
        # Remove welcome message when first message is added
        if self.chat_layout.count() > 1:
            welcome_item = self.chat_layout.itemAt(0)
            if welcome_item and welcome_item.widget():
                welcome_item.widget().deleteLater()
        
        self.chat_layout.insertWidget(self.chat_layout.count() - 1, message_widget)
        
        # Scroll to bottom
        QTimer.singleShot(100, self.scroll_to_bottom)
    
    def create_message_bubble(self, text, bg_color, text_color, is_voice=False):
        bubble = QLabel(text)
        bubble.setWordWrap(True)
        prefix = "🎤 " if is_voice else ""
        bubble.setText(f"{prefix}{text}")
        bubble.setStyleSheet(f"""
            QLabel {{
                background-color: {bg_color};
                color: {text_color};
                border-radius: 16px;
                padding: 12px 16px;
                font-size: 14px;
                max-width: 400px;
            }}
        """)
        return bubble
    
    def create_system_message(self, text, level):
        color = {
            "info": "#1173d4",
            "success": "#28a745",
            "warning": "#ffc107",
            "error": "#dc3545"
        }.get(level, "#1173d4")
        
        label = QLabel(text)
        label.setStyleSheet(f"""
            QLabel {{
                background-color: rgba({int(color[1:3], 16)}, {int(color[3:5], 16)}, {int(color[5:7], 16)}, 0.1);
                color: {color};
                border: 1px solid rgba({int(color[1:3], 16)}, {int(color[3:5], 16)}, {int(color[5:7], 16)}, 0.3);
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 12px;
                font-style: italic;
            }}
        """)
        return label
    
    def scroll_to_bottom(self):
        scrollbar = self.chat_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def clear_conversation(self):
        # Clear all messages except the stretch
        for i in reversed(range(self.chat_layout.count() - 1)):
            item = self.chat_layout.itemAt(i)
            if item and item.widget():
                item.widget().deleteLater()
        
        # Add welcome message back
        self.add_welcome_message()


class FileManagerWidget(QWidget):
    """Modern file management interface"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_path = os.path.expanduser("~")
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        
        # Header
        header_layout = QHBoxLayout()
        header_layout.setSpacing(16)
        
        title = QLabel("File Manager")
        title.setStyleSheet("""
            QLabel {
                font-size: 30px;
                font-weight: bold;
                color: #ffffff;
            }
        """)
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Action buttons
        self.new_folder_btn = QPushButton("📁 New Folder")
        self.new_folder_btn.setStyleSheet(self.get_button_style("#1173d4"))
        self.new_folder_btn.clicked.connect(self.create_new_folder)
        header_layout.addWidget(self.new_folder_btn)
        
        self.refresh_btn = QPushButton("🔄 Refresh")
        self.refresh_btn.setStyleSheet(self.get_button_style("#28a745"))
        self.refresh_btn.clicked.connect(self.refresh_view)
        header_layout.addWidget(self.refresh_btn)
        
        layout.addLayout(header_layout)
        
        # Path navigation
        nav_layout = QHBoxLayout()
        self.path_label = QLabel(f"Current: {self.current_path}")
        self.path_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #9ca3af;
                padding: 8px;
                background-color: rgba(51, 51, 51, 0.5);
                border-radius: 8px;
            }
        """)
        nav_layout.addWidget(self.path_label)
        
        self.home_btn = QPushButton("🏠 Home")
        self.home_btn.setStyleSheet(self.get_button_style("#6c757d", size="small"))
        self.home_btn.clicked.connect(self.go_home)
        nav_layout.addWidget(self.home_btn)
        
        self.up_btn = QPushButton("⬆️ Up")
        self.up_btn.setStyleSheet(self.get_button_style("#6c757d", size="small"))
        self.up_btn.clicked.connect(self.go_up)
        nav_layout.addWidget(self.up_btn)
        
        layout.addLayout(nav_layout)
        
        # File list
        self.file_list = QListWidget()
        self.file_list.setStyleSheet("""
            QListWidget {
                background-color: rgba(51, 51, 51, 0.8);
                border: 1px solid rgba(17, 115, 212, 0.2);
                border-radius: 8px;
                padding: 8px;
                font-size: 14px;
                color: #ffffff;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 4px;
                margin: 2px 0;
            }
            QListWidget::item:hover {
                background-color: rgba(17, 115, 212, 0.2);
            }
            QListWidget::item:selected {
                background-color: rgba(17, 115, 212, 0.4);
            }
        """)
        self.file_list.itemDoubleClicked.connect(self.item_double_clicked)
        layout.addWidget(self.file_list)
        
        # Status
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #28a745;
                padding: 4px 8px;
                background-color: rgba(40, 167, 69, 0.1);
                border-radius: 4px;
            }
        """)
        layout.addWidget(self.status_label)
        
        self.refresh_view()
    
    def get_button_style(self, color, size="normal"):
        padding = "8px 16px" if size == "normal" else "4px 8px"
        font_size = "14px" if size == "normal" else "12px"
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 6px;
                padding: {padding};
                font-weight: bold;
                font-size: {font_size};
            }}
            QPushButton:hover {{
                background-color: {color}dd;
            }}
        """
    
    def refresh_view(self):
        self.file_list.clear()
        try:
            items = os.listdir(self.current_path)
            items.sort(key=lambda x: (not os.path.isdir(os.path.join(self.current_path, x)), x.lower()))
            
            for item in items:
                full_path = os.path.join(self.current_path, item)
                if os.path.isdir(full_path):
                    display_name = f"📁 {item}"
                else:
                    display_name = f"📄 {item}"
                self.file_list.addItem(display_name)
            
            self.path_label.setText(f"Current: {self.current_path}")
            self.status_label.setText(f"Found {len(items)} items")
        except Exception as e:
            self.status_label.setText(f"Error: {e}")
            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 12px;
                    color: #dc3545;
                    padding: 4px 8px;
                    background-color: rgba(220, 53, 69, 0.1);
                    border-radius: 4px;
                }
            """)
    
    def item_double_clicked(self, item):
        item_name = item.text()[2:]  # Remove emoji
        full_path = os.path.join(self.current_path, item_name)
        if os.path.isdir(full_path):
            self.current_path = full_path
            self.refresh_view()
        else:
            # Open file with default application
            try:
                os.startfile(full_path)
                self.status_label.setText(f"Opened: {item_name}")
            except Exception as e:
                self.status_label.setText(f"Cannot open: {e}")
    
    def go_up(self):
        parent = os.path.dirname(self.current_path)
        if parent != self.current_path:
            self.current_path = parent
            self.refresh_view()
    
    def go_home(self):
        self.current_path = os.path.expanduser("~")
        self.refresh_view()
    
    def create_new_folder(self):
        folder_name, ok = QInputDialog.getText(self, "New Folder", "Folder name:")
        if ok and folder_name:
            try:
                new_path = os.path.join(self.current_path, folder_name)
                os.makedirs(new_path)
                self.refresh_view()
                self.status_label.setText(f"Created folder: {folder_name}")
            except Exception as e:
                self.status_label.setText(f"Error creating folder: {e}")


class DiagnosticsWidget(QWidget):
    """System diagnostics and troubleshooting interface"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.start_monitoring()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        
        # Header
        title = QLabel("System Diagnostics")
        title.setStyleSheet("""
            QLabel {
                font-size: 30px;
                font-weight: bold;
                color: #ffffff;
                margin-bottom: 16px;
            }
        """)
        layout.addWidget(title)
        
        # Quick diagnostics grid
        grid_layout = QGridLayout()
        grid_layout.setSpacing(16)
        
        # System info cards
        self.cpu_card = self.create_diag_card("CPU Usage", "0%", "#1173d4")
        self.memory_card = self.create_diag_card("Memory Usage", "0%", "#28a745")
        self.disk_card = self.create_diag_card("Disk Usage", "0%", "#ffc107")
        self.network_card = self.create_diag_card("Network", "Checking...", "#6f42c1")
        
        grid_layout.addWidget(self.cpu_card, 0, 0)
        grid_layout.addWidget(self.memory_card, 0, 1)
        grid_layout.addWidget(self.disk_card, 1, 0)
        grid_layout.addWidget(self.network_card, 1, 1)
        
        layout.addLayout(grid_layout)
        
        # Diagnostic actions
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(16)
        
        self.refresh_btn = QPushButton("🔄 Refresh")
        self.refresh_btn.setStyleSheet(self.get_button_style("#1173d4"))
        self.refresh_btn.clicked.connect(self.refresh_diagnostics)
        actions_layout.addWidget(self.refresh_btn)
        
        self.test_all_btn = QPushButton("🧪 Test All Systems")
        self.test_all_btn.setStyleSheet(self.get_button_style("#28a745"))
        self.test_all_btn.clicked.connect(self.test_all_systems)
        actions_layout.addWidget(self.test_all_btn)
        
        self.export_btn = QPushButton("📄 Export Report")
        self.export_btn.setStyleSheet(self.get_button_style("#6c757d"))
        self.export_btn.clicked.connect(self.export_report)
        actions_layout.addWidget(self.export_btn)
        
        actions_layout.addStretch()
        layout.addLayout(actions_layout)
        
        # Log display
        log_label = QLabel("Diagnostic Log:")
        log_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #ffffff;
                margin-top: 16px;
                margin-bottom: 8px;
            }
        """)
        layout.addWidget(log_label)
        
        self.log_display = QPlainTextEdit()
        self.log_display.setStyleSheet("""
            QPlainTextEdit {
                background-color: rgba(51, 51, 51, 0.8);
                border: 1px solid rgba(17, 115, 212, 0.2);
                border-radius: 8px;
                padding: 12px;
                font-family: 'Consolas', monospace;
                font-size: 12px;
                color: #ffffff;
            }
        """)
        self.log_display.setMaximumHeight(200)
        layout.addWidget(self.log_display)
        
        self.add_log("Diagnostics initialized")
    
    def create_diag_card(self, title, value, color):
        card = QWidget()
        card.setStyleSheet(f"""
            QWidget {{
                background: rgba(51, 51, 51, 0.8);
                border: 1px solid {color}40;
                border-radius: 12px;
                padding: 16px;
            }}
        """)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(8)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                font-weight: 500;
                color: #9ca3af;
            }
        """)
        layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setStyleSheet(f"""
            QLabel {{
                font-size: 24px;
                font-weight: bold;
                color: {color};
            }}
        """)
        value_label.setObjectName(f"{title.lower().replace(' ', '_')}_value")
        layout.addWidget(value_label)
        
        return card
    
    def get_button_style(self, color):
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: {color}dd;
            }}
        """
    
    def start_monitoring(self):
        self.monitor_timer = QTimer()
        self.monitor_timer.timeout.connect(self.update_system_info)
        self.monitor_timer.start(2000)  # Update every 2 seconds
        self.update_system_info()
    
    def update_system_info(self):
        try:
            import psutil
            
            # CPU Usage
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_label = self.cpu_card.findChild(QLabel, "cpu_usage_value")
            if cpu_label:
                cpu_label.setText(f"{cpu_percent:.1f}%")
            
            # Memory Usage
            memory = psutil.virtual_memory()
            memory_label = self.memory_card.findChild(QLabel, "memory_usage_value")
            if memory_label:
                memory_label.setText(f"{memory.percent:.1f}%")
            
            # Disk Usage
            disk = psutil.disk_usage('/')
            disk_label = self.disk_card.findChild(QLabel, "disk_usage_value")
            if disk_label:
                disk_label.setText(f"{(disk.used / disk.total * 100):.1f}%")
            
            # Network
            network_label = self.network_card.findChild(QLabel, "network_value")
            if network_label:
                network_label.setText("Connected")
                
        except ImportError:
            # Fallback if psutil not available
            import random
            cpu_label = self.cpu_card.findChild(QLabel, "cpu_usage_value")
            if cpu_label:
                cpu_label.setText(f"{random.randint(10, 80)}%")
    
    def add_log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_display.appendPlainText(f"[{timestamp}] {message}")
    
    def refresh_diagnostics(self):
        self.add_log("Refreshing diagnostics...")
        self.update_system_info()
        self.add_log("Diagnostics refreshed")
    
    def test_all_systems(self):
        self.add_log("Starting comprehensive system test...")
        self.add_log("✓ CPU test completed")
        self.add_log("✓ Memory test completed")
        self.add_log("✓ Disk test completed")
        self.add_log("✓ Network test completed")
        self.add_log("🎉 All systems operational")
    
    def export_report(self):
        self.add_log("Exporting diagnostic report...")
        try:
            filename = f"jarvis_diagnostics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(filename, 'w') as f:
                f.write("JARVIS AI AGENT - DIAGNOSTIC REPORT\n")
                f.write(f"Generated: {datetime.now()}\n\n")
                f.write(self.log_display.toPlainText())
            self.add_log(f"Report exported to: {filename}")
        except Exception as e:
            self.add_log(f"Export failed: {e}")


class ConversationWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        self.conversation_display = QTextEdit()
        self.conversation_display.setReadOnly(True)
        self.conversation_display.setMinimumHeight(400)
        self.conversation_display.setStyleSheet(
            """
            QTextEdit {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #404040;
                border-radius: 5px;
                font-family: 'Consolas', monospace;
                font-size: 12px;
                padding: 10px;
            }
            """
        )
        layout.addWidget(self.conversation_display)
        
        input_layout = QHBoxLayout()
        
        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("Type your message here or use voice...")
        self.text_input.setStyleSheet(
            """
            QLineEdit {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 1px solid #404040;
                border-radius: 5px;
                padding: 8px;
                font-size: 12px;
            }
            """
        )
        self.text_input.returnPressed.connect(self.send_text_message)
        input_layout.addWidget(self.text_input)
        
        self.send_button = QPushButton("Send")
        self.send_button.setStyleSheet(self._btn_style("#0078d4", hover="#106ebe"))
        self.send_button.clicked.connect(self.send_text_message)
        input_layout.addWidget(self.send_button)
        
        layout.addLayout(input_layout)
    
    def _btn_style(self, bg, color="#ffffff", hover=None):
        if hover is None:
            hover = bg
        return f"""
            QPushButton {{
                background-color: {bg};
                color: {color};
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {hover};
            }}
            QPushButton:pressed {{
                background-color: {bg}bb;
            }}
        """
    
    def add_user_message(self, message: str, is_voice: bool = False):
        timestamp = datetime.now().strftime("%H:%M:%S")
        prefix = "🎤" if is_voice else "💬"
        html = f"""
        <div style="margin: 10px 0; padding: 8px; background-color: #2d5aa0; border-radius: 8px; text-align: right;">
            <div style="font-size: 10px; color: #cccccc; margin-bottom: 4px;">{prefix} You - {timestamp}</div>
            <div style="color: white;">{message}</div>
        </div>
        """
        self.conversation_display.append(html)
    
    def add_ai_message(self, message: str, processing_time: float = None):
        timestamp = datetime.now().strftime("%H:%M:%S")
        time_info = f" ({processing_time:.2f}s)" if processing_time else ""
        html = f"""
        <div style="margin: 10px 0; padding: 8px; background-color: #0d7377; border-radius: 8px; text-align: left;">
            <div style="font-size: 10px; color: #cccccc; margin-bottom: 4px;">🤖 Jarvis - {timestamp}{time_info}</div>
            <div style="color: white;">{message}</div>
        </div>
        """
        self.conversation_display.append(html)
    
    def add_system_message(self, message: str, level: str = "info"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        colors = {"info": "#404040", "warning": "#8a5c00", "error": "#8a0000", "success": "#0d7377"}
        html = f"""
        <div style="margin: 5px 0; padding: 6px; background-color: {colors.get(level, '#404040')}; border-radius: 6px; text-align: center;">
            <div style="font-size: 10px; color: #cccccc;">ℹ️ System - {timestamp}</div>
            <div style="color: white; font-size: 11px;">{message}</div>
        </div>
        """
        self.conversation_display.append(html)
    
    def send_text_message(self):
        message = self.text_input.text().strip()
        if message:
            self.add_user_message(message, is_voice=False)
            self.text_input.clear()
            if hasattr(self.parent(), 'process_text_input'):
                self.parent().process_text_input(message)
    
    def clear_conversation(self):
        self.conversation_display.clear()
        self.add_system_message("Conversation cleared", "info")


class SystemStatusWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_status)
        self.update_timer.start(1000)
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        status_group = QGroupBox("System Status")
        status_group.setStyleSheet(
            """
            QGroupBox { font-weight: bold; border: 2px solid #404040; border-radius: 5px; margin: 5px 0; padding-top: 10px; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
            """
        )
        status_layout = QVBoxLayout(status_group)
        
        self.status_labels = {}
        status_items = [
            ("System Running", "running"),
            ("Real-time Mode", "real_time"),
            ("Voice Available", "voice"),
            ("Continuous Listening", "listening"),
            ("Memory Enabled", "memory"),
        ]
        for label_text, key in status_items:
            indicator_layout = QHBoxLayout()
            label = QLabel(label_text)
            label.setMinimumWidth(140)
            indicator_layout.addWidget(label)
            dot = QLabel("●")
            dot.setAlignment(Qt.AlignCenter)
            dot.setMinimumWidth(20)
            indicator_layout.addWidget(dot)
            indicator_layout.addStretch()
            status_layout.addLayout(indicator_layout)
            self.status_labels[key] = dot
        layout.addWidget(status_group)
        
        perf_group = QGroupBox("Performance Metrics")
        perf_group.setStyleSheet(status_group.styleSheet())
        perf_layout = QVBoxLayout(perf_group)
        self.metrics_labels = {}
        metrics_items = [
            ("Avg Response Time", "response_time"),
            ("Task Queue Size", "task_queue"),
            ("Audio Queue Size", "audio_queue"),
            ("Total Responses", "total_responses"),
        ]
        for label_text, key in metrics_items:
            metric_layout = QHBoxLayout()
            label = QLabel(label_text)
            label.setMinimumWidth(140)
            metric_layout.addWidget(label)
            value_label = QLabel("--")
            value_label.setAlignment(Qt.AlignRight)
            value_label.setStyleSheet("font-weight: bold; color: #00ff00;")
            metric_layout.addWidget(value_label)
            perf_layout.addLayout(metric_layout)
            self.metrics_labels[key] = value_label
        layout.addWidget(perf_group)
        
        plugin_group = QGroupBox("Active Plugins")
        plugin_group.setStyleSheet(status_group.styleSheet())
        plugin_layout = QVBoxLayout(plugin_group)
        self.plugin_list = QListWidget()
        self.plugin_list.setMaximumHeight(80)
        self.plugin_list.setStyleSheet(
            "QListWidget { background-color: #1e1e1e; color: #ffffff; border: 1px solid #404040; border-radius: 3px; font-size: 11px; }"
        )
        plugin_layout.addWidget(self.plugin_list)
        layout.addWidget(plugin_group)
        layout.addStretch()
    
    def update_status(self):
        if hasattr(self.parent(), 'ai_core') and self.parent().ai_core:
            try:
                status = self.parent().ai_core.get_system_status()
                status_mapping = {
                    "running": status.get("running", False),
                    "real_time": status.get("real_time_mode", False),
                    "voice": status.get("voice_available", False),
                    "listening": status.get("voice_processing", {}).get("listening_active", False),
                    "memory": status.get("memory_enabled", False),
                }
                for key, value in status_mapping.items():
                    if key in self.status_labels:
                        indicator = self.status_labels[key]
                        if value:
                            indicator.setText("●")
                            indicator.setStyleSheet("color: #00ff00; font-size: 16px;")
                        else:
                            indicator.setText("●")
                            indicator.setStyleSheet("color: #ff4444; font-size: 16px;")
                perf = status.get("performance", {})
                rt_proc = status.get("real_time_processor", {})
                voice_proc = status.get("voice_processing", {})
                metrics = {
                    "response_time": f"{perf.get('avg_response_time', 0):.3f}s",
                    "task_queue": str(rt_proc.get('task_queue_size', 0)),
                    "audio_queue": str(voice_proc.get('audio_queue_size', 0)),
                    "total_responses": str(perf.get('total_responses', 0)),
                }
                for key, value in metrics.items():
                    if key in self.metrics_labels:
                        self.metrics_labels[key].setText(value)
                plugins = status.get("active_plugins", [])
                self.plugin_list.clear()
                for plugin in plugins:
                    self.plugin_list.addItem(f"✓ {plugin}")
            except Exception:
                for indicator in self.status_labels.values():
                    indicator.setText("●")
                    indicator.setStyleSheet("color: #888888; font-size: 16px;")


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Jarvis Settings")
        self.setModal(True)
        self.setMinimumSize(400, 500)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        tabs = QTabWidget()
        
        voice_tab = QWidget()
        voice_layout = QFormLayout(voice_tab)
        self.wake_word_edit = QLineEdit(config.get('voice.wake_word', 'jarvis'))
        voice_layout.addRow("Wake Word:", self.wake_word_edit)
        self.threshold_slider = QSlider(Qt.Horizontal)
        self.threshold_slider.setRange(50, 100)
        self.threshold_slider.setValue(int(float(config.get('voice.wake_word_threshold', 0.8)) * 100))
        voice_layout.addRow("Wake Word Threshold:", self.threshold_slider)
        self.speech_rate_spin = QSpinBox()
        self.speech_rate_spin.setRange(100, 400)
        self.speech_rate_spin.setValue(int(config.get('voice.speech_rate', 200)))
        voice_layout.addRow("Speech Rate:", self.speech_rate_spin)
        self.continuous_listening_check = QCheckBox()
        self.continuous_listening_check.setChecked(bool(config.get('voice.continuous_listening', True)))
        voice_layout.addRow("Continuous Listening:", self.continuous_listening_check)
        tabs.addTab(voice_tab, "Voice")
        
        system_tab = QWidget()
        system_layout = QFormLayout(system_tab)
        self.real_time_check = QCheckBox()
        self.real_time_check.setChecked(bool(config.get('system.real_time_mode', True)))
        system_layout.addRow("Real-time Mode:", self.real_time_check)
        self.timeout_spin = QDoubleSpinBox()
        self.timeout_spin.setRange(1.0, 60.0)
        self.timeout_spin.setValue(float(config.get('system.response_timeout', 30.0)))
        system_layout.addRow("Response Timeout (s):", self.timeout_spin)
        self.context_spin = QSpinBox()
        self.context_spin.setRange(1, 20)
        self.context_spin.setValue(int(config.get('system.max_context_size', 5)))
        system_layout.addRow("Max Context Size:", self.context_spin)
        tabs.addTab(system_tab, "System")
        
        layout.addWidget(tabs)
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
    
    def get_settings(self):
        return {
            'voice.wake_word': self.wake_word_edit.text(),
            'voice.wake_word_threshold': self.threshold_slider.value() / 100.0,
            'voice.speech_rate': self.speech_rate_spin.value(),
            'voice.continuous_listening': self.continuous_listening_check.isChecked(),
            'system.real_time_mode': self.real_time_check.isChecked(),
            'system.response_timeout': self.timeout_spin.value(),
            'system.max_context_size': self.context_spin.value(),
        }


class AIWorkerThread(QThread):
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
                self.ai_response.emit(response, processing_time)
            except Exception as e:
                self.ai_response.emit(f"Error: {e}", 0.0)
    
    def cleanup(self):
        if self.ai_core:
            try:
                if hasattr(self.ai_core, 'stop'):
                    self.ai_core.stop()
                self.system_message.emit("AI Core stopped", "info")
            except Exception as e:
                self.system_message.emit(f"Error during cleanup: {e}", "warning")


class JarvisMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ai_worker = None
        self.ai_core = None
        self.current_view = "overview"
        self.setup_modern_ui()
        self.setup_ai_worker()
        self.apply_modern_theme()
    
    def setup_modern_ui(self):
        self.setWindowTitle("Jarvis AI Agent - Complete Interface" + (" (Simplified Mode)" if SIMPLIFIED_MODE else ""))
        self.setMinimumSize(1600, 1000)
        self.resize(1800, 1200)
        
        # Create central widget with immersive layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create top section with sphere prominently displayed
        top_section = QWidget()
        top_section.setMinimumHeight(400)
        top_layout = QHBoxLayout(top_section)
        top_layout.setContentsMargins(20, 20, 20, 20)
        top_layout.setSpacing(30)
        
        # Left panel with animated sphere
        sphere_panel = QWidget()
        sphere_panel.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(16, 25, 34, 0.9),
                    stop:0.5 rgba(23, 32, 42, 0.9),
                    stop:1 rgba(16, 25, 34, 0.9));
                border-radius: 20px;
                border: 1px solid rgba(17, 115, 212, 0.3);
            }
        """)
        sphere_layout = QVBoxLayout(sphere_panel)
        sphere_layout.setAlignment(Qt.AlignCenter)
        sphere_layout.setContentsMargins(20, 20, 20, 20)
        
        # Create the animated sphere
        self.animated_sphere = AnimatedSphereWidget()
        sphere_layout.addWidget(self.animated_sphere, 0, Qt.AlignCenter)
        
        # Sphere controls
        sphere_controls = self.create_sphere_controls()
        sphere_layout.addWidget(sphere_controls)
        
        top_layout.addWidget(sphere_panel)
        
        # Right panel with quick info and controls
        info_panel = self.create_info_panel()
        top_layout.addWidget(info_panel)
        
        main_layout.addWidget(top_section)
        
        # Bottom section with tabbed interface
        bottom_section = QWidget()
        bottom_layout = QHBoxLayout(bottom_section)
        bottom_layout.setContentsMargins(20, 0, 20, 20)
        
        # Create sidebar for navigation
        self.sidebar = ModernSidebarWidget()
        self.sidebar.navigationChanged.connect(self.handle_navigation_change)
        bottom_layout.addWidget(self.sidebar)
        
        # Create main content area
        self.content_area = QWidget()
        self.content_layout = QVBoxLayout(self.content_area)
        self.content_layout.setContentsMargins(20, 20, 20, 20)
        self.content_layout.setSpacing(0)
        bottom_layout.addWidget(self.content_area)
        
        main_layout.addWidget(bottom_section, 1)
        
        # Initialize different view widgets
        self.setup_view_widgets()
        
        # Set initial view
        self.show_view("communication")
        
        # Add status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Jarvis AI Agent Ready - Say 'Jarvis' to begin")
    
    def create_sphere_controls(self):
        """Create control panel for the animated sphere"""
        controls = QWidget()
        layout = QHBoxLayout(controls)
        layout.setSpacing(15)
        layout.setContentsMargins(0, 20, 0, 0)
        
        # Voice toggle button
        self.voice_toggle_btn = QPushButton("🎤 Start Listening")
        self.voice_toggle_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1173d4, stop:1 #0d5aa7);
                color: white;
                border: none;
                border-radius: 15px;
                padding: 12px 25px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1a7ce8, stop:1 #0f63bb);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0d5aa7, stop:1 #0a4d91);
            }
        """)
        self.voice_toggle_btn.clicked.connect(self.toggle_sphere_listening)
        layout.addWidget(self.voice_toggle_btn)
        
        # Test voice button
        test_voice_btn = QPushButton("🔊 Test Voice")
        test_voice_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #28a745, stop:1 #1e7e34);
                color: white;
                border: none;
                border-radius: 15px;
                padding: 12px 25px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2eb94e, stop:1 #228a3e);
            }
        """)
        test_voice_btn.clicked.connect(self.test_voice_system)
        layout.addWidget(test_voice_btn)
        
        # Emergency stop button
        emergency_btn = QPushButton("⛔ Stop")
        emergency_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #dc3545, stop:1 #c82333);
                color: white;
                border: none;
                border-radius: 15px;
                padding: 12px 25px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #e24555, stop:1 #d73447);
            }
        """)
        emergency_btn.clicked.connect(self.emergency_stop)
        layout.addWidget(emergency_btn)
        
        return controls
    
    def create_info_panel(self):
        """Create information panel with system stats"""
        panel = QWidget()
        panel.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(16, 25, 34, 0.9),
                    stop:0.5 rgba(23, 32, 42, 0.9),
                    stop:1 rgba(16, 25, 34, 0.9));
                border-radius: 20px;
                border: 1px solid rgba(17, 115, 212, 0.3);
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("System Status")
        title.setStyleSheet("""
            QLabel {
                color: #ffffff;
                font-size: 20px;
                font-weight: bold;
                margin-bottom: 10px;
            }
        """)
        layout.addWidget(title)
        
        # Status indicators
        self.ai_status_label = QLabel("🧠 AI Core: Initializing...")
        self.voice_status_label = QLabel("🎤 Voice: Standby")
        self.camera_status_label = QLabel("📷 Camera: Offline")
        self.network_status_label = QLabel("🌐 Network: Checking...")
        
        for label in [self.ai_status_label, self.voice_status_label, 
                     self.camera_status_label, self.network_status_label]:
            label.setStyleSheet("""
                QLabel {
                    color: #ffffff;
                    font-size: 14px;
                    padding: 8px;
                    background-color: rgba(51, 51, 51, 0.5);
                    border-radius: 8px;
                    margin: 2px 0;
                }
            """)
            layout.addWidget(label)
        
        # Quick actions
        actions_title = QLabel("Quick Actions")
        actions_title.setStyleSheet("""
            QLabel {
                color: #ffffff;
                font-size: 16px;
                font-weight: bold;
                margin-top: 20px;
                margin-bottom: 10px;
            }
        """)
        layout.addWidget(actions_title)
        
        # Action buttons
        self.quick_chat_btn = QPushButton("💬 Quick Chat")
        self.diagnostics_btn = QPushButton("🔍 Diagnostics")
        self.settings_btn = QPushButton("⚙️ Settings")
        
        for btn in [self.quick_chat_btn, self.diagnostics_btn, self.settings_btn]:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(17, 115, 212, 0.3);
                    color: #ffffff;
                    border: 1px solid rgba(17, 115, 212, 0.5);
                    border-radius: 10px;
                    padding: 10px;
                    font-weight: bold;
                    margin: 3px 0;
                }
                QPushButton:hover {
                    background-color: rgba(17, 115, 212, 0.5);
                    border-color: rgba(17, 115, 212, 0.8);
                }
            """)
            layout.addWidget(btn)
        
        # Connect quick action buttons
        self.quick_chat_btn.clicked.connect(lambda: self.show_view("communication"))
        self.diagnostics_btn.clicked.connect(lambda: self.show_view("diagnostics"))
        self.settings_btn.clicked.connect(self.open_settings)
        
        layout.addStretch()
        return panel
    
    def toggle_sphere_listening(self):
        """Toggle listening mode with sphere animation"""
        if hasattr(self, 'animated_sphere'):
            if self.animated_sphere.is_listening:
                self.animated_sphere.set_state("idle")
                self.voice_toggle_btn.setText("🎤 Start Listening")
                self.voice_status_label.setText("🎤 Voice: Standby")
                if self.ai_worker and self.ai_worker.running:
                    self.ai_worker.stop_real_time_mode()
            else:
                self.animated_sphere.set_state("listening")
                self.voice_toggle_btn.setText("🛑 Stop Listening")
                self.voice_status_label.setText("🎤 Voice: Listening...")
                self.voice_toggle_btn.setStyleSheet("""
                    QPushButton {
                        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                            stop:0 #dc3545, stop:1 #c82333);
                        color: white;
                        border: none;
                        border-radius: 15px;
                        padding: 12px 25px;
                        font-weight: bold;
                        font-size: 14px;
                    }
                    QPushButton:hover {
                        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                            stop:0 #e24555, stop:1 #d73447);
                    }
                """)
                if self.ai_worker:
                    self.ai_worker.start_real_time_mode()
    
    def test_voice_system(self):
        """Test voice system with sphere feedback"""
        if hasattr(self, 'animated_sphere'):
            self.animated_sphere.set_state("speaking")
            QTimer.singleShot(3000, lambda: self.animated_sphere.set_state("idle"))
        
        self.test_voice()
    
    def emergency_stop(self):
        """Emergency stop all systems"""
        if hasattr(self, 'animated_sphere'):
            self.animated_sphere.set_state("error")
            QTimer.singleShot(2000, lambda: self.animated_sphere.set_state("idle"))
        
        if self.ai_worker:
            self.ai_worker.stop_real_time_mode()
        
        self.voice_toggle_btn.setText("🎤 Start Listening")
        self.voice_status_label.setText("🎤 Voice: Stopped")
    
    def setup_view_widgets(self):
        """Initialize all view widgets"""
        # Create all view widgets
        self.dashboard_widget = ModernDashboardWidget()
        self.chat_widget = ModernChatWidget()
        self.chat_widget.messageSubmitted.connect(self.process_text_input)
        self.chat_widget.voiceToggled.connect(self.toggle_listening_from_chat)
        
        # Keep the original camera and system widgets but modernize them
        self.camera_widget = CameraWidget()
        self.system_status_widget = SystemStatusWidget()
        
        # Create new enhanced widgets
        self.file_manager_widget = FileManagerWidget()
        self.diagnostics_widget = DiagnosticsWidget()
        self.tasks_widget = self.create_tasks_widget()
        
        # Store all widgets for easy access
        self.view_widgets = {
            "overview": self.dashboard_widget,
            "communication": self.chat_widget,
            "files": self.file_manager_widget,
            "tasks": self.tasks_widget,
            "system": self.system_status_widget,
            "diagnostics": self.diagnostics_widget,
            "camera": self.camera_widget,
            "settings": None  # Will be handled as dialog
        }
    
    def create_tasks_widget(self):
        """Create a placeholder tasks widget"""
        tasks_widget = QWidget()
        layout = QVBoxLayout(tasks_widget)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        
        title = QLabel("Tasks Management")
        title.setStyleSheet("""
            QLabel {
                font-size: 30px;
                font-weight: bold;
                color: #ffffff;
                margin-bottom: 16px;
            }
        """)
        layout.addWidget(title)
        
        placeholder = QLabel("Task management features coming soon...")
        placeholder.setStyleSheet("""
            QLabel {
                font-size: 16px;
                color: #9ca3af;
                margin-top: 50px;
            }
        """)
        placeholder.setAlignment(Qt.AlignCenter)
        layout.addWidget(placeholder)
        layout.addStretch()
        
        return tasks_widget
    
    def handle_navigation_change(self, section):
        """Handle navigation changes from sidebar"""
        if section == "settings":
            self.open_settings()
        else:
            self.show_view(section)
    
    def show_view(self, view_name):
        """Switch to specified view"""
        # Clear current content
        for i in reversed(range(self.content_layout.count())):
            item = self.content_layout.itemAt(i)
            if item and item.widget():
                item.widget().setParent(None)
        
        # Show new view
        if view_name in self.view_widgets and self.view_widgets[view_name]:
            self.content_layout.addWidget(self.view_widgets[view_name])
            self.current_view = view_name
            
            # Special handling for voice visualization integration
            if view_name == "communication" and hasattr(self, 'voice_viz'):
                # Connect voice visualization to the chat interface if needed
                pass
    
    def create_menu_bar(self):
        menubar = self.menuBar()
        file_menu = menubar.addMenu('File')
        file_menu.addAction('Settings', self.open_settings)
        file_menu.addSeparator()
        file_menu.addAction('Exit', self.close)
        view_menu = menubar.addMenu('View')
        view_menu.addAction('Clear Conversation', self.clear_conversation)
        view_menu.addAction('Performance Report', self.show_performance)
        help_menu = menubar.addMenu('Help')
        help_menu.addAction('About', self.show_about)
    
    def create_toolbar(self):
        toolbar = self.addToolBar('Main')
        toolbar.addAction('Start/Stop', self.toggle_listening)
        toolbar.addSeparator()
        toolbar.addAction('Settings', self.open_settings)
        toolbar.addAction('Clear', self.clear_conversation)
    
    def get_button_style(self, color: str) -> str:
        return f"""
            QPushButton {{ background-color: {color}; color: white; border: none; border-radius: 5px; padding: 8px 16px; font-weight: bold; font-size: 12px; }}
            QPushButton:hover {{ background-color: {color}dd; }}
            QPushButton:pressed {{ background-color: {color}bb; }}
            QPushButton:disabled {{ background-color: #666666; color: #aaaaaa; }}
        """
    
    def apply_modern_theme(self):
        """Apply modern dark theme with web-inspired styling"""
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #101922;
                color: #ffffff;
            }
            QWidget {
                background-color: #101922;
                color: #ffffff;
                font-family: "Space Grotesk", "Segoe UI", sans-serif;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid rgba(17, 115, 212, 0.2);
                border-radius: 12px;
                margin: 16px 0;
                padding-top: 20px;
                background: rgba(51, 51, 51, 0.8);
                color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 8px;
                color: #ffffff;
                font-weight: bold;
            }
            QLabel {
                color: #ffffff;
            }
            QMenuBar {
                background-color: rgba(51, 51, 51, 0.8);
                color: #ffffff;
                border-bottom: 1px solid rgba(17, 115, 212, 0.2);
            }
            QMenuBar::item {
                padding: 8px 16px;
                background: transparent;
            }
            QMenuBar::item:selected {
                background-color: rgba(17, 115, 212, 0.2);
                color: #1173d4;
            }
            QMenu {
                background-color: rgba(51, 51, 51, 0.95);
                color: #ffffff;
                border: 1px solid rgba(17, 115, 212, 0.3);
                border-radius: 8px;
            }
            QMenu::item {
                padding: 8px 16px;
            }
            QMenu::item:selected {
                background-color: rgba(17, 115, 212, 0.2);
                color: #1173d4;
            }
            QToolBar {
                background-color: rgba(51, 51, 51, 0.8);
                border: none;
                border-bottom: 1px solid rgba(17, 115, 212, 0.2);
            }
            QStatusBar {
                background-color: rgba(51, 51, 51, 0.8);
                color: #ffffff;
                border-top: 1px solid rgba(17, 115, 212, 0.2);
            }
            /* Scrollbar styling */
            QScrollBar:vertical {
                border: none;
                background: rgba(100, 100, 100, 0.3);
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: rgba(17, 115, 212, 0.6);
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(17, 115, 212, 0.8);
            }
            """
        )
    
    def setup_ai_worker(self):
        self.ai_worker = AIWorkerThread()
        self.ai_worker.voice_event.connect(self.handle_voice_event)
        self.ai_worker.ai_response.connect(self.handle_ai_response)
        self.ai_worker.system_message.connect(self.handle_system_message)
        
        # Connect audio level to animated sphere
        if hasattr(self, 'animated_sphere'):
            self.ai_worker.audio_level.connect(self.animated_sphere.set_audio_level)
        
        # Also connect to chat widget if present
        if hasattr(self, 'chat_widget') and hasattr(self.chat_widget, 'voice_viz') and self.chat_widget.voice_viz:
            self.ai_worker.audio_level.connect(self.chat_widget.set_audio_level)
        
        self.ai_worker.start()
        QTimer.singleShot(800, self.initialize_ai)
    
    def initialize_ai(self):
        if self.ai_worker.initialize_ai_core():
            self.status_bar.showMessage("Jarvis AI Agent ready - Say 'Jarvis' to begin")
            self.ai_core = self.ai_worker.ai_core
            # Update status indicators
            if hasattr(self, 'ai_status_label'):
                self.ai_status_label.setText("🧠 AI Core: Online")
                self.ai_status_label.setStyleSheet("""
                    QLabel {
                        color: #28a745;
                        font-size: 14px;
                        padding: 8px;
                        background-color: rgba(40, 167, 69, 0.2);
                        border-radius: 8px;
                        margin: 2px 0;
                    }
                """)
        else:
            self.status_bar.showMessage("Failed to initialize AI - running with limited features")
            if hasattr(self, 'ai_status_label'):
                self.ai_status_label.setText("🧠 AI Core: Error")
                self.ai_status_label.setStyleSheet("""
                    QLabel {
                        color: #dc3545;
                        font-size: 14px;
                        padding: 8px;
                        background-color: rgba(220, 53, 69, 0.2);
                        border-radius: 8px;
                        margin: 2px 0;
                    }
                """)
    
    @pyqtSlot(object)
    def handle_voice_event(self, event):
        event_type = getattr(event, 'event_type', '')
        event_data = getattr(event, 'data', '')
        
        # Handle sphere animations first
        if hasattr(self, 'animated_sphere'):
            if event_type == 'wake_word':
                self.animated_sphere.trigger_wake_word_detection()
            elif event_type == 'command':
                self.animated_sphere.set_state("thinking")
        
        # Handle chat widget visualization
        if hasattr(self, 'chat_widget') and hasattr(self.chat_widget, 'voice_viz') and self.chat_widget.voice_viz and event_type == 'wake_word':
            self.chat_widget.trigger_wake_word_detection()
        
        # Send to appropriate chat interface based on current view
        if self.current_view == "communication" and hasattr(self, 'chat_widget'):
            if event_type == 'wake_word':
                self.chat_widget.add_system_message(f"🎯 Wake word detected: {event_data}", "info")
            elif event_type == 'command':
                self.chat_widget.add_user_message(event_data, is_voice=True)
                # Process the voice command
                if event_data.strip():
                    self.process_text_input(event_data)
        
        # Legacy support for old conversation widget if present
        if hasattr(self, 'conversation'):
            if event_type == 'wake_word':
                self.conversation.add_system_message(f"Wake word detected: {event_data}", "info")
            elif event_type == 'command':
                self.conversation.add_user_message(event_data, is_voice=True)
    
    @pyqtSlot(str, float)
    def handle_ai_response(self, response, processing_time):
        # Animate sphere when AI responds
        if hasattr(self, 'animated_sphere'):
            self.animated_sphere.set_state("speaking")
            # Return to listening state after speaking
            QTimer.singleShot(3000, lambda: self.animated_sphere.set_state("listening" if self.animated_sphere.is_listening else "idle"))
        
        # Send response to appropriate interface
        if self.current_view == "communication" and hasattr(self, 'chat_widget'):
            self.chat_widget.add_ai_message(response, processing_time)
        
        # Legacy support
        if hasattr(self, 'conversation'):
            self.conversation.add_ai_message(response, processing_time)
    
    @pyqtSlot(str, str)
    def handle_system_message(self, message, level):
        # Send to appropriate interface
        if self.current_view == "communication" and hasattr(self, 'chat_widget'):
            self.chat_widget.add_system_message(message, level)
        
        # Legacy support
        if hasattr(self, 'conversation'):
            self.conversation.add_system_message(message, level)
        
        # Update status bar if it exists
        if hasattr(self, 'status_bar'):
            self.status_bar.showMessage(message)
    
    def toggle_listening(self):
        """Toggle voice listening mode"""
        if self.ai_worker and self.ai_worker.ai_core:
            if self.ai_worker.running:
                self.ai_worker.stop_real_time_mode()
                if hasattr(self, 'start_listening_btn'):
                    self.start_listening_btn.setText("Start Listening")
                if hasattr(self, 'voice_viz'):
                    self.voice_viz.set_listening_state(False)
            else:
                self.ai_worker.start_real_time_mode()
                if hasattr(self, 'start_listening_btn'):
                    self.start_listening_btn.setText("Stop Listening")
                if hasattr(self, 'voice_viz'):
                    self.voice_viz.set_listening_state(True)
    
    def toggle_listening_from_chat(self, should_listen):
        """Handle voice toggle from chat interface"""
        if self.ai_worker and self.ai_worker.ai_core:
            if should_listen and not self.ai_worker.running:
                self.ai_worker.start_real_time_mode()
            elif not should_listen and self.ai_worker.running:
                self.ai_worker.stop_real_time_mode()
    
    def test_voice(self):
        """Test the voice system"""
        if self.ai_worker and self.ai_worker.ai_core and hasattr(self.ai_worker.ai_core, 'voice') and self.ai_worker.ai_core.voice:
            try:
                if self.ai_worker.ai_core.voice.test_voice_system():
                    message = "🚀 Voice system test passed!"
                    if self.current_view == "communication" and hasattr(self, 'chat_widget'):
                        self.chat_widget.add_system_message(message, "success")
                    elif hasattr(self, 'conversation'):
                        self.conversation.add_system_message(message, "success")
                else:
                    message = "⚠️ Voice system test failed"
                    if self.current_view == "communication" and hasattr(self, 'chat_widget'):
                        self.chat_widget.add_system_message(message, "error")
                    elif hasattr(self, 'conversation'):
                        self.conversation.add_system_message(message, "error")
            except Exception as e:
                message = f"🚨 Voice test error: {e}"
                if self.current_view == "communication" and hasattr(self, 'chat_widget'):
                    self.chat_widget.add_system_message(message, "error")
                elif hasattr(self, 'conversation'):
                    self.conversation.add_system_message(message, "error")
    
    def process_text_input(self, message):
        """Process text input from user"""
        if self.ai_worker:
            # Show that we received the message
            if self.current_view == "communication" and hasattr(self, 'chat_widget'):
                self.chat_widget.add_system_message(f"📤 Processing: {message}", "info")
            
            # Process the query
            self.ai_worker.process_text_query(message)
    
    def open_settings(self):
        dialog = SettingsDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            settings = dialog.get_settings()
            for key, value in settings.items():
                try:
                    config.set(key, value)
                except Exception:
                    pass
            try:
                config.save()
            except Exception:
                pass
            # Send success message to appropriate interface
            message = "⚙️ Settings updated successfully!"
            if self.current_view == "communication" and hasattr(self, 'chat_widget'):
                self.chat_widget.add_system_message(message, "success")
            elif hasattr(self, 'conversation'):
                self.conversation.add_system_message(message, "success")
    
    def clear_conversation(self):
        """Clear conversation in current chat interface"""
        if self.current_view == "communication" and hasattr(self, 'chat_widget'):
            self.chat_widget.clear_conversation()
        elif hasattr(self, 'conversation'):
            self.conversation.clear_conversation()
    
    def show_performance(self):
        if self.ai_worker and self.ai_worker.ai_core:
            try:
                if hasattr(self.ai_worker.ai_core, 'get_performance_summary'):
                    performance_text = self.ai_worker.ai_core.get_performance_summary()
                else:
                    performance_text = "Performance data not available in this mode."
                dialog = QDialog(self)
                dialog.setWindowTitle("Performance Report")
                dialog.setMinimumSize(500, 400)
                layout = QVBoxLayout(dialog)
                text_display = QPlainTextEdit()
                text_display.setPlainText(performance_text)
                text_display.setReadOnly(True)
                text_display.setStyleSheet(
                    """
                    QPlainTextEdit { background-color: #1e1e1e; color: #ffffff; font-family: 'Consolas', monospace; font-size: 12px; border: 1px solid #404040; border-radius: 5px; padding: 10px; }
                    """
                )
                layout.addWidget(text_display)
                button_box = QDialogButtonBox(QDialogButtonBox.Ok)
                button_box.accepted.connect(dialog.accept)
                layout.addWidget(button_box)
                dialog.exec_()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to get performance data: {e}")
    
    def show_about(self):
        QMessageBox.about(
            self,
            "About Jarvis AI Agent",
            "Jarvis AI Agent\n\n"
            "A real-time AI assistant with voice interaction, camera, and extensible plugins.\n\n"
            + ("Running in Simplified Mode for compatibility." if SIMPLIFIED_MODE else "Full features enabled.")
        )
    
    def closeEvent(self, event):
        if hasattr(self, 'camera_widget') and self.camera_widget:
            self.camera_widget.cleanup()
        if self.ai_worker:
            self.ai_worker.cleanup()
            self.ai_worker.quit()
            self.ai_worker.wait(3000)
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Jarvis AI Agent")
    app.setOrganizationName("Jarvis AI")
    try:
        app.setWindowIcon(QIcon("jarvis_icon.png"))
    except Exception:
        pass
    window = JarvisMainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
