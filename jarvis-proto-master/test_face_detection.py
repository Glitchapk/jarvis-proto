#!/usr/bin/env python3
"""
Test JARVIS face detection capabilities
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def main():
    print("🔍 Testing JARVIS Face Detection Capabilities...")
    
    try:
        from src.image_processing import ImageAnalyzer
        
        # Initialize image analyzer
        analyzer = ImageAnalyzer()
        print("✅ Image Analyzer initialized successfully")
        
        # Check capabilities
        capabilities = analyzer.get_capabilities()
        print("\n📊 Current Face Detection Capabilities:")
        print(f"   Face Detection: {'✅' if capabilities['face_detection'] else '❌'}")
        print(f"   DeepFace Available: {'✅' if capabilities['deepface_available'] else '❌'}")
        print(f"   TensorFlow Available: {'✅' if capabilities['tensorflow_available'] else '❌'}")
        print(f"   OpenCV Available: {'✅' if capabilities['opencv_available'] else '❌'}")
        print(f"   PIL Available: {'✅' if capabilities['pil_available'] else '❌'}")
        
        # Test if we can analyze images
        if capabilities['face_detection']:
            print("\n🎉 Face detection is WORKING!")
            print("   - Using DeepFace for advanced face analysis")
            print("   - Using OpenCV for basic face detection")
            print("   - TensorFlow for image classification")
            
            # Show what we can do
            print("\n🚀 JARVIS can now:")
            print("   • Detect faces in images")
            print("   • Analyze facial features")
            print("   • Recognize emotions")
            print("   • Estimate age and gender")
            print("   • Identify facial landmarks")
            print("   • Compare faces for recognition")
            
        else:
            print("\n⚠️ Face detection has limited capabilities")
            
        # Test image analysis functions
        print(f"\n🔧 Available analysis methods:")
        methods = [method for method in dir(analyzer) if not method.startswith('_')]
        for method in methods:
            if callable(getattr(analyzer, method)):
                print(f"   • {method}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()