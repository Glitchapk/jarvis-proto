# 🤖 Jarvis AI Agent

A modular AI assistant inspired by the Marvel character, built with Python. Features voice interaction, web search, image processing, and an extensible plugin system.

## ✨ Features

- **🎤 Voice Interaction**: Wake word detection ("Jarvis") with speech recognition and text-to-speech
- **🔍 Web Search**: Google search with content summarization and Wikipedia lookup
- **👁️ Image Processing**: Face detection, recognition, and object classification using computer vision
- **🧠 Persistent Memory**: Vector-based memory storage with semantic search using ChromaDB
- **🔌 Plugin System**: Extensible architecture for adding new capabilities
- **⚙️ Configuration Management**: Centralized configuration with environment variable support
- **🛡️ Graceful Degradation**: Works even when optional dependencies are missing

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Microphone and speakers (for voice interaction)
- Internet connection (for web search features)

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd jarvis-ai-agent
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run Jarvis**:
   ```bash
   python main.py
   ```

### Basic Usage

```bash
# Start interactive mode (default)
python main.py

# Run a single command
python main.py --command "search for artificial intelligence"

# Check system status
python main.py --status

# Test voice system
python main.py --test-voice
```

## 📁 Project Structure

```
jarvis-ai-agent/
├── main.py                 # Main entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── .gitignore             # Git ignore rules
├── config/
│   ├── config.py          # Configuration management
│   └── settings.json      # Configuration file (auto-created)
├── src/
│   ├── core.py            # Main AI orchestrator
│   ├── voice_controller.py # Voice input/output handling
│   ├── image_processing.py # Computer vision capabilities
│   └── plugins/           # Plugin system
│       ├── __init__.py    # Plugin base classes
│       ├── plugin_manager.py # Plugin management
│       └── web_search.py  # Web search plugins
├── tests/                 # Unit tests (future)
└── logs/                  # Log files (auto-created)
```

## 🎯 Core Components

### Voice Controller
- **Speech Recognition**: Converts speech to text using Google Speech API
- **Text-to-Speech**: Converts text to speech with customizable voice properties
- **Wake Word Detection**: Listens for "Jarvis" to activate
- **Fallback Support**: Gracefully falls back to text input/output when voice hardware isn't available

### Image Processing
- **Face Detection**: Locate faces in images using face_recognition library
- **Face Analysis**: Analyze age, gender, emotion using DeepFace
- **Object Classification**: Identify objects using MobileNetV2
- **Screenshot Capture**: Take and process screenshots

### Knowledge Base
- **Persistent Memory**: Store and retrieve information using ChromaDB
- **Vector Embeddings**: Semantic search using sentence transformers
- **Context Management**: Maintain conversation history
- **Fallback Storage**: Simple in-memory storage when ChromaDB isn't available

### Plugin System
- **Modular Architecture**: Easy to add new capabilities
- **Web Search**: Google search with content extraction and summarization  
- **Wikipedia**: Direct Wikipedia article lookup
- **Plugin Manager**: Register, enable/disable, and manage plugins

## ⚙️ Configuration

Jarvis uses a hierarchical configuration system:

1. **Default values** in `config/config.py`
2. **Configuration file** at `config/settings.json` (auto-created)
3. **Environment variables** for sensitive data

### Environment Variables

```bash
# API Keys (optional)
export JARVIS_OPENAI_API_KEY="your-key-here"
export JARVIS_GOOGLE_API_KEY="your-key-here"

# Database connections
export JARVIS_REDIS_URL="redis://localhost:6379"
export JARVIS_NEO4J_URL="bolt://localhost:7687"
```

### Configuration Example

```json
{
  "voice": {
    "wake_word": "jarvis",
    "timeout": 5,
    "speech_rate": 200
  },
  "plugins": {
    "web_search": {
      "enabled": true,
      "max_results": 3
    },
    "wikipedia": {
      "enabled": true,
      "max_sentences": 2
    }
  }
}
```

## 🔧 Dependencies

### Core Dependencies (Required)
- `SpeechRecognition`: Voice input
- `pyttsx3`: Text-to-speech
- `requests`: HTTP requests
- `beautifulsoup4`: Web scraping
- `numpy`: Numerical computing

### Optional Dependencies
- `tensorflow`: Image classification
- `face-recognition`: Face detection
- `deepface`: Advanced face analysis
- `chromadb`: Vector database for memory
- `sentence-transformers`: Text embeddings
- `redis`: Message queue and caching
- `wikipedia`: Wikipedia API

### System Dependencies

#### Windows
```bash
# No additional system dependencies required
```

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install python3-dev portaudio19-dev
```

#### macOS
```bash
brew install portaudio
```

## 🎮 Usage Examples

### Voice Commands
- "Jarvis, search for artificial intelligence"
- "Jarvis, what is machine learning on Wikipedia"
- "Jarvis, what do you remember about Python programming"
- "Jarvis, help" or "what can you do"

### Text Commands
```bash
# Web search
python main.py -c "search for climate change"

# Wikipedia lookup
python main.py -c "wikipedia quantum computing"

# Memory queries
python main.py -c "what do you remember about AI"

# System help
python main.py -c "help"
```

## 🔌 Creating Plugins

Create custom plugins by extending the `Plugin` base class:

```python
from src.plugins import Plugin

class MyCustomPlugin(Plugin):
    def __init__(self):
        super().__init__("MyCustomPlugin")
    
    def process(self, data: str) -> str:
        # Your plugin logic here
        return f"Processed: {data}"

# Register the plugin
plugin_manager.register_plugin("my_plugin", MyCustomPlugin())
```

## 🐛 Troubleshooting

### Voice Recognition Issues
- **Microphone not detected**: Check system audio settings
- **Speech not recognized**: Speak clearly, reduce background noise
- **No audio output**: Check speakers/headphones, verify pyttsx3 installation

### Dependency Issues
- **Import errors**: Run `pip install -r requirements.txt`
- **TensorFlow issues**: Install specific version for your system
- **Face recognition fails**: Install cmake and dlib system packages

### Common Solutions
```bash
# Reinstall dependencies
pip uninstall -r requirements.txt -y
pip install -r requirements.txt

# Check system status
python main.py --status

# Enable debug logging
python main.py --log-level DEBUG
```

## 📝 Logging

Logs are automatically created in the `logs/` directory:
- `logs/jarvis.log`: Main application log
- Console output for immediate feedback

Log levels: `DEBUG`, `INFO`, `WARNING`, `ERROR`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

### Development Setup
```bash
# Install development dependencies
pip install -r requirements.txt
pip install pytest black flake8

# Run tests
pytest tests/

# Format code
black src/

# Lint code
flake8 src/
```

## 📊 System Requirements

### Minimum Requirements
- **OS**: Windows 10, macOS 10.14, Ubuntu 18.04
- **RAM**: 4GB (8GB recommended)
- **Storage**: 2GB free space
- **Python**: 3.8+

### Recommended Requirements
- **RAM**: 8GB+ (for ML models)
- **GPU**: CUDA-compatible (for faster image processing)
- **Microphone**: USB or built-in microphone
- **Internet**: Broadband connection for web features

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🎯 Roadmap

- [ ] **Advanced NLP**: Integration with large language models (GPT, Claude)
- [ ] **Home Automation**: Smart home device control
- [ ] **Calendar Integration**: Schedule management and reminders
- [ ] **Multi-language Support**: Support for multiple languages
- [ ] **Mobile App**: Android/iOS companion app
- [ ] **Plugin Marketplace**: Community plugin sharing
- [ ] **Cloud Sync**: Multi-device synchronization

## ⚠️ Disclaimer

This is an educational project inspired by fictional AI assistants. It's not affiliated with Marvel or any commercial AI assistant. Use responsibly and respect privacy when processing voice and image data.

## 🙏 Acknowledgments

- OpenAI for inspiration and AI research
- The Python community for excellent libraries
- Marvel for the iconic Jarvis character
- All contributors and users of this project

---

**Made with ❤️ by the Jarvis AI Team**