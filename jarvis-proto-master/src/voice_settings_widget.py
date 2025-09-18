#!/usr/bin/env python3
"""
Voice Settings Widget for Jarvis AI
Provides GUI controls for voice customization
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, 
    QGroupBox, QSlider, QLabel, QComboBox, QPushButton,
    QSpinBox, QCheckBox, QTabWidget, QTextEdit, QLineEdit
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont

try:
    from src.warning_suppressor import suppress_all_warnings
    suppress_all_warnings()
except ImportError:
    pass


class VoiceSettingsWidget(QWidget):
    """Advanced voice settings widget for Jarvis customization"""
    
    # Signals for voice parameter changes
    voice_settings_changed = pyqtSignal(dict)
    test_voice_requested = pyqtSignal(str)
    
    def __init__(self, voice_manager=None, parent=None):
        super().__init__(parent)
        self.voice_manager = voice_manager
        self.current_settings = {
            'rate': 185,
            'volume': 0.95,
            'voice_index': 0,
            'engine': 'pyttsx3',
            'accent': 'default',
            'pitch': 0,
            'jarvis_mode': True
        }
        
        self.setup_ui()
        self.connect_signals()
        
    def setup_ui(self):
        """Set up the voice settings interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)
        
        # Create tab widget for different settings categories
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet(self.get_tab_style())
        
        # Voice Settings Tab
        self.voice_tab = self.create_voice_settings_tab()
        self.tab_widget.addTab(self.voice_tab, "🎙️ Voice")
        
        # Advanced Settings Tab
        self.advanced_tab = self.create_advanced_settings_tab()
        self.tab_widget.addTab(self.advanced_tab, "⚙️ Advanced")
        
        # Test & Preview Tab
        self.test_tab = self.create_test_tab()
        self.tab_widget.addTab(self.test_tab, "🧪 Test")
        
        layout.addWidget(self.tab_widget)
        
        # Apply button
        apply_layout = QHBoxLayout()
        apply_layout.addStretch()
        
        self.apply_button = QPushButton("✅ Apply Settings")
        self.apply_button.setStyleSheet(self.get_button_style("#28a745"))
        self.apply_button.clicked.connect(self.apply_settings)
        apply_layout.addWidget(self.apply_button)
        
        self.reset_button = QPushButton("🔄 Reset to Default")
        self.reset_button.setStyleSheet(self.get_button_style("#6c757d"))
        self.reset_button.clicked.connect(self.reset_settings)
        apply_layout.addWidget(self.reset_button)
        
        layout.addLayout(apply_layout)
        
    def create_voice_settings_tab(self):
        """Create the main voice settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # TTS Engine Selection
        engine_group = QGroupBox("🎤 Text-to-Speech Engine")
        engine_group.setStyleSheet(self.get_group_style())
        engine_layout = QVBoxLayout(engine_group)
        
        self.engine_combo = QComboBox()
        self.engine_combo.addItems(['pyttsx3 (Windows SAPI)', 'Google TTS (Online)', 'Azure Speech (Premium)'])
        self.engine_combo.setCurrentIndex(0)
        engine_layout.addWidget(self.engine_combo)
        
        layout.addWidget(engine_group)
        
        # Voice Parameters
        params_group = QGroupBox("🎛️ Voice Parameters")
        params_group.setStyleSheet(self.get_group_style())
        params_layout = QGridLayout(params_group)
        
        # Speech Rate
        params_layout.addWidget(QLabel("Speech Rate:"), 0, 0)
        self.rate_slider = QSlider(Qt.Horizontal)
        self.rate_slider.setMinimum(50)
        self.rate_slider.setMaximum(300)
        self.rate_slider.setValue(185)
        self.rate_label = QLabel("185 WPM")
        params_layout.addWidget(self.rate_slider, 0, 1)
        params_layout.addWidget(self.rate_label, 0, 2)
        
        # Volume
        params_layout.addWidget(QLabel("Volume:"), 1, 0)
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setMinimum(0)
        self.volume_slider.setMaximum(100)
        self.volume_slider.setValue(95)
        self.volume_label = QLabel("95%")
        params_layout.addWidget(self.volume_slider, 1, 1)
        params_layout.addWidget(self.volume_label, 1, 2)
        
        # Voice Selection
        params_layout.addWidget(QLabel("Voice:"), 2, 0)
        self.voice_combo = QComboBox()
        self.populate_voices()
        params_layout.addWidget(self.voice_combo, 2, 1, 1, 2)
        
        layout.addWidget(params_group)
        
        # Jarvis-Specific Settings
        jarvis_group = QGroupBox("🤖 Jarvis Mode")
        jarvis_group.setStyleSheet(self.get_group_style())
        jarvis_layout = QVBoxLayout(jarvis_group)
        
        self.jarvis_mode_check = QCheckBox("Enable Jarvis-style speech patterns")
        self.jarvis_mode_check.setChecked(True)
        jarvis_layout.addWidget(self.jarvis_mode_check)
        
        self.formal_speech_check = QCheckBox("Use formal speech (I shall instead of I will)")
        self.formal_speech_check.setChecked(True)
        jarvis_layout.addWidget(self.formal_speech_check)
        
        self.dramatic_pauses_check = QCheckBox("Add dramatic pauses")
        self.dramatic_pauses_check.setChecked(True)
        jarvis_layout.addWidget(self.dramatic_pauses_check)
        
        layout.addWidget(jarvis_group)
        
        layout.addStretch()
        return tab
    
    def create_advanced_settings_tab(self):
        """Create the advanced settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Audio Processing
        audio_group = QGroupBox("🔊 Audio Processing")
        audio_group.setStyleSheet(self.get_group_style())
        audio_layout = QGridLayout(audio_group)
        
        # Pitch adjustment (for supported engines)
        audio_layout.addWidget(QLabel("Pitch Adjustment:"), 0, 0)
        self.pitch_slider = QSlider(Qt.Horizontal)
        self.pitch_slider.setMinimum(-50)
        self.pitch_slider.setMaximum(50)
        self.pitch_slider.setValue(0)
        self.pitch_label = QLabel("0")
        audio_layout.addWidget(self.pitch_slider, 0, 1)
        audio_layout.addWidget(self.pitch_label, 0, 2)
        
        # Audio quality
        audio_layout.addWidget(QLabel("Audio Quality:"), 1, 0)
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(['Standard', 'High', 'Premium'])
        self.quality_combo.setCurrentIndex(1)
        audio_layout.addWidget(self.quality_combo, 1, 1, 1, 2)
        
        layout.addWidget(audio_group)
        
        # Wake Word Settings
        wake_group = QGroupBox("👂 Wake Word Detection")
        wake_group.setStyleSheet(self.get_group_style())
        wake_layout = QGridLayout(wake_group)
        
        # Sensitivity
        wake_layout.addWidget(QLabel("Sensitivity:"), 0, 0)
        self.sensitivity_slider = QSlider(Qt.Horizontal)
        self.sensitivity_slider.setMinimum(50)
        self.sensitivity_slider.setMaximum(100)
        self.sensitivity_slider.setValue(80)
        self.sensitivity_label = QLabel("80%")
        wake_layout.addWidget(self.sensitivity_slider, 0, 1)
        wake_layout.addWidget(self.sensitivity_label, 0, 2)
        
        # Timeout
        wake_layout.addWidget(QLabel("Command Timeout:"), 1, 0)
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setMinimum(1)
        self.timeout_spin.setMaximum(10)
        self.timeout_spin.setValue(3)
        self.timeout_spin.setSuffix(" seconds")
        wake_layout.addWidget(self.timeout_spin, 1, 1, 1, 2)
        
        layout.addWidget(wake_group)
        
        # Response Settings
        response_group = QGroupBox("💬 Response Behavior")
        response_group.setStyleSheet(self.get_group_style())
        response_layout = QVBoxLayout(response_group)
        
        self.confirm_actions_check = QCheckBox("Confirm actions before execution")
        self.confirm_actions_check.setChecked(False)
        response_layout.addWidget(self.confirm_actions_check)
        
        self.verbose_responses_check = QCheckBox("Verbose responses")
        self.verbose_responses_check.setChecked(True)
        response_layout.addWidget(self.verbose_responses_check)
        
        layout.addWidget(response_group)
        
        layout.addStretch()
        return tab
    
    def create_test_tab(self):
        """Create the test and preview tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Test Input
        input_group = QGroupBox("🗣️ Test Voice")
        input_group.setStyleSheet(self.get_group_style())
        input_layout = QVBoxLayout(input_group)
        
        self.test_text_edit = QTextEdit()
        self.test_text_edit.setMaximumHeight(100)
        self.test_text_edit.setPlainText("Good day. I am Jarvis, your AI assistant. Voice systems are operational and ready for action.")
        self.test_text_edit.setStyleSheet("""
            QTextEdit {
                background-color: #2a2a2a;
                color: #ffffff;
                border: 1px solid #555555;
                border-radius: 5px;
                padding: 8px;
                font-family: 'Segoe UI';
                font-size: 12px;
            }
        """)
        input_layout.addWidget(self.test_text_edit)
        
        test_buttons_layout = QHBoxLayout()
        
        self.test_voice_button = QPushButton("🔊 Test Current Voice")
        self.test_voice_button.setStyleSheet(self.get_button_style("#0078d4"))
        self.test_voice_button.clicked.connect(self.test_current_voice)
        test_buttons_layout.addWidget(self.test_voice_button)
        
        self.test_jarvis_button = QPushButton("🤖 Test Jarvis Mode")
        self.test_jarvis_button.setStyleSheet(self.get_button_style("#7c4dff"))
        self.test_jarvis_button.clicked.connect(self.test_jarvis_voice)
        test_buttons_layout.addWidget(self.test_jarvis_button)
        
        input_layout.addLayout(test_buttons_layout)
        layout.addWidget(input_group)
        
        # Presets
        presets_group = QGroupBox("⚡ Voice Presets")
        presets_group.setStyleSheet(self.get_group_style())
        presets_layout = QGridLayout(presets_group)
        
        preset_buttons = [
            ("🤖 Classic Jarvis", self.preset_classic_jarvis),
            ("🎭 Movie Jarvis", self.preset_movie_jarvis),
            ("💼 Professional", self.preset_professional),
            ("🏃 Fast & Efficient", self.preset_fast),
            ("🐌 Slow & Clear", self.preset_slow),
            ("🔄 Default", self.preset_default)
        ]
        
        for i, (name, callback) in enumerate(preset_buttons):
            button = QPushButton(name)
            button.setStyleSheet(self.get_button_style("#6f42c1"))
            button.clicked.connect(callback)
            presets_layout.addWidget(button, i // 2, i % 2)
        
        layout.addWidget(presets_group)
        
        # Status
        status_group = QGroupBox("📊 Voice Status")
        status_group.setStyleSheet(self.get_group_style())
        status_layout = QVBoxLayout(status_group)
        
        self.status_label = QLabel("✅ All voice systems operational")
        self.status_label.setStyleSheet("color: #28a745; font-weight: bold;")
        status_layout.addWidget(self.status_label)
        
        layout.addWidget(status_group)
        
        layout.addStretch()
        return tab
    
    def populate_voices(self):
        """Populate available voices"""
        self.voice_combo.clear()
        if self.voice_manager and hasattr(self.voice_manager, 'voice_controller'):
            try:
                import pyttsx3
                engine = pyttsx3.init()
                voices = engine.getProperty('voices')
                for i, voice in enumerate(voices):
                    voice_name = voice.name if voice.name else f"Voice {i+1}"
                    self.voice_combo.addItem(f"{voice_name}")
                engine.stop()
                del engine
            except Exception as e:
                print(f"⚠️ Could not load voices: {e}")
                self.voice_combo.addItem("Default Voice")
        else:
            self.voice_combo.addItem("Default Voice")
    
    def connect_signals(self):
        """Connect UI signals to handlers"""
        self.rate_slider.valueChanged.connect(lambda v: self.rate_label.setText(f"{v} WPM"))
        self.volume_slider.valueChanged.connect(lambda v: self.volume_label.setText(f"{v}%"))
        self.pitch_slider.valueChanged.connect(lambda v: self.pitch_label.setText(str(v)))
        self.sensitivity_slider.valueChanged.connect(lambda v: self.sensitivity_label.setText(f"{v}%"))
        
        # Auto-apply on slider changes (with debounce)
        self.rate_slider.sliderReleased.connect(self.apply_settings_delayed)
        self.volume_slider.sliderReleased.connect(self.apply_settings_delayed)
        self.pitch_slider.sliderReleased.connect(self.apply_settings_delayed)
    
    def apply_settings_delayed(self):
        """Apply settings with a small delay to avoid too many updates"""
        QTimer.singleShot(300, self.apply_settings)
    
    def apply_settings(self):
        """Apply current voice settings"""
        self.current_settings = {
            'rate': self.rate_slider.value(),
            'volume': self.volume_slider.value() / 100.0,
            'voice_index': self.voice_combo.currentIndex(),
            'engine': ['pyttsx3', 'gtts', 'azure'][self.engine_combo.currentIndex()],
            'pitch': self.pitch_slider.value(),
            'jarvis_mode': self.jarvis_mode_check.isChecked(),
            'formal_speech': self.formal_speech_check.isChecked(),
            'dramatic_pauses': self.dramatic_pauses_check.isChecked(),
            'sensitivity': self.sensitivity_slider.value(),
            'timeout': self.timeout_spin.value()
        }
        
        # Apply to voice manager if available
        if self.voice_manager:
            try:
                self.voice_manager.configure_voice(
                    rate=self.current_settings['rate'],
                    volume=self.current_settings['volume'],
                    voice_index=self.current_settings['voice_index']
                )
                self.status_label.setText("✅ Settings applied successfully")
                self.status_label.setStyleSheet("color: #28a745; font-weight: bold;")
            except Exception as e:
                self.status_label.setText(f"❌ Error applying settings: {e}")
                self.status_label.setStyleSheet("color: #dc3545; font-weight: bold;")
        
        # Emit signal for external handling
        self.voice_settings_changed.emit(self.current_settings)
    
    def test_current_voice(self):
        """Test the current voice settings"""
        test_text = self.test_text_edit.toPlainText().strip()
        if not test_text:
            test_text = "Hello, this is a voice test."
        
        self.apply_settings()  # Apply current settings first
        self.test_voice_requested.emit(test_text)
    
    def test_jarvis_voice(self):
        """Test with Jarvis-style text"""
        jarvis_text = "Good day. I am Jarvis, your advanced AI assistant. All systems are operational and I am ready to assist you with any task you require."
        self.test_voice_requested.emit(jarvis_text)
    
    # Preset methods
    def preset_classic_jarvis(self):
        """Apply Classic Jarvis preset"""
        self.rate_slider.setValue(185)
        self.volume_slider.setValue(95)
        self.jarvis_mode_check.setChecked(True)
        self.formal_speech_check.setChecked(True)
        self.dramatic_pauses_check.setChecked(True)
        self.apply_settings()
    
    def preset_movie_jarvis(self):
        """Apply Movie Jarvis preset"""
        self.rate_slider.setValue(175)
        self.volume_slider.setValue(90)
        self.jarvis_mode_check.setChecked(True)
        self.formal_speech_check.setChecked(True)
        self.dramatic_pauses_check.setChecked(True)
        self.pitch_slider.setValue(-10)
        self.apply_settings()
    
    def preset_professional(self):
        """Apply Professional preset"""
        self.rate_slider.setValue(200)
        self.volume_slider.setValue(85)
        self.jarvis_mode_check.setChecked(False)
        self.formal_speech_check.setChecked(True)
        self.dramatic_pauses_check.setChecked(False)
        self.apply_settings()
    
    def preset_fast(self):
        """Apply Fast & Efficient preset"""
        self.rate_slider.setValue(250)
        self.volume_slider.setValue(90)
        self.jarvis_mode_check.setChecked(False)
        self.formal_speech_check.setChecked(False)
        self.dramatic_pauses_check.setChecked(False)
        self.apply_settings()
    
    def preset_slow(self):
        """Apply Slow & Clear preset"""
        self.rate_slider.setValue(130)
        self.volume_slider.setValue(100)
        self.dramatic_pauses_check.setChecked(True)
        self.apply_settings()
    
    def preset_default(self):
        """Reset to default settings"""
        self.reset_settings()
    
    def reset_settings(self):
        """Reset all settings to defaults"""
        self.rate_slider.setValue(185)
        self.volume_slider.setValue(95)
        self.pitch_slider.setValue(0)
        self.sensitivity_slider.setValue(80)
        self.timeout_spin.setValue(3)
        self.voice_combo.setCurrentIndex(0)
        self.engine_combo.setCurrentIndex(0)
        self.jarvis_mode_check.setChecked(True)
        self.formal_speech_check.setChecked(True)
        self.dramatic_pauses_check.setChecked(True)
        self.confirm_actions_check.setChecked(False)
        self.verbose_responses_check.setChecked(True)
        self.quality_combo.setCurrentIndex(1)
        self.apply_settings()
    
    def get_current_settings(self):
        """Get current settings as dictionary"""
        return self.current_settings.copy()
    
    def update_status(self, message: str, success: bool = True):
        """Update status message"""
        color = "#28a745" if success else "#dc3545"
        icon = "✅" if success else "❌"
        self.status_label.setText(f"{icon} {message}")
        self.status_label.setStyleSheet(f"color: {color}; font-weight: bold;")
    
    def get_tab_style(self):
        """Get tab widget styling"""
        return """
            QTabWidget::pane {
                border: 1px solid #555555;
                background-color: #1a1a1a;
                border-radius: 5px;
            }
            QTabWidget::tab-bar {
                alignment: left;
            }
            QTabBar::tab {
                background-color: #333333;
                color: #ffffff;
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #0078d4;
                color: #ffffff;
            }
            QTabBar::tab:hover {
                background-color: #404040;
            }
        """
    
    def get_group_style(self):
        """Get group box styling"""
        return """
            QGroupBox {
                font-weight: bold;
                color: #ffffff;
                border: 2px solid #404040;
                border-radius: 8px;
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
            }
        """
    
    def get_button_style(self, color):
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


# Simple test application
def test_voice_settings_widget():
    """Test the voice settings widget"""
    from PyQt5.QtWidgets import QApplication, QMainWindow
    import sys
    
    app = QApplication(sys.argv)
    
    # Create main window
    window = QMainWindow()
    window.setWindowTitle("Jarvis Voice Settings")
    window.setGeometry(100, 100, 800, 600)
    
    # Create voice settings widget
    voice_settings = VoiceSettingsWidget()
    
    # Connect signals
    def on_settings_changed(settings):
        print(f"🔧 Settings changed: {settings}")
    
    def on_test_voice(text):
        print(f"🔊 Testing voice with: {text[:50]}...")
    
    voice_settings.voice_settings_changed.connect(on_settings_changed)
    voice_settings.test_voice_requested.connect(on_test_voice)
    
    window.setCentralWidget(voice_settings)
    
    # Apply dark theme
    window.setStyleSheet("""
        QMainWindow {
            background-color: #1a1a1a;
            color: #ffffff;
        }
    """)
    
    window.show()
    
    return app.exec_()


if __name__ == "__main__":
    test_voice_settings_widget()