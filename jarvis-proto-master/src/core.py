"""
Core AI System for Jarvis AI Agent
Main orchestrator that brings together all components with real-time processing
"""
import logging
import time
import sys
import asyncio
import threading
import queue
from typing import Optional, Dict, Any, Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

# Local imports
from config.config import config
from .voice_controller import VoiceController, VoiceEvent
from .image_processing import ImageAnalyzer
from .plugins.plugin_manager import PluginManager
from .plugins.web_search import WebSearchPlugin, WikipediaPlugin

# Optional dependencies with graceful fallbacks
try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    logging.warning("Redis not available. Memory and messaging features will be limited.")

try:
    from chromadb import PersistentClient
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    logging.warning("ChromaDB not available. Persistent memory will be limited.")

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    logging.warning("sentence-transformers not available. Advanced embeddings disabled.")


@dataclass
class ProcessingTask:
    """Task for async processing queue"""
    task_id: str
    task_type: str  # 'query', 'command', 'response'
    data: Any
    priority: int = 0
    timestamp: float = None
    callback: Optional[Callable] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()


class RealTimeEventProcessor:
    """Handles real-time event processing and async task management"""
    
    def __init__(self, ai_core_instance):
        self.ai_core = ai_core_instance
        self.task_queue = queue.PriorityQueue(maxsize=100)
        self.response_queue = queue.Queue(maxsize=50)
        self.executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="RealTime")
        
        # Control flags
        self.processing = False
        self.shutdown_flag = threading.Event()
        
        # Processing threads
        self.task_processor = None
        self.response_handler = None
        
        # Performance tracking
        self.processing_times = []
        self.max_processing_time = config.get('system.response_timeout', 30.0)
        
        logging.info("Real-time event processor initialized")
    
    def start(self) -> bool:
        """Start real-time processing threads"""
        if self.processing:
            logging.warning("Real-time processor already running")
            return True
        
        try:
            self.processing = True
            self.shutdown_flag.clear()
            
            # Start task processing thread
            self.task_processor = threading.Thread(
                target=self._task_processing_loop,
                name="TaskProcessor",
                daemon=True
            )
            self.task_processor.start()
            
            # Start response handling thread
            self.response_handler = threading.Thread(
                target=self._response_handling_loop,
                name="ResponseHandler",
                daemon=True
            )
            self.response_handler.start()
            
            logging.info("Real-time event processor started")
            return True
            
        except Exception as e:
            logging.error(f"Failed to start real-time processor: {e}")
            self.processing = False
            return False
    
    def stop(self):
        """Stop real-time processing"""
        if not self.processing:
            return
        
        logging.info("Stopping real-time event processor...")
        self.processing = False
        self.shutdown_flag.set()
        
        # Wait for threads to finish
        if self.task_processor and self.task_processor.is_alive():
            self.task_processor.join(timeout=2.0)
        if self.response_handler and self.response_handler.is_alive():
            self.response_handler.join(timeout=2.0)
        
        # Shutdown executor
        self.executor.shutdown(wait=True)
        
        logging.info("Real-time event processor stopped")
    
    def queue_task(self, task: ProcessingTask) -> bool:
        """Queue a task for processing"""
        try:
            # Use negative priority for priority queue (higher number = higher priority)
            self.task_queue.put((-task.priority, task.timestamp, task), timeout=0.1)
            return True
        except queue.Full:
            logging.warning("Task queue full, dropping task")
            return False
    
    def _task_processing_loop(self):
        """Main task processing loop"""
        logging.info("Task processing loop started")
        
        while self.processing and not self.shutdown_flag.is_set():
            try:
                # Get task from queue
                priority, timestamp, task = self.task_queue.get(timeout=0.5)
                
                # Process task asynchronously
                future = self.executor.submit(self._process_task, task)
                
                # Track processing time
                start_time = time.time()
                
                try:
                    result = future.result(timeout=self.max_processing_time)
                    processing_time = time.time() - start_time
                    
                    # Track performance
                    self.processing_times.append(processing_time)
                    if len(self.processing_times) > 100:
                        self.processing_times.pop(0)
                    
                    # Queue response
                    if result:
                        self.response_queue.put((task, result), timeout=0.1)
                        
                except Exception as e:
                    logging.error(f"Task processing error: {e}")
                    future.cancel()
                    
            except queue.Empty:
                continue
            except Exception as e:
                if self.processing:
                    logging.warning(f"Task processing loop error: {e}")
        
        logging.info("Task processing loop ended")
    
    def _response_handling_loop(self):
        """Handle processed responses with Iron Man style feedback"""
        logging.info("Response handling loop started")
        
        while self.processing and not self.shutdown_flag.is_set():
            try:
                task, result = self.response_queue.get(timeout=0.5)
                
                # Handle response based on task type
                if task.task_type == 'command':
                    # Display response in Iron Man style
                    print(f"\n💬 JARVIS: {result}")
                    
                    # Queue TTS response
                    if hasattr(self.ai_core, 'voice') and self.ai_core.voice:
                        self.ai_core.voice.queue_response(result, priority=1)
                        
                elif task.task_type == 'query':
                    # Handle query response
                    if task.callback:
                        try:
                            task.callback(result)
                        except Exception as e:
                            logging.error(f"Callback error: {e}")
                    else:
                        # Show query result too
                        print(f"\n💬 JARVIS: {result}")
                
                print("🎤 Listening for 'JARVIS'...")  # Show ready status
                logging.debug(f"Response handled for task {task.task_id}")
                
            except queue.Empty:
                continue
            except Exception as e:
                if self.processing:
                    logging.warning(f"Response handling error: {e}")
        
        logging.info("Response handling loop ended")
    
    def _process_task(self, task: ProcessingTask) -> Optional[str]:
        """Process a single task"""
        try:
            if task.task_type == 'command':
                # Process voice command
                return self.ai_core._process_query_sync(task.data)
            elif task.task_type == 'query':
                # Process general query
                return self.ai_core._process_query_sync(task.data)
            elif task.task_type == 'storage':
                # Handle memory storage task
                data = task.data
                if isinstance(data, dict) and 'query' in data and 'response' in data:
                    self.ai_core.knowledge_base.store_memory(
                        data['query'], 
                        metadata={"response": data['response']}
                    )
                    self.ai_core.context_manager.add_interaction(data['query'], data['response'])
                    return "stored"
                else:
                    logging.warning(f"Invalid storage task data: {data}")
                    return None
            else:
                logging.warning(f"Unknown task type: {task.task_type}")
                return None
                
        except Exception as e:
            logging.error(f"Error processing task {task.task_id}: {e}")
            return f"Error processing request: {e}"
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics"""
        avg_processing_time = sum(self.processing_times) / len(self.processing_times) if self.processing_times else 0
        return {
            "task_queue_size": self.task_queue.qsize(),
            "response_queue_size": self.response_queue.qsize(),
            "processing_active": self.processing,
            "avg_processing_time": avg_processing_time,
            "max_processing_time": max(self.processing_times) if self.processing_times else 0,
            "total_tasks_processed": len(self.processing_times)
        }


class PersistentKnowledgeBase:
    """Manages persistent knowledge storage and retrieval"""
    
    def __init__(self):
        self.client = None
        self.collection = None
        self.embedding_model = None
        self.enabled = False
        
        if CHROMADB_AVAILABLE:
            try:
                persist_dir = config.get('databases.chromadb.persist_directory', 'chroma_db')
                collection_name = config.get('databases.chromadb.collection_name', 'jarvis_memory')
                
                self.client = PersistentClient(path=persist_dir)
                self.collection = self.client.get_or_create_collection(name=collection_name)
                
                # Initialize embedding model
                if SENTENCE_TRANSFORMERS_AVAILABLE:
                    model_name = config.get('models.embedding_model', 'all-MiniLM-L6-v2')
                    self.embedding_model = SentenceTransformer(model_name)
                
                self.enabled = True
                logging.info("Persistent Knowledge Base initialized with ChromaDB")
                
            except Exception as e:
                logging.error(f"Error initializing ChromaDB: {e}")
                self.enabled = False
        else:
            logging.warning("ChromaDB not available. Using fallback memory storage.")
            # Simple in-memory fallback
            self.memory = []
    
    def store_memory(self, content: str, metadata: Dict[str, Any] = None) -> bool:
        """Store a memory with optional metadata"""
        try:
            if self.enabled and self.embedding_model:
                # Use ChromaDB with embeddings
                import datetime
                
                timestamp = datetime.datetime.now().isoformat()
                embedding = self.embedding_model.encode(content).tolist()
                
                if metadata is None:
                    metadata = {}
                metadata['timestamp'] = timestamp
                
                self.collection.add(
                    embeddings=[embedding],
                    documents=[content],
                    metadatas=[metadata],
                    ids=[f"memory_{timestamp}"]
                )
                logging.info(f"Memory stored: '{content[:50]}...'")
                return True
                
            else:
                # Fallback to simple storage
                import datetime
                if not hasattr(self, 'memory'):
                    self.memory = []
                
                self.memory.append({
                    'content': content,
                    'metadata': metadata or {},
                    'timestamp': datetime.datetime.now().isoformat()
                })
                
                # Keep only last 100 memories in fallback mode
                if len(self.memory) > 100:
                    self.memory.pop(0)
                
                logging.info(f"Memory stored (fallback): '{content[:50]}...'")
                return True
                
        except Exception as e:
            logging.error(f"Error storing memory: {e}")
            return False
    
    def retrieve_memory(self, query: str, n_results: int = 3) -> Optional[list]:
        """Retrieve relevant memories based on query"""
        try:
            if self.enabled and self.embedding_model:
                # Use ChromaDB semantic search
                embedding = self.embedding_model.encode(query).tolist()
                
                results = self.collection.query(
                    query_embeddings=[embedding],
                    n_results=n_results
                )
                
                if results and results['documents'] and results['documents'][0]:
                    logging.info(f"Retrieved {len(results['documents'][0])} memories for query '{query}'")
                    return results['documents'][0]
                    
            else:
                # Fallback to simple text matching
                if hasattr(self, 'memory') and self.memory:
                    query_lower = query.lower()
                    matches = []
                    
                    for mem in self.memory:
                        if query_lower in mem['content'].lower():
                            matches.append(mem['content'])
                    
                    if matches:
                        logging.info(f"Retrieved {len(matches)} memories (fallback) for query '{query}'")
                        return matches[:n_results]
            
            logging.info(f"No relevant memories found for query '{query}'")
            return None
            
        except Exception as e:
            logging.error(f"Error retrieving memory: {e}")
            return None


class ContextManager:
    """Manages conversation context and history"""
    
    def __init__(self, max_context_size: int = None):
        self.max_context_size = max_context_size or config.get('system.max_context_size', 5)
        self.context = []
    
    def add_interaction(self, query: str, response: str):
        """Add a query-response pair to context"""
        self.context.append({"query": query, "response": response})
        
        if len(self.context) > self.max_context_size:
            self.context.pop(0)
    
    def get_context(self) -> list:
        """Get current context"""
        return self.context
    
    def clear_context(self):
        """Clear conversation context"""
        self.context = []
        logging.info("Context cleared")


class MessageQueue:
    """Handles inter-component messaging (optional Redis-based)"""
    
    def __init__(self):
        self.redis_client = None
        self.enabled = False
        
        if REDIS_AVAILABLE and config.get('databases.redis.enabled', True):
            try:
                host = config.get('databases.redis.host', 'localhost')
                port = config.get('databases.redis.port', 6379)
                db = config.get('databases.redis.db', 0)
                
                self.redis_client = redis.Redis(host=host, port=port, db=db)
                # Test connection
                self.redis_client.ping()
                self.enabled = True
                logging.info("Message Queue initialized with Redis")
                
            except Exception as e:
                # Redis not available - this is optional, so just disable quietly
                logging.debug(f"Redis not available (optional): {e}")
                self.enabled = False
    
    def send_message(self, message: Dict[str, Any], destination: str) -> bool:
        """Send a message"""
        if not self.enabled:
            logging.debug(f"Message queue disabled. Would send to {destination}: {message}")
            return False
        
        try:
            import json
            self.redis_client.publish(destination, json.dumps(message))
            logging.debug(f"Message sent to {destination}")
            return True
            
        except Exception as e:
            logging.error(f"Error sending message: {e}")
            return False


class AICore:
    """Main AI system coordinator with real-time processing capabilities"""
    
    def __init__(self):
        """Initialize all AI components with real-time processing"""
        try:
            logging.info("Initializing Jarvis AI Core with real-time processing...")
            
            # Initialize real-time processor first
            self.real_time_processor = RealTimeEventProcessor(self)
            
            # Core components with event callback
            self.voice = VoiceController(event_callback=self._handle_voice_event)
            self.knowledge_base = PersistentKnowledgeBase()
            self.context_manager = ContextManager()
            self.message_queue = MessageQueue()
            self.image_analyzer = ImageAnalyzer()
            
            # Plugin system
            self.plugin_manager = PluginManager()
            self._register_plugins()
            
            # System state
            self.running = False
            self.real_time_mode = config.get('system.real_time_mode', True)
            
            # Performance tracking
            self.last_response_time = 0
            self.response_times = []
            self.low_latency_threshold = config.get('system.low_latency_threshold', 0.5)
            
            logging.info("Jarvis AI Core initialized successfully with real-time processing")
            
        except Exception as e:
            logging.error(f"Error initializing AI Core: {e}")
            raise
    
    def _register_plugins(self):
        """Register available plugins"""
        try:
            # Web search plugins
            web_search = WebSearchPlugin()
            wikipedia = WikipediaPlugin()
            
            self.plugin_manager.register_plugin("web_search", web_search, ["search", "google"])
            self.plugin_manager.register_plugin("wikipedia", wikipedia, ["wiki"])
            
            logging.info("Core plugins registered")
            
        except Exception as e:
            logging.error(f"Error registering plugins: {e}")
    
    def _handle_voice_event(self, event: VoiceEvent):
        """Handle real-time voice events from VoiceController - Iron Man Jarvis style"""
        try:
            logging.debug(f"Handling voice event: {event.event_type}")
            
            if event.event_type == 'wake_word':
                # Wake word detected - Give Iron Man style acknowledgment
                print(f"\n🔄 JARVIS: Wake word detected (confidence: {event.confidence:.2f})")
                print("⏳ Ready for command...")
                logging.info(f"Wake word detected: {event.data}")
                
            elif event.event_type == 'command':
                # Command received - Process with Iron Man style feedback
                print(f"\n🎤 COMMAND: {event.data}")
                print("⚡ Processing...")
                logging.info(f"Command received for real-time processing: {event.data}")
                
                # Create processing task with high priority
                task_id = f"voice_cmd_{int(time.time() * 1000)}"
                task = ProcessingTask(
                    task_id=task_id,
                    task_type='command',
                    data=event.data,
                    priority=10  # High priority for voice commands
                )
                
                # Queue task for immediate processing
                if not self.real_time_processor.queue_task(task):
                    logging.error("Failed to queue voice command for processing")
                    # Fallback to direct processing
                    response = self._process_query_sync(event.data)
                    print(f"💬 JARVIS: {response}")
                    self.voice.speak(response, async_mode=True)
                    
            elif event.event_type == 'error':
                print(f"\n⚠️ JARVIS: Audio processing issue - {event.data}")
                logging.warning(f"Voice processing error: {event.data}")
                
        except Exception as e:
            logging.error(f"Error handling voice event: {e}")
    
    def _process_query_sync(self, query: str, image_path: str = None) -> str:
        """Synchronous query processing for real-time use"""
        start_time = time.time()
        
        try:
            if not query or not query.strip():
                return "I didn't receive a query to process."
            
            query = query.strip()
            logging.info(f"Processing query (sync): {query[:50]}{'...' if len(query) > 50 else ''}")
            
            # Handle image analysis if image provided
            if image_path:
                image_results = self.image_analyzer.analyze_image(image_path)
                if image_results and not image_results.get('error'):
                    if image_results.get('faces'):
                        query += f" (detected {image_results['faces']} faces)"
                    if image_results.get('objects'):
                        objects = [obj['label'] for obj in image_results['objects'][:3]]
                        query += f" (detected objects: {', '.join(objects)})"
            
            # Context resolution
            context = self.context_manager.get_context()
            if "it" in query.lower() and context:
                # Simple pronoun resolution
                last_response = context[-1]["response"]
                query = query.lower().replace("it", last_response)
            
            # Route to appropriate plugin or handler
            response = self._route_query(query)
            
            # Store interaction (async to avoid blocking)
            if hasattr(self, 'real_time_processor') and self.real_time_processor.processing:
                storage_task = ProcessingTask(
                    task_id=f"storage_{int(time.time() * 1000)}",
                    task_type='storage',
                    data={'query': query, 'response': response},
                    priority=1  # Lower priority for storage
                )
                self.real_time_processor.queue_task(storage_task)
            else:
                # Fallback to synchronous storage
                self.knowledge_base.store_memory(query, metadata={"response": response})
                self.context_manager.add_interaction(query, response)
            
            # Send message if queue available
            self.message_queue.send_message({
                "command": query,
                "response": response
            }, "response_channel")
            
            # Track response time
            response_time = time.time() - start_time
            self.response_times.append(response_time)
            if len(self.response_times) > 100:
                self.response_times.pop(0)
            
            if response_time > self.low_latency_threshold:
                logging.warning(f"High latency response: {response_time:.2f}s")
            
            return response
            
        except Exception as e:
            error_msg = f"Error processing query: {e}"
            logging.error(error_msg)
            return error_msg
    
    def process_query(self, query: str, image_path: str = None, async_mode: bool = None) -> str:
        """Process a user query and return response - supports both sync and async modes"""
        # Determine if we should use async mode
        if async_mode is None:
            async_mode = self.real_time_mode and self.real_time_processor.processing
        
        if async_mode:
            # Queue for async processing
            task_id = f"query_{int(time.time() * 1000)}"
            task = ProcessingTask(
                task_id=task_id,
                task_type='query',
                data=query,
                priority=5  # Medium priority for general queries
            )
            
            if self.real_time_processor.queue_task(task):
                return "Processing your request..."
            else:
                # Fall back to sync processing
                logging.warning("Async processing queue full, falling back to sync")
                return self._process_query_sync(query, image_path)
        else:
            # Direct synchronous processing
            return self._process_query_sync(query, image_path)
    
    def start_real_time_mode(self) -> bool:
        """Start real-time continuous processing mode"""
        logging.info("Starting real-time mode...")
        
        try:
            # Start real-time processor
            if not self.real_time_processor.start():
                logging.error("Failed to start real-time processor")
                return False
            
            # Start continuous voice listening
            if self.voice.is_available():
                if not self.voice.start_continuous_listening():
                    logging.error("Failed to start continuous listening")
                    self.real_time_processor.stop()
                    return False
            
            self.running = True
            logging.info("Real-time mode started successfully")
            return True
            
        except Exception as e:
            logging.error(f"Error starting real-time mode: {e}")
            return False
    
    def stop_real_time_mode(self):
        """Stop real-time processing mode"""
        logging.info("Stopping real-time mode...")
        
        # Stop voice listening
        if hasattr(self.voice, 'stop_continuous_listening'):
            self.voice.stop_continuous_listening()
        
        # Stop real-time processor
        if hasattr(self.real_time_processor, 'stop'):
            self.real_time_processor.stop()
        
        self.running = False
        logging.info("Real-time mode stopped")
    
    def _route_query(self, query: str) -> str:
        """Route query to appropriate handler"""
        query_lower = query.lower()
        
        # Check for specific plugin triggers
        if "search the web" in query_lower or "google" in query_lower:
            search_term = query_lower.replace("search the web for", "").replace("google", "").strip()
            return self.plugin_manager.run_plugin("web_search", search_term)
        
        elif "wikipedia" in query_lower or "wiki" in query_lower:
            return self.plugin_manager.run_plugin("wikipedia", query)
        
        elif "what do you remember about" in query_lower:
            memory_query = query_lower.replace("what do you remember about", "").strip()
            memories = self.knowledge_base.retrieve_memory(memory_query)
            if memories:
                return f"I remember: {' | '.join(memories[:2])}"  # Show top 2 memories
            else:
                return f"I don't have specific memories about '{memory_query}'."
        
        elif query_lower in ["help", "what can you do", "capabilities"]:
            return self._get_capabilities_summary()
        
        else:
            # General knowledge retrieval
            memories = self.knowledge_base.retrieve_memory(query)
            if memories:
                return f"Based on what I know: {memories[0]}"
            else:
                return "I'm not sure how to help with that. Try asking about something specific or say 'help' for capabilities."
    
    def _get_capabilities_summary(self) -> str:
        """Get summary of current capabilities"""
        capabilities = []
        
        # Voice capabilities
        voice_caps = self.voice.get_capabilities()
        if voice_caps["speech_recognition"]:
            capabilities.append("voice recognition")
        if voice_caps["text_to_speech"]:
            capabilities.append("speech synthesis")
        
        # Plugin capabilities
        plugins = self.plugin_manager.get_enabled_plugins()
        if "web_search" in plugins:
            capabilities.append("web search")
        if "wikipedia" in plugins:
            capabilities.append("Wikipedia lookup")
        
        # Image capabilities
        img_caps = self.image_analyzer.get_capabilities()
        if img_caps["face_detection"]:
            capabilities.append("face detection")
        if img_caps["image_classification"]:
            capabilities.append("image recognition")
        
        # Memory capabilities
        if self.knowledge_base.enabled:
            capabilities.append("persistent memory")
        
        if capabilities:
            return f"I can help with: {', '.join(capabilities)}. Just ask me something!"
        else:
            return "I'm running with limited capabilities. Some dependencies may be missing."
    
    def run_interactive(self, real_time_mode: bool = None):
        """Run interactive mode with voice/text input - supports legacy and real-time modes"""
        if real_time_mode is None:
            real_time_mode = config.get('voice.continuous_listening', True)
        
        if real_time_mode and self.voice.is_available():
            # Start real-time continuous mode
            logging.info("Starting real-time interactive mode...")
            if self.start_real_time_mode():
                # Give it a moment to fully initialize
                time.sleep(2.0)
                
                # Show status after initialization
                print("\n🚀 JARVIS ONLINE - Real-time systems active")
                print(f"✅ System Running: {'YES' if self.running else 'NO'}")
                print(f"✅ Voice Listening: {'ACTIVE' if self.voice.is_listening() else 'INACTIVE'}")
                print(f"✅ Real-time Processing: {'ACTIVE' if self.real_time_processor.processing else 'INACTIVE'}")
                print("\n🎤 Listening for 'JARVIS'... (Say 'Jarvis' followed by your command)")
                print("Press Ctrl+C to stop\n")
                
                try:
                    # Keep running until stopped
                    while self.running:
                        time.sleep(1.0)  # Check status periodically
                        
                        # Optionally show periodic status updates
                        # This could be enhanced with activity indicators
                        
                except KeyboardInterrupt:
                    logging.info("Interrupted by user")
                finally:
                    print("\n🚀 JARVIS going offline...")
                    self.stop_real_time_mode()
            else:
                print("❌ Failed to start real-time mode. Falling back to legacy mode...")
                logging.warning("Failed to start real-time mode, falling back to legacy mode")
                self._run_legacy_interactive()
        else:
            # Legacy interactive mode
            self._run_legacy_interactive()
    
    def _run_legacy_interactive(self):
        """Legacy interactive mode for backward compatibility"""
        self.running = True
        logging.info("Starting legacy interactive mode...")
        
        try:
            while self.running:
                try:
                    # Try voice input first
                    if self.voice.is_available():
                        if self.voice.listen_for_wake_word():
                            command = self.voice.listen()
                            if command:
                                response = self.process_query(command, async_mode=False)
                                self.voice.speak(response, async_mode=False)
                    else:
                        # Fallback to text input
                        try:
                            command = input("\nYou: ").strip()
                            if command.lower() in ['quit', 'exit', 'bye']:
                                break
                            if command:
                                response = self.process_query(command, async_mode=False)
                                print(f"Jarvis: {response}")
                        except (KeyboardInterrupt, EOFError):
                            break
                    
                    time.sleep(0.1)  # Small delay to prevent excessive CPU usage
                    
                except KeyboardInterrupt:
                    logging.info("Interrupted by user")
                    break
                    
        except Exception as e:
            logging.error(f"Error in interactive mode: {e}")
        
        finally:
            self.running = False
            logging.info("Interactive mode stopped")
    
    def stop(self):
        """Stop the AI system and cleanup resources"""
        logging.info("AI system stopping...")
        
        # Stop real-time processing if active
        self.stop_real_time_mode()
        
        # Cleanup voice controller
        if hasattr(self.voice, 'cleanup'):
            self.voice.cleanup()
        
        self.running = False
        logging.info("AI system stopped")
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status including real-time metrics"""
        status = {
            "running": self.running,
            "real_time_mode": self.real_time_mode,
            "voice_available": self.voice.is_available(),
            "memory_enabled": self.knowledge_base.enabled,
            "message_queue_enabled": self.message_queue.enabled,
            "active_plugins": self.plugin_manager.get_enabled_plugins(),
            "image_processing": self.image_analyzer.get_capabilities()
        }
        
        # Add real-time processing metrics if available
        if hasattr(self, 'real_time_processor'):
            status["real_time_processor"] = self.real_time_processor.get_performance_metrics()
        
        # Add voice processing metrics if available
        if hasattr(self.voice, 'get_performance_metrics'):
            status["voice_processing"] = self.voice.get_performance_metrics()
        
        # Add response time metrics
        if self.response_times:
            avg_response_time = sum(self.response_times) / len(self.response_times)
            status["performance"] = {
                "avg_response_time": avg_response_time,
                "max_response_time": max(self.response_times),
                "low_latency_threshold": self.low_latency_threshold,
                "total_responses": len(self.response_times)
            }
        
        return status
    
    def get_performance_summary(self) -> str:
        """Get a human-readable performance summary"""
        status = self.get_system_status()
        
        lines = []
        lines.append("🚀 Jarvis AI System Status")
        lines.append("=" * 30)
        
        # Basic status
        lines.append(f"System Running: {'✅' if status['running'] else '❌'}")
        lines.append(f"Real-time Mode: {'✅' if status.get('real_time_mode') else '❌'}")
        lines.append(f"Voice Available: {'✅' if status['voice_available'] else '❌'}")
        
        # Performance metrics
        if 'performance' in status:
            perf = status['performance']
            lines.append(f"\n📊 Performance Metrics:")
            lines.append(f"  Average Response: {perf['avg_response_time']:.2f}s")
            lines.append(f"  Max Response: {perf['max_response_time']:.2f}s")
            lines.append(f"  Low Latency Threshold: {perf['low_latency_threshold']}s")
            lines.append(f"  Total Responses: {perf['total_responses']}")
        
        # Real-time processor metrics
        if 'real_time_processor' in status:
            rt = status['real_time_processor']
            lines.append(f"\n⚡ Real-time Processing:")
            lines.append(f"  Task Queue: {rt['task_queue_size']} items")
            lines.append(f"  Response Queue: {rt['response_queue_size']} items")
            lines.append(f"  Processing Active: {'✅' if rt['processing_active'] else '❌'}")
            lines.append(f"  Avg Processing Time: {rt['avg_processing_time']:.2f}s")
        
        # Voice processing metrics
        if 'voice_processing' in status:
            voice = status['voice_processing']
            lines.append(f"\n🎤 Voice Processing:")
            lines.append(f"  Audio Queue: {voice['audio_queue_size']} chunks")
            lines.append(f"  Listening Active: {'✅' if voice['listening_active'] else '❌'}")
        
        return "\n".join(lines)
