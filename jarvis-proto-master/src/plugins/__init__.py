"""
Plugin System for Jarvis AI Agent
"""
from abc import ABC, abstractmethod
from typing import Any, Dict


class Plugin(ABC):
    """Base class for all Jarvis plugins"""
    
    def __init__(self, name: str = None):
        self.name = name or self.__class__.__name__
        self.enabled = True
    
    @abstractmethod
    def process(self, data: Any) -> str:
        """
        Process data and return a response
        Args:
            data: Input data to process
        Returns:
            String response
        """
        raise NotImplementedError("Plugin must implement process method")
    
    def is_enabled(self) -> bool:
        """Check if plugin is enabled"""
        return self.enabled
    
    def enable(self):
        """Enable the plugin"""
        self.enabled = True
    
    def disable(self):
        """Disable the plugin"""
        self.enabled = False
    
    def get_info(self) -> Dict[str, Any]:
        """Get plugin information"""
        return {
            "name": self.name,
            "enabled": self.enabled,
            "class": self.__class__.__name__
        }