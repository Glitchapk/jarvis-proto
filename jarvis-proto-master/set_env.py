#!/usr/bin/env python3
"""
Set environment variables to suppress TensorFlow warnings
"""
import os

def setup_environment():
    """Setup environment variables for cleaner JARVIS startup"""
    
    # Suppress TensorFlow warnings
    os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # Only errors
    
    # Suppress other verbose logging
    os.environ['PYTHONWARNINGS'] = 'ignore'
    
    print("✅ Environment configured for clean JARVIS startup")

if __name__ == "__main__":
    setup_environment()