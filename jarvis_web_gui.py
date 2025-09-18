#!/usr/bin/env python3
"""
Jarvis AI Agent - Modern Web-based GUI
Serves HTML interfaces using Flask and integrates with existing AI functionality
"""
import os
import sys
import json
import logging
import threading
import time
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from flask import Flask, render_template, request, jsonify, send_from_directory
    from flask_socketio import SocketIO, emit
    FLASK_AVAILABLE = True
except ImportError:
    print("⚠️  Flask not available. Installing...")
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "flask", "flask-socketio", "--user"])
    try:
        from flask import Flask, render_template, request, jsonify, send_from_directory
        from flask_socketio import SocketIO, emit
        FLASK_AVAILABLE = True
    except ImportError:
        FLASK_AVAILABLE = False
        print("❌ Could not install Flask. Web GUI disabled.")

# Import Jarvis components with enhanced error handling
TF_AVAILABLE = False
try:
    from src.tf_config import initialize as tf_initialize
    tf_initialize()
    TF_AVAILABLE = True
    print("✅ TensorFlow configuration initialized")
except ImportError as e:
    print(f"⚠️  TensorFlow configuration not available: {e}")
except Exception as e:
    print(f"⚠️  TensorFlow initialization failed: {e}")

# Import core components with individual error handling
AI_CORE_AVAILABLE = False
CAMERA_AVAILABLE = False
FACE_ANALYZER_AVAILABLE = False
CONFIG_AVAILABLE = False

try:
    from src.core import AICore
    AI_CORE_AVAILABLE = True
    print("✅ AI Core module loaded")
except ImportError as e:
    print(f"⚠️  AI Core not available: {e}")
except Exception as e:
    print(f"⚠️  AI Core loading failed: {e}")

try:
    from src.camera_manager import CameraManager, CameraConfig
    CAMERA_AVAILABLE = True
    print("✅ Camera Manager loaded")
except ImportError as e:
    print(f"⚠️  Camera Manager not available: {e}")
except Exception as e:
    print(f"⚠️  Camera Manager loading failed: {e}")

try:
    from src.face_analyzer import FaceAnalyzer
    FACE_ANALYZER_AVAILABLE = True
    print("✅ Face Analyzer loaded")
except ImportError as e:
    print(f"⚠️  Face Analyzer not available: {e}")
except Exception as e:
    print(f"⚠️  Face Analyzer loading failed: {e}")

try:
    from config.config import config
    CONFIG_AVAILABLE = True
    print("✅ Configuration loaded")
except ImportError as e:
    print(f"⚠️  Configuration not available: {e}")
except Exception as e:
    print(f"⚠️  Configuration loading failed: {e}")

JARVIS_CORE_AVAILABLE = AI_CORE_AVAILABLE or CAMERA_AVAILABLE or FACE_ANALYZER_AVAILABLE

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JarvisWebServer:
    """Main web server for Jarvis GUI"""
    
    def __init__(self):
        self.app = Flask(__name__, 
                        template_folder='gui_templates',
                        static_folder='gui_static')
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        
        # Jarvis components
        self.ai_core: Optional[AICore] = None
        self.camera_manager: Optional[CameraManager] = None
        self.face_analyzer: Optional[FaceAnalyzer] = None
        
        # System state
        self.system_stats = {
            'status': 'idle',
            'cpu_usage': 0,
            'memory_usage': 0,
            'tasks_completed': 0,
            'messages_received': 0,
            'camera_active': False,
            'voice_active': False,
            'last_command': '',
            'current_mode': 'dashboard'
        }
        
        self.setup_routes()
        self.setup_socketio()
        self.setup_jarvis_components()
        
    def setup_routes(self):
        """Setup Flask routes"""
        
        @self.app.route('/')
        def dashboard():
            """Main dashboard page"""
            return render_template('dashboard.html', stats=self.system_stats)
        
        @self.app.route('/chat')
        def chat():
            """Chat interface page"""
            return render_template('chat.html')
        
        @self.app.route('/voice')
        def voice():
            """Voice interface page"""
            return render_template('voice.html')
        
        @self.app.route('/voice2')
        def voice2():
            """Alternative voice interface page"""
            return render_template('voice2.html')
        
        @self.app.route('/settings')
        def settings():
            """Settings page"""
            return render_template('settings.html')
        
        @self.app.route('/api/status')
        def api_status():
            """API endpoint for system status"""
            return jsonify(self.get_system_status())
        
        @self.app.route('/api/process_command', methods=['POST'])
        def api_process_command():
            """API endpoint to process commands"""
            data = request.get_json()
            command = data.get('command', '')
            return jsonify(self.process_command(command))
        
        @self.app.route('/api/camera/<action>', methods=['POST'])
        def api_camera_control(action):
            """API endpoint for camera control"""
            return jsonify(self.control_camera(action))
        
        @self.app.route('/api/voice/<action>', methods=['POST'])
        def api_voice_control(action):
            """API endpoint for voice control"""
            return jsonify(self.control_voice(action))
    
    def setup_socketio(self):
        """Setup SocketIO event handlers"""
        
        @self.socketio.on('connect')
        def handle_connect():
            logger.info('Client connected')
            emit('status_update', self.get_system_status())
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            logger.info('Client disconnected')
        
        @self.socketio.on('send_command')
        def handle_command(data):
            command = data.get('message', '')
            response = self.process_command(command)
            emit('command_response', response)
        
        @self.socketio.on('start_voice')
        def handle_start_voice():
            result = self.control_voice('start')
            emit('voice_status', result)
        
        @self.socketio.on('stop_voice')
        def handle_stop_voice():
            result = self.control_voice('stop')
            emit('voice_status', result)
        
        @self.socketio.on('camera_action')
        def handle_camera_action(data):
            action = data.get('action', '')
            result = self.control_camera(action)
            emit('camera_status', result)
    
    def setup_jarvis_components(self):
        """Initialize Jarvis AI components with enhanced error handling"""
        if not JARVIS_CORE_AVAILABLE:
            logger.warning("Jarvis core components not available - running in demo mode")
            return
        
        # Initialize AI Core
        if AI_CORE_AVAILABLE:
            try:
                logger.info("Initializing Jarvis AI Core...")
                self.ai_core = AICore()
                logger.info("✅ AI Core initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize AI Core: {e}")
                self.ai_core = None
        else:
            logger.info("💭 AI Core module not available - text processing limited")
            
        # Initialize Camera Manager
        if CAMERA_AVAILABLE:
            try:
                logger.info("Initializing Camera Manager...")
                camera_config = CameraConfig(device_id=0, width=640, height=480, fps=30)
                self.camera_manager = CameraManager(camera_config)
                
                # Test camera availability
                if self.camera_manager.start_camera():
                    logger.info("✅ Camera Manager initialized and camera detected")
                    self.camera_manager.stop_camera()  # Stop for now
                else:
                    logger.warning("⚠️  Camera Manager initialized but no camera detected")
                    
            except Exception as e:
                logger.error(f"Failed to initialize Camera Manager: {e}")
                self.camera_manager = None
        else:
            logger.info("📷 Camera Manager not available - camera features disabled")
            
        # Initialize Face Analyzer
        if FACE_ANALYZER_AVAILABLE:
            try:
                logger.info("Initializing Face Analyzer...")
                self.face_analyzer = FaceAnalyzer(max_workers=1)
                logger.info("✅ Face Analyzer initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Face Analyzer: {e}")
                self.face_analyzer = None
        else:
            logger.info("👤 Face Analyzer not available - face analysis disabled")
            
        # Report final status
        active_components = []
        if self.ai_core:
            active_components.append("AI Core")
        if self.camera_manager:
            active_components.append("Camera")
        if self.face_analyzer:
            active_components.append("Face Analysis")
            
        if active_components:
            logger.info(f"✅ Jarvis components active: {', '.join(active_components)}")
        else:
            logger.warning("⚠️  No Jarvis components available - running in basic web mode")
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status"""
        # Update system stats with real data if available
        try:
            import psutil
            self.system_stats['cpu_usage'] = psutil.cpu_percent(interval=0.1)
            self.system_stats['memory_usage'] = psutil.virtual_memory().percent
        except ImportError:
            # Mock data if psutil not available
            import random
            self.system_stats['cpu_usage'] = random.randint(30, 70)
            self.system_stats['memory_usage'] = random.randint(40, 60)
        
        # Update camera and voice status
        if self.camera_manager:
            self.system_stats['camera_active'] = self.camera_manager.is_running
        
        # Add timestamp
        self.system_stats['timestamp'] = datetime.now().isoformat()
        
        return self.system_stats
    
    def process_command(self, command: str) -> Dict[str, Any]:
        """Process a user command"""
        logger.info(f"Processing command: {command}")
        
        response = {
            'success': True,
            'command': command,
            'response': '',
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            if self.ai_core:
                # Use real AI processing
                ai_response = self.ai_core.process_query(command)
                response['response'] = ai_response
            else:
                # Mock response for demo
                response['response'] = f"I understand you want me to: {command}. This is a demo response."
            
            # Update stats
            self.system_stats['tasks_completed'] += 1
            self.system_stats['last_command'] = command
            self.system_stats['messages_received'] += 1
            
            # Emit real-time update
            self.socketio.emit('status_update', self.get_system_status())
            
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            response['success'] = False
            response['response'] = f"Sorry, I encountered an error: {str(e)}"
        
        return response
    
    def control_camera(self, action: str) -> Dict[str, Any]:
        """Control camera functionality"""
        logger.info(f"Camera action: {action}")
        
        result = {
            'success': True,
            'action': action,
            'message': '',
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            if not self.camera_manager:
                result['success'] = False
                result['message'] = "Camera manager not available"
                return result
            
            if action == 'start':
                success = self.camera_manager.start_camera()
                result['message'] = "Camera started successfully" if success else "Failed to start camera"
                result['success'] = success
                
            elif action == 'stop':
                self.camera_manager.stop_camera()
                result['message'] = "Camera stopped"
                
            elif action == 'snapshot':
                filename = self.camera_manager.save_frame()
                if filename:
                    result['message'] = f"Snapshot saved: {filename}"
                else:
                    result['success'] = False
                    result['message'] = "Failed to save snapshot"
            
            # Update system status
            self.system_stats['camera_active'] = self.camera_manager.is_running if self.camera_manager else False
            self.socketio.emit('status_update', self.get_system_status())
            
        except Exception as e:
            logger.error(f"Camera control error: {e}")
            result['success'] = False
            result['message'] = f"Camera error: {str(e)}"
        
        return result
    
    def control_voice(self, action: str) -> Dict[str, Any]:
        """Control voice functionality"""
        logger.info(f"Voice action: {action}")
        
        result = {
            'success': True,
            'action': action,
            'message': '',
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            if action == 'start':
                # Start voice listening
                if self.ai_core:
                    # Use real voice system
                    result['message'] = "Voice listening started"
                    self.system_stats['voice_active'] = True
                else:
                    # Mock voice system
                    result['message'] = "Voice listening started (demo mode)"
                    self.system_stats['voice_active'] = True
                
            elif action == 'stop':
                # Stop voice listening
                result['message'] = "Voice listening stopped"
                self.system_stats['voice_active'] = False
            
            # Emit status update
            self.socketio.emit('status_update', self.get_system_status())
            
        except Exception as e:
            logger.error(f"Voice control error: {e}")
            result['success'] = False
            result['message'] = f"Voice error: {str(e)}"
        
        return result
    
    def create_templates(self):
        """Create HTML templates from the GUI folder"""
        templates_dir = Path('gui_templates')
        templates_dir.mkdir(exist_ok=True)
        static_dir = Path('gui_static')
        static_dir.mkdir(exist_ok=True)
        
        # Copy and convert HTML files to Flask templates
        gui_mappings = {
            'gui/jarvis_ai_assistant_dashboard/code.html': 'dashboard.html',
            'gui/jarvis_integrated_chat_interface/code.html': 'chat.html',
            'gui/jarvis_voice_command_gui_1/code.html': 'voice.html',
            'gui/jarvis_voice_command_gui_2/code.html': 'voice2.html',
            'gui/jarvis_settings_page/code.html': 'settings.html'
        }
        
        for source_path, template_name in gui_mappings.items():
            try:
                if os.path.exists(source_path):
                    with open(source_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Process HTML for Flask templating
                    processed_content = self.process_html_for_flask(content, template_name)
                    
                    # Write template
                    template_path = templates_dir / template_name
                    with open(template_path, 'w', encoding='utf-8') as f:
                        f.write(processed_content)
                    
                    logger.info(f"Created template: {template_name}")
                else:
                    logger.warning(f"Source file not found: {source_path}")
                    
            except Exception as e:
                logger.error(f"Error processing {source_path}: {e}")
        
        # Create JavaScript API integration file
        self.create_api_js(static_dir)
    
    def process_html_for_flask(self, html_content: str, template_name: str) -> str:
        """Process HTML content for Flask templating"""
        
        # Add SocketIO and API integration
        api_script = """
<script src="https://cdn.socket.io/4.7.4/socket.io.min.js"></script>
<script src="{{ url_for('static', filename='jarvis-api.js') }}"></script>
<script>
    // Initialize Jarvis Web API
    window.JarvisAPI.init();
</script>
"""
        
        # Insert before closing body tag
        if '</body>' in html_content:
            html_content = html_content.replace('</body>', api_script + '\n</body>')
        
        # Add navigation between pages (for dashboard template)
        if template_name == 'dashboard.html':
            nav_links = self.get_navigation_html()
            # Replace existing navigation with dynamic links
            html_content = html_content.replace(
                '<a class="text-sm font-medium text-gray-600 hover:text-primary dark:text-gray-300 dark:hover:text-primary" href="#">Tasks</a>',
                f'<a class="text-sm font-medium text-gray-600 hover:text-primary dark:text-gray-300 dark:hover:text-primary" href="/chat">Chat</a>'
            )
            html_content = html_content.replace(
                '<a class="text-sm font-medium text-primary dark:text-primary" href="#">Settings</a>',
                f'<a class="text-sm font-medium text-gray-600 hover:text-primary dark:text-gray-300 dark:hover:text-primary" href="/settings">Settings</a>'
            )
        
        return html_content
    
    def get_navigation_html(self) -> str:
        """Generate navigation HTML"""
        return """
        <nav class="flex items-center gap-6">
            <a href="/" class="text-sm font-medium text-gray-600 hover:text-primary dark:text-gray-300 dark:hover:text-primary">Dashboard</a>
            <a href="/chat" class="text-sm font-medium text-gray-600 hover:text-primary dark:text-gray-300 dark:hover:text-primary">Chat</a>
            <a href="/voice" class="text-sm font-medium text-gray-600 hover:text-primary dark:text-gray-300 dark:hover:text-primary">Voice</a>
            <a href="/settings" class="text-sm font-medium text-gray-600 hover:text-primary dark:text-gray-300 dark:hover:text-primary">Settings</a>
        </nav>
        """
    
    def create_api_js(self, static_dir: Path):
        """Create JavaScript API integration file"""
        api_js_content = """
// Jarvis Web API Integration
window.JarvisAPI = {
    socket: null,
    
    init: function() {
        this.socket = io();
        this.setupEventListeners();
        console.log('Jarvis Web API initialized');
    },
    
    setupEventListeners: function() {
        const self = this;
        
        // Socket event listeners
        this.socket.on('connect', function() {
            console.log('Connected to Jarvis server');
        });
        
        this.socket.on('status_update', function(data) {
            self.updateSystemStatus(data);
        });
        
        this.socket.on('command_response', function(data) {
            self.handleCommandResponse(data);
        });
        
        this.socket.on('voice_status', function(data) {
            self.handleVoiceStatus(data);
        });
        
        this.socket.on('camera_status', function(data) {
            self.handleCameraStatus(data);
        });
    },
    
    sendCommand: function(command) {
        this.socket.emit('send_command', { message: command });
    },
    
    startVoice: function() {
        this.socket.emit('start_voice');
    },
    
    stopVoice: function() {
        this.socket.emit('stop_voice');
    },
    
    cameraAction: function(action) {
        this.socket.emit('camera_action', { action: action });
    },
    
    updateSystemStatus: function(data) {
        // Update system stats in dashboard
        if (document.getElementById('cpu-usage')) {
            document.getElementById('cpu-usage').textContent = data.cpu_usage + '%';
        }
        if (document.getElementById('memory-usage')) {
            document.getElementById('memory-usage').textContent = data.memory_usage + '%';
        }
        if (document.getElementById('tasks-completed')) {
            document.getElementById('tasks-completed').textContent = data.tasks_completed;
        }
        if (document.getElementById('messages-received')) {
            document.getElementById('messages-received').textContent = data.messages_received;
        }
        
        // Update status indicators
        this.updateStatusIndicators(data);
    },
    
    updateStatusIndicators: function(data) {
        // Update camera status
        const cameraStatus = document.querySelector('.camera-status');
        if (cameraStatus) {
            cameraStatus.textContent = data.camera_active ? 'Active' : 'Inactive';
            cameraStatus.className = data.camera_active ? 
                'camera-status text-green-500' : 'camera-status text-red-500';
        }
        
        // Update voice status
        const voiceStatus = document.querySelector('.voice-status');
        if (voiceStatus) {
            voiceStatus.textContent = data.voice_active ? 'Listening' : 'Inactive';
            voiceStatus.className = data.voice_active ? 
                'voice-status text-green-500' : 'voice-status text-red-500';
        }
    },
    
    handleCommandResponse: function(data) {
        console.log('Command response:', data);
        
        // Add message to chat if chat interface is active
        const chatContainer = document.getElementById('chat-container');
        if (chatContainer) {
            this.addChatMessage('user', data.command);
            this.addChatMessage('jarvis', data.response);
        }
        
        // Show notification
        this.showNotification(data.response);
    },
    
    handleVoiceStatus: function(data) {
        console.log('Voice status:', data);
        
        // Update voice interface state
        const voicePrompt = document.getElementById('prompt');
        if (voicePrompt) {
            if (data.action === 'start') {
                voicePrompt.textContent = 'Listening...';
            } else {
                voicePrompt.textContent = 'What can I help you with?';
            }
        }
    },
    
    handleCameraStatus: function(data) {
        console.log('Camera status:', data);
        this.showNotification(data.message);
    },
    
    addChatMessage: function(sender, message) {
        const chatContainer = document.getElementById('chat-messages');
        if (!chatContainer) return;
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `message message-${sender} p-3 mb-2 rounded-lg`;
        
        if (sender === 'user') {
            messageDiv.className += ' bg-primary text-white ml-8';
        } else {
            messageDiv.className += ' bg-gray-100 dark:bg-gray-800 mr-8';
        }
        
        messageDiv.innerHTML = `
            <div class="font-medium text-sm mb-1">${sender === 'user' ? 'You' : 'Jarvis'}</div>
            <div>${message}</div>
        `;
        
        chatContainer.appendChild(messageDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    },
    
    showNotification: function(message) {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = 'fixed top-4 right-4 bg-primary text-white px-4 py-2 rounded-lg shadow-lg z-50';
        notification.textContent = message;
        
        document.body.appendChild(notification);
        
        // Remove after 3 seconds
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 3000);
    }
};

// Auto-initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    if (typeof io !== 'undefined') {
        window.JarvisAPI.init();
    }
});
"""
        
        # Write API JavaScript file
        api_js_path = static_dir / 'jarvis-api.js'
        with open(api_js_path, 'w', encoding='utf-8') as f:
            f.write(api_js_content)
        
        logger.info("Created API integration JavaScript file")
    
    def run(self, host='127.0.0.1', port=5000, debug=False):
        """Start the web server"""
        logger.info(f"Starting Jarvis Web GUI on http://{host}:{port}")
        
        # Create templates and static files
        self.create_templates()
        
        # Start the Flask-SocketIO server
        self.socketio.run(self.app, host=host, port=port, debug=debug)

def main():
    """Main function to start Jarvis Web GUI"""
    if not FLASK_AVAILABLE:
        print("❌ Flask is required but not available. Please install it:")
        print("   pip install flask flask-socketio")
        return False
    
    print("="*60)
    print("🤖 JARVIS AI AGENT - MODERN WEB GUI")
    print("="*60)
    
    try:
        # Create and start web server
        server = JarvisWebServer()
        
        print("🚀 Starting web server...")
        print("   Dashboard: http://127.0.0.1:5000/")
        print("   Chat:      http://127.0.0.1:5000/chat")
        print("   Voice:     http://127.0.0.1:5000/voice")
        print("   Settings:  http://127.0.0.1:5000/settings")
        print("   Press Ctrl+C to stop")
        
        # Start server
        server.run(host='127.0.0.1', port=5000, debug=False)
        
    except KeyboardInterrupt:
        print("\n👋 Jarvis Web GUI stopped by user")
        return True
    except Exception as e:
        print(f"❌ Failed to start web GUI: {e}")
        logger.exception("Web GUI error")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)