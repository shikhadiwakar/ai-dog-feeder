# led_control.py
# LED control functions for Smart Dog Feeder
# Uses RPi.GPIO (compatible with your existing working code)

import RPi.GPIO as GPIO
import config

# Initialize GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

class LEDController:
    """Controls the three status LEDs for the dog feeder"""
    
    def __init__(self):
        """Initialize all LED pins as outputs"""
        self.red_pin = config.LED_RED_PIN
        self.green_pin = config.LED_GREEN_PIN
        self.blue_pin = config.LED_BLUE_PIN
        
        # Setup all pins
        GPIO.setup(self.red_pin, GPIO.OUT)
        GPIO.setup(self.green_pin, GPIO.OUT)
        GPIO.setup(self.blue_pin, GPIO.OUT)
        
        # Start with all LEDs off
        self.all_off()
    
    def turn_on_LED(self, led_pin):
        """Turn on a specific LED"""
        GPIO.output(led_pin, GPIO.HIGH)
    
    def turn_off_LED(self, led_pin):
        """Turn off a specific LED"""
        GPIO.output(led_pin, GPIO.LOW)
    
    def all_off(self):
        """Turn off all LEDs"""
        GPIO.output(self.red_pin, GPIO.LOW)
        GPIO.output(self.green_pin, GPIO.LOW)
        GPIO.output(self.blue_pin, GPIO.LOW)
    
    def red_on(self):
        """Turn on red LED only (not authorized state)"""
        self.all_off()
        GPIO.output(self.red_pin, GPIO.HIGH)
        if config.ENABLE_DEBUG_OUTPUT:
            print("[LED] Red ON - Not Authorized")
    
    def green_on(self):
        """Turn on green LED only (authorized/dispensing state)"""
        self.all_off()
        GPIO.output(self.green_pin, GPIO.HIGH)
        if config.ENABLE_DEBUG_OUTPUT:
            print("[LED] Green ON - Authorized")
    
    def blue_on(self):
        """Turn on blue LED only (system ready/scanning state)"""
        self.all_off()
        GPIO.output(self.blue_pin, GPIO.HIGH)
        if config.ENABLE_DEBUG_OUTPUT:
            print("[LED] Blue ON - System Ready")
    
    def cleanup(self):
        """Clean up GPIO resources"""
        self.all_off()
        # Note: Don't call GPIO.cleanup() here as servo also uses GPIO


# Test function
if __name__ == "__main__":
    import time
    
    print("Testing LED Controller...")
    led = LEDController()
    
    try:
        print("Testing Blue LED (System Ready)...")
        led.blue_on()
        time.sleep(2)
        
        print("Testing Green LED (Authorized)...")
        led.green_on()
        time.sleep(2)
        
        print("Testing Red LED (Not Authorized)...")
        led.red_on()
        time.sleep(2)
        
        print("All LEDs off...")
        led.all_off()
        
        print("LED test complete!")
        
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
    finally:
        led.cleanup()
        GPIO.cleanup()
