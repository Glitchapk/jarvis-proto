#!/usr/bin/env python3
"""
Warning Suppressor Module for Jarvis AI Agent
Suppresses all warnings from optional dependencies to provide a clean user experience
"""
import os
import sys
import warnings
import logging


def suppress_all_warnings():
    """Suppress all warnings from optional libraries and system components"""
    
    # Suppress Python warnings
    warnings.filterwarnings("ignore")
    
    # Suppress TensorFlow warnings
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
    os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
    
    # Suppress CUDA warnings
    os.environ['CUDA_VISIBLE_DEVICES'] = ''
    
    # Suppress other library warnings
    os.environ['PYTHONWARNINGS'] = 'ignore'
    
    # Configure logging to suppress warnings
    logging.getLogger('tensorflow').setLevel(logging.ERROR)
    logging.getLogger('deepface').setLevel(logging.ERROR)
    logging.getLogger('PIL').setLevel(logging.ERROR)
    logging.getLogger('cv2').setLevel(logging.ERROR)
    logging.getLogger('speech_recognition').setLevel(logging.ERROR)
    logging.getLogger('pyttsx3').setLevel(logging.ERROR)
    
    # Suppress matplotlib warnings
    try:
        import matplotlib
        matplotlib.use('Agg')
    except ImportError:
        pass


def safe_import(module_name, fallback_name=None):
    """Safely import modules without warnings"""
    try:
        module = __import__(module_name)
        return module, True
    except ImportError:
        if fallback_name:
            try:
                fallback = __import__(fallback_name)
                return fallback, True
            except ImportError:
                pass
        return None, False


def check_audio_system():
    """Check and initialize audio system without warnings"""
    try:
        import speech_recognition as sr
        import pyttsx3
        
        # Test microphone quietly
        r = sr.Recognizer()
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=0.5)
        
        # Test TTS quietly
        engine = pyttsx3.init()
        engine.setProperty('rate', 200)
        
        return True
    except Exception:
        return False


def initialize_silent_mode():
    """Initialize all components in silent mode"""
    suppress_all_warnings()
    
    # Redirect stderr temporarily to suppress initialization warnings
    original_stderr = sys.stderr
    try:
        sys.stderr = open(os.devnull, 'w')
        
        # Import and initialize problematic libraries
        try:
            import tensorflow as tf
            tf.get_logger().setLevel('ERROR')
        except ImportError:
            pass
            
        try:
            import deepface
        except ImportError:
            pass
            
    finally:
        sys.stderr.close()
        sys.stderr = original_stderr


# Call on module import
suppress_all_warnings()