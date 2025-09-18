"""
Image Processing Module for Jarvis AI Agent
Handles face detection, recognition, and general image classification
"""
# Suppress TensorFlow warnings first
try:
    from .tf_warnings_fix import suppress_tf_warnings
except ImportError:
    pass

import logging
import os
from typing import List, Dict, Optional, Tuple, Any

# Check for required dependencies
try:
    import cv2
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    logging.warning("OpenCV not available. Video processing will be disabled.")

try:
    import face_recognition
    FACE_RECOGNITION_AVAILABLE = True
except ImportError:
    FACE_RECOGNITION_AVAILABLE = False
    # Note: We use DeepFace for face detection instead

try:
    from deepface import DeepFace
    DEEPFACE_AVAILABLE = True
except ImportError:
    DEEPFACE_AVAILABLE = False
    logging.warning("DeepFace not available. Advanced face analysis will be disabled.")

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    logging.error("NumPy not available. Image processing will not work.")

try:
    from tensorflow.keras.applications import MobileNetV2
    from tensorflow.keras.applications.mobilenet_v2 import preprocess_input, decode_predictions
    from tensorflow.keras.preprocessing import image
    import tensorflow as tf
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    logging.warning("TensorFlow not available. Advanced image classification will be disabled.")

try:
    from PIL import Image, ImageGrab
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logging.warning("PIL not available. Some image operations will be disabled.")

from config.config import config


class FaceDetector:
    """Handles face detection and recognition tasks"""
    
    def __init__(self):
        self.enabled = DEEPFACE_AVAILABLE or FACE_RECOGNITION_AVAILABLE
        if not self.enabled:
            logging.warning("No face detection libraries available")
        else:
            if DEEPFACE_AVAILABLE:
                logging.info("Face detection enabled with DeepFace (advanced AI)")
            elif FACE_RECOGNITION_AVAILABLE:
                logging.info("Face detection enabled with face_recognition library")
    
    def detect_faces(self, image_path: str) -> Optional[List[Tuple[int, int, int, int]]]:
        """
        Detect faces in an image
        Args:
            image_path: Path to the image file
        Returns:
            List of face locations as (top, right, bottom, left) tuples, or None if error
        """
        if not FACE_RECOGNITION_AVAILABLE:
            logging.warning("Face recognition not available")
            return None
        
        if not os.path.exists(image_path):
            logging.error(f"Image file not found: {image_path}")
            return None
        
        try:
            # Load image
            image = face_recognition.load_image_file(image_path)
            
            # Find face locations
            face_locations = face_recognition.face_locations(image)
            
            if face_locations:
                logging.info(f"Detected {len(face_locations)} face(s) in {image_path}")
                return face_locations
            else:
                logging.info(f"No faces detected in {image_path}")
                return []
                
        except Exception as e:
            logging.error(f"Error detecting faces in {image_path}: {e}")
            return None
    
    def recognize_faces(self, image_path: str) -> Optional[Dict[str, Any]]:
        """
        Analyze faces for identity and other attributes
        Args:
            image_path: Path to the image file
        Returns:
            Analysis results or None if error
        """
        if not DEEPFACE_AVAILABLE:
            logging.warning("DeepFace not available for face recognition")
            return None
        
        if not os.path.exists(image_path):
            logging.error(f"Image file not found: {image_path}")
            return None
        
        try:
            # Analyze faces using DeepFace
            analysis = DeepFace.analyze(
                img_path=image_path, 
                actions=['age', 'gender', 'race', 'emotion'],
                enforce_detection=False
            )
            
            logging.info(f"Face analysis completed for {image_path}")
            return analysis
            
        except Exception as e:
            logging.error(f"Error analyzing faces in {image_path}: {e}")
            return None
    
    def encode_faces(self, image_path: str) -> Optional[List]:
        """
        Generate face encodings for face matching
        Args:
            image_path: Path to the image file
        Returns:
            List of face encodings or None if error
        """
        if not FACE_RECOGNITION_AVAILABLE:
            logging.warning("Face recognition not available")
            return None
        
        try:
            image = face_recognition.load_image_file(image_path)
            encodings = face_recognition.face_encodings(image)
            
            if encodings:
                logging.info(f"Generated {len(encodings)} face encoding(s) for {image_path}")
                return encodings
            else:
                logging.info(f"No face encodings generated for {image_path}")
                return []
                
        except Exception as e:
            logging.error(f"Error encoding faces in {image_path}: {e}")
            return None


class ImageProcessor:
    """Handles general image classification and processing"""
    
    def __init__(self):
        self.model = None
        self.enabled = False
        
        if TENSORFLOW_AVAILABLE:
            try:
                # Load MobileNetV2 for image classification
                self.model = MobileNetV2(weights='imagenet')
                self.enabled = True
                logging.info("Image processor initialized with MobileNetV2")
            except Exception as e:
                logging.error(f"Error loading MobileNetV2 model: {e}")
        else:
            logging.warning("TensorFlow not available. Image classification disabled.")
    
    def process_image(self, image_path: str) -> Optional[List[Tuple[str, str, float]]]:
        """
        Classify objects in an image
        Args:
            image_path: Path to the image file
        Returns:
            List of (class_id, label, confidence) tuples, or None if error
        """
        if not self.enabled or not self.model:
            logging.warning("Image processing not available")
            return None
        
        if not os.path.exists(image_path):
            logging.error(f"Image file not found: {image_path}")
            return None
        
        try:
            # Load and preprocess image
            img = image.load_img(image_path, target_size=(224, 224))
            img_array = image.img_to_array(img)
            img_array = np.expand_dims(img_array, axis=0)
            img_array = preprocess_input(img_array)
            
            # Make predictions
            predictions = self.model.predict(img_array, verbose=0)
            
            # Decode predictions
            decoded_predictions = decode_predictions(predictions, top=3)[0]
            
            logging.info(f"Image classification completed for {image_path}")
            logging.debug(f"Top predictions: {decoded_predictions}")
            
            return decoded_predictions
            
        except Exception as e:
            logging.error(f"Error processing image {image_path}: {e}")
            return None
    
    def capture_screenshot(self, save_path: str = "screenshot.png") -> Optional[str]:
        """
        Capture a screenshot of the current screen
        Args:
            save_path: Path to save the screenshot
        Returns:
            Path to saved screenshot or None if error
        """
        if not PIL_AVAILABLE:
            logging.warning("PIL not available for screenshot capture")
            return None
        
        try:
            # Capture screenshot
            screenshot = ImageGrab.grab()
            
            # Save screenshot
            screenshot.save(save_path)
            
            logging.info(f"Screenshot saved to {save_path}")
            return save_path
            
        except Exception as e:
            logging.error(f"Error capturing screenshot: {e}")
            return None
    
    def resize_image(self, image_path: str, size: Tuple[int, int], output_path: str = None) -> Optional[str]:
        """
        Resize an image
        Args:
            image_path: Path to input image
            size: Target size as (width, height)
            output_path: Path for output image (defaults to input_path with _resized suffix)
        Returns:
            Path to resized image or None if error
        """
        if not PIL_AVAILABLE:
            logging.warning("PIL not available for image resizing")
            return None
        
        try:
            with Image.open(image_path) as img:
                resized_img = img.resize(size, Image.Resampling.LANCZOS)
                
                if output_path is None:
                    name, ext = os.path.splitext(image_path)
                    output_path = f"{name}_resized{ext}"
                
                resized_img.save(output_path)
                logging.info(f"Image resized and saved to {output_path}")
                return output_path
                
        except Exception as e:
            logging.error(f"Error resizing image {image_path}: {e}")
            return None


class VideoProcessor:
    """Handles video processing tasks"""
    
    def __init__(self):
        self.enabled = OPENCV_AVAILABLE
        if not self.enabled:
            logging.warning("OpenCV not available. Video processing disabled.")
    
    def extract_frames(self, video_path: str, output_dir: str, frame_interval: int = 30) -> List[str]:
        """
        Extract frames from a video
        Args:
            video_path: Path to video file
            output_dir: Directory to save frames
            frame_interval: Extract every Nth frame
        Returns:
            List of saved frame paths
        """
        if not self.enabled:
            logging.warning("Video processing not available")
            return []
        
        try:
            # Create output directory
            os.makedirs(output_dir, exist_ok=True)
            
            # Open video
            cap = cv2.VideoCapture(video_path)
            frame_paths = []
            frame_count = 0
            saved_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Save frame at intervals
                if frame_count % frame_interval == 0:
                    frame_path = os.path.join(output_dir, f"frame_{saved_count:06d}.jpg")
                    cv2.imwrite(frame_path, frame)
                    frame_paths.append(frame_path)
                    saved_count += 1
                
                frame_count += 1
            
            cap.release()
            logging.info(f"Extracted {saved_count} frames from {video_path}")
            return frame_paths
            
        except Exception as e:
            logging.error(f"Error extracting frames from {video_path}: {e}")
            return []


class ImageAnalyzer:
    """High-level image analysis combining multiple processors"""
    
    def __init__(self):
        self.face_detector = FaceDetector()
        self.image_processor = ImageProcessor()
        self.video_processor = VideoProcessor()
    
    def analyze_image(self, image_path: str) -> Dict[str, Any]:
        """
        Comprehensive image analysis
        Args:
            image_path: Path to image file
        Returns:
            Dictionary with analysis results
        """
        results = {
            "image_path": image_path,
            "faces": None,
            "face_analysis": None,
            "objects": None,
            "error": None
        }
        
        if not os.path.exists(image_path):
            results["error"] = f"Image file not found: {image_path}"
            return results
        
        try:
            # Face detection
            if self.face_detector.enabled:
                faces = self.face_detector.detect_faces(image_path)
                if faces:
                    results["faces"] = len(faces)
                    
                    # Face analysis
                    face_analysis = self.face_detector.recognize_faces(image_path)
                    if face_analysis:
                        results["face_analysis"] = face_analysis
            
            # Object classification
            if self.image_processor.enabled:
                objects = self.image_processor.process_image(image_path)
                if objects:
                    results["objects"] = [{"label": obj[1], "confidence": float(obj[2])} for obj in objects]
            
            logging.info(f"Comprehensive image analysis completed for {image_path}")
            
        except Exception as e:
            results["error"] = str(e)
            logging.error(f"Error in comprehensive image analysis: {e}")
        
        return results
    
    def get_capabilities(self) -> Dict[str, bool]:
        """Get current image processing capabilities"""
        return {
            "face_detection": self.face_detector.enabled,
            "image_classification": self.image_processor.enabled,
            "video_processing": self.video_processor.enabled,
            "opencv_available": OPENCV_AVAILABLE,
            "tensorflow_available": TENSORFLOW_AVAILABLE,
            "face_recognition_available": FACE_RECOGNITION_AVAILABLE,
            "deepface_available": DEEPFACE_AVAILABLE,
            "pil_available": PIL_AVAILABLE
        }