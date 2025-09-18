"""
Configuration management for Jarvis AI Agent
"""
import os
import json
import logging
from typing import Dict, Any, Optional

class Config:
    """Configuration manager for Jarvis AI Agent"""
    
    def __init__(self, config_file: str = "config/settings.json"):
        self.config_file = config_file
        self.config = self._load_config()
        self._validate_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from JSON file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            else:
                return self._default_config()
        except Exception as e:
            logging.warning(f"Error loading config file {self.config_file}: {e}")
            return self._default_config()
    
    def _default_config(self) -> Dict[str, Any]:
        """Default configuration values"""
        return {
            # Voice settings
            "voice": {
                "wake_word": "jarvis",
                "timeout": 5,
                "ambient_noise_adjustment": True,
                "speech_rate": 200,
                # Real-time processing settings
                "continuous_listening": True,
                "wake_word_threshold": 0.8,
                "audio_chunk_duration": 1.0,
                "silence_timeout": 3.0,
                "energy_threshold": 300,
                "dynamic_energy_threshold": True,
                "pause_threshold": 0.8,
                "phrase_threshold": 0.3,
                "real_time_processing": True,
                "low_latency_mode": True
            },
            
            # AI Model settings
            "models": {
                "llm_model": "mistralai/Mixtral-8x7B-Instruct-v0.1",
                "embedding_model": "all-MiniLM-L6-v2",
                "summarization_model": "facebook/bart-large-cnn",
                "sentiment_model": "SamLowe/roberta-base-go_emotion",
                "image_model": "mobilenet_v2"
            },
            
            # Database settings
            "databases": {
                "redis": {
                    "host": "localhost",
                    "port": 6379,
                    "db": 0,
                    "enabled": True
                },
                "neo4j": {
                    "uri": "bolt://localhost:7687",
                    "username": "neo4j",
                    "password": "password",
                    "enabled": False
                },
                "chromadb": {
                    "persist_directory": "chroma_db",
                    "collection_name": "jarvis_memory"
                }
            },
            
            # Plugin settings
            "plugins": {
                "web_search": {
                    "enabled": True,
                    "max_results": 3,
                    "timeout": 5
                },
                "wikipedia": {
                    "enabled": True,
                    "max_sentences": 2
                },
                "browser": {
                    "enabled": False,  # Requires selenium
                    "driver": "chrome"
                },
                "app_manager": {
                    "enabled": True,
                    "security_check": True
                }
            },
            
            # System settings
            "system": {
                "max_context_size": 5,
                "log_level": "INFO",
                "continuous_listening": True,
                "auto_save_memory": True,
                "memory_training_interval": 3600,  # seconds
                # Real-time processing settings
                "real_time_mode": True,
                "response_timeout": 30.0,
                "max_concurrent_queries": 3,
                "async_processing": True,
                "performance_monitoring": True,
                "low_latency_threshold": 0.5  # seconds
            },
            
            # Security settings
            "security": {
                "device_control_enabled": False,
                "require_confirmation_for_actions": True,
                "allowed_applications": ["notepad", "chrome", "calculator"]
            }
        }
    
    def _validate_config(self):
        """Validate configuration values"""
        # Ensure required sections exist
        required_sections = ["voice", "models", "databases", "plugins", "system"]
        for section in required_sections:
            if section not in self.config:
                logging.warning(f"Missing config section '{section}', using defaults")
                default_config = self._default_config()
                self.config[section] = default_config.get(section, {})
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value using dot notation (e.g., 'voice.wake_word')"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """Set configuration value using dot notation"""
        keys = key.split('.')
        config_ref = self.config
        
        for k in keys[:-1]:
            if k not in config_ref:
                config_ref[k] = {}
            config_ref = config_ref[k]
        
        config_ref[keys[-1]] = value
    
    def save(self):
        """Save configuration to file"""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            logging.error(f"Error saving config: {e}")
    
    def get_api_key(self, service: str) -> Optional[str]:
        """Get API key from environment variables"""
        env_var = f"JARVIS_{service.upper()}_API_KEY"
        return os.getenv(env_var)
    
    def is_enabled(self, component: str) -> bool:
        """Check if a component is enabled"""
        return self.get(f"{component}.enabled", False)

# Global config instance
config = Config()