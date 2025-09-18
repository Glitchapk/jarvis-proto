#!/usr/bin/env python3
"""
Demo JARVIS face detection with webcam or images
"""
import sys
import os
import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def main():
    print("📷 JARVIS Face Detection Demo")
    print("="*40)
    
    try:
        from src.image_processing import ImageAnalyzer
        
        # Initialize analyzer
        analyzer = ImageAnalyzer()
        print("✅ JARVIS Image Analysis System Online")
        
        # Test with webcam
        print("\n🎥 Testing with webcam...")
        print("Press 'q' to quit, 's' to save screenshot")
        
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Cannot open webcam")
            return
        
        print("✅ Webcam connected - JARVIS is now analyzing...")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Convert BGR to RGB for processing
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Use OpenCV's built-in face detection for real-time
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            # Draw rectangles around faces
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, 'JARVIS: Face Detected', (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            # Show frame
            cv2.imshow('JARVIS Face Detection', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                # Save and analyze with DeepFace
                cv2.imwrite('temp_face.jpg', frame)
                print("\n📸 Analyzing captured image with JARVIS AI...")
                
                try:
                    results = analyzer.analyze_image('temp_face.jpg')
                    if results and not results.get('error'):
                        print("🧠 JARVIS Analysis Results:")
                        if 'faces' in results:
                            print(f"   👤 Faces detected: {results['faces']}")
                        if 'objects' in results:
                            print(f"   🔍 Objects found: {len(results['objects'])}")
                            for obj in results['objects'][:3]:
                                print(f"      • {obj['label']} ({obj['confidence']:.2f})")
                except Exception as e:
                    print(f"⚠️ Advanced analysis error: {e}")
                
                # Clean up
                try:
                    os.remove('temp_face.jpg')
                except:
                    pass
        
        cap.release()
        cv2.destroyAllWindows()
        print("\n👋 JARVIS Face Detection Demo Complete")
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Demo stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Note: Make sure you have a webcam connected")

if __name__ == "__main__":
    main()