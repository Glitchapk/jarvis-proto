#!/usr/bin/env python3
"""
GUI Utilities and Additional Components for Jarvis AI Agent
"""
import sys
import os
from typing import List, Dict, Any, Optional
from datetime import datetime

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QTextEdit, QProgressBar,
    QFrame, QScrollArea, QGroupBox, QDialog,
    QDialogButtonBox, QTabWidget, QListWidget,
    QListWidgetItem, QTreeWidget, QTreeWidgetItem,
    QSlider, QSpinBox, QCheckBox, QComboBox
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt5.QtGui import QFont, QColor, QPainter, QPen, QBrush


class AudioLevelMeter(QWidget):
    """Audio level meter widget with VU-style visualization"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(20, 200)
        self.setMaximumWidth(30)
        
        self.level = 0.0  # 0.0 to 1.0
        self.peak_level = 0.0
        self.peak_hold_timer = 0
        
        # Update timer for peak hold
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_peak_hold)
        self.update_timer.start(50)  # 20 FPS
    
    def set_level(self, level: float):
        """Set the current audio level"""
        self.level = max(0.0, min(1.0, level))
        
        # Update peak hold
        if self.level > self.peak_level:
            self.peak_level = self.level
            self.peak_hold_timer = 30  # Hold for 30 frames (1.5 seconds at 20fps)
        
        self.update()
    
    def update_peak_hold(self):
        """Update peak hold logic"""
        if self.peak_hold_timer > 0:
            self.peak_hold_timer -= 1
        else:
            # Slowly decay peak level
            self.peak_level = max(0.0, self.peak_level - 0.02)
            if self.peak_level > 0:
                self.update()
    
    def paintEvent(self, event):
        """Paint the audio level meter"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        width = rect.width() - 4
        height = rect.height() - 4
        
        # Background
        painter.fillRect(2, 2, width, height, QColor(20, 20, 20))
        painter.setPen(QPen(QColor(100, 100, 100), 1))
        painter.drawRect(2, 2, width, height)
        
        if self.level > 0:
            # Calculate level height
            level_height = int(height * self.level)
            
            # Draw level bars with color gradient
            segment_height = height // 20
            for i in range(20):
                segment_y = height - (i + 1) * segment_height + 2
                
                if segment_y >= height - level_height + 2:
                    # Color based on level
                    if i < 12:  # Green zone
                        color = QColor(0, 255, 0)
                    elif i < 16:  # Yellow zone
                        color = QColor(255, 255, 0)
                    else:  # Red zone
                        color = QColor(255, 0, 0)
                    
                    painter.fillRect(4, segment_y, width - 4, segment_height - 1, color)
        
        # Draw peak hold line
        if self.peak_level > 0:
            peak_y = height - int(height * self.peak_level) + 2
            painter.setPen(QPen(QColor(255, 255, 255), 2))
            painter.drawLine(2, peak_y, width + 2, peak_y)


class PluginStatusWidget(QWidget):
    """Widget for displaying detailed plugin status"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the plugin status interface"""
        layout = QVBoxLayout(self)
        
        # Plugin list
        self.plugin_tree = QTreeWidget()
        self.plugin_tree.setHeaderLabels(["Plugin", "Status", "Info"])
        self.plugin_tree.setStyleSheet("""
            QTreeWidget {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #404040;
                border-radius: 3px;
                font-size: 11px;
            }
            QTreeWidget::item {
                padding: 4px;
            }
            QTreeWidget::item:selected {
                background-color: #0078d4;
            }
        """)
        layout.addWidget(self.plugin_tree)
        
        # Update timer
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_plugin_status)
        self.update_timer.start(2000)  # Update every 2 seconds
    
    def update_plugin_status(self):
        """Update plugin status display"""
        # This would be called by the main window with actual plugin data
        pass
    
    def set_plugin_data(self, plugin_data: Dict[str, Any]):
        """Set plugin data to display"""
        self.plugin_tree.clear()
        
        for plugin_name, info in plugin_data.items():
            item = QTreeWidgetItem(self.plugin_tree)
            item.setText(0, plugin_name)
            item.setText(1, "✅ Active" if info.get('enabled', False) else "❌ Inactive")
            item.setText(2, info.get('description', 'No description'))
            
            # Add sub-items for plugin details
            if 'dependencies' in info:
                deps_item = QTreeWidgetItem(item)
                deps_item.setText(0, "Dependencies")
                
                for dep, available in info['dependencies'].items():
                    dep_item = QTreeWidgetItem(deps_item)
                    dep_item.setText(0, dep)
                    dep_item.setText(1, "✅ Available" if available else "❌ Missing")


class ConversationExportDialog(QDialog):
    """Dialog for exporting conversation history"""
    
    def __init__(self, conversation_data: List[Dict], parent=None):
        super().__init__(parent)
        self.conversation_data = conversation_data
        self.setWindowTitle("Export Conversation")
        self.setMinimumSize(400, 300)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the export dialog"""
        layout = QVBoxLayout(self)
        
        # Format selection
        format_group = QGroupBox("Export Format")
        format_layout = QVBoxLayout(format_group)
        
        self.format_combo = QComboBox()
        self.format_combo.addItems(["Plain Text", "JSON", "HTML", "CSV"])
        format_layout.addWidget(self.format_combo)
        
        layout.addWidget(format_group)
        
        # Options
        options_group = QGroupBox("Options")
        options_layout = QVBoxLayout(options_group)
        
        self.include_timestamps = QCheckBox("Include timestamps")
        self.include_timestamps.setChecked(True)
        options_layout.addWidget(self.include_timestamps)
        
        self.include_system_messages = QCheckBox("Include system messages")
        self.include_system_messages.setChecked(False)
        options_layout.addWidget(self.include_system_messages)
        
        layout.addWidget(options_group)
        
        # Preview
        preview_group = QGroupBox("Preview")
        preview_layout = QVBoxLayout(preview_group)
        
        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setMaximumHeight(150)
        self.preview_text.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #404040;
                border-radius: 3px;
                font-family: 'Consolas', monospace;
                font-size: 10px;
            }
        """)
        preview_layout.addWidget(self.preview_text)
        
        layout.addWidget(preview_group)
        
        # Update preview when format changes
        self.format_combo.currentTextChanged.connect(self.update_preview)
        self.include_timestamps.toggled.connect(self.update_preview)
        self.include_system_messages.toggled.connect(self.update_preview)
        
        # Button box
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        # Initial preview update
        self.update_preview()
    
    def update_preview(self):
        """Update the export preview"""
        format_type = self.format_combo.currentText()
        include_ts = self.include_timestamps.isChecked()
        include_sys = self.include_system_messages.isChecked()
        
        preview_data = self.conversation_data[:3]  # Show first 3 items
        
        if format_type == "Plain Text":
            text = self.format_as_text(preview_data, include_ts, include_sys)
        elif format_type == "JSON":
            text = self.format_as_json(preview_data, include_ts, include_sys)
        elif format_type == "HTML":
            text = self.format_as_html(preview_data, include_ts, include_sys)
        elif format_type == "CSV":
            text = self.format_as_csv(preview_data, include_ts, include_sys)
        else:
            text = "Format not supported"
        
        text += "\n\n... (preview of first 3 items)"
        self.preview_text.setPlainText(text)
    
    def format_as_text(self, data: List[Dict], include_ts: bool, include_sys: bool) -> str:
        """Format conversation as plain text"""
        lines = []
        for item in data:
            if not include_sys and item.get('type') == 'system':
                continue
            
            line = f"{item['speaker']}: {item['message']}"
            if include_ts:
                line = f"[{item['timestamp']}] {line}"
            lines.append(line)
        
        return "\n".join(lines)
    
    def format_as_json(self, data: List[Dict], include_ts: bool, include_sys: bool) -> str:
        """Format conversation as JSON"""
        import json
        filtered_data = []
        
        for item in data:
            if not include_sys and item.get('type') == 'system':
                continue
            
            export_item = {
                'speaker': item['speaker'],
                'message': item['message']
            }
            
            if include_ts:
                export_item['timestamp'] = item['timestamp']
            
            filtered_data.append(export_item)
        
        return json.dumps(filtered_data, indent=2)
    
    def format_as_html(self, data: List[Dict], include_ts: bool, include_sys: bool) -> str:
        """Format conversation as HTML"""
        lines = ["<html><body><h2>Jarvis Conversation</h2>"]
        
        for item in data:
            if not include_sys and item.get('type') == 'system':
                continue
            
            timestamp = f"<small>{item['timestamp']}</small><br>" if include_ts else ""
            speaker_class = item['speaker'].lower().replace(' ', '_')
            
            lines.append(f'<div class="{speaker_class}">')
            lines.append(timestamp)
            lines.append(f"<strong>{item['speaker']}:</strong> {item['message']}")
            lines.append("</div><br>")
        
        lines.append("</body></html>")
        return "\n".join(lines)
    
    def format_as_csv(self, data: List[Dict], include_ts: bool, include_sys: bool) -> str:
        """Format conversation as CSV"""
        import csv
        import io
        
        output = io.StringIO()
        
        fieldnames = ['speaker', 'message']
        if include_ts:
            fieldnames.insert(0, 'timestamp')
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        
        for item in data:
            if not include_sys and item.get('type') == 'system':
                continue
            
            row = {
                'speaker': item['speaker'],
                'message': item['message']
            }
            
            if include_ts:
                row['timestamp'] = item['timestamp']
            
            writer.writerow(row)
        
        return output.getvalue()
    
    def get_export_data(self) -> str:
        """Get the formatted export data"""
        format_type = self.format_combo.currentText()
        include_ts = self.include_timestamps.isChecked()
        include_sys = self.include_system_messages.isChecked()
        
        if format_type == "Plain Text":
            return self.format_as_text(self.conversation_data, include_ts, include_sys)
        elif format_type == "JSON":
            return self.format_as_json(self.conversation_data, include_ts, include_sys)
        elif format_type == "HTML":
            return self.format_as_html(self.conversation_data, include_ts, include_sys)
        elif format_type == "CSV":
            return self.format_as_csv(self.conversation_data, include_ts, include_sys)
        else:
            return ""


class AdvancedSettingsWidget(QWidget):
    """Advanced settings widget with more detailed configuration options"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the advanced settings interface"""
        layout = QVBoxLayout(self)
        
        # Create tabs for different setting categories
        tabs = QTabWidget()
        
        # Audio settings
        audio_tab = QWidget()
        audio_layout = QVBoxLayout(audio_tab)
        
        # Audio device selection
        device_group = QGroupBox("Audio Devices")
        device_layout = QGridLayout(device_group)
        
        device_layout.addWidget(QLabel("Input Device:"), 0, 0)
        self.input_device_combo = QComboBox()
        self.input_device_combo.addItems(["Default", "Microphone (USB)", "Built-in Microphone"])
        device_layout.addWidget(self.input_device_combo, 0, 1)
        
        device_layout.addWidget(QLabel("Output Device:"), 1, 0)
        self.output_device_combo = QComboBox()
        self.output_device_combo.addItems(["Default", "Speakers", "Headphones"])
        device_layout.addWidget(self.output_device_combo, 1, 1)
        
        audio_layout.addWidget(device_group)
        
        # Audio levels
        levels_group = QGroupBox("Audio Levels")
        levels_layout = QGridLayout(levels_group)
        
        levels_layout.addWidget(QLabel("Input Gain:"), 0, 0)
        self.input_gain_slider = QSlider(Qt.Horizontal)
        self.input_gain_slider.setRange(0, 100)
        self.input_gain_slider.setValue(50)
        levels_layout.addWidget(self.input_gain_slider, 0, 1)
        
        levels_layout.addWidget(QLabel("Output Volume:"), 1, 0)
        self.output_volume_slider = QSlider(Qt.Horizontal)
        self.output_volume_slider.setRange(0, 100)
        self.output_volume_slider.setValue(75)
        levels_layout.addWidget(self.output_volume_slider, 1, 1)
        
        audio_layout.addWidget(levels_group)
        
        tabs.addTab(audio_tab, "Audio")
        
        # Performance settings
        perf_tab = QWidget()
        perf_layout = QVBoxLayout(perf_tab)
        
        # Threading settings
        thread_group = QGroupBox("Threading")
        thread_layout = QGridLayout(thread_group)
        
        thread_layout.addWidget(QLabel("Worker Threads:"), 0, 0)
        self.worker_threads_spin = QSpinBox()
        self.worker_threads_spin.setRange(1, 8)
        self.worker_threads_spin.setValue(4)
        thread_layout.addWidget(self.worker_threads_spin, 0, 1)
        
        thread_layout.addWidget(QLabel("Queue Size:"), 1, 0)
        self.queue_size_spin = QSpinBox()
        self.queue_size_spin.setRange(10, 500)
        self.queue_size_spin.setValue(100)
        thread_layout.addWidget(self.queue_size_spin, 1, 1)
        
        perf_layout.addWidget(thread_group)
        
        # Memory settings
        memory_group = QGroupBox("Memory Management")
        memory_layout = QGridLayout(memory_group)
        
        memory_layout.addWidget(QLabel("Memory Limit (MB):"), 0, 0)
        self.memory_limit_spin = QSpinBox()
        self.memory_limit_spin.setRange(100, 4000)
        self.memory_limit_spin.setValue(512)
        memory_layout.addWidget(self.memory_limit_spin, 0, 1)
        
        self.auto_cleanup_check = QCheckBox("Auto cleanup old conversations")
        self.auto_cleanup_check.setChecked(True)
        memory_layout.addWidget(self.auto_cleanup_check, 1, 0, 1, 2)
        
        perf_layout.addWidget(memory_group)
        
        tabs.addTab(perf_tab, "Performance")
        
        # UI settings
        ui_tab = QWidget()
        ui_layout = QVBoxLayout(ui_tab)
        
        # Theme settings
        theme_group = QGroupBox("Appearance")
        theme_layout = QGridLayout(theme_group)
        
        theme_layout.addWidget(QLabel("Theme:"), 0, 0)
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light", "Auto"])
        theme_layout.addWidget(self.theme_combo, 0, 1)
        
        theme_layout.addWidget(QLabel("Font Size:"), 1, 0)
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(8, 24)
        self.font_size_spin.setValue(12)
        theme_layout.addWidget(self.font_size_spin, 1, 1)
        
        self.animations_check = QCheckBox("Enable animations")
        self.animations_check.setChecked(True)
        theme_layout.addWidget(self.animations_check, 2, 0, 1, 2)
        
        ui_layout.addWidget(theme_group)
        
        tabs.addTab(ui_tab, "Interface")
        
        layout.addWidget(tabs)
    
    def get_settings(self) -> Dict[str, Any]:
        """Get current settings values"""
        return {
            # Audio settings
            'audio.input_device': self.input_device_combo.currentText(),
            'audio.output_device': self.output_device_combo.currentText(),
            'audio.input_gain': self.input_gain_slider.value(),
            'audio.output_volume': self.output_volume_slider.value(),
            
            # Performance settings
            'performance.worker_threads': self.worker_threads_spin.value(),
            'performance.queue_size': self.queue_size_spin.value(),
            'performance.memory_limit': self.memory_limit_spin.value(),
            'performance.auto_cleanup': self.auto_cleanup_check.isChecked(),
            
            # UI settings
            'ui.theme': self.theme_combo.currentText(),
            'ui.font_size': self.font_size_spin.value(),
            'ui.animations': self.animations_check.isChecked(),
        }


# Utility functions for GUI components
def create_styled_button(text: str, color: str = "#0078d4") -> QPushButton:
    """Create a styled button with consistent appearance"""
    button = QPushButton(text)
    button.setStyleSheet(f"""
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
    """)
    return button

def create_info_label(text: str, info_type: str = "info") -> QLabel:
    """Create an information label with appropriate styling"""
    label = QLabel(text)
    
    colors = {
        "info": "#0078d4",
        "warning": "#ff8c00",
        "error": "#dc3545",
        "success": "#28a745"
    }
    
    color = colors.get(info_type, "#0078d4")
    
    label.setStyleSheet(f"""
        QLabel {{
            background-color: {color}22;
            color: {color};
            border: 1px solid {color}44;
            border-radius: 4px;
            padding: 6px 8px;
            font-size: 11px;
        }}
    """)
    
    return label