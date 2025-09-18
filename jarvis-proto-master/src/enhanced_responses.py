#!/usr/bin/env python3
"""
Enhanced AI Response Handler for Jarvis
Provides intelligent responses for common queries and conversations
"""
import random
import time
import datetime
import os
import platform
import psutil
from typing import Dict, List, Any


class EnhancedResponseHandler:
    """Enhanced response handler with intelligent conversation abilities"""
    
    def __init__(self):
        self.conversation_history = []
        self.user_preferences = {}
        self.context = {}
        
        # Define response templates
        self.greeting_responses = [
            "Hello! I'm Jarvis, your AI assistant. How can I help you today?",
            "Hi there! I'm ready to assist you. What would you like to know?",
            "Greetings! I'm Jarvis. What can I do for you?",
            "Hello! How may I assist you today?",
            "Good day! I'm here to help. What do you need?"
        ]
        
        self.goodbye_responses = [
            "Goodbye! Have a great day!",
            "See you later! Take care!",
            "Until next time! Stay safe!",
            "Farewell! It was a pleasure helping you!",
            "Goodbye! Feel free to ask me anything anytime!"
        ]
        
        self.time_responses = [
            "The current time is {time}.",
            "It's currently {time}.",
            "Right now it's {time}.",
            "The time is {time}."
        ]
        
        # Define response patterns
        self.response_patterns = {
            'greeting': ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening'],
            'goodbye': ['bye', 'goodbye', 'see you', 'farewell', 'exit', 'quit'],
            'time': ['time', 'what time', 'current time', 'clock'],
            'date': ['date', 'what date', 'today', 'current date'],
            'weather': ['weather', 'temperature', 'forecast', 'rain', 'sunny'],
            'capabilities': ['what can you do', 'help', 'capabilities', 'functions', 'abilities'],
            'personal': ['who are you', 'what are you', 'your name', 'about you'],
            'system': ['system info', 'computer', 'hardware', 'cpu', 'memory', 'disk'],
            'thanks': ['thank you', 'thanks', 'appreciate', 'grateful'],
            'music': ['play music', 'song', 'music', 'spotify', 'youtube music'],
            'open_app': ['open', 'launch', 'start', 'run'],
            'search': ['search', 'google', 'find', 'look up', 'information about']
        }
    
    def get_enhanced_response(self, query: str) -> str:
        """Get an enhanced response for the given query"""
        query_lower = query.lower().strip()
        
        # Store the query in conversation history
        self.conversation_history.append(query)
        if len(self.conversation_history) > 20:
            self.conversation_history.pop(0)
        
        # Check for patterns and generate appropriate responses
        response = self._match_pattern_and_respond(query_lower)
        
        return response
    
    def _match_pattern_and_respond(self, query_lower: str) -> str:
        """Match query patterns and generate responses"""
        
        # Greeting responses
        if any(word in query_lower for word in self.response_patterns['greeting']):
            return random.choice(self.greeting_responses)
        
        # Goodbye responses
        elif any(word in query_lower for word in self.response_patterns['goodbye']):
            return random.choice(self.goodbye_responses)
        
        # Time queries
        elif any(word in query_lower for word in self.response_patterns['time']):
            current_time = datetime.datetime.now().strftime("%I:%M %p")
            return random.choice(self.time_responses).format(time=current_time)
        
        # Date queries
        elif any(word in query_lower for word in self.response_patterns['date']):
            current_date = datetime.datetime.now().strftime("%B %d, %Y")
            return f"Today is {current_date}."
        
        # Personal information
        elif any(word in query_lower for word in self.response_patterns['personal']):
            return ("I'm Jarvis, your personal AI assistant. I'm here to help you with "
                   "various tasks including answering questions, providing information, "
                   "and assisting with computer operations. How can I help you today?")
        
        # Capabilities
        elif any(word in query_lower for word in self.response_patterns['capabilities']):
            return self._get_capabilities_response()
        
        # System information
        elif any(word in query_lower for word in self.response_patterns['system']):
            return self._get_system_info()
        
        # Thanks
        elif any(word in query_lower for word in self.response_patterns['thanks']):
            thanks_responses = [
                "You're welcome! Happy to help!",
                "My pleasure! Anything else I can do for you?",
                "Glad I could help! What else can I do?",
                "You're very welcome! Feel free to ask me anything else!",
                "Happy to assist! Is there anything else you need?"
            ]
            return random.choice(thanks_responses)
        
        # Music requests
        elif any(word in query_lower for word in self.response_patterns['music']):
            return self._handle_music_request(query_lower)
        
        # App launching
        elif 'open' in query_lower or 'launch' in query_lower:
            return self._handle_app_launch(query_lower)
        
        # Search requests
        elif any(word in query_lower for word in self.response_patterns['search']):
            return self._handle_search_request(query_lower)
        
        # Weather (placeholder - would need API integration)
        elif any(word in query_lower for word in self.response_patterns['weather']):
            return ("I don't have access to current weather data right now, but I'd "
                   "recommend checking a weather app or website for the most accurate forecast.")
        
        # Math calculations
        elif any(op in query_lower for op in ['calculate', 'math', 'plus', 'minus', 'times', 'divide']):
            return self._handle_math(query_lower)
        
        # Default conversational response
        else:
            return self._get_default_response(query_lower)
    
    def _get_capabilities_response(self) -> str:
        """Get capabilities summary"""
        capabilities = [
            "✓ Answer questions and have conversations",
            "✓ Provide current time and date",
            "✓ Give system information",
            "✓ Help with basic calculations",
            "✓ Assist with app launching",
            "✓ Voice recognition and speech synthesis",
            "✓ Remember our conversation context"
        ]
        
        return ("Here's what I can help you with:\n\n" + 
                "\n".join(capabilities) + 
                "\n\nJust ask me anything or say 'help' anytime!")
    
    def _get_system_info(self) -> str:
        """Get system information"""
        try:
            system_info = []
            system_info.append(f"Operating System: {platform.system()} {platform.release()}")
            system_info.append(f"Python Version: {platform.python_version()}")
            
            # Try to get system resources
            try:
                import psutil
                cpu_percent = psutil.cpu_percent(interval=1)
                memory = psutil.virtual_memory()
                system_info.append(f"CPU Usage: {cpu_percent}%")
                system_info.append(f"Memory Usage: {memory.percent}%")
                system_info.append(f"Available Memory: {memory.available // 1024 // 1024} MB")
            except ImportError:
                system_info.append("System monitoring tools not available")
            
            return "Here's your system information:\n\n" + "\n".join(system_info)
            
        except Exception as e:
            return f"I couldn't retrieve all system information. Error: {e}"
    
    def _handle_music_request(self, query: str) -> str:
        """Handle music-related requests"""
        responses = [
            "I'd love to help with music! However, I don't have direct access to music services right now. You could try opening Spotify, YouTube Music, or your preferred music app.",
            "For music, I recommend using your favorite streaming service like Spotify, Apple Music, or YouTube Music. Would you like me to help you with anything else?",
            "I can't directly play music, but I can suggest checking out your music apps or streaming services. What type of music are you in the mood for?"
        ]
        return random.choice(responses)
    
    def _handle_app_launch(self, query: str) -> str:
        """Handle app launching requests"""
        # Extract app name from query
        app_keywords = {
            'youtube': 'YouTube',
            'spotify': 'Spotify',
            'chrome': 'Google Chrome',
            'firefox': 'Firefox',
            'notepad': 'Notepad',
            'calculator': 'Calculator',
            'browser': 'your default browser'
        }
        
        for keyword, app_name in app_keywords.items():
            if keyword in query:
                return f"I'd help you open {app_name}, but I don't have direct system access right now. You can manually open it or use your system's search function."
        
        return "I'd like to help you open that application, but I don't have direct system access currently. You can use your system's search or start menu to launch applications."
    
    def _handle_search_request(self, query: str) -> str:
        """Handle search requests"""
        search_term = query.replace('search for', '').replace('google', '').replace('find', '').replace('look up', '').strip()
        
        if search_term:
            return f"I'd help you search for '{search_term}', but I don't have web access right now. You could try searching for it in your browser or ask me something else I can help with directly!"
        else:
            return "What would you like me to help you find information about? I can answer many questions directly!"
    
    def _handle_math(self, query: str) -> str:
        """Handle basic math calculations"""
        try:
            # Simple math expressions (be careful with eval in production!)
            # This is a simplified version - in production, use a proper math parser
            math_expressions = {
                'plus': '+', 'add': '+', 'and': '+',
                'minus': '-', 'subtract': '-',
                'times': '*', 'multiply': '*', 'multiplied by': '*',
                'divide': '/', 'divided by': '/'
            }
            
            # Replace words with symbols
            math_query = query.lower()
            for word, symbol in math_expressions.items():
                math_query = math_query.replace(word, symbol)
            
            # Extract numbers and operators (basic implementation)
            import re
            numbers = re.findall(r'\d+\.?\d*', math_query)
            
            if len(numbers) >= 2:
                return f"I can see you want to do some math! For safety, I'd recommend using a calculator app for precise calculations. The numbers I see are: {', '.join(numbers)}"
            else:
                return "I'd be happy to help with math! Could you rephrase your calculation more clearly? For example: 'What is 5 plus 3?'"
                
        except Exception:
            return "I'd love to help with calculations! Could you try rephrasing your math question more clearly?"
    
    def _get_default_response(self, query: str) -> str:
        """Get default conversational response"""
        default_responses = [
            "That's interesting! Could you tell me more about that?",
            "I'm not sure I have specific information about that, but I'm happy to discuss it with you!",
            "That's a great question! While I don't have detailed information on that topic, I'm here to help however I can.",
            "I'd love to help you with that! Could you provide a bit more context or ask me something more specific?",
            "Interesting topic! Is there a particular aspect of that you'd like to explore?",
            "I appreciate you sharing that with me! What would you like to know or discuss about it?",
            "That sounds fascinating! While I might not have extensive knowledge on that specific topic, I'm happy to chat about it.",
            f"Thanks for asking about that! I'm still learning, but I'm here to help. What else would you like to know?"
        ]
        
        return random.choice(default_responses)
    
    def get_context_aware_response(self, query: str, conversation_history: List[str] = None) -> str:
        """Get context-aware response considering conversation history"""
        if conversation_history:
            self.conversation_history = conversation_history
        
        return self.get_enhanced_response(query)