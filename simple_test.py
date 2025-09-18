#!/usr/bin/env python3
import sys
import os
import time

print("Starting simple diagnostic...")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    print("1. Importing AICore...")
    from src.core import AICore
    print("✅ Import successful")
    
    print("2. Creating AICore instance...")
    ai_core = AICore()
    print("✅ AICore created")
    
    print("3. Getting status...")
    status = ai_core.get_system_status()
    print(f"✅ Status retrieved: {status.get('running', 'unknown')}")
    
    print("4. Testing start_real_time_mode...")
    result = ai_core.start_real_time_mode()
    print(f"✅ Start result: {result}")
    
    if result:
        time.sleep(2)
        print(f"5. System running after start: {ai_core.running}")
        ai_core.stop_real_time_mode()
        print("6. Real-time mode stopped")
    
    print("Diagnostic complete!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()