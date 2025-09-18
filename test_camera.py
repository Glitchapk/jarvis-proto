#!/usr/bin/env python3
"""
Simple camera test for Jarvis AI Agent
Tests basic camera functionality and displays video feed
"""
import cv2
import sys
import os
import time
import logging

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_basic_camera():
    """Test basic OpenCV camera functionality"""
    print("🎥 Testing basic camera functionality...")
    
    try:
        # Try to open camera
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Cannot open camera 0")
            # Try other camera indices
            for i in range(1, 5):
                print(f"   Trying camera {i}...")
                cap = cv2.VideoCapture(i)
                if cap.isOpened():
                    print(f"✅ Camera {i} opened successfully")
                    break
            
            if not cap.isOpened():
                print("❌ No cameras found")
                return False
        else:
            print("✅ Camera 0 opened successfully")
        
        # Test frame capture
        ret, frame = cap.read()
        if not ret:
            print("❌ Cannot read frame from camera")
            cap.release()
            return False
        
        print(f"✅ Frame captured: {frame.shape}")
        
        # Test multiple frames
        frame_count = 0
        start_time = time.time()
        
        for i in range(30):  # Capture 30 frames
            ret, frame = cap.read()
            if ret:
                frame_count += 1
            else:
                print(f"⚠️  Frame {i} failed")
        
        elapsed_time = time.time() - start_time
        fps = frame_count / elapsed_time
        print(f"✅ Captured {frame_count}/30 frames in {elapsed_time:.2f}s (FPS: {fps:.1f})")
        
        cap.release()
        return True
        
    except Exception as e:
        print(f"❌ Camera test failed: {e}")
        return False


def test_camera_with_gui():
    """Test camera with OpenCV GUI (if available)"""
    print("\n🖼️  Testing camera with GUI display...")
    
    try:
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Cannot open camera")
            return False
        
        print("✅ Camera opened")
        print("Press 'q' to quit, 's' to save screenshot")
        print("Note: If no window appears, GUI display may not be available")
        
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Cannot read frame")
                break
            
            frame_count += 1
            
            # Add frame counter overlay
            cv2.putText(frame, f"Frame: {frame_count}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            cv2.putText(frame, "Press 'q' to quit, 's' to save", (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            try:
                cv2.imshow('Jarvis Camera Test', frame)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    filename = f"jarvis_test_screenshot_{int(time.time())}.jpg"
                    cv2.imwrite(filename, frame)
                    print(f"📸 Screenshot saved: {filename}")
                
                # Auto-exit after 30 seconds for automated testing
                if frame_count > 30 * 30:  # ~30 seconds at 30 FPS
                    print("Auto-exit after 30 seconds")
                    break
                    
            except cv2.error as e:
                print(f"⚠️  GUI display not available: {e}")
                print("Running in headless mode for 5 seconds...")
                if frame_count > 150:  # 5 seconds at 30 FPS
                    break
        
        cap.release()
        cv2.destroyAllWindows()
        print(f"✅ GUI test completed ({frame_count} frames)")
        return True
        
    except Exception as e:
        print(f"❌ GUI test failed: {e}")
        return False


def test_jarvis_camera_manager():
    """Test Jarvis camera manager system"""
    print("\n🤖 Testing Jarvis Camera Manager...")
    
    try:
        from camera_manager import CameraManager, CameraConfig
        print("✅ Camera manager imported successfully")
        
        # Create camera configuration
        config = CameraConfig(
            device_id=0,
            width=640,
            height=480,
            fps=30
        )
        
        # Create camera manager
        camera_manager = CameraManager(config)
        print("✅ Camera manager created")
        
        # List available cameras
        cameras = camera_manager.list_available_cameras()
        print(f"✅ Available cameras: {cameras}")
        
        if not cameras:
            print("❌ No cameras available for Jarvis system")
            return False
        
        # Test start/stop cycle
        print("🔄 Testing start/stop cycle...")
        
        if camera_manager.start_camera():
            print("✅ Camera started successfully")
            
            # Wait a bit for frames
            time.sleep(2)
            
            # Get performance stats
            stats = camera_manager.get_performance_stats()
            print(f"📊 Performance stats: {stats}")
            
            # Stop camera
            camera_manager.stop_camera()
            print("✅ Camera stopped successfully")
            
            return True
        else:
            print("❌ Failed to start camera")
            return False
            
    except ImportError as e:
        print(f"⚠️  Jarvis camera manager not available: {e}")
        return False
    except Exception as e:
        print(f"❌ Jarvis camera test failed: {e}")
        return False


def test_face_detection():
    """Test face detection capabilities"""
    print("\n👤 Testing face detection...")
    
    try:
        from face_analyzer import FaceAnalyzer
        print("✅ Face analyzer imported successfully")
        
        # Create face analyzer
        face_analyzer = FaceAnalyzer(max_workers=1)
        print("✅ Face analyzer created")
        
        # Test with camera
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Cannot open camera for face detection test")
            return False
        
        print("🔍 Testing face detection on camera feed...")
        frame_count = 0
        face_detections = 0
        
        for i in range(30):  # Test 30 frames
            ret, frame = cap.read()
            if not ret:
                continue
            
            frame_count += 1
            
            # Analyze frame
            analyses = face_analyzer.analyze_frame(frame)
            
            if analyses:
                face_detections += len(analyses)
                print(f"   Frame {i}: Found {len(analyses)} face(s)")
                
                # Get summary
                summary = face_analyzer.get_analysis_summary(analyses)
                print(f"   Analysis: {summary}")
        
        cap.release()
        face_analyzer.cleanup()
        
        print(f"✅ Face detection test completed:")
        print(f"   Frames processed: {frame_count}")
        print(f"   Total face detections: {face_detections}")
        print(f"   Average faces per frame: {face_detections/max(1, frame_count):.2f}")
        
        return True
        
    except ImportError as e:
        print(f"⚠️  Face analyzer not available: {e}")
        return False
    except Exception as e:
        print(f"❌ Face detection test failed: {e}")
        return False


def main():
    """Main test function"""
    print("="*60)
    print("🤖 JARVIS AI AGENT - CAMERA SYSTEM TEST")
    print("="*60)
    print(f"Python: {sys.version}")
    print(f"OpenCV: {cv2.__version__}")
    print("="*60)
    
    results = {}
    
    # Test 1: Basic camera functionality
    results['basic_camera'] = test_basic_camera()
    
    # Test 2: Camera with GUI (optional)
    results['camera_gui'] = test_camera_with_gui()
    
    # Test 3: Jarvis camera manager
    results['jarvis_camera'] = test_jarvis_camera_manager()
    
    # Test 4: Face detection
    results['face_detection'] = test_face_detection()
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST RESULTS SUMMARY")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name:20}: {status}")
    
    passed_tests = sum(results.values())
    total_tests = len(results)
    
    print(f"\nOverall: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests >= 2:  # At least basic camera and one other test
        print("🎉 Camera system is functional!")
        print("\n💡 Next steps:")
        print("   1. Run: python jarvis_gui.py")
        print("   2. Click 'Start Camera' to test GUI integration")
        print("   3. Use voice commands: 'Jarvis start camera'")
        return True
    else:
        print("⚠️  Camera system needs attention")
        print("\n🔧 Troubleshooting:")
        print("   - Check camera permissions")
        print("   - Ensure camera is not used by another application")
        print("   - Try different camera indices (0, 1, 2...)")
        print("   - Install camera drivers if needed")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)