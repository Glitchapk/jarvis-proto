"""
Plugin Manager for Jarvis AI Agent
Manages plugin registration, loading, and execution
"""
import logging
from typing import Dict, Any, Optional, List
from . import Plugin


class PluginManager:
    """Manages all plugins for the Jarvis system"""
    
    def __init__(self):
        self.plugins: Dict[str, Plugin] = {}
        self.plugin_aliases: Dict[str, str] = {}
        logging.info("Plugin Manager initialized")
    
    def register_plugin(self, name: str, plugin: Plugin, aliases: List[str] = None) -> bool:
        """
        Register a plugin with the system
        Args:
            name: Plugin name
            plugin: Plugin instance
            aliases: List of alternative names for the plugin
        Returns:
            True if registration successful, False otherwise
        """
        try:
            if not isinstance(plugin, Plugin):
                logging.error(f"Plugin {name} is not a valid Plugin instance")
                return False
            
            if name in self.plugins:
                logging.warning(f"Plugin {name} already registered, replacing...")
            
            self.plugins[name] = plugin
            plugin.name = name
            
            # Register aliases
            if aliases:
                for alias in aliases:
                    self.plugin_aliases[alias] = name
            
            logging.info(f"Plugin '{name}' registered successfully")
            return True
            
        except Exception as e:
            logging.error(f"Error registering plugin '{name}': {e}")
            return False
    
    def unregister_plugin(self, name: str) -> bool:
        """
        Unregister a plugin
        Args:
            name: Plugin name
        Returns:
            True if successful, False otherwise
        """
        try:
            if name in self.plugins:
                del self.plugins[name]
                
                # Remove aliases
                aliases_to_remove = [alias for alias, plugin_name in self.plugin_aliases.items() if plugin_name == name]
                for alias in aliases_to_remove:
                    del self.plugin_aliases[alias]
                
                logging.info(f"Plugin '{name}' unregistered successfully")
                return True
            else:
                logging.warning(f"Plugin '{name}' not found for unregistration")
                return False
                
        except Exception as e:
            logging.error(f"Error unregistering plugin '{name}': {e}")
            return False
    
    def get_plugin_name(self, name_or_alias: str) -> Optional[str]:
        """
        Get the actual plugin name from name or alias
        Args:
            name_or_alias: Plugin name or alias
        Returns:
            Actual plugin name or None if not found
        """
        # Check direct name match
        if name_or_alias in self.plugins:
            return name_or_alias
        
        # Check aliases
        if name_or_alias in self.plugin_aliases:
            return self.plugin_aliases[name_or_alias]
        
        return None
    
    def run_plugin(self, name_or_alias: str, data: Any) -> str:
        """
        Execute a plugin
        Args:
            name_or_alias: Plugin name or alias
            data: Data to pass to the plugin
        Returns:
            Plugin response string
        """
        try:
            plugin_name = self.get_plugin_name(name_or_alias)
            
            if not plugin_name:
                available_plugins = list(self.plugins.keys())
                available_aliases = list(self.plugin_aliases.keys())
                return f"Plugin '{name_or_alias}' not found. Available plugins: {available_plugins}. Aliases: {available_aliases}"
            
            plugin = self.plugins[plugin_name]
            
            if not plugin.is_enabled():
                return f"Plugin '{plugin_name}' is disabled."
            
            # Execute plugin
            logging.info(f"Executing plugin '{plugin_name}' with data type: {type(data)}")
            result = plugin.process(data)
            
            logging.info(f"Plugin '{plugin_name}' executed successfully")
            return result
            
        except Exception as e:
            error_msg = f"Error executing plugin '{name_or_alias}': {e}"
            logging.error(error_msg)
            return error_msg
    
    def list_plugins(self) -> Dict[str, Dict[str, Any]]:
        """
        Get information about all registered plugins
        Returns:
            Dictionary with plugin information
        """
        plugins_info = {}
        
        for name, plugin in self.plugins.items():
            plugins_info[name] = plugin.get_info()
            
            # Add aliases
            aliases = [alias for alias, plugin_name in self.plugin_aliases.items() if plugin_name == name]
            plugins_info[name]["aliases"] = aliases
        
        return plugins_info
    
    def enable_plugin(self, name_or_alias: str) -> bool:
        """
        Enable a plugin
        Args:
            name_or_alias: Plugin name or alias
        Returns:
            True if successful, False otherwise
        """
        plugin_name = self.get_plugin_name(name_or_alias)
        
        if plugin_name and plugin_name in self.plugins:
            self.plugins[plugin_name].enable()
            logging.info(f"Plugin '{plugin_name}' enabled")
            return True
        else:
            logging.warning(f"Plugin '{name_or_alias}' not found")
            return False
    
    def disable_plugin(self, name_or_alias: str) -> bool:
        """
        Disable a plugin
        Args:
            name_or_alias: Plugin name or alias
        Returns:
            True if successful, False otherwise
        """
        plugin_name = self.get_plugin_name(name_or_alias)
        
        if plugin_name and plugin_name in self.plugins:
            self.plugins[plugin_name].disable()
            logging.info(f"Plugin '{plugin_name}' disabled")
            return True
        else:
            logging.warning(f"Plugin '{name_or_alias}' not found")
            return False
    
    def get_enabled_plugins(self) -> List[str]:
        """
        Get list of enabled plugin names
        Returns:
            List of enabled plugin names
        """
        return [name for name, plugin in self.plugins.items() if plugin.is_enabled()]
    
    def get_disabled_plugins(self) -> List[str]:
        """
        Get list of disabled plugin names
        Returns:
            List of disabled plugin names
        """
        return [name for name, plugin in self.plugins.items() if not plugin.is_enabled()]
    
    def reload_plugin(self, name_or_alias: str) -> bool:
        """
        Reload a plugin (disable then enable)
        Args:
            name_or_alias: Plugin name or alias
        Returns:
            True if successful, False otherwise
        """
        plugin_name = self.get_plugin_name(name_or_alias)
        
        if plugin_name and plugin_name in self.plugins:
            self.plugins[plugin_name].disable()
            self.plugins[plugin_name].enable()
            logging.info(f"Plugin '{plugin_name}' reloaded")
            return True
        else:
            logging.warning(f"Plugin '{name_or_alias}' not found for reload")
            return False