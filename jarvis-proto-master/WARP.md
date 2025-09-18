# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Repository Overview

This is **Jarvis AI Agent** - a modular Python-based AI assistant with voice interaction, web search, image processing, and an extensible plugin system. The architecture emphasizes graceful degradation when optional dependencies are missing.

## Essential Commands

### Setup & Environment
```bash
# Install dependencies
pip install -r requirements.txt

# Run the agent (real-time mode - default)
python main.py

# Run in legacy mode
python main.py --legacy

# Launch modern GUI interface
python launch_gui.py
# or directly: python jarvis_gui.py

# Run with specific commands
python main.py --command "search for artificial intelligence"
python main.py --status
python main.py --performance  # Detailed real-time metrics
python main.py --test-voice
```

### Development Commands
```bash
# Development tools (mentioned in README)
pip install pytest black flake8

# Run tests
pytest tests/

# Format code
black src/

# Lint code
flake8 src/

# Check logs
cat logs/jarvis.log
```

## Architecture Overview

### Core Components

**Main Orchestrator**: `src/core.py` - `AICore`
- **Real-time Event Processor**: Async task queue with priority handling
- **Voice Event Handler**: Immediate response to wake word/command events
- **Low-latency Pipeline**: Sub-second response times with performance monitoring
- **Dual Mode**: Supports both real-time and legacy processing modes
- **Graceful Degradation**: Automatic fallbacks when components unavailable

**Voice System**: `src/voice_controller.py` - `VoiceController`
- **Real-time**: Continuous audio capture with background threads
- **Wake Word Detection**: Streaming recognition with confidence scoring
- **Event-driven**: Emits VoiceEvents for immediate processing
- **Async TTS**: Non-blocking text-to-speech with response queuing
- **Legacy Support**: Traditional listen/speak methods for backward compatibility

**Image Processing**: `src/image_processing.py` - `ImageAnalyzer`
- Face detection/recognition (face_recognition, DeepFace)
- Object classification (MobileNetV2)
- Video processing capabilities (OpenCV)

**Plugin System**: `src/plugins/` directory
- Base class: `Plugin` (abstract base in `__init__.py`)
- Manager: `PluginManager` for registration and execution
- Built-in plugins: `WebSearchPlugin`, `WikipediaPlugin`

**Configuration**: `config/config.py` - `Config`
- Hierarchical config: defaults → JSON file → environment variables
- Dot notation access (e.g., `config.get('voice.wake_word')`)
- Auto-creates `config/settings.json` on first run

**GUI Interface**: `jarvis_gui.py` - `JarvisMainWindow`
- **Modern PyQt5 Interface**: Professional dark-themed GUI with real-time visualizations
- **Voice Visualization**: Animated audio level display with wake word detection
- **Chat Interface**: Conversation view with voice/text differentiation and timestamps
- **System Dashboard**: Live status monitoring and performance metrics
- **Settings Management**: Tabbed configuration interface with live preview

### Data Flow Architecture

**Real-time Mode (Default)**:
1. **Continuous Listening**: Background audio capture and wake word detection
2. **Event-driven Processing**: Voice events trigger immediate async query processing
3. **Concurrent Execution**: Multiple processing threads handle tasks by priority
4. **Streaming Response**: TTS responses queued and played without blocking
5. **Low-latency Storage**: Memory operations handled asynchronously

**Legacy Mode**:
1. **Input Processing**: Voice → Text OR Direct Text Input
2. **Query Routing**: Core analyzes query and routes to appropriate plugin/handler
3. **Plugin Execution**: WebSearch, Wikipedia, Memory retrieval, etc.
4. **Response Generation**: Plugin output → Context storage → Voice/Text output
5. **Memory Storage**: All interactions stored in ChromaDB (with fallback to in-memory)

### Dependency Management Strategy

The codebase uses **optional dependencies with graceful degradation**:
- Core functionality works with minimal deps (speech_recognition, pyttsx3, requests)
- Advanced features require additional packages (tensorflow, chromadb, face_recognition)
- Each module checks for dependencies and disables features if missing
- Always provides fallback behaviors (e.g., text I/O when voice unavailable)

## Key Architectural Patterns

### Plugin Registration Flow
```python
# In src/core.py AICore._register_plugins()
web_search = WebSearchPlugin()
self.plugin_manager.register_plugin("web_search", web_search, ["search", "google"])
```

### Configuration Access Pattern
```python
# Throughout codebase
from config.config import config
wake_word = config.get('voice.wake_word', 'jarvis')
# Real-time settings
continuous_listening = config.get('voice.continuous_listening', True)
low_latency_mode = config.get('voice.low_latency_mode', True)
```

### Graceful Degradation Pattern
```python
# Common pattern across modules
try:
    import optional_library
    FEATURE_AVAILABLE = True
except ImportError:
    FEATURE_AVAILABLE = False
    logging.warning("Feature disabled due to missing dependency")
```

### Memory Storage Integration
- `PersistentKnowledgeBase` in `core.py` handles both ChromaDB and fallback storage
- All user interactions automatically stored with semantic search capability
- Context maintained across conversation turns

## Development Insights

### Adding New Plugins
1. Extend `src.plugins.Plugin` base class
2. Implement `process(self, data)` method
3. Register in `AICore._register_plugins()` with aliases
4. Plugin automatically appears in help/status output

### Configuration Extensions
- Add defaults in `config.py` `_default_config()`
- Access via dot notation: `config.get('new.section.value')`
- Environment variables: `JARVIS_SERVICE_API_KEY`

### Testing Voice Features
- Use `python main.py --test-voice` to verify microphone/speakers
- Use `python main.py --performance` for real-time performance metrics
- Test real-time mode: `python test_real_time.py`
- Launch GUI: `python launch_gui.py` (with dependency checking)
- Voice system falls back to text I/O automatically
- Wake word detection uses fuzzy matching for better accuracy

### GUI Development
- **Main GUI**: `jarvis_gui.py` - Complete PyQt5 interface
- **GUI Utilities**: `gui_utils.py` - Additional widgets and components
- **Launcher**: `launch_gui.py` - Dependency checking and easy startup
- **Documentation**: `GUI_README.md` - Comprehensive GUI documentation
- **Threading**: GUI uses worker threads to maintain responsiveness
- **Real-time Updates**: Live system status and performance monitoring

### Debugging
- Logs written to `logs/jarvis.log`
- Use `--log-level DEBUG` for verbose output
- Status command shows all component availability: `python main.py --status`

## Common Development Patterns

### Error Handling
- All modules use comprehensive try/catch with logging
- Graceful degradation preferred over hard failures
- User-friendly error messages in responses

### Logging Strategy
- Module-level loggers throughout
- Info level for user actions, Debug for internal state
- Both file and console output configured in `main.py`

### Async vs Sync
- Currently synchronous architecture
- Voice processing blocks on recognition/synthesis
- Plugin execution is sequential

## Important Notes for WARP

- **Real-time by Default**: System now operates in continuous listening mode with sub-second response times
- **Thread-safe Architecture**: Multiple concurrent processing threads - be aware of shared state
- **Performance Critical**: Voice processing happens in background threads - avoid blocking operations
- **Event-driven Design**: Voice events trigger immediate async processing via callback system
- **Windows Compatibility**: Project runs on Windows with PowerShell (as evidenced by environment)
- **Dependency Flexibility**: Many features optional - graceful degradation when missing
- **Configuration First**: Check `config/settings.json` and environment variables before hardcoding
- **Plugin Architecture**: Extend via plugins rather than modifying core
- **Memory System**: All interactions stored automatically with async processing
- **Low-latency Focus**: Monitor response times via `get_performance_summary()`

When modifying this codebase:
1. **Maintain real-time performance** - avoid blocking calls in event handlers
2. **Use async patterns** - leverage the RealTimeEventProcessor for heavy operations  
3. **Preserve backward compatibility** - legacy mode must continue working
4. **Monitor performance** - new features should not increase latency significantly
