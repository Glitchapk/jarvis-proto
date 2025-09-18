#!/usr/bin/env python3
"""
OpenAI Integration Module for Jarvis AI Agent
Provides intelligent responses using OpenAI's GPT models
"""
import os
import json
import time
import logging
from typing import Optional, Dict, Any, List
from src.warning_suppressor import suppress_all_warnings

suppress_all_warnings()

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("❌ OpenAI package not available")


class OpenAIHandler:
    """Handler for OpenAI API interactions with intelligent task analysis"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.client = None
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.model = "gpt-3.5-turbo"  # Default model
        self.max_tokens = 500
        self.temperature = 0.7
        self.conversation_history = []
        self.max_history = 10
        
        # System prompt for Jarvis
        self.system_prompt = """You are Jarvis, an intelligent AI assistant. You help users with various tasks including:

1. Opening applications and websites
2. Providing information and answering questions  
3. Helping with calculations and conversions
4. Managing files and system operations
5. General conversation and assistance

When a user asks you to perform a system action (like "open YouTube" or "launch calculator"), respond with:
1. A brief acknowledgment of what you're doing
2. Mark the action with [ACTION:type:command] where:
   - type: can be 'open_website', 'open_app', 'system_command', 'search', etc.
   - command: the specific command or URL

Examples:
- "open YouTube" → "I'll open YouTube for you! [ACTION:open_website:https://youtube.com]"
- "launch calculator" → "Opening the calculator app! [ACTION:open_app:calc]"
- "search for cats" → "I'll search for information about cats! [ACTION:search:cats]"

Always be helpful, friendly, and conversational like a real assistant would be."""

        self.initialize_client()
    
    def initialize_client(self) -> bool:
        """Initialize OpenAI client"""
        if not OPENAI_AVAILABLE:
            print("⚠️ OpenAI not available - using fallback responses")
            return False
        
        if not self.api_key:
            print("⚠️ OpenAI API key not found. Set OPENAI_API_KEY environment variable or provide api_key parameter")
            print("💡 You can get an API key from: https://platform.openai.com/api-keys")
            return False
        
        try:
            self.client = OpenAI(api_key=self.api_key)
            print("✅ OpenAI client initialized successfully")
            return True
        except Exception as e:
            print(f"❌ Failed to initialize OpenAI client: {e}")
            return False
    
    def get_response(self, user_input: str, include_history: bool = True) -> tuple[str, Optional[Dict]]:
        """
        Get response from OpenAI
        Returns: (response_text, action_data)
        action_data is a dict with action details if an action was requested
        """
        if not self.client:
            return self._get_fallback_response(user_input)
        
        try:
            # Build messages for the conversation
            messages = [{"role": "system", "content": self.system_prompt}]
            
            # Add conversation history if requested
            if include_history:
                for entry in self.conversation_history[-self.max_history:]:
                    messages.append({"role": "user", "content": entry["user"]})
                    messages.append({"role": "assistant", "content": entry["assistant"]})
            
            # Add current user input
            messages.append({"role": "user", "content": user_input})
            
            # Get response from OpenAI
            start_time = time.time()
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            processing_time = time.time() - start_time
            response_text = response.choices[0].message.content
            
            # Store in conversation history
            self.conversation_history.append({
                "user": user_input,
                "assistant": response_text,
                "timestamp": time.time()
            })
            
            # Keep history manageable
            if len(self.conversation_history) > self.max_history:
                self.conversation_history.pop(0)
            
            # Parse for actions
            action_data = self._parse_action(response_text)
            
            print(f"🧠 OpenAI response generated in {processing_time:.2f}s")
            
            return response_text, action_data
            
        except Exception as e:
            error_msg = f"OpenAI API error: {e}"
            print(f"❌ {error_msg}")
            return self._get_fallback_response(user_input)
    
    def _parse_action(self, response_text: str) -> Optional[Dict]:
        """Parse action commands from response text"""
        import re
        
        # Look for [ACTION:type:command] pattern
        action_pattern = r'\[ACTION:([^:]+):([^\]]+)\]'
        match = re.search(action_pattern, response_text)
        
        if match:
            action_type = match.group(1).strip()
            command = match.group(2).strip()
            
            return {
                "type": action_type,
                "command": command,
                "original_response": response_text
            }
        
        return None
    
    def _get_fallback_response(self, user_input: str) -> tuple[str, Optional[Dict]]:
        """Generate fallback response when OpenAI is not available"""
        user_lower = user_input.lower()
        
        # Basic pattern matching for common requests
        if "open youtube" in user_lower:
            return "I'll open YouTube for you!", {
                "type": "open_website", 
                "command": "https://youtube.com"
            }
        elif "open google" in user_lower:
            return "Opening Google!", {
                "type": "open_website", 
                "command": "https://google.com"
            }
        elif "calculator" in user_lower:
            return "Opening the calculator!", {
                "type": "open_app", 
                "command": "calc"
            }
        elif "notepad" in user_lower:
            return "Opening Notepad!", {
                "type": "open_app", 
                "command": "notepad"
            }
        elif "hello" in user_lower or "hi" in user_lower:
            return "Hello! I'm Jarvis, your AI assistant. How can I help you today?", None
        elif "time" in user_lower:
            import datetime
            current_time = datetime.datetime.now().strftime("%I:%M %p")
            return f"The current time is {current_time}.", None
        elif "search" in user_lower:
            search_term = user_lower.replace("search for", "").replace("search", "").strip()
            if search_term:
                return f"I'll search for '{search_term}' for you!", {
                    "type": "search",
                    "command": search_term
                }
        
        # Default fallback
        fallback_responses = [
            "I'm here to help! Could you please rephrase that or ask me something specific?",
            "That's interesting! I'm ready to assist you with various tasks. What would you like me to do?",
            "I'd be happy to help! Try asking me to open an app, search for something, or ask me a question.",
            "I'm your AI assistant Jarvis! I can help you open apps, search the web, answer questions, and more. What can I do for you?"
        ]
        
        import random
        return random.choice(fallback_responses), None
    
    def set_api_key(self, api_key: str):
        """Set OpenAI API key"""
        self.api_key = api_key
        self.initialize_client()
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        print("🧹 Conversation history cleared")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status"""
        return {
            "openai_available": OPENAI_AVAILABLE,
            "client_initialized": self.client is not None,
            "api_key_set": bool(self.api_key),
            "model": self.model,
            "conversation_length": len(self.conversation_history)
        }


class ActionExecutor:
    """Executes actions parsed from OpenAI responses"""
    
    def __init__(self):
        self.action_handlers = {
            "open_website": self._open_website,
            "open_app": self._open_app,
            "system_command": self._execute_system_command,
            "search": self._search_web
        }
    
    def execute_action(self, action_data: Dict) -> bool:
        """Execute an action based on action data"""
        if not action_data:
            return False
        
        action_type = action_data.get("type")
        command = action_data.get("command")
        
        if action_type in self.action_handlers:
            try:
                return self.action_handlers[action_type](command)
            except Exception as e:
                print(f"❌ Error executing action {action_type}: {e}")
                return False
        else:
            print(f"⚠️ Unknown action type: {action_type}")
            return False
    
    def _open_website(self, url: str) -> bool:
        """Open a website in the default browser"""
        import webbrowser
        try:
            webbrowser.open(url)
            print(f"🌐 Opened website: {url}")
            return True
        except Exception as e:
            print(f"❌ Failed to open website {url}: {e}")
            return False
    
    def _open_app(self, app_name: str) -> bool:
        """Open an application"""
        import subprocess
        import os
        
        try:
            # Windows app shortcuts
            app_commands = {
                "calc": "calc.exe",
                "calculator": "calc.exe",
                "notepad": "notepad.exe",
                "paint": "mspaint.exe",
                "cmd": "cmd.exe",
                "powershell": "powershell.exe",
                "explorer": "explorer.exe",
                "chrome": "chrome.exe",
                "firefox": "firefox.exe",
                "edge": "msedge.exe"
            }
            
            app_lower = app_name.lower()
            if app_lower in app_commands:
                subprocess.Popen(app_commands[app_lower])
                print(f"🚀 Opened app: {app_name}")
                return True
            else:
                # Try to open directly
                subprocess.Popen(app_name)
                print(f"🚀 Opened app: {app_name}")
                return True
                
        except Exception as e:
            print(f"❌ Failed to open app {app_name}: {e}")
            return False
    
    def _execute_system_command(self, command: str) -> bool:
        """Execute a system command"""
        import subprocess
        try:
            # Be careful with system commands - only allow safe ones
            safe_commands = [
                "dir", "ls", "pwd", "date", "time", "whoami", "hostname"
            ]
            
            if any(cmd in command.lower() for cmd in safe_commands):
                result = subprocess.run(command, shell=True, capture_output=True, text=True)
                print(f"💻 Command executed: {command}")
                print(f"Output: {result.stdout}")
                return True
            else:
                print(f"⚠️ Command not allowed for security: {command}")
                return False
                
        except Exception as e:
            print(f"❌ Failed to execute command {command}: {e}")
            return False
    
    def _search_web(self, search_term: str) -> bool:
        """Search the web for a term"""
        import webbrowser
        import urllib.parse
        
        try:
            # Use Google search
            query = urllib.parse.quote(search_term)
            search_url = f"https://www.google.com/search?q={query}"
            webbrowser.open(search_url)
            print(f"🔍 Searched for: {search_term}")
            return True
        except Exception as e:
            print(f"❌ Failed to search for {search_term}: {e}")
            return False


# Test the integration
def test_openai_integration():
    """Test the OpenAI integration"""
    print("🧪 Testing OpenAI Integration...")
    
    # Create handler
    handler = OpenAIHandler()
    executor = ActionExecutor()
    
    # Test queries
    test_queries = [
        "Hello Jarvis",
        "Open YouTube",
        "What time is it?",
        "Launch calculator",
        "Search for Python programming"
    ]
    
    for query in test_queries:
        print(f"\n📝 Query: {query}")
        response, action = handler.get_response(query)
        print(f"🤖 Response: {response}")
        
        if action:
            print(f"⚡ Action: {action}")
            success = executor.execute_action(action)
            print(f"✅ Executed: {success}")
    
    print(f"\n📊 Status: {handler.get_status()}")


if __name__ == "__main__":
    test_openai_integration()