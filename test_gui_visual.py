#!/usr/bin/env python3
"""
GUI Visual Test Script for Jarvis Complete Interface
Tests all visual components and states of the animated sphere.
"""

import sys
import time
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer
from jarvis_complete_gui import JarvisCompleteMainWindow

def test_gui_states():
    """Test different GUI states and animations"""
    app = QApplication(sys.argv)
    window = JarvisCompleteMainWindow()
    window.show()
    
    # Test sequence with different states
    states_to_test = [
        ('idle', 2000),
        ('listening', 3000),
        ('thinking', 2000),
        ('speaking', 3000),
        ('error', 2000),
        ('idle', 1000)
    ]
    
    def change_state(state_index=[0]):  # Mutable default for closure
        if state_index[0] < len(states_to_test):
            state, duration = states_to_test[state_index[0]]
            print(f"Testing state: {state}")
            
            # Update sphere state
            sphere = window.sphere_widget
            sphere.current_state = state
            sphere.update()
            
            # Schedule next state change
            state_index[0] += 1
            if state_index[0] < len(states_to_test):
                QTimer.singleShot(duration, lambda: change_state(state_index))
            else:
                print("Visual test complete!")
    
    # Start the test sequence
    QTimer.singleShot(1000, change_state)  # Start after 1 second
    
    # Add test messages to chat
    QTimer.singleShot(500, lambda: window.add_message("system", "GUI Test Started"))
    QTimer.singleShot(1500, lambda: window.add_message("user", "Testing animated sphere states"))
    QTimer.singleShot(4000, lambda: window.add_message("assistant", "All visual components are working perfectly!"))
    
    return app.exec_()

if __name__ == "__main__":
    print("Starting Jarvis GUI Visual Test...")
    print("This will cycle through different sphere states:")
    print("- Idle (blue glow)")
    print("- Listening (green pulsing)")
    print("- Thinking (yellow rotation)")
    print("- Speaking (orange waves)")
    print("- Error (red alert)")
    print("- Back to Idle")
    
    test_gui_states()