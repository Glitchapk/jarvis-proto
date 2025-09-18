#!/usr/bin/env python3
"""
TensorFlow warning suppression
"""
import warnings
import os

def suppress_tf_warnings():
    """Suppress TensorFlow warnings and deprecation notices"""
    
    # Set TensorFlow environment variables before import
    os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
    
    # Suppress specific warnings
    warnings.filterwarnings('ignore', category=UserWarning, module='.*tensorflow.*')
    warnings.filterwarnings('ignore', category=FutureWarning, module='.*tensorflow.*')
    warnings.filterwarnings('ignore', category=DeprecationWarning, module='.*tensorflow.*')
    
    # Suppress specific deprecated function warnings
    warnings.filterwarnings('ignore', message='.*sparse_softmax_cross_entropy.*')

# Apply suppression when module is imported
suppress_tf_warnings()