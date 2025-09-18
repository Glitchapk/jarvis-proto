# Jarvis AI Agent - Modern GUI Interface

A professional, real-time graphical user interface for the Jarvis AI Agent built with PyQt5. This GUI provides an intuitive and responsive way to interact with the AI assistant while showcasing its continuous listening and processing capabilities.

## 🎨 **Interface Overview**

### **Main Window Features**
- **Real-time Voice Visualization**: Animated display showing audio levels and wake word detection
- **Chat Interface**: Modern conversation view with voice/text message differentiation
- **System Status Dashboard**: Live monitoring of AI components and performance metrics
- **Professional Styling**: Dark theme with consistent modern design elements

### **Key Components**

#### **Voice Visualization Widget**
- Real-time audio level visualization with concentric circles
- Wake word detection animations with green flash effect
- LISTENING/IDLE state indicators
- Smooth 20 FPS animations for professional feel

#### **Conversation Interface**
- Chat-style message display with timestamps
- Voice (🎤) and text (💬) message differentiation  
- Color-coded responses (User: blue, AI: teal, System: contextual)
- Processing time display for performance monitoring
- Text input with send button for manual interaction

#### **System Status Panel**
- Real-time indicators for system health (running, voice, memory, etc.)
- Performance metrics (response time, queue sizes, total responses)
- Active plugins list with status indicators
- Auto-updating every second for live monitoring

#### **Settings Dialog**
- Tabbed interface for different configuration categories
- Voice settings (wake word, threshold, speech rate, continuous listening)
- System settings (real-time mode, response timeout, context size)
- Live preview of setting changes

## 🚀 **Usage**

### **Quick Start**
```bash
# Launch with dependency checking
python launch_gui.py

# Or launch directly (if dependencies are installed)
python jarvis_gui.py
```

### **GUI Controls**

#### **Voice Control Panel**
- **Start/Stop Listening**: Toggle real-time continuous processing mode
- **Test Voice**: Verify microphone and speaker functionality
- **Voice Visualization**: Shows audio input levels and wake word detection

#### **System Control Panel**
- **Settings**: Open configuration dialog for system parameters
- **Clear Conversation**: Reset conversation history
- **Performance Report**: View detailed system performance metrics

#### **Menu Bar Options**
- **File Menu**: Settings access and application exit
- **View Menu**: Conversation management and performance reports  
- **Help Menu**: About dialog with version information

### **Real-time Interaction**
1. **Voice Mode**: Say "Jarvis" followed by your command
2. **Text Mode**: Type messages in the input field and press Enter
3. **Mixed Mode**: Seamlessly switch between voice and text input

## 🛠 **Technical Architecture**

### **Threading Model**
- **Main Thread**: UI updates and user interaction
- **AI Worker Thread**: Background AI processing to keep UI responsive
- **Voice Processing**: Continuous audio capture and recognition
- **Signal/Slot System**: Thread-safe communication between components

### **Key Classes**

#### **JarvisMainWindow**
- Main application window and primary UI coordinator
- Manages all child widgets and handles user interactions
- Integrates with AICore through worker thread

#### **VoiceVisualizationWidget**
- Custom QPainter-based visualization of voice input
- Real-time audio level display with color-coded zones
- Wake word detection animations

#### **ConversationWidget**  
- HTML-formatted chat interface for conversation display
- Handles both voice transcripts and text messages
- Automatic scrolling and timestamp integration

#### **SystemStatusWidget**
- Live system monitoring with performance indicators
- Plugin status tracking and health reporting
- Auto-refreshing metrics display

#### **AIWorkerThread**
- Background thread for AI processing operations
- Event-driven voice processing integration
- Thread-safe signal emission for UI updates

### **Event Flow**
1. **Voice Detection**: Background audio monitoring detects wake word
2. **Signal Emission**: VoiceEvent emitted from worker thread  
3. **UI Update**: Main thread updates visualization and conversation
4. **Processing**: Query processed asynchronously in worker thread
5. **Response**: AI response displayed in conversation interface

## 🎨 **Visual Design**

### **Color Scheme**
- **Background**: Dark theme (`#2b2b2b`, `#333333`)
- **Text**: White (`#ffffff`) with contextual colors
- **Accent Blue**: `#0078d4` for primary actions
- **Success Green**: `#28a745` for positive states
- **Warning Orange**: `#ff8c00` for cautions
- **Error Red**: `#dc3545` for errors

### **Typography**
- **Primary Font**: System default for UI elements
- **Monospace Font**: 'Consolas' for conversation and code display
- **Font Sizes**: Responsive scaling from 10px (details) to 16px (status)

### **Animations**
- **Voice Visualization**: Smooth audio level animations at 20 FPS
- **Wake Word Detection**: Fade-in/out flash effects
- **Status Updates**: Smooth transitions for state changes

## 🔧 **Customization**

### **Adding New Widgets**
```python
# Example: Custom plugin status widget
class MyPluginWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        # Add your custom UI elements
        
# Integrate into main window
right_layout.addWidget(MyPluginWidget())
```

### **Extending Settings Dialog**
```python
# Add new settings tab
settings_tab = QWidget()
settings_layout = QFormLayout(settings_tab)

# Add settings controls
my_setting = QCheckBox()
settings_layout.addRow("My Setting:", my_setting)

tabs.addTab(settings_tab, "My Settings")
```

### **Custom Styling**
```python
# Apply custom stylesheet
widget.setStyleSheet("""
    QWidget {
        background-color: #custom_color;
        color: #text_color;
        border-radius: 5px;
    }
""")
```

## 🚨 **Error Handling**

### **Graceful Degradation**
- GUI continues to function even if AI backend is unavailable
- Visual indicators show component status (green=active, red=inactive)
- Error messages displayed in conversation interface
- Automatic fallbacks for missing dependencies

### **User Feedback**
- Status bar shows current system state and error messages  
- Conversation interface displays system messages with context
- Performance dialog shows detailed diagnostics
- Settings validation with immediate feedback

## 🧪 **Testing**

### **Component Testing**
```python
# Test voice visualization
voice_viz = VoiceVisualizationWidget()
voice_viz.set_audio_level(0.5)  # 50% level
voice_viz.trigger_wake_word_detection()

# Test conversation interface  
conversation = ConversationWidget()
conversation.add_user_message("Test message", is_voice=True)
conversation.add_ai_message("Response", processing_time=0.5)
```

### **Integration Testing**
- Launch GUI with `launch_gui.py` for dependency verification
- Use "Test Voice" button to verify audio system integration
- Monitor performance metrics in real-time during operation

## 🔍 **Troubleshooting**

### **Common Issues**

#### **GUI Won't Launch**
```bash
# Check dependencies
python launch_gui.py

# Manual dependency check
pip install PyQt5 SpeechRecognition pyttsx3
```

#### **Voice Visualization Not Working**
- Verify microphone permissions in system settings
- Check audio device configuration in GUI settings
- Test with "Test Voice" button in voice control panel

#### **AI Backend Connection Issues**
- Check console output for initialization errors
- Verify all Jarvis modules are properly installed
- Use Performance Report to diagnose backend issues

#### **Performance Issues**
- Monitor task queue sizes in system status panel
- Check memory usage in performance report
- Adjust worker thread count in advanced settings

### **Debug Mode**
```bash
# Launch with debug logging
python jarvis_gui.py --log-level DEBUG

# Check log files
cat logs/jarvis.log
```

## 🎯 **Best Practices**

### **UI Responsiveness**
- Always use worker threads for AI processing
- Keep UI updates on main thread only
- Use signals/slots for thread communication
- Implement progress indicators for long operations

### **User Experience**
- Provide immediate visual feedback for user actions
- Show processing states clearly (listening, processing, responding)
- Use consistent styling and color schemes
- Implement keyboard shortcuts for common actions

### **Error Recovery**
- Display user-friendly error messages
- Provide suggestions for resolving issues
- Maintain UI functionality during backend failures
- Log detailed error information for debugging

## 📈 **Performance Characteristics**

### **Resource Usage**
- **Memory**: ~50-100MB base GUI + AI backend requirements
- **CPU**: <5% for GUI updates, variable for AI processing  
- **GPU**: Minimal (only for UI rendering)

### **Response Times**
- **Voice Visualization**: <50ms update latency
- **UI Updates**: <16ms (60 FPS target)
- **Voice Processing**: Sub-second wake word detection
- **AI Response**: Variable based on query complexity

## 🔮 **Future Enhancements**

### **Planned Features**
- **Multi-language Support**: Internationalization for global users
- **Custom Themes**: User-selectable color schemes and layouts
- **Plugin Management UI**: Visual plugin installation and configuration
- **Advanced Voice Features**: Speaker recognition, voice training
- **Mobile Companion**: Remote control via mobile app

### **Architecture Improvements**
- **WebSocket Integration**: Real-time web interface option
- **Plugin Widgets**: Dynamic UI elements from plugins
- **Advanced Analytics**: Detailed usage and performance analytics
- **Cloud Sync**: Settings and conversation sync across devices

## 📄 **License**

This GUI is part of the Jarvis AI Agent project and follows the same MIT License terms as the main project.

---

**🤖 Built with ❤️ for the Jarvis AI Agent Community**