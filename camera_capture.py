# camera_capture.py
# Camera capture module for Smart Dog Feeder
# Handles frame capture from USB webcam or Pi Camera

import cv2
import config
import numpy as np

class CameraCapture:
    """Handles camera initialization and frame capture"""
    
    def __init__(self):
        """Initialize camera connection"""
        self.camera_index = config.CAMERA_INDEX
        self.width = config.CAPTURE_WIDTH
        self.height = config.CAPTURE_HEIGHT
        self.cap = None
        
        if config.ENABLE_DEBUG_OUTPUT:
            print("[CAMERA] Initializing camera...")
        
        self._initialize_camera()
    
    def _initialize_camera(self):
        """Open camera and set resolution"""
        try:
            # Try to open camera
            self.cap = cv2.VideoCapture(self.camera_index)
            
            if not self.cap.isOpened():
                raise Exception("Could not open camera at index {}".format(
                    self.camera_index))
            
            # Set resolution
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            
            # Verify settings
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            if config.ENABLE_DEBUG_OUTPUT:
                print("[CAMERA] Camera opened successfully")
                print("[CAMERA] Resolution: {}x{}".format(
                    actual_width, actual_height))
            
            # Warm up camera (capture and discard a few frames)
            for i in range(5):
                self.cap.read()
            
        except Exception as e:
            error_msg = "[CAMERA ERROR] Failed to initialize: {}".format(str(e))
            print(error_msg)
            raise
    
    def capture_frame(self):
        """
        Capture a single frame from the camera
        
        Returns:
            numpy.ndarray: BGR image frame, or None if capture failed
        """
        if not self.cap or not self.cap.isOpened():
            print("[CAMERA ERROR] Camera not initialized or disconnected")
            return None
        
        ret, frame = self.cap.read()
        
        if not ret or frame is None:
            print("[CAMERA ERROR] Failed to capture frame")
            return None
        
        if config.ENABLE_DEBUG_OUTPUT:
            print("[CAMERA] Frame captured: shape={}".format(frame.shape))
        
        return frame
    
    def is_opened(self):
        """Check if camera is currently open"""
        return self.cap is not None and self.cap.isOpened()
    
    def release(self):
        """Release camera resources"""
        if self.cap:
            self.cap.release()
            if config.ENABLE_DEBUG_OUTPUT:
                print("[CAMERA] Camera released")
    
    def __del__(self):
        """Destructor to ensure camera is released"""
        self.release()


# Test function
if __name__ == "__main__":
    import time
    
    print("=== Camera Capture Test ===")
    print("This will capture and save test images.")
    print("Press Ctrl+C to stop.\n")
    
    try:
        camera = CameraCapture()
        
        if not camera.is_opened():
            print("ERROR: Could not open camera!")
            exit(1)
        
        print("Camera initialized successfully!")
        print("\nCapturing test images...")
        
        # Capture 5 test images
        for i in range(5):
            print("\nCapture {} of 5...".format(i + 1))
            frame = camera.capture_frame()
            
            if frame is not None:
                filename = "test_capture_{}.jpg".format(i + 1)
                cv2.imwrite(filename, frame)
                print("Saved: {}".format(filename))
                print("Image shape: {}".format(frame.shape))
            else:
                print("Failed to capture frame!")
            
            time.sleep(1)
        
        print("\n=== Test Complete ===")
        print("Check current directory for test_capture_*.jpg files")
        
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
    except Exception as e:
        print("Error during test: {}".format(str(e)))
    finally:
        camera.release()
        cv2.destroyAllWindows()
