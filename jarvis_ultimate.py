#!/usr/bin/env python3
"""
Ultimate Jarvis AI Agent GUI
Complete integration with OpenAI, real system control, and beautiful voice sphere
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
    QDialogButtonBox, QFormLayout, QPlainTextEdit, QSizePolicy, QInputDialog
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
    from src.voice_integration import VoiceIntegrationManager, VoiceEvent
    from src.enhanced_voice_controller import EnhancedVoiceController
    from src.optimized_audio import OptimizedAudioHandler
    from src.openai_integration import OpenAIHandler, ActionExecutor
    from src.voice_settings_widget import VoiceSettingsWidget
    print("✅ All Ultimate Jarvis components loaded successfully")
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)


class UltimateVoiceSphere(QWidget):
    """Ultimate voice sphere with enhanced animations and real AI integration"""
    
    # Signals for communication
    wake_word_detected = pyqtSignal(str)
    voice_command_received = pyqtSignal(str)
    action_executing = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(350, 350)
        self.setMaximumSize(450, 450)
        
        # Animation state
        self.audio_level = 0.0
        self.is_listening = False
        self.is_speaking = False
        self.is_thinking = False
        self.is_executing = False
        self.wake_word_active = False
        
        # Enhanced wave parameters
        self.wave_offset = 0.0
        self.wave_amplitude = 0.0
        self.wave_frequency = 2.0
        self.ripples = []
        self.particles = []
        self.energy_rings = []
        
        # Enhanced colors
        self.idle_color = QColor(60, 80, 120)
        self.listening_color = QColor(0, 150, 255)
        self.speaking_color = QColor(0, 255, 150)
        self.thinking_color = QColor(255, 165, 0)  # Orange for AI thinking
        self.executing_color = QColor(255, 0, 255)  # Magenta for executing actions
        self.wake_word_color = QColor(255, 100, 0)
        
        # Enhanced animation timer - 60 FPS
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.update_animation)
        self.animation_timer.start(16)
        
        # Initialize enhanced particles
        self.init_enhanced_particles()
    
    def init_enhanced_particles(self):
        """Initialize enhanced particle system"""
        # Main particles
        for _ in range(25):
            angle = random.uniform(0, 2 * math.pi)
            distance = random.uniform(90, 140)
            self.particles.append({
                'angle': angle,
                'distance': distance,
                'speed': random.uniform(0.005, 0.03),
                'size': random.uniform(2, 6),
                'opacity': random.uniform(0.4, 0.9),
                'pulse': random.uniform(0, 2 * math.pi)
            })
        
        # Energy rings
        for i in range(3):
            self.energy_rings.append({
                'radius': 80 + (i * 20),
                'opacity': 0.3 - (i * 0.1),
                'rotation': 0,
                'speed': 0.02 + (i * 0.01)
            })
    
    def set_audio_level(self, level: float):
        """Enhanced audio level processing"""
        self.audio_level = max(0.0, min(1.0, level))
        self.wave_amplitude = self.audio_level * 35
        
        # Add energy to particles based on audio
        if level > 0.3:
            for particle in self.particles:
                particle['pulse'] += 0.2
    
    def set_listening_state(self, listening: bool):
        """Set listening state with enhanced effects"""
        if listening != self.is_listening:
            self.is_listening = listening
            if listening:
                self.create_enhanced_ripple_effect()
                self.boost_particles()
    
    def set_speaking_state(self, speaking: bool):
        """Set speaking state with enhanced effects"""
        if speaking != self.is_speaking:
            self.is_speaking = speaking
            if speaking:
                self.create_speaking_animation()
    
    def set_thinking_state(self, thinking: bool):
        """Set AI thinking state"""
        if thinking != self.is_thinking:
            self.is_thinking = thinking
            if thinking:
                self.create_thinking_effect()
    
    def set_executing_state(self, executing: bool, action: str = ""):
        """Set action executing state"""
        if executing != self.is_executing:
            self.is_executing = executing
            if executing:
                self.action_executing.emit(action)
                self.create_execution_effect()
    
    def trigger_wake_word_detection(self, wake_word: str = "jarvis"):
        """Enhanced wake word detection animation"""
        self.wake_word_active = True
        self.create_enhanced_explosion_effect()
        self.wake_word_detected.emit(wake_word)
        
        QTimer.singleShot(1200, lambda: setattr(self, 'wake_word_active', False))
    
    def create_enhanced_ripple_effect(self):
        """Enhanced ripple effect"""
        for i in range(4):
            self.ripples.append({
                'radius': 0,
                'max_radius': 180 + (i * 20),
                'opacity': 0.9 - (i * 0.2),
                'created': time.time(),
                'speed': 1.5 + (i * 0.3)
            })
    
    def create_speaking_animation(self):
        """Enhanced speaking animation"""
        self.wave_frequency = 5.0
        # Add speaking particles
        for _ in range(8):
            angle = random.uniform(0, 2 * math.pi)
            self.particles.append({
                'angle': angle,
                'distance': 60,
                'speed': random.uniform(0.08, 0.15),
                'size': random.uniform(4, 8),
                'opacity': 1.0,
                'pulse': 0,
                'speaking': True,
                'life': 1.0
            })
    
    def create_thinking_effect(self):
        """Create thinking effect for AI processing"""
        # Add orbital thinking particles
        for i in range(6):
            angle = (i / 6) * 2 * math.pi
            self.particles.append({
                'angle': angle,
                'distance': 70,
                'speed': 0.05,
                'size': 4,
                'opacity': 0.8,
                'pulse': 0,
                'thinking': True,
                'life': 3.0,
                'orbital': True
            })
    
    def create_execution_effect(self):
        """Create effect for action execution"""
        # Create burst effect
        for _ in range(12):
            angle = random.uniform(0, 2 * math.pi)
            self.particles.append({
                'angle': angle,
                'distance': 50,
                'speed': random.uniform(0.1, 0.2),
                'size': random.uniform(5, 10),
                'opacity': 1.0,
                'pulse': 0,
                'executing': True,
                'life': 1.5
            })
    
    def create_enhanced_explosion_effect(self):
        """Enhanced explosion effect for wake word"""
        for _ in range(15):
            angle = random.uniform(0, 2 * math.pi)
            self.particles.append({
                'angle': angle,
                'distance': 40,
                'speed': random.uniform(0.08, 0.15),
                'size': random.uniform(4, 12),
                'opacity': 1.0,
                'pulse': 0,
                'exploding': True,
                'life': 1.2
            })
    
    def boost_particles(self):
        """Boost existing particles when listening starts"""
        for particle in self.particles:
            if not any(key in particle for key in ['exploding', 'speaking', 'thinking', 'executing']):
                particle['speed'] *= 1.5
                particle['opacity'] = min(1.0, particle['opacity'] * 1.3)
    
    def update_animation(self):
        """Enhanced animation update with multiple states"""
        current_time = time.time()
        
        # Update wave offset
        self.wave_offset += 0.12
        if self.wave_offset >= 2 * math.pi:
            self.wave_offset = 0
        
        # Update ripples with variable speed
        self.ripples = [r for r in self.ripples if current_time - r['created'] < 3.0]
        for ripple in self.ripples:
            age = current_time - ripple['created']
            progress = age / 3.0
            ripple['radius'] = progress * ripple['max_radius'] * ripple['speed']
            ripple['opacity'] = max(0, 0.9 * (1 - progress))
        
        # Update energy rings
        for ring in self.energy_rings:
            ring['rotation'] += ring['speed']
            if ring['rotation'] >= 2 * math.pi:
                ring['rotation'] = 0
        
        # Enhanced particle updates
        for particle in self.particles:
            particle['angle'] += particle['speed']
            particle['pulse'] += 0.1
            
            # Handle special particle types
            if 'life' in particle:
                particle['life'] -= 0.02
                particle['opacity'] = max(0, particle['life'])
                
                if 'exploding' in particle:
                    particle['distance'] += 6
                elif 'speaking' in particle:
                    particle['distance'] += 4
                elif 'executing' in particle:
                    particle['distance'] += 5
                elif 'thinking' in particle and 'orbital' in particle:
                    # Thinking particles orbit in place
                    pass
            
            # Pulse effect
            if 'pulse' in particle:
                pulse_factor = 1 + 0.3 * math.sin(particle['pulse'])
                particle['current_size'] = particle['size'] * pulse_factor
        
        # Remove dead particles
        self.particles = [p for p in self.particles if p.get('life', 1) > 0]
        
        # Maintain minimum particle count
        while len([p for p in self.particles if not any(k in p for k in ['exploding', 'speaking', 'thinking', 'executing'])]) < 25:
            angle = random.uniform(0, 2 * math.pi)
            distance = random.uniform(90, 140)
            self.particles.append({
                'angle': angle,
                'distance': distance,
                'speed': random.uniform(0.005, 0.03),
                'size': random.uniform(2, 6),
                'opacity': random.uniform(0.4, 0.9),
                'pulse': random.uniform(0, 2 * math.pi)
            })
        
        self.update()
    
    def paintEvent(self, event):
        """Enhanced paint event with multiple visual states"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
        
        rect = self.rect()
        center = rect.center()
        
        # Enhanced background with subtle gradient
        bg_gradient = QRadialGradient(center, rect.width())
        bg_gradient.setColorAt(0.0, QColor(25, 25, 35))
        bg_gradient.setColorAt(1.0, QColor(15, 15, 20))
        painter.fillRect(rect, QBrush(bg_gradient))
        
        # Determine current color based on state priority
        if self.wake_word_active:
            current_color = self.wake_word_color
        elif self.is_executing:
            current_color = self.executing_color
        elif self.is_thinking:
            current_color = self.thinking_color
        elif self.is_speaking:
            current_color = self.speaking_color
        elif self.is_listening:
            current_color = self.listening_color
        else:
            current_color = self.idle_color
        
        # Draw energy rings
        for ring in self.energy_rings:
            if ring['opacity'] > 0:
                painter.save()
                painter.translate(center)
                painter.rotate(ring['rotation'] * 180 / math.pi)
                
                ring_color = QColor(current_color)
                ring_color.setAlpha(int(255 * ring['opacity']))
                
                pen = QPen(ring_color, 1)
                painter.setPen(pen)
                painter.setBrush(Qt.NoBrush)
                
                # Draw segmented ring
                for i in range(0, 360, 10):
                    painter.drawArc(
                        int(-ring['radius']), int(-ring['radius']),
                        int(ring['radius'] * 2), int(ring['radius'] * 2),
                        i * 16, 5 * 16
                    )
                
                painter.restore()
        
        # Draw enhanced particles
        for particle in self.particles:
            x = center.x() + particle['distance'] * math.cos(particle['angle'])
            y = center.y() + particle['distance'] * math.sin(particle['angle'])
            
            alpha = int(255 * particle['opacity'])
            particle_color = QColor(current_color)
            particle_color.setAlpha(alpha)
            
            # Enhanced particle rendering with glow
            glow_radius = particle.get('current_size', particle['size']) * 1.5
            glow_color = QColor(particle_color)
            glow_color.setAlpha(alpha // 3)
            
            # Draw glow
            painter.setBrush(QBrush(glow_color))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QPointF(x, y), glow_radius, glow_radius)
            
            # Draw particle
            painter.setBrush(QBrush(particle_color))
            particle_size = particle.get('current_size', particle['size'])
            painter.drawEllipse(QPointF(x, y), particle_size/2, particle_size/2)
        
        # Draw enhanced ripples
        for ripple in self.ripples:
            if ripple['opacity'] > 0:
                alpha = int(255 * ripple['opacity'])
                ripple_color = QColor(current_color)
                ripple_color.setAlpha(alpha)
                
                pen = QPen(ripple_color, 3)
                painter.setPen(pen)
                painter.setBrush(Qt.NoBrush)
                
                painter.drawEllipse(
                    int(center.x() - ripple['radius']),
                    int(center.y() - ripple['radius']),
                    int(ripple['radius'] * 2),
                    int(ripple['radius'] * 2)
                )
        
        # Draw enhanced main sphere
        base_radius = 70
        num_points = 80
        
        points = []
        for i in range(num_points):
            angle = (i / num_points) * 2 * math.pi
            
            wave_intensity = 1.0
            if self.is_listening or self.is_speaking or self.is_thinking:
                wave1 = math.sin(angle * self.wave_frequency + self.wave_offset) * self.wave_amplitude * 0.25
                wave2 = math.sin(angle * self.wave_frequency * 3 + self.wave_offset * 2) * self.wave_amplitude * 0.15
                wave_intensity += (wave1 + wave2) / base_radius
            
            if self.audio_level > 0:
                pulse = 1 + (self.audio_level * 0.4 * math.sin(self.wave_offset * 4))
                wave_intensity *= pulse
            
            radius = base_radius * wave_intensity
            x = center.x() + radius * math.cos(angle)
            y = center.y() + radius * math.sin(angle)
            points.append(QPointF(x, y))
        
        # Enhanced sphere gradient
        gradient = QRadialGradient(center, base_radius * 1.4)
        
        if self.wake_word_active:
            gradient.setColorAt(0.0, QColor(255, 220, 120, 220))
            gradient.setColorAt(0.3, QColor(255, 150, 80, 180))
            gradient.setColorAt(0.7, QColor(255, 100, 50, 120))
            gradient.setColorAt(1.0, QColor(120, 50, 0, 80))
        elif self.is_executing:
            gradient.setColorAt(0.0, QColor(255, 120, 255, 200))
            gradient.setColorAt(0.5, QColor(200, 0, 200, 150))
            gradient.setColorAt(1.0, QColor(100, 0, 100, 100))
        elif self.is_thinking:
            gradient.setColorAt(0.0, QColor(255, 200, 120, 200))
            gradient.setColorAt(0.5, QColor(255, 165, 0, 150))
            gradient.setColorAt(1.0, QColor(150, 80, 0, 100))
        elif self.is_speaking:
            gradient.setColorAt(0.0, QColor(120, 255, 220, 200))
            gradient.setColorAt(0.5, QColor(0, 255, 150, 150))
            gradient.setColorAt(1.0, QColor(0, 120, 80, 100))
        elif self.is_listening:
            gradient.setColorAt(0.0, QColor(120, 220, 255, 200))
            gradient.setColorAt(0.5, QColor(0, 150, 255, 150))
            gradient.setColorAt(1.0, QColor(0, 80, 120, 100))
        else:
            gradient.setColorAt(0.0, QColor(140, 160, 200, 150))
            gradient.setColorAt(0.5, QColor(80, 100, 140, 120))
            gradient.setColorAt(1.0, QColor(40, 50, 80, 100))
        
        # Draw main sphere
        polygon = QPolygonF(points)
        painter.setBrush(QBrush(gradient))
        painter.setPen(QPen(current_color, 2))
        painter.drawPolygon(polygon)
        
        # Enhanced inner core
        core_gradient = QRadialGradient(center, base_radius * 0.5)
        core_color = QColor(current_color)
        core_color.setAlpha(150)
        core_gradient.setColorAt(0.0, core_color)
        core_color.setAlpha(0)
        core_gradient.setColorAt(1.0, core_color)
        
        painter.setBrush(QBrush(core_gradient))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(
            int(center.x() - base_radius * 0.3), 
            int(center.y() - base_radius * 0.3),
            int(base_radius * 0.6), 
            int(base_radius * 0.6)
        )
        
        # Enhanced status text
        if self.wake_word_active:
            state_text = "WAKE WORD DETECTED!"
            text_color = QColor(255, 255, 100, 255)
        elif self.is_executing:
            state_text = "EXECUTING ACTION"
            text_color = QColor(255, 100, 255, 255)
        elif self.is_thinking:
            state_text = "THINKING..."
            text_color = QColor(255, 200, 100, 255)
        elif self.is_speaking:
            state_text = "SPEAKING"
            text_color = QColor(100, 255, 200, 255)
        elif self.is_listening:
            state_text = "LISTENING"
            text_color = QColor(100, 200, 255, 255)
        else:
            state_text = "READY"
            text_color = QColor(255, 255, 255, 200)
        
        painter.setPen(text_color)
        painter.setFont(QFont("Arial", 14, QFont.Bold))
        text_rect = painter.fontMetrics().boundingRect(state_text)
        painter.drawText(
            center.x() - text_rect.width() // 2,
            rect.height() - 25,
            state_text
        )


class UltimateAIWorkerThread(QThread):
    """Ultimate AI worker thread with OpenAI integration and action execution"""
    
    # Enhanced signals
    ai_response = pyqtSignal(str, float)  # response, processing_time
    system_message = pyqtSignal(str, str)  # message, level
    speech_finished = pyqtSignal()
    voice_event = pyqtSignal(object)  # VoiceEvent
    action_started = pyqtSignal(str)  # action description
    action_completed = pyqtSignal(bool, str)  # success, result
    thinking_started = pyqtSignal()
    thinking_finished = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.openai_handler = None
        self.action_executor = None
        self.voice_controller = None
        self.mutex = QMutex()
        self.running = False
        self.voice_listening = False
        
    def initialize_systems(self, openai_api_key: str = None):
        """Initialize all AI systems"""
        try:
            print("🤖 Initializing Ultimate Jarvis AI Systems...")
            
            # Initialize OpenAI handler
            self.openai_handler = OpenAIHandler(api_key=openai_api_key)
            self.system_message.emit("OpenAI handler initialized", "success")
            
            # Initialize action executor
            self.action_executor = ActionExecutor()
            self.system_message.emit("Action executor initialized", "success")
            
            # Initialize enhanced voice integration manager
            self.voice_manager = VoiceIntegrationManager.initialize()
            self.voice_controller = self.voice_manager.voice_controller
            
            # Connect enhanced voice signals
            self.voice_manager.signals.wake_word_detected.connect(self.handle_wake_word_event)
            self.voice_manager.signals.command_received.connect(self.handle_voice_command_event)
            self.voice_manager.signals.voice_error.connect(lambda error: self.system_message.emit(error, "error"))
            self.voice_manager.signals.voice_status.connect(lambda status: self.system_message.emit(status, "info"))
            
            if self.voice_controller and self.voice_controller.is_available():
                self.system_message.emit("Enhanced voice controller initialized", "success")
            else:
                self.system_message.emit("Voice controller not available", "warning")
            
            print("✅ Ultimate Jarvis AI Systems ready!")
            return True
            
        except Exception as e:
            error_msg = f"Failed to initialize AI systems: {e}"
            self.system_message.emit(error_msg, "error")
            print(f"❌ {error_msg}")
            return False
    
    def handle_voice_event(self, event: VoiceEvent):
        """Handle voice events (legacy)"""
        self.voice_event.emit(event)
        
        if event.event_type == 'wake_word':
            print(f"👂 Wake word detected: {event.data}")
        elif event.event_type == 'command':
            print(f"🎤 Voice command: {event.data}")
            self.process_query(event.data, is_voice=True)
    
    def handle_wake_word_event(self, event: VoiceEvent):
        """Handle enhanced wake word events"""
        print(f"👂 Enhanced wake word detected: {event.data} (confidence: {event.confidence:.2f})")
        self.voice_event.emit(event)
        
    def handle_voice_command_event(self, event: VoiceEvent):
        """Handle enhanced voice command events"""
        print(f"🎤 Enhanced voice command: {event.data}")
        self.process_query(event.data, is_voice=True)
        self.voice_event.emit(event)
    
    def start_voice_listening(self):
        """Start enhanced voice listening"""
        if hasattr(self, 'voice_manager') and self.voice_manager:
            try:
                success = self.voice_manager.start_listening()
                if success:
                    self.voice_listening = True
                    self.system_message.emit("Enhanced voice listening started", "success")
                    return True
                else:
                    self.system_message.emit("Failed to start enhanced voice listening", "error")
                    return False
            except Exception as e:
                self.system_message.emit(f"Enhanced voice listening error: {e}", "error")
                return False
        elif self.voice_controller:
            # Fallback to legacy voice controller
            try:
                if self.voice_controller.start_continuous_listening():
                    self.voice_listening = True
                    self.system_message.emit("Voice listening started (legacy)", "success")
                    return True
                else:
                    self.system_message.emit("Failed to start voice listening", "error")
                    return False
            except Exception as e:
                self.system_message.emit(f"Voice listening error: {e}", "error")
                return False
        return False
    
    def stop_voice_listening(self):
        """Stop enhanced voice listening"""
        if hasattr(self, 'voice_manager') and self.voice_manager:
            try:
                self.voice_manager.stop_listening()
                self.voice_listening = False
                self.system_message.emit("Enhanced voice listening stopped", "info")
            except Exception as e:
                self.system_message.emit(f"Error stopping enhanced voice: {e}", "warning")
        elif self.voice_controller:
            # Fallback to legacy voice controller
            try:
                self.voice_controller.stop_continuous_listening()
                self.voice_listening = False
                self.system_message.emit("Voice listening stopped", "info")
            except Exception as e:
                self.system_message.emit(f"Error stopping voice: {e}", "warning")
    
    def process_query(self, query: str, is_voice: bool = False):
        """Process a query through OpenAI and execute any actions"""
        if not self.openai_handler:
            self.ai_response.emit("AI system not initialized", 0.0)
            return
        
        try:
            # Signal start of thinking
            self.thinking_started.emit()
            
            start_time = time.time()
            print(f"🧠 Processing query: {query[:50]}...")
            
            # Get response from OpenAI
            response_text, action_data = self.openai_handler.get_response(query)
            
            processing_time = time.time() - start_time
            
            # Signal end of thinking
            self.thinking_finished.emit()
            
            print(f"✅ OpenAI response generated in {processing_time:.2f}s")
            
            # Clean response text (remove action markers for display)
            clean_response = response_text
            if action_data:
                import re
                clean_response = re.sub(r'\[ACTION:[^\]]+\]', '', response_text).strip()
            
            # Emit the response
            self.ai_response.emit(clean_response, processing_time)
            
            # Execute action if present
            if action_data:
                self.execute_action(action_data)
            
            # Speak the response
            self.speak_response(clean_response)
            
        except Exception as e:
            self.thinking_finished.emit()
            error_msg = f"Error processing query: {e}"
            print(f"❌ {error_msg}")
            self.ai_response.emit(error_msg, 0.0)
    
    def execute_action(self, action_data: Dict):
        """Execute an action with progress tracking"""
        if not self.action_executor or not action_data:
            return
        
        try:
            action_type = action_data.get('type', 'unknown')
            command = action_data.get('command', '')
            
            # Signal action start
            action_description = f"Executing {action_type}: {command}"
            self.action_started.emit(action_description)
            print(f"⚡ {action_description}")
            
            # Execute the action
            success = self.action_executor.execute_action(action_data)
            
            # Signal completion
            result = "Action completed successfully" if success else "Action failed"
            self.action_completed.emit(success, result)
            
        except Exception as e:
            error_msg = f"Action execution error: {e}"
            print(f"❌ {error_msg}")
            self.action_completed.emit(False, error_msg)
    
    def speak_response(self, text: str):
        """Speak the response using enhanced TTS"""
        if hasattr(self, 'voice_manager') and self.voice_manager:
            try:
                print(f"🔊 Speaking (Enhanced): {text[:50]}...")
                self.voice_manager.speak(text)
                # Note: speech_finished will be emitted by voice manager signals
                QTimer.singleShot(100, self.speech_finished.emit)  # Small delay for responsiveness
            except Exception as e:
                print(f"❌ Enhanced TTS Error: {e}")
                self.speech_finished.emit()
        elif self.voice_controller and hasattr(self.voice_controller, 'speak'):
            try:
                print(f"🔊 Speaking (Legacy): {text[:50]}...")
                self.voice_controller.speak(text)
                self.speech_finished.emit()
            except Exception as e:
                print(f"❌ TTS Error: {e}")
                self.speech_finished.emit()
        else:
            print(f"💬 Would speak: {text}")
            self.speech_finished.emit()
    
    def set_openai_api_key(self, api_key: str):
        """Set OpenAI API key"""
        if self.openai_handler:
            self.openai_handler.set_api_key(api_key)
            self.system_message.emit("OpenAI API key updated", "success")
        else:
            self.openai_handler = OpenAIHandler(api_key=api_key)
            self.system_message.emit("OpenAI handler initialized with new API key", "success")
    
    def cleanup(self):
        """Cleanup all systems"""
        if self.voice_controller:
            try:
                self.voice_controller.stop_continuous_listening()
                self.system_message.emit("Voice systems stopped", "info")
            except Exception as e:
                self.system_message.emit(f"Error during cleanup: {e}", "warning")


class UltimateConversationWidget(QWidget):
    """Ultimate conversation widget with enhanced features"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.message_count = 0
        self.max_messages = 150
        self.setup_ui()
    
    def setup_ui(self):
        """Setup enhanced conversation interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # Enhanced conversation display
        self.conversation_display = QTextEdit()
        self.conversation_display.setReadOnly(True)
        self.conversation_display.setMinimumHeight(450)
        self.conversation_display.document().setMaximumBlockCount(self.max_messages)
        self.conversation_display.setStyleSheet("""
            QTextEdit {
                background-color: #1a1a1a;
                color: #ffffff;
                border: 2px solid #333333;
                border-radius: 12px;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 14px;
                padding: 15px;
                line-height: 1.5;
            }
            QScrollBar:vertical {
                background-color: #2a2a2a;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #555555;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #666666;
            }
        """)
        layout.addWidget(self.conversation_display)
        
        # Enhanced input area
        input_layout = QHBoxLayout()
        
        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("Ask Jarvis anything or use voice commands...")
        self.text_input.setStyleSheet("""
            QLineEdit {
                background-color: #2a2a2a;
                color: #ffffff;
                border: 2px solid #404040;
                border-radius: 10px;
                padding: 15px;
                font-size: 14px;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QLineEdit:focus {
                border-color: #0078d4;
                background-color: #333333;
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
                border-radius: 10px;
                padding: 15px 25px;
                font-weight: bold;
                font-size: 14px;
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
        self.add_system_message("🚀 Welcome to Ultimate Jarvis AI! I'm powered by OpenAI and can perform real system actions. Try saying 'Open YouTube' or 'Launch calculator'!", "success")
    
    def add_message(self, message: str, sender: str, is_voice: bool = False, processing_time: float = None):
        """Add enhanced message with better formatting"""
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
        <div style="margin: 10px 0; padding: 15px; background-color: {color}; 
                    border-radius: 15px; text-align: {align}; max-width: 85%; 
                    box-shadow: 0 2px 10px rgba(0,0,0,0.3);">
            <div style="font-size: 12px; color: #cccccc; margin-bottom: 8px; opacity: 0.9;">
                {prefix} {name} - {timestamp}{time_info}
            </div>
            <div style="color: white; font-size: 15px; line-height: 1.4;">{message}</div>
        </div>
        """
        
        self.conversation_display.append(html)
        self.message_count += 1
        
        # Auto-scroll to bottom
        cursor = self.conversation_display.textCursor()
        cursor.movePosition(cursor.End)
        self.conversation_display.setTextCursor(cursor)
    
    def add_system_message(self, message: str, level: str = "info"):
        """Add enhanced system message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        colors = {
            "info": "#404040",
            "warning": "#8a5c00", 
            "error": "#8a0000",
            "success": "#0d7377"
        }
        
        icons = {
            "info": "ℹ️",
            "warning": "⚠️",
            "error": "❌",
            "success": "✅"
        }
        
        color = colors.get(level, "#404040")
        icon = icons.get(level, "ℹ️")
        
        html = f"""
        <div style="margin: 8px 0; padding: 12px; background-color: {color}; 
                    border-radius: 10px; text-align: center; opacity: 0.9;">
            <div style="font-size: 11px; color: #cccccc; margin-bottom: 4px;">
                {icon} System - {timestamp}
            </div>
            <div style="color: white; font-size: 13px;">{message}</div>
        </div>
        """
        
        self.conversation_display.append(html)
    
    def send_text_message(self):
        """Handle text message sending"""
        message = self.text_input.text().strip()
        if message:
            self.add_message(message, "user", is_voice=False)
            self.text_input.clear()
            
            # Emit to parent for processing
            if hasattr(self.parent(), 'process_text_input'):
                self.parent().process_text_input(message)


class UltimateJarvisMainWindow(QMainWindow):
    """Ultimate Jarvis main window with all advanced features"""
    
    def __init__(self):
        super().__init__()
        self.ai_worker = None
        self.audio_handler = None
        self.openai_api_key = None
        self.setup_ui()
        self.apply_ultimate_theme()
        self.setup_systems()
        
        print("✅ Ultimate Jarvis GUI initialized")
    
    def setup_ui(self):
        """Setup ultimate UI"""
        self.setWindowTitle("🤖 ULTIMATE JARVIS AI AGENT - OpenAI Powered")
        self.setMinimumSize(1500, 1000)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(15)
        
        # Create main splitter
        main_splitter = QSplitter(Qt.Horizontal)
        
        # Left panel
        left_panel = self.create_left_panel()
        main_splitter.addWidget(left_panel)
        
        # Right panel
        right_panel = self.create_right_panel()
        main_splitter.addWidget(right_panel)
        
        # Set splitter sizes
        main_splitter.setSizes([1100, 400])
        main_layout.addWidget(main_splitter)
        
        # Enhanced status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("🚀 Ultimate Jarvis AI - Initializing systems...")
        
        # Create menu bar
        self.create_menu_bar()
    
    def create_left_panel(self):
        """Create enhanced left panel"""
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        # Enhanced voice sphere container
        sphere_container = QWidget()
        sphere_container.setFixedHeight(400)
        sphere_layout = QVBoxLayout(sphere_container)
        
        # Ultimate voice sphere
        self.voice_sphere = UltimateVoiceSphere()
        self.voice_sphere.wake_word_detected.connect(self.handle_wake_word)
        self.voice_sphere.action_executing.connect(self.handle_action_executing)
        sphere_layout.addWidget(self.voice_sphere, 0, Qt.AlignCenter)
        
        # Enhanced control buttons
        controls_layout = QHBoxLayout()
        
        self.listen_button = QPushButton("🎤 Start Listening")
        self.listen_button.setStyleSheet(self.get_button_style("#0078d4"))
        self.listen_button.clicked.connect(self.toggle_listening)
        controls_layout.addWidget(self.listen_button)
        
        self.speak_button = QPushButton("🔊 Test Speech")
        self.speak_button.setStyleSheet(self.get_button_style("#7c4dff"))
        self.speak_button.clicked.connect(self.test_speech)
        controls_layout.addWidget(self.speak_button)
        
        self.api_key_button = QPushButton("🔑 Set API Key")
        self.api_key_button.setStyleSheet(self.get_button_style("#ff6b35"))
        self.api_key_button.clicked.connect(self.set_api_key)
        controls_layout.addWidget(self.api_key_button)
        
        self.voice_settings_button = QPushButton("🎤 Voice Settings")
        self.voice_settings_button.setStyleSheet(self.get_button_style("#6f42c1"))
        self.voice_settings_button.clicked.connect(self.open_voice_settings)
        controls_layout.addWidget(self.voice_settings_button)
        
        sphere_layout.addLayout(controls_layout)
        left_layout.addWidget(sphere_container)
        
        # Ultimate conversation widget
        self.conversation = UltimateConversationWidget()
        left_layout.addWidget(self.conversation, 1)
        
        return left_panel
    
    def create_right_panel(self):
        """Create enhanced right panel"""
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        # Enhanced system status
        status_group = QGroupBox("🔧 System Status")
        status_group.setStyleSheet(self.get_group_style())
        status_layout = QVBoxLayout(status_group)
        
        self.status_labels = {}
        status_items = [
            ("OpenAI Integration", "openai"),
            ("Voice Recognition", "voice_input"),
            ("Speech Synthesis", "voice_output"),
            ("Action Executor", "actions"),
            ("Real-time Mode", "real_time")
        ]
        
        for label_text, key in status_items:
            item_layout = QHBoxLayout()
            
            label = QLabel(label_text)
            label.setStyleSheet("color: #ffffff; font-size: 13px; font-weight: bold;")
            item_layout.addWidget(label)
            
            indicator = QLabel("●")
            indicator.setStyleSheet("color: #ff4444; font-size: 18px; font-weight: bold;")
            item_layout.addWidget(indicator)
            
            item_layout.addStretch()
            status_layout.addLayout(item_layout)
            
            self.status_labels[key] = indicator
        
        right_layout.addWidget(status_group)
        
        # Enhanced action log
        log_group = QGroupBox("📋 Action Log")
        log_group.setStyleSheet(self.get_group_style())
        log_layout = QVBoxLayout(log_group)
        
        self.action_log = QTextEdit()
        self.action_log.setMaximumHeight(200)
        self.action_log.setReadOnly(True)
        self.action_log.setStyleSheet("""
            QTextEdit {
                background-color: #1a1a1a;
                color: #00ff88;
                border: 1px solid #333333;
                border-radius: 8px;
                font-family: 'Consolas', monospace;
                font-size: 11px;
                padding: 8px;
            }
        """)
        log_layout.addWidget(self.action_log)
        
        right_layout.addWidget(log_group)
        
        # Enhanced controls
        control_group = QGroupBox("🎮 Controls")
        control_group.setStyleSheet(self.get_group_style())
        control_layout = QVBoxLayout(control_group)
        
        self.clear_button = QPushButton("🗑️ Clear Chat")
        self.clear_button.setStyleSheet(self.get_button_style("#dc3545"))
        self.clear_button.clicked.connect(self.clear_conversation)
        control_layout.addWidget(self.clear_button)
        
        self.test_button = QPushButton("🧪 Test OpenAI")
        self.test_button.setStyleSheet(self.get_button_style("#28a745"))
        self.test_button.clicked.connect(self.test_openai)
        control_layout.addWidget(self.test_button)
        
        right_layout.addWidget(control_group)
        right_layout.addStretch()
        
        return right_panel
    
    def create_menu_bar(self):
        """Create enhanced menu bar"""
        menubar = self.menuBar()
        
        # Settings menu
        settings_menu = menubar.addMenu('🔧 Settings')
        settings_menu.addAction('🔑 Set OpenAI API Key', self.set_api_key)
        settings_menu.addAction('🎤 Voice Settings', self.open_voice_settings)
        settings_menu.addSeparator()
        settings_menu.addAction('❌ Exit', self.close)
        
        # Actions menu
        actions_menu = menubar.addMenu('⚡ Actions')
        actions_menu.addAction('🌐 Open YouTube', lambda: self.process_text_input("open youtube"))
        actions_menu.addAction('🔍 Search Google', lambda: self.process_text_input("search google"))
        actions_menu.addAction('🧮 Open Calculator', lambda: self.process_text_input("open calculator"))
        actions_menu.addAction('📝 Open Notepad', lambda: self.process_text_input("open notepad"))
        
        # Help menu
        help_menu = menubar.addMenu('❓ Help')
        help_menu.addAction('ℹ️ About', self.show_about)
        help_menu.addAction('🔗 Get OpenAI API Key', self.open_api_key_info)
    
    def get_button_style(self, color: str) -> str:
        """Enhanced button style"""
        return f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 {color}, stop:1 {color}dd);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 18px;
                font-weight: bold;
                font-size: 13px;
                margin: 3px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 {color}ee, stop:1 {color}bb);
                transform: translateY(-1px);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 {color}cc, stop:1 {color}99);
            }}
        """
    
    def get_group_style(self) -> str:
        """Enhanced group style"""
        return """
            QGroupBox {
                font-weight: bold;
                color: #ffffff;
                border: 2px solid #404040;
                border-radius: 12px;
                margin: 10px 0;
                padding-top: 15px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #333333, stop:1 #2a2a2a);
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px;
                font-size: 14px;
            }
        """
    
    def apply_ultimate_theme(self):
        """Apply ultimate dark theme"""
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #1a1a1a, stop:1 #0d0d0d);
                color: #ffffff;
            }
            QWidget {
                background: transparent;
                color: #ffffff;
            }
            QMenuBar {
                background-color: #333333;
                color: #ffffff;
                border-bottom: 2px solid #555555;
                padding: 5px;
            }
            QMenuBar::item:selected {
                background-color: #0078d4;
                border-radius: 5px;
            }
            QMenu {
                background-color: #333333;
                color: #ffffff;
                border: 1px solid #555555;
                border-radius: 8px;
            }
            QMenu::item:selected {
                background-color: #0078d4;
            }
            QStatusBar {
                background-color: #333333;
                color: #ffffff;
                border-top: 2px solid #555555;
                padding: 5px;
            }
        """)
    
    def setup_systems(self):
        """Setup all AI systems"""
        self.ai_worker = UltimateAIWorkerThread()
        
        # Connect all signals
        self.ai_worker.ai_response.connect(self.handle_ai_response)
        self.ai_worker.system_message.connect(self.handle_system_message)
        self.ai_worker.speech_finished.connect(self.handle_speech_finished)
        self.ai_worker.voice_event.connect(self.handle_voice_event)
        self.ai_worker.action_started.connect(self.handle_action_started)
        self.ai_worker.action_completed.connect(self.handle_action_completed)
        self.ai_worker.thinking_started.connect(self.handle_thinking_started)
        self.ai_worker.thinking_finished.connect(self.handle_thinking_finished)
        
        # Start worker thread
        self.ai_worker.start()
        
        # Initialize audio handler
        self.audio_handler = OptimizedAudioHandler(callback=self.voice_sphere.set_audio_level)
        
        # Initialize systems after a delay and connect enhanced voice signals
        QTimer.singleShot(1000, self.initialize_ai_systems)
        QTimer.singleShot(1500, self.connect_enhanced_voice_signals)
    
    def initialize_ai_systems(self):
        """Initialize AI systems"""
        if self.ai_worker.initialize_systems(self.openai_api_key):
            self.status_bar.showMessage("🚀 Ultimate Jarvis AI - Ready for action!")
            self.update_status_indicator("actions", True)
            
            # Check OpenAI status
            if self.openai_api_key:
                self.update_status_indicator("openai", True)
            else:
                self.conversation.add_system_message("💡 Set your OpenAI API key to unlock full AI capabilities!", "warning")
        else:
            self.status_bar.showMessage("⚠️ Some systems failed to initialize")
    
    def connect_enhanced_voice_signals(self):
        """Connect enhanced voice signals to sphere animation"""
        if hasattr(self.ai_worker, 'voice_manager') and self.ai_worker.voice_manager:
            try:
                # Connect voice level for smooth animation
                self.ai_worker.voice_manager.signals.voice_level.connect(self.voice_sphere.set_audio_level)
                
                # Connect wake word detection to sphere
                self.ai_worker.voice_manager.signals.wake_word_detected.connect(
                    lambda event: self.voice_sphere.trigger_wake_word_detection(event.data)
                )
                
                # Connect speech events to sphere animation
                self.ai_worker.voice_manager.signals.speech_started.connect(
                    lambda: self.voice_sphere.set_speaking_state(True)
                )
                self.ai_worker.voice_manager.signals.speech_finished.connect(
                    lambda: self.voice_sphere.set_speaking_state(False)
                )
                
                # Update status indicators
                self.update_status_indicator("voice_input", True)
                self.update_status_indicator("voice_output", True)
                
                print("✅ Enhanced voice signals connected to sphere animation")
                
            except Exception as e:
                print(f"❌ Failed to connect enhanced voice signals: {e}")
    
    def set_api_key(self):
        """Set OpenAI API key"""
        key, ok = QInputDialog.getText(
            self, 'OpenAI API Key', 
            'Enter your OpenAI API key:\n(Get one from https://platform.openai.com/api-keys)',
            QLineEdit.Password
        )
        
        if ok and key.strip():
            self.openai_api_key = key.strip()
            if self.ai_worker:
                self.ai_worker.set_openai_api_key(self.openai_api_key)
            self.update_status_indicator("openai", True)
            self.conversation.add_system_message("🔑 OpenAI API key set successfully! Full AI capabilities unlocked!", "success")
    
    def open_voice_settings(self):
        """Open voice settings dialog"""
        try:
            # Create voice settings dialog
            dialog = QDialog(self)
            dialog.setWindowTitle("🎤 Jarvis Voice Settings")
            dialog.setModal(True)
            dialog.resize(900, 700)
            
            # Apply dialog styling
            dialog.setStyleSheet("""
                QDialog {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                        stop:0 #2a2a2a, stop:1 #1a1a1a);
                    color: #ffffff;
                    border: 2px solid #404040;
                    border-radius: 10px;
                }
            """)
            
            # Create dialog layout
            dialog_layout = QVBoxLayout(dialog)
            dialog_layout.setContentsMargins(20, 20, 20, 20)
            
            # Create voice settings widget
            voice_manager = getattr(self.ai_worker, 'voice_manager', None) if hasattr(self, 'ai_worker') else None
            voice_settings = VoiceSettingsWidget(voice_manager=voice_manager)
            
            # Connect voice settings signals
            def on_settings_changed(settings):
                print(f"🔧 Voice settings updated: {settings}")
                self.conversation.add_system_message(
                    f"🎤 Voice settings updated: Rate={settings.get('rate', 185)}WPM, "
                    f"Volume={int(settings.get('volume', 0.95) * 100)}%, "
                    f"Engine={settings.get('engine', 'pyttsx3')}", 
                    "info"
                )
            
            def on_test_voice(text):
                print(f"🔊 Testing voice: {text[:50]}...")
                if hasattr(self, 'ai_worker') and self.ai_worker and hasattr(self.ai_worker, 'voice_manager'):
                    try:
                        self.ai_worker.voice_manager.speak(text)
                    except Exception as e:
                        print(f"⚠️ Voice test error: {e}")
                else:
                    print("⚠️ Voice manager not available")
            
            voice_settings.voice_settings_changed.connect(on_settings_changed)
            voice_settings.test_voice_requested.connect(on_test_voice)
            
            dialog_layout.addWidget(voice_settings)
            
            # Add dialog buttons
            button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
            button_box.setStyleSheet("""
                QDialogButtonBox QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                        stop:0 #0078d4, stop:1 #005a9e);
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 20px;
                    font-weight: bold;
                    margin: 5px;
                }
                QDialogButtonBox QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                        stop:0 #106ebe, stop:1 #004578);
                }
            """)
            
            button_box.accepted.connect(dialog.accept)
            button_box.rejected.connect(dialog.reject)
            dialog_layout.addWidget(button_box)
            
            # Show dialog
            result = dialog.exec_()
            if result == QDialog.Accepted:
                # Apply final settings
                final_settings = voice_settings.get_current_settings()
                self.conversation.add_system_message(
                    "✅ Voice settings applied successfully!", "success"
                )
                print(f"✅ Final voice settings: {final_settings}")
            
        except Exception as e:
            error_msg = f"Error opening voice settings: {e}"
            print(f"❌ {error_msg}")
            QMessageBox.warning(self, "Voice Settings Error", error_msg)
    
    def open_api_key_info(self):
        """Open API key information"""
        import webbrowser
        webbrowser.open("https://platform.openai.com/api-keys")
        self.conversation.add_system_message("🌐 Opened OpenAI API key page in your browser", "info")
    
    def update_status_indicator(self, key: str, status: bool):
        """Update status indicator"""
        if key in self.status_labels:
            indicator = self.status_labels[key]
            if status:
                indicator.setStyleSheet("color: #00ff88; font-size: 18px; font-weight: bold;")
            else:
                indicator.setStyleSheet("color: #ff4444; font-size: 18px; font-weight: bold;")
    
    def add_action_log(self, message: str):
        """Add message to action log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.action_log.append(log_entry)
        
        # Auto-scroll to bottom
        cursor = self.action_log.textCursor()
        cursor.movePosition(cursor.End)
        self.action_log.setTextCursor(cursor)
    
    # Event Handlers
    def process_text_input(self, message: str):
        """Process text input"""
        if self.ai_worker:
            self.ai_worker.process_query(message)
        else:
            self.conversation.add_message("AI system not initialized", "ai")
    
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
        test_message = "Hello! I am Ultimate Jarvis, powered by OpenAI. I can help you with various tasks!"
        self.voice_sphere.set_speaking_state(True)
        if self.ai_worker:
            self.ai_worker.speak_response(test_message)
        self.status_bar.showMessage("🔊 Testing speech synthesis...")
    
    def test_openai(self):
        """Test OpenAI integration"""
        if not self.openai_api_key:
            self.conversation.add_system_message("⚠️ Please set your OpenAI API key first!", "warning")
            return
        
        test_query = "Hello, this is a test. Can you confirm you're working?"
        self.conversation.add_message(test_query, "user")
        self.process_text_input(test_query)
    
    def clear_conversation(self):
        """Clear conversation"""
        self.conversation.conversation_display.clear()
        self.action_log.clear()
        self.conversation.add_system_message("🗑️ Conversation and action log cleared", "info")
    
    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(self, "About Ultimate Jarvis", 
                         "🤖 Ultimate Jarvis AI Agent v3.0\n\n"
                         "🚀 Features:\n"
                         "• OpenAI GPT Integration\n"
                         "• Real System Action Execution\n"
                         "• Advanced Voice Recognition\n"
                         "• Beautiful Animated Voice Sphere\n"
                         "• Zero Warning Operation\n"
                         "• Professional GUI Interface\n\n"
                         "💡 Say 'Open YouTube' or 'Launch Calculator' to see real actions!")
    
    # Signal Handlers
    @pyqtSlot(str)
    def handle_wake_word(self, wake_word: str):
        """Handle wake word detection"""
        self.conversation.add_system_message(f"👂 Wake word '{wake_word}' detected!", "success")
        self.add_action_log(f"Wake word detected: {wake_word}")
    
    @pyqtSlot(str)
    def handle_action_executing(self, action: str):
        """Handle action execution notification"""
        self.add_action_log(f"Action executing: {action}")
    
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
        """Handle speech finished"""
        self.voice_sphere.set_speaking_state(False)
    
    @pyqtSlot(object)
    def handle_voice_event(self, event: VoiceEvent):
        """Handle voice events"""
        if event.event_type == 'wake_word':
            self.voice_sphere.trigger_wake_word_detection(event.data)
        elif event.event_type == 'command':
            self.conversation.add_message(event.data, "user", is_voice=True)
    
    @pyqtSlot(str)
    def handle_action_started(self, description: str):
        """Handle action start"""
        self.voice_sphere.set_executing_state(True, description)
        self.add_action_log(f"Started: {description}")
    
    @pyqtSlot(bool, str)
    def handle_action_completed(self, success: bool, result: str):
        """Handle action completion"""
        self.voice_sphere.set_executing_state(False)
        status = "✅ Success" if success else "❌ Failed"
        self.add_action_log(f"{status}: {result}")
    
    @pyqtSlot()
    def handle_thinking_started(self):
        """Handle AI thinking start"""
        self.voice_sphere.set_thinking_state(True)
    
    @pyqtSlot()
    def handle_thinking_finished(self):
        """Handle AI thinking finished"""
        self.voice_sphere.set_thinking_state(False)
    
    def closeEvent(self, event):
        """Handle application close"""
        print("🛑 Shutting down Ultimate Jarvis...")
        
        # Cleanup all systems
        if self.audio_handler:
            self.audio_handler.cleanup()
        
        if self.ai_worker:
            self.ai_worker.cleanup()
            self.ai_worker.quit()
            self.ai_worker.wait(3000)
        
        event.accept()
        print("👋 Ultimate Jarvis shutdown complete!")


def main():
    """Main application entry point"""
    suppress_all_warnings()
    
    app = QApplication(sys.argv)
    app.setApplicationName("Ultimate Jarvis AI Agent")
    app.setOrganizationName("Ultimate AI Systems")
    
    # Create and show main window
    window = UltimateJarvisMainWindow()
    window.show()
    
    print("🚀 ULTIMATE JARVIS AI LAUNCHED!")
    print("✨ Features: OpenAI Integration, Real System Control, Advanced Voice Sphere")
    print("💡 Don't forget to set your OpenAI API key for full functionality!")
    
    # Start event loop
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()