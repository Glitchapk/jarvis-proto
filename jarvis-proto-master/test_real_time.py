#!/usr/bin/env python3
"""
Test script for real-time AI agent functionality
"""
import sys
import os
import time
import logging

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.core import AICore, VoiceEvent
from config.config import config

def test_voice_event_handling():
    """Test voice event handling"""
    print("🧪 Testing voice event handling...")
    
    # Initialize AI Core
    ai_core = AICore()
    
    # Create test voice events
    wake_word_event = VoiceEvent(
        event_type='wake_word',
        data='jarvis',
        confidence=0.95
    )
    
    command_event = VoiceEvent(
        event_type='command',
        data='what can you do',
        confidence=1.0
    )
    
    # Test event handling
    print("Testing wake word event...")
    ai_core._handle_voice_event(wake_word_event)
    
    print("Testing command event...")
    ai_core._handle_voice_event(command_event)
    
    # Wait a moment for processing
    time.sleep(2)
    
    print("✅ Voice event handling test completed")
    ai_core.stop()

def test_real_time_processor():
    """Test real-time processing system"""
    print("\n🧪 Testing real-time processor...")
    
    ai_core = AICore()
    
    # Start real-time processor
    if ai_core.real_time_processor.start():
        print("✅ Real-time processor started")
        
        # Test task queueing
        from src.core import ProcessingTask
        
        task = ProcessingTask(
            task_id="test_task_1",
            task_type="query",
            data="what can you do",
            priority=5
        )
        
        if ai_core.real_time_processor.queue_task(task):
            print("✅ Task queued successfully")
        else:
            print("❌ Failed to queue task")
        
        # Wait for processing
        time.sleep(3)
        
        # Check performance metrics
        metrics = ai_core.real_time_processor.get_performance_metrics()
        print(f"📊 Performance metrics: {metrics}")
        
        ai_core.real_time_processor.stop()
        print("✅ Real-time processor stopped")
    else:
        print("❌ Failed to start real-time processor")
    
    ai_core.stop()

def test_system_status():
    """Test system status reporting"""
    print("\n🧪 Testing system status reporting...")
    
    ai_core = AICore()
    
    # Get system status
    status = ai_core.get_system_status()
    print("📊 System Status:")
    for key, value in status.items():
        print(f"  {key}: {value}")
    
    # Get performance summary
    print("\n📈 Performance Summary:")
    print(ai_core.get_performance_summary())
    
    ai_core.stop()
    print("✅ System status test completed")

def test_voice_controller():
    """Test voice controller capabilities"""
    print("\n🧪 Testing voice controller...")
    
    ai_core = AICore()
    voice = ai_core.voice
    
    print(f"Voice available: {voice.is_available()}")
    print(f"Capabilities: {voice.get_capabilities()}")
    
    if hasattr(voice, 'get_performance_metrics'):
        print(f"Performance metrics: {voice.get_performance_metrics()}")
    
    # Test TTS
    print("Testing text-to-speech...")
    voice.speak("Real-time AI agent test", async_mode=False)
    
    ai_core.stop()
    print("✅ Voice controller test completed")

def main():
    """Run all tests"""
    print("🚀 Starting Real-time AI Agent Tests")
    print("=" * 50)
    
    # Set up logging
    logging.basicConfig(level=logging.INFO)
    
    try:
        test_voice_event_handling()
        test_real_time_processor()
        test_system_status()
        test_voice_controller()
        
        print("\n" + "=" * 50)
        print("✅ All tests completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()