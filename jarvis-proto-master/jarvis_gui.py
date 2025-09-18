#!/usr/bin/env python3
"""
Jarvis AI Agent - Modern GUI Interface
A professional PyQt5 interface for the real-time AI assistant
"""
import sys
import os
import json
import time
import threading
from typing import Optional, Dict, Any
from datetime import datetime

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
    QDialogButtonBox, QFormLayout, QPlainTextEdit
)
from PyQt5.QtCore import (
    Qt, QTimer, QThread, pyqtSignal, pyqtSlot, QMutex, QSize
)
from PyQt5.QtGui import (
    QIcon, QFont, QPixmap, QPainter, QPen, QBrush, QColor,
    QLinearGradient, QPalette
)

# Import Jarvis components
try:
    from src.core import AICore, VoiceEvent, ProcessingTask
    from src.voice_controller import VoiceController
    from config.config import config
except ImportError as e:
    print(f"Error importing Jarvis modules: {e}")
    sys.exit(1)


class VoiceVisualizationWidget(QWidget):
    """Widget for visualizing voice input levels and wake word detection"""
    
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
        """Set current audio input level (0.0 to 1.0)"""
        self.audio_level = max(0.0, min(1.0, level))
        self.update()
    
    def set_listening_state(self, listening: bool):
        """Set listening state"""
        if listening != self.is_listening:
            self.is_listening = listening
            self.update()
    
    def trigger_wake_word_detection(self):
        """Trigger wake word detection animation"""
        self.wake_word_detected = True
        self.detection_fade = 1.0
        self.update()
    
    def update_animation(self):
        """Update animation states"""
        if self.wake_word_detected:
            self.detection_fade -= 0.05
            if self.detection_fade <= 0:
                self.wake_word_detected = False
                self.detection_fade = 0.0
            self.update()
    
    def paintEvent(self, event):
        """Custom paint event for voice visualization"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        center_x = rect.width() // 2
        center_y = rect.height() // 2
        
        # Background
        painter.fillRect(rect, QColor(20, 25, 30))
        
        # Draw audio level visualization
        if self.is_listening:
            # Draw concentric circles for audio level
            max_radius = min(center_x, center_y) - 10
            
            for i in range(3):
                radius = (max_radius * (i + 1) / 3) * self.audio_level
                alpha = 255 - (i * 80)
                
                if radius > 0:
                    painter.setPen(QPen(QColor(0, 150, 255, alpha), 2))
                    painter.setBrush(QBrush(QColor(0, 150, 255, alpha // 4)))
                    painter.drawEllipse(center_x - radius, center_y - radius, 
                                      radius * 2, radius * 2)
        
        # Wake word detection flash
        if self.wake_word_detected and self.detection_fade > 0:
            alpha = int(255 * self.detection_fade)
            painter.setBrush(QBrush(QColor(0, 255, 100, alpha // 2)))
            painter.setPen(QPen(QColor(0, 255, 100, alpha), 3))
            flash_radius = max_radius * 0.8
            painter.drawEllipse(center_x - flash_radius, center_y - flash_radius,
                              flash_radius * 2, flash_radius * 2)
        
        # Central microphone icon
        mic_radius = 15
        painter.setPen(QPen(QColor(200, 200, 200), 2))
        painter.setBrush(QBrush(QColor(100, 100, 100) if self.is_listening 
                               else QColor(60, 60, 60)))
        painter.drawEllipse(center_x - mic_radius, center_y - mic_radius,
                           mic_radius * 2, mic_radius * 2)
        
        # Status text
        status_text = "LISTENING" if self.is_listening else "IDLE"
        painter.setPen(QColor(255, 255, 255))
        painter.setFont(QFont("Arial", 10, QFont.Bold))
        text_rect = painter.fontMetrics().boundingRect(status_text)
        painter.drawText(center_x - text_rect.width() // 2, 
                        rect.height() - 10, status_text)


class ConversationWidget(QWidget):
    """Widget for displaying conversation history"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the conversation interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # Conversation display
        self.conversation_display = QTextEdit()
        self.conversation_display.setReadOnly(True)
        self.conversation_display.setMinimumHeight(400)
        self.conversation_display.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #404040;
                border-radius: 5px;
                font-family: 'Consolas', monospace;
                font-size: 12px;
                padding: 10px;
            }
        """)
        layout.addWidget(self.conversation_display)
        
        # Input area
        input_layout = QHBoxLayout()
        
        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("Type your message here or use voice...")
        self.text_input.setStyleSheet("""
            QLineEdit {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 1px solid #404040;
                border-radius: 5px;
                padding: 8px;
                font-size: 12px;
            }
        """)
        self.text_input.returnPressed.connect(self.send_text_message)
        input_layout.addWidget(self.text_input)
        
        self.send_button = QPushButton("Send")
        self.send_button.setStyleSheet("""
            QPushButton {
                background-color: #0078d4;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #106ebe;
            }
            QPushButton:pressed {
                background-color: #005a9e;
            }
        """)
        self.send_button.clicked.connect(self.send_text_message)
        input_layout.addWidget(self.send_button)
        
        layout.addLayout(input_layout)
    
    def add_user_message(self, message: str, is_voice: bool = False):
        """Add a user message to the conversation"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        prefix = "🎤" if is_voice else "💬"
        
        html = f"""
        <div style="margin: 10px 0; padding: 8px; background-color: #2d5aa0; 
                    border-radius: 8px; text-align: right;">
            <div style="font-size: 10px; color: #cccccc; margin-bottom: 4px;">
                {prefix} You - {timestamp}
            </div>
            <div style="color: white;">{message}</div>
        </div>
        """
        self.conversation_display.append(html)
    
    def add_ai_message(self, message: str, processing_time: float = None):
        """Add an AI response to the conversation"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        time_info = f" ({processing_time:.2f}s)" if processing_time else ""
        
        html = f"""
        <div style="margin: 10px 0; padding: 8px; background-color: #0d7377; 
                    border-radius: 8px; text-align: left;">
            <div style="font-size: 10px; color: #cccccc; margin-bottom: 4px;">
                🤖 Jarvis - {timestamp}{time_info}
            </div>
            <div style="color: white;">{message}</div>
        </div>
        """
        self.conversation_display.append(html)
    
    def add_system_message(self, message: str, level: str = "info"):
        """Add a system message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        colors = {
            "info": "#404040",
            "warning": "#8a5c00",
            "error": "#8a0000",
            "success": "#0d7377"
        }
        
        html = f"""
        <div style="margin: 5px 0; padding: 6px; background-color: {colors.get(level, '#404040')}; 
                    border-radius: 6px; text-align: center;">
            <div style="font-size: 10px; color: #cccccc;">
                ℹ️ System - {timestamp}
            </div>
            <div style="color: white; font-size: 11px;">{message}</div>
        </div>
        """
        self.conversation_display.append(html)
    
    def send_text_message(self):
        """Handle text message sending"""
        message = self.text_input.text().strip()
        if message:
            self.add_user_message(message, is_voice=False)
            self.text_input.clear()
            # Emit signal to parent to process the message
            if hasattr(self.parent(), 'process_text_input'):
                self.parent().process_text_input(message)
    
    def clear_conversation(self):
        """Clear the conversation history"""
        self.conversation_display.clear()
        self.add_system_message("Conversation cleared", "info")


class SystemStatusWidget(QWidget):
    """Widget for displaying real-time system status"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
        # Update timer
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_status)
        self.update_timer.start(1000)  # Update every second
    
    def setup_ui(self):
        """Setup the status display interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # System status group
        status_group = QGroupBox("System Status")
        status_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #404040;
                border-radius: 5px;
                margin: 5px 0;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        status_layout = QVBoxLayout(status_group)
        
        # Status indicators
        self.status_labels = {}
        status_items = [
            ("System Running", "running"),
            ("Real-time Mode", "real_time"),
            ("Voice Available", "voice"),
            ("Continuous Listening", "listening"),
            ("Memory Enabled", "memory")
        ]
        
        for label_text, key in status_items:
            indicator_layout = QHBoxLayout()
            
            label = QLabel(label_text)
            label.setMinimumWidth(140)
            indicator_layout.addWidget(label)
            
            status_indicator = QLabel("●")
            status_indicator.setAlignment(Qt.AlignCenter)
            status_indicator.setMinimumWidth(20)
            indicator_layout.addWidget(status_indicator)
            
            indicator_layout.addStretch()
            status_layout.addLayout(indicator_layout)
            
            self.status_labels[key] = status_indicator
        
        layout.addWidget(status_group)
        
        # Performance metrics group
        perf_group = QGroupBox("Performance Metrics")
        perf_group.setStyleSheet(status_group.styleSheet())
        perf_layout = QVBoxLayout(perf_group)
        
        # Metrics labels
        self.metrics_labels = {}
        metrics_items = [
            ("Avg Response Time", "response_time"),
            ("Task Queue Size", "task_queue"),
            ("Audio Queue Size", "audio_queue"),
            ("Total Responses", "total_responses")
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
        
        # Plugin status group
        plugin_group = QGroupBox("Active Plugins")
        plugin_group.setStyleSheet(status_group.styleSheet())
        plugin_layout = QVBoxLayout(plugin_group)
        
        self.plugin_list = QListWidget()
        self.plugin_list.setMaximumHeight(80)
        self.plugin_list.setStyleSheet("""
            QListWidget {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #404040;
                border-radius: 3px;
                font-size: 11px;
            }
        """)
        plugin_layout.addWidget(self.plugin_list)
        
        layout.addWidget(plugin_group)
        
        layout.addStretch()
    
    def update_status(self):
        """Update status indicators with current system state"""
        if hasattr(self.parent(), 'ai_core') and self.parent().ai_core:
            try:
                status = self.parent().ai_core.get_system_status()
                
                # Update status indicators
                status_mapping = {
                    "running": status.get("running", False),
                    "real_time": status.get("real_time_mode", False),
                    "voice": status.get("voice_available", False),
                    "listening": status.get("voice_processing", {}).get("listening_active", False),
                    "memory": status.get("memory_enabled", False)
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
                
                # Update performance metrics
                perf = status.get("performance", {})
                rt_proc = status.get("real_time_processor", {})
                voice_proc = status.get("voice_processing", {})
                
                metrics = {
                    "response_time": f"{perf.get('avg_response_time', 0):.3f}s",
                    "task_queue": str(rt_proc.get('task_queue_size', 0)),
                    "audio_queue": str(voice_proc.get('audio_queue_size', 0)),
                    "total_responses": str(perf.get('total_responses', 0))
                }
                
                for key, value in metrics.items():
                    if key in self.metrics_labels:
                        self.metrics_labels[key].setText(value)
                
                # Update plugin list
                plugins = status.get("active_plugins", [])
                self.plugin_list.clear()
                for plugin in plugins:
                    self.plugin_list.addItem(f"✓ {plugin}")
                
            except Exception as e:
                # Handle errors gracefully
                for indicator in self.status_labels.values():
                    indicator.setText("●")
                    indicator.setStyleSheet("color: #888888; font-size: 16px;")


class SettingsDialog(QDialog):
    """Dialog for configuring Jarvis settings"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Jarvis Settings")
        self.setModal(True)
        self.setMinimumSize(400, 500)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the settings dialog interface"""
        layout = QVBoxLayout(self)
        
        # Create tab widget
        tabs = QTabWidget()
        
        # Voice settings tab
        voice_tab = QWidget()
        voice_layout = QFormLayout(voice_tab)
        
        # Wake word settings
        self.wake_word_edit = QLineEdit(config.get('voice.wake_word', 'jarvis'))
        voice_layout.addRow("Wake Word:", self.wake_word_edit)
        
        # Threshold settings
        self.threshold_slider = QSlider(Qt.Horizontal)
        self.threshold_slider.setRange(50, 100)
        self.threshold_slider.setValue(int(config.get('voice.wake_word_threshold', 0.8) * 100))
        voice_layout.addRow("Wake Word Threshold:", self.threshold_slider)
        
        # Speech rate
        self.speech_rate_spin = QSpinBox()
        self.speech_rate_spin.setRange(100, 400)
        self.speech_rate_spin.setValue(config.get('voice.speech_rate', 200))
        voice_layout.addRow("Speech Rate:", self.speech_rate_spin)
        
        # Continuous listening
        self.continuous_listening_check = QCheckBox()
        self.continuous_listening_check.setChecked(config.get('voice.continuous_listening', True))
        voice_layout.addRow("Continuous Listening:", self.continuous_listening_check)
        
        tabs.addTab(voice_tab, "Voice")
        
        # System settings tab
        system_tab = QWidget()
        system_layout = QFormLayout(system_tab)
        
        # Real-time mode
        self.real_time_check = QCheckBox()
        self.real_time_check.setChecked(config.get('system.real_time_mode', True))
        system_layout.addRow("Real-time Mode:", self.real_time_check)
        
        # Response timeout
        self.timeout_spin = QDoubleSpinBox()
        self.timeout_spin.setRange(1.0, 60.0)
        self.timeout_spin.setValue(config.get('system.response_timeout', 30.0))
        system_layout.addRow("Response Timeout (s):", self.timeout_spin)
        
        # Max context size
        self.context_spin = QSpinBox()
        self.context_spin.setRange(1, 20)
        self.context_spin.setValue(config.get('system.max_context_size', 5))
        system_layout.addRow("Max Context Size:", self.context_spin)
        
        tabs.addTab(system_tab, "System")
        
        layout.addWidget(tabs)
        
        # Button box
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
    
    def get_settings(self):
        """Get the current settings from the dialog"""
        return {
            'voice.wake_word': self.wake_word_edit.text(),
            'voice.wake_word_threshold': self.threshold_slider.value() / 100.0,
            'voice.speech_rate': self.speech_rate_spin.value(),
            'voice.continuous_listening': self.continuous_listening_check.isChecked(),
            'system.real_time_mode': self.real_time_check.isChecked(),
            'system.response_timeout': self.timeout_spin.value(),
            'system.max_context_size': self.context_spin.value()
        }


class AIWorkerThread(QThread):
    """Worker thread for AI processing to keep UI responsive"""
    
    # Signals
    voice_event = pyqtSignal(object)  # VoiceEvent
    ai_response = pyqtSignal(str, float)  # response, processing_time
    system_message = pyqtSignal(str, str)  # message, level
    audio_level = pyqtSignal(float)  # audio level
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ai_core = None
        self.mutex = QMutex()
        self.running = False
    
    def initialize_ai_core(self):
        """Initialize the AI core in the worker thread"""
        try:
            self.ai_core = AICore()
            self.ai_core.voice.event_callback = self.handle_voice_event
            self.system_message.emit("AI Core initialized successfully", "success")
            return True
        except Exception as e:
            self.system_message.emit(f"Failed to initialize AI Core: {e}", "error")
            return False
    
    def handle_voice_event(self, event):
        """Handle voice events from the AI core"""
        self.voice_event.emit(event)
    
    def start_real_time_mode(self):
        """Start real-time processing mode"""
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
        """Stop real-time processing mode"""
        if self.ai_core:
            try:
                self.ai_core.stop_real_time_mode()
                self.system_message.emit("Real-time mode stopped", "info")
                self.running = False
            except Exception as e:
                self.system_message.emit(f"Error stopping real-time mode: {e}", "error")
    
    def process_text_query(self, query: str):
        """Process a text query"""
        if self.ai_core:
            try:
                start_time = time.time()
                response = self.ai_core.process_query(query, async_mode=False)
                processing_time = time.time() - start_time
                self.ai_response.emit(response, processing_time)
            except Exception as e:
                self.ai_response.emit(f"Error: {e}", 0.0)
    
    def cleanup(self):
        """Cleanup AI core resources"""
        if self.ai_core:
            try:
                self.ai_core.stop()
                self.system_message.emit("AI Core stopped", "info")
            except Exception as e:
                self.system_message.emit(f"Error during cleanup: {e}", "warning")


class JarvisMainWindow(QMainWindow):
    """Main window for the Jarvis AI Agent GUI"""
    
    def __init__(self):
        super().__init__()
        self.ai_worker = None
        self.setup_ui()
        self.setup_ai_worker()
        self.apply_dark_theme()
    
    def setup_ui(self):
        """Setup the main user interface"""
        self.setWindowTitle("Jarvis AI Agent - Real-time Assistant")
        self.setMinimumSize(1200, 800)
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create toolbar
        self.create_toolbar()
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)
        
        # Create main splitter
        main_splitter = QSplitter(Qt.Horizontal)
        
        # Left panel (conversation and voice)
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        # Voice visualization
        voice_group = QGroupBox("Voice Control")
        voice_layout = QVBoxLayout(voice_group)
        
        self.voice_viz = VoiceVisualizationWidget()
        voice_layout.addWidget(self.voice_viz)
        
        # Voice control buttons
        voice_buttons_layout = QHBoxLayout()
        
        self.start_listening_btn = QPushButton("Start Listening")
        self.start_listening_btn.clicked.connect(self.toggle_listening)
        self.start_listening_btn.setStyleSheet(self.get_button_style("#0078d4"))
        voice_buttons_layout.addWidget(self.start_listening_btn)
        
        self.test_voice_btn = QPushButton("Test Voice")
        self.test_voice_btn.clicked.connect(self.test_voice)
        self.test_voice_btn.setStyleSheet(self.get_button_style("#7c4dff"))
        voice_buttons_layout.addWidget(self.test_voice_btn)
        
        voice_layout.addLayout(voice_buttons_layout)
        left_layout.addWidget(voice_group)
        
        # Conversation interface
        self.conversation = ConversationWidget()
        left_layout.addWidget(self.conversation, 1)
        
        left_panel.setMinimumWidth(600)
        main_splitter.addWidget(left_panel)
        
        # Right panel (status and controls)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        # System status
        self.status_widget = SystemStatusWidget()
        right_layout.addWidget(self.status_widget)
        
        # Control buttons
        control_group = QGroupBox("System Control")
        control_layout = QVBoxLayout(control_group)
        
        self.settings_btn = QPushButton("Settings")
        self.settings_btn.clicked.connect(self.open_settings)
        self.settings_btn.setStyleSheet(self.get_button_style("#6c757d"))
        control_layout.addWidget(self.settings_btn)
        
        self.clear_btn = QPushButton("Clear Conversation")
        self.clear_btn.clicked.connect(self.clear_conversation)
        self.clear_btn.setStyleSheet(self.get_button_style("#dc3545"))
        control_layout.addWidget(self.clear_btn)
        
        self.performance_btn = QPushButton("Performance Report")
        self.performance_btn.clicked.connect(self.show_performance)
        self.performance_btn.setStyleSheet(self.get_button_style("#28a745"))
        control_layout.addWidget(self.performance_btn)
        
        right_layout.addWidget(control_group)
        right_layout.addStretch()
        
        right_panel.setMinimumWidth(300)
        right_panel.setMaximumWidth(400)
        main_splitter.addWidget(right_panel)
        
        main_layout.addWidget(main_splitter)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Initializing Jarvis AI Agent...")
    
    def create_menu_bar(self):
        """Create the menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu('File')
        file_menu.addAction('Settings', self.open_settings)
        file_menu.addSeparator()
        file_menu.addAction('Exit', self.close)
        
        # View menu
        view_menu = menubar.addMenu('View')
        view_menu.addAction('Clear Conversation', self.clear_conversation)
        view_menu.addAction('Performance Report', self.show_performance)
        
        # Help menu
        help_menu = menubar.addMenu('Help')
        help_menu.addAction('About', self.show_about)
    
    def create_toolbar(self):
        """Create the toolbar"""
        toolbar = self.addToolBar('Main')
        toolbar.addAction('Start/Stop', self.toggle_listening)
        toolbar.addSeparator()
        toolbar.addAction('Settings', self.open_settings)
        toolbar.addAction('Clear', self.clear_conversation)
    
    def get_button_style(self, color: str) -> str:
        """Get button style with specified color"""
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background-color: {color}dd;
            }}
            QPushButton:pressed {{
                background-color: {color}bb;
            }}
            QPushButton:disabled {{
                background-color: #666666;
                color: #aaaaaa;
            }}
        """
    
    def apply_dark_theme(self):
        """Apply dark theme to the application"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QWidget {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #404040;
                border-radius: 5px;
                margin: 5px 0;
                padding-top: 10px;
                background-color: #333333;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
            }
            QMenuBar {
                background-color: #404040;
                color: #ffffff;
            }
            QMenuBar::item:selected {
                background-color: #0078d4;
            }
            QMenu {
                background-color: #404040;
                color: #ffffff;
                border: 1px solid #555555;
            }
            QMenu::item:selected {
                background-color: #0078d4;
            }
            QToolBar {
                background-color: #404040;
                border: none;
            }
            QStatusBar {
                background-color: #404040;
                color: #ffffff;
            }
        """)
    
    def setup_ai_worker(self):
        """Setup the AI worker thread"""
        self.ai_worker = AIWorkerThread()
        
        # Connect signals
        self.ai_worker.voice_event.connect(self.handle_voice_event)
        self.ai_worker.ai_response.connect(self.handle_ai_response)
        self.ai_worker.system_message.connect(self.handle_system_message)
        self.ai_worker.audio_level.connect(self.voice_viz.set_audio_level)
        
        # Start worker thread
        self.ai_worker.start()
        
        # Initialize AI core in worker thread
        QTimer.singleShot(1000, self.initialize_ai)  # Delay to let UI settle
    
    def initialize_ai(self):
        """Initialize the AI system"""
        if self.ai_worker.initialize_ai_core():
            self.status_bar.showMessage("Jarvis AI Agent ready")
            self.ai_core = self.ai_worker.ai_core  # Store reference for status widget
        else:
            self.status_bar.showMessage("Failed to initialize AI - check console for errors")
    
    @pyqtSlot(object)
    def handle_voice_event(self, event):
        """Handle voice events from the AI worker"""
        if event.event_type == 'wake_word':
            self.voice_viz.trigger_wake_word_detection()
            self.conversation.add_system_message(f"Wake word detected: {event.data}", "info")
        elif event.event_type == 'command':
            self.conversation.add_user_message(event.data, is_voice=True)
    
    @pyqtSlot(str, float)
    def handle_ai_response(self, response, processing_time):
        """Handle AI responses"""
        self.conversation.add_ai_message(response, processing_time)
    
    @pyqtSlot(str, str)
    def handle_system_message(self, message, level):
        """Handle system messages"""
        self.conversation.add_system_message(message, level)
        self.status_bar.showMessage(message)
    
    def toggle_listening(self):
        """Toggle real-time listening mode"""
        if self.ai_worker and self.ai_worker.ai_core:
            if self.ai_worker.running:
                self.ai_worker.stop_real_time_mode()
                self.start_listening_btn.setText("Start Listening")
                self.voice_viz.set_listening_state(False)
            else:
                self.ai_worker.start_real_time_mode()
                self.start_listening_btn.setText("Stop Listening")
                self.voice_viz.set_listening_state(True)
    
    def test_voice(self):
        """Test the voice system"""
        if self.ai_worker and self.ai_worker.ai_core:
            try:
                if self.ai_worker.ai_core.voice.test_voice_system():
                    self.conversation.add_system_message("Voice system test passed", "success")
                else:
                    self.conversation.add_system_message("Voice system test failed", "error")
            except Exception as e:
                self.conversation.add_system_message(f"Voice test error: {e}", "error")
    
    def process_text_input(self, message):
        """Process text input from conversation widget"""
        if self.ai_worker:
            self.ai_worker.process_text_query(message)
    
    def open_settings(self):
        """Open the settings dialog"""
        dialog = SettingsDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            settings = dialog.get_settings()
            # Apply settings
            for key, value in settings.items():
                config.set(key, value)
            config.save()
            self.conversation.add_system_message("Settings updated", "success")
    
    def clear_conversation(self):
        """Clear the conversation history"""
        self.conversation.clear_conversation()
    
    def show_performance(self):
        """Show performance metrics dialog"""
        if self.ai_worker and self.ai_worker.ai_core:
            try:
                performance_text = self.ai_worker.ai_core.get_performance_summary()
                
                dialog = QDialog(self)
                dialog.setWindowTitle("Performance Report")
                dialog.setMinimumSize(500, 400)
                
                layout = QVBoxLayout(dialog)
                
                text_display = QPlainTextEdit()
                text_display.setPlainText(performance_text)
                text_display.setReadOnly(True)
                text_display.setStyleSheet("""
                    QPlainTextEdit {
                        background-color: #1e1e1e;
                        color: #ffffff;
                        font-family: 'Consolas', monospace;
                        font-size: 12px;
                        border: 1px solid #404040;
                        border-radius: 5px;
                        padding: 10px;
                    }
                """)
                layout.addWidget(text_display)
                
                button_box = QDialogButtonBox(QDialogButtonBox.Ok)
                button_box.accepted.connect(dialog.accept)
                layout.addWidget(button_box)
                
                dialog.exec_()
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to get performance data: {e}")
    
    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(self, "About Jarvis AI Agent", 
                         "Jarvis AI Agent v2.0\n\n"
                         "A real-time AI assistant with voice interaction,\n"
                         "web search, and extensible plugin system.\n\n"
                         "Features:\n"
                         "• Continuous voice listening\n"
                         "• Real-time processing\n"
                         "• Plugin architecture\n"
                         "• Modern GUI interface")
    
    def closeEvent(self, event):
        """Handle application close event"""
        if self.ai_worker:
            self.ai_worker.cleanup()
            self.ai_worker.quit()
            self.ai_worker.wait(3000)  # Wait up to 3 seconds for thread to finish
        event.accept()


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("Jarvis AI Agent")
    app.setOrganizationName("Jarvis AI")
    
    # Set application icon if available
    try:
        app.setWindowIcon(QIcon("jarvis_icon.png"))
    except:
        pass
    
    # Create and show main window
    window = JarvisMainWindow()
    window.show()
    
    # Start event loop
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()