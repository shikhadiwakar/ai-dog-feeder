#!/usr/bin/env python3
# main_controller.py
# Main orchestration loop for AI-Powered Smart Dog Feeder
# Integrates camera, AI model, servo, and LEDs

import RPi.GPIO as GPIO
import time
import sys
from datetime import datetime

# Import project modules
import config
from camera_capture import CameraCapture
from dog_recognition import DogRecognizer
from servo_control import ServoController
from led_control import LEDController


class SmartDogFeeder:
    """Main controller for the smart dog feeder system"""
    
    def __init__(self):
        """Initialize all subsystems"""
        print("\n" + "="*50)
        print("AI-POWERED SMART DOG FEEDER")
        print("Raspberry Pi 3 - Version 1.0")
        print("="*50 + "\n")
        
        # Initialize components
        self.camera = None
        self.recognizer = None
        self.servo = None
        self.leds = None
        
        # State tracking
        self.last_dispense_time = 0
        self.consecutive_detections = 0
        
        # Setup logging
        self._setup_logging()
        
        # Initialize hardware
        self._initialize_system()
    
    def _setup_logging(self):
        """Setup log file"""
        import os
        log_dir = os.path.dirname(config.LOG_FILE)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Write startup message
        self.log_event("=== System Starting ===")
    
    def _initialize_system(self):
        """Initialize all hardware components"""
        try:
            print("[INIT] Initializing LEDs...")
            self.leds = LEDController()
            self.leds.blue_on()  # Show system is starting
            
            print("[INIT] Initializing servo...")
            self.servo = ServoController()
            
            print("[INIT] Initializing camera...")
            self.camera = CameraCapture()
            
            print("[INIT] Loading AI model...")
            self.recognizer = DogRecognizer()
            
            print("\n[INIT] All systems initialized successfully!")
            self.log_event("System initialized successfully")
            
            # Flash LEDs to show ready
            self.leds.green_on()
            time.sleep(0.3)
            self.leds.red_on()
            time.sleep(0.3)
            self.leds.blue_on()
            
        except Exception as e:
            print("\n[INIT ERROR] Failed to initialize: {}".format(str(e)))
            self.log_event("Initialization failed: {}".format(str(e)))
            self.cleanup()
            sys.exit(1)
    
    def log_event(self, message):
        """Write event to log file with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = "[{}] {}\n".format(timestamp, message)
        
        try:
            with open(config.LOG_FILE, 'a') as f:
                f.write(log_line)
        except Exception as e:
            print("[LOG ERROR] Could not write to log: {}".format(str(e)))
        
        if config.ENABLE_DEBUG_OUTPUT:
            print("[LOG] {}".format(message))
    
    def check_cooldown(self):
        """Check if cooldown period has elapsed since last dispense"""
        current_time = time.time()
        elapsed = current_time - self.last_dispense_time
        
        if elapsed < config.COOLDOWN_PERIOD:
            remaining = config.COOLDOWN_PERIOD - elapsed
            if config.ENABLE_DEBUG_OUTPUT:
                print("[COOLDOWN] {:.0f} seconds remaining".format(remaining))
            return False
        
        return True
    
    def dispense_food(self):
        """Execute food dispensing sequence"""
        print("\n" + "="*50)
        print("DISPENSING FOOD")
        print("="*50)
        
        self.log_event("Starting food dispense")
        
        # Turn on green LED
        self.leds.green_on()
        
        # Open gate
        self.servo.open_gate()
        
        # Keep gate open for configured duration
        print("[DISPENSE] Gate open for {} seconds...".format(
            config.DISPENSE_DURATION))
        time.sleep(config.DISPENSE_DURATION)
        
        # Close gate
        self.servo.close_gate()
        
        # Return to blue LED (ready state)
        self.leds.blue_on()
        
        # Update last dispense time
        self.last_dispense_time = time.time()
        
        print("[DISPENSE] Dispense complete!")
        print("="*50 + "\n")
        
        self.log_event("Food dispensed successfully")
    
    def process_frame(self):
        """Capture and process a single frame"""
        # Capture frame
        frame = self.camera.capture_frame()
        
        if frame is None:
            print("[WARNING] Failed to capture frame, skipping...")
            self.log_event("Frame capture failed")
            return
        
        # Run AI inference
        label, confidence = self.recognizer.run_inference(frame)
        
        # Log detection
        detection_msg = "Detection: {} ({:.1f}% confidence)".format(
            label, confidence * 100)
        
        print("\n{}".format(detection_msg))
        
        # Check if authorized
        if label == 'authorized_dog' and confidence >= config.CONFIDENCE_THRESHOLD:
            # Increment consecutive detection counter
            self.consecutive_detections += 1
            
            print("[DETECTION] Authorized dog detected!")
            print("[DETECTION] Consecutive detections: {}/{}".format(
                self.consecutive_detections, config.CONSECUTIVE_FRAMES))
            
            self.log_event(detection_msg + " - AUTHORIZED")
            
            # Check if we have enough consecutive detections
            if self.consecutive_detections >= config.CONSECUTIVE_FRAMES:
                # Check cooldown
                if self.check_cooldown():
                    # Dispense food
                    self.dispense_food()
                    
                    # Reset counter
                    self.consecutive_detections = 0
                else:
                    print("[COOLDOWN] Cannot dispense - cooldown active")
                    self.log_event("Dispense blocked - cooldown active")
        
        else:
            # Not authorized or low confidence
            if self.consecutive_detections > 0:
                print("[DETECTION] Lost authorization - resetting counter")
                self.consecutive_detections = 0
            
            # Flash red LED briefly
            self.leds.red_on()
            time.sleep(0.5)
            self.leds.blue_on()
            
            self.log_event(detection_msg + " - NOT AUTHORIZED")
    
    def run(self):
        """Main system loop"""
        print("\n[SYSTEM] Starting main loop...")
        print("[SYSTEM] Scanning for authorized dog...")
        print("[SYSTEM] Press Ctrl+C to stop\n")
        
        self.leds.blue_on()
        self.log_event("Main loop started")
        
        try:
            while True:
                # Process one frame
                self.process_frame()
                
                # Wait before next capture
                time.sleep(config.CAPTURE_INTERVAL)
        
        except KeyboardInterrupt:
            print("\n\n[SYSTEM] Shutdown requested by user")
            self.log_event("System shutdown by user")
        
        except Exception as e:
            print("\n[SYSTEM ERROR] Unexpected error: {}".format(str(e)))
            self.log_event("System error: {}".format(str(e)))
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up all resources"""
        print("\n[CLEANUP] Shutting down system...")
        
        try:
            if self.servo:
                self.servo.cleanup()
            
            if self.leds:
                self.leds.cleanup()
            
            if self.camera:
                self.camera.release()
            
            GPIO.cleanup()
            
            print("[CLEANUP] Cleanup complete")
            self.log_event("System shutdown complete")
        
        except Exception as e:
            print("[CLEANUP ERROR] {}".format(str(e)))


def main():
    """Main entry point"""
    feeder = SmartDogFeeder()
    feeder.run()


if __name__ == "__main__":
    main()
