# servo_control.py
# Servo motor control for Smart Dog Feeder gate mechanism
# Uses RPi.GPIO for PWM control

import RPi.GPIO as GPIO
import time
import config

# Initialize GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

class ServoController:
    """Controls the servo motor for the food gate"""
    
    def __init__(self):
        """Initialize servo on GPIO pin with PWM"""
        self.servo_pin = config.SERVO_GPIO_PIN
        self.close_angle = config.SERVO_CLOSE_ANGLE
        self.open_angle = config.SERVO_OPEN_ANGLE
        
        # Setup servo pin
        GPIO.setup(self.servo_pin, GPIO.OUT)
        
        # Create PWM instance at 50Hz (standard for servos)
        self.pwm = GPIO.PWM(self.servo_pin, 50)
        
        # Start PWM with 0% duty cycle (will set position immediately)
        self.pwm.start(0)
        
        # Initialize to closed position
        self.is_gate_open = False
        self.close_gate()
        
        if config.ENABLE_DEBUG_OUTPUT:
            print("[SERVO] Initialized on GPIO{}".format(self.servo_pin))
    
    def angle_to_duty_cycle(self, angle):
        """
        Convert angle (0-180 degrees) to duty cycle (2-12%)
        
        Servo PWM Details:
        - Frequency: 50Hz (20ms period)
        - 0 degrees   = 1.0ms pulse = 5.0% duty cycle
        - 90 degrees  = 1.5ms pulse = 7.5% duty cycle
        - 180 degrees = 2.0ms pulse = 10.0% duty cycle
        
        Formula: duty_cycle = (angle / 18) + 2
        """
        duty = (angle / 18.0) + 2.0
        return duty
    
    def set_angle(self, angle):
        """Set servo to specific angle (0-180 degrees)"""
        if angle < 0:
            angle = 0
        elif angle > 180:
            angle = 180
        
        duty = self.angle_to_duty_cycle(angle)
        self.pwm.ChangeDutyCycle(duty)
        
        if config.ENABLE_DEBUG_OUTPUT:
            print("[SERVO] Moving to {} degrees (duty cycle: {:.1f}%)".format(
                angle, duty))
        
        # Wait for servo to reach position
        time.sleep(config.SERVO_MOVE_DELAY)
        
        # Stop sending PWM signal to prevent jitter
        self.pwm.ChangeDutyCycle(0)
    
    def open_gate(self):
        """Open the food gate"""
        if config.ENABLE_DEBUG_OUTPUT:
            print("[SERVO] Opening gate...")
        
        self.set_angle(self.open_angle)
        self.is_gate_open = True
    
    def close_gate(self):
        """Close the food gate"""
        if config.ENABLE_DEBUG_OUTPUT:
            print("[SERVO] Closing gate...")
        
        self.set_angle(self.close_angle)
        self.is_gate_open = False
    
    def is_open(self):
        """Check if gate is currently open"""
        return self.is_gate_open
    
    def cleanup(self):
        """Clean up PWM and GPIO resources"""
        if config.ENABLE_DEBUG_OUTPUT:
            print("[SERVO] Cleaning up...")
        
        # Ensure gate is closed before cleanup
        if self.is_gate_open:
            self.close_gate()
        
        self.pwm.stop()
        # Note: Don't call GPIO.cleanup() here as LEDs also use GPIO


# Test function
if __name__ == "__main__":
    print("=== Servo Calibration and Test ===")
    print("This will help you find the correct open and close angles.")
    print("Press Ctrl+C to stop at any time.\n")
    
    servo = ServoController()
    
    try:
        while True:
            print("\nServo Test Menu:")
            print("1. Test CLOSE angle ({}°)".format(config.SERVO_CLOSE_ANGLE))
            print("2. Test OPEN angle ({}°)".format(config.SERVO_OPEN_ANGLE))
            print("3. Manual angle input")
            print("4. Full cycle test")
            print("5. Exit")
            
            choice = input("\nEnter choice (1-5): ").strip()
            
            if choice == '1':
                print("Moving to CLOSE position...")
                servo.close_gate()
                print("Gate should now be CLOSED (blocking food).")
                input("Press Enter to continue...")
                
            elif choice == '2':
                print("Moving to OPEN position...")
                servo.open_gate()
                print("Gate should now be OPEN (dispensing food).")
                input("Press Enter to continue...")
                
            elif choice == '3':
                angle_str = input("Enter angle (0-180): ").strip()
                try:
                    angle = int(angle_str)
                    print("Moving to {} degrees...".format(angle))
                    servo.set_angle(angle)
                    input("Press Enter to continue...")
                except ValueError:
                    print("Invalid angle. Please enter a number.")
                    
            elif choice == '4':
                print("Running full cycle test...")
                print("Closing gate...")
                servo.close_gate()
                time.sleep(2)
                print("Opening gate...")
                servo.open_gate()
                time.sleep(2)
                print("Closing gate...")
                servo.close_gate()
                print("Cycle complete!")
                
            elif choice == '5':
                print("Exiting...")
                break
                
            else:
                print("Invalid choice. Please enter 1-5.")
    
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
    
    finally:
        servo.cleanup()
        GPIO.cleanup()
        print("Servo test complete!")
