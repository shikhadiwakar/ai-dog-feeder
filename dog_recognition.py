# dog_recognition.py
# AI model inference for dog recognition
# Uses TensorFlow Lite for edge inference

import cv2
import numpy as np
import config

# Try to import TFLite runtime
try:
    from tflite_runtime.interpreter import Interpreter
    TFLITE_AVAILABLE = True
except ImportError:
    try:
        import tensorflow as tf
        TFLITE_AVAILABLE = True
        print("[MODEL] Using full TensorFlow (tflite_runtime not available)")
    except ImportError:
        TFLITE_AVAILABLE = False
        print("[MODEL WARNING] Neither tflite_runtime nor tensorflow found!")
        print("[MODEL WARNING] Running in SIMULATION mode")


class DogRecognizer:
    """Handles AI model loading and inference for dog recognition"""
    
    def __init__(self):
        """Load and initialize the TFLite model"""
        self.model_path = config.MODEL_PATH
        self.input_size = config.INPUT_IMAGE_SIZE
        self.interpreter = None
        self.input_details = None
        self.output_details = None
        self.model_loaded = False
        
        if TFLITE_AVAILABLE:
            self._load_model()
        else:
            print("[MODEL] Running in SIMULATION mode - random predictions")
    
    def _load_model(self):
        """Load the TFLite model file"""
        try:
            if config.ENABLE_DEBUG_OUTPUT:
                print("[MODEL] Loading model from: {}".format(self.model_path))
            
            # Load TFLite model
            self.interpreter = Interpreter(model_path=self.model_path)
            self.interpreter.allocate_tensors()
            
            # Get input and output details
            self.input_details = self.interpreter.get_input_details()
            self.output_details = self.interpreter.get_output_details()
            
            self.model_loaded = True
            
            if config.ENABLE_DEBUG_OUTPUT:
                print("[MODEL] Model loaded successfully")
                print("[MODEL] Input shape: {}".format(
                    self.input_details[0]['shape']))
                print("[MODEL] Output shape: {}".format(
                    self.output_details[0]['shape']))
        
        except FileNotFoundError:
            print("[MODEL ERROR] Model file not found: {}".format(
                self.model_path))
            print("[MODEL] Running in SIMULATION mode")
            self.model_loaded = False
        
        except Exception as e:
            print("[MODEL ERROR] Failed to load model: {}".format(str(e)))
            print("[MODEL] Running in SIMULATION mode")
            self.model_loaded = False
    
    def preprocess_frame(self, frame):
        """
        Preprocess frame for model input
        
        Args:
            frame: OpenCV BGR image (numpy array)
        
        Returns:
            numpy.ndarray: Preprocessed image ready for inference
        """
        # Resize to model input size
        resized = cv2.resize(frame, (self.input_size, self.input_size),
                           interpolation=cv2.INTER_AREA)
        
        # Convert BGR to RGB
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        
        # Convert to float32 and normalize to [0, 1]
        normalized = rgb.astype(np.float32) / 255.0
        
        # Add batch dimension: (224, 224, 3) -> (1, 224, 224, 3)
        batched = np.expand_dims(normalized, axis=0)
        
        return batched
    
    def run_inference(self, frame):
        """
        Run model inference on a frame
        
        Args:
            frame: OpenCV BGR image
        
        Returns:
            tuple: (label, confidence)
                label: 'authorized_dog' or 'not_authorized'
                confidence: float between 0.0 and 1.0
        """
        if not self.model_loaded:
            # Simulation mode - return random results for testing
            import random
            label = random.choice(['authorized_dog', 'not_authorized'])
            confidence = random.uniform(0.5, 0.95)
            
            if config.ENABLE_DEBUG_OUTPUT:
                print("[MODEL SIMULATION] Label: {}, Confidence: {:.2f}".format(
                    label, confidence))
            
            return label, confidence
        
        try:
            # Preprocess the frame
            processed = self.preprocess_frame(frame)
            
            # Set input tensor
            self.interpreter.set_tensor(
                self.input_details[0]['index'], processed)
            
            # Run inference
            self.interpreter.invoke()
            
            # Get output tensor
            output = self.interpreter.get_tensor(
                self.output_details[0]['index'])
            
            # output shape is (1, 2) for binary classification
            # [probability_class_0, probability_class_1]
            probabilities = output[0]
            
            # Get predicted class (highest probability)
            predicted_class = np.argmax(probabilities)
            confidence = float(probabilities[predicted_class])
            
            # Map class index to label
            label = config.CLASS_LABELS.get(predicted_class, 'unknown')
            
            if config.ENABLE_DEBUG_OUTPUT:
                print("[MODEL] Inference complete")
                print("[MODEL] Probabilities: {}".format(probabilities))
                print("[MODEL] Predicted: {} (confidence: {:.2f})".format(
                    label, confidence))
            
            return label, confidence
        
        except Exception as e:
            print("[MODEL ERROR] Inference failed: {}".format(str(e)))
            return 'not_authorized', 0.0


# Test function
if __name__ == "__main__":
    import time
    from camera_capture import CameraCapture
    
    print("=== Dog Recognition Test ===")
    print("This will test the AI model with live camera feed.")
    print("Press Ctrl+C to stop.\n")
    
    try:
        # Initialize camera and model
        camera = CameraCapture()
        recognizer = DogRecognizer()
        
        if not camera.is_opened():
            print("ERROR: Could not open camera!")
            exit(1)
        
        print("System initialized. Running inference test...\n")
        
        # Run inference on 10 frames
        for i in range(10):
            print("\n--- Frame {} ---".format(i + 1))
            
            # Capture frame
            frame = camera.capture_frame()
            
            if frame is None:
                print("Failed to capture frame!")
                continue
            
            # Run inference
            label, confidence = recognizer.run_inference(frame)
            
            print("Result: {} ({:.1f}% confidence)".format(
                label, confidence * 100))
            
            # Check against threshold
            if label == 'authorized_dog' and confidence >= config.CONFIDENCE_THRESHOLD:
                print(">>> AUTHORIZED - Would dispense food!")
            else:
                print(">>> NOT AUTHORIZED - Gate stays locked")
            
            time.sleep(1)
        
        print("\n=== Test Complete ===")
        
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
    except Exception as e:
        print("Error during test: {}".format(str(e)))
    finally:
        camera.release()
