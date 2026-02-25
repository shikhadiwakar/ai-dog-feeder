#!/usr/bin/env python3
# test_hardware.py
# Quick hardware test - matches your working LED code style

import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

def turn_off_LED(led_pin):
    GPIO.setup(led_pin, GPIO.OUT)
    GPIO.output(led_pin, GPIO.LOW)
    print("LED {} Off".format(led_pin))

def turn_on_LED(led_pin):
    GPIO.setup(led_pin, GPIO.OUT)
    GPIO.output(led_pin, GPIO.HIGH)
    print("LED {} On".format(led_pin))

def test_servo(servo_pin):
    """Test servo movement"""
    GPIO.setup(servo_pin, GPIO.OUT)
    pwm = GPIO.PWM(servo_pin, 50)  # 50Hz
    pwm.start(0)
    
    print("\nServo test starting...")
    
    # Move to 0 degrees
    print("Moving to 0 degrees...")
    pwm.ChangeDutyCycle(2.0)
    time.sleep(1)
    
    # Move to 90 degrees
    print("Moving to 90 degrees...")
    pwm.ChangeDutyCycle(7.0)
    time.sleep(1)
    
    # Back to 0
    print("Moving back to 0 degrees...")
    pwm.ChangeDutyCycle(2.0)
    time.sleep(1)
    
    pwm.stop()
    print("Servo test complete!")

print("="*50)
print("SMART DOG FEEDER - Hardware Test")
print("="*50)

# Pin assignments (same as config.py)
blue_pin = 21
green_pin = 20
red_pin = 16
servo_pin = 12

try:
    print("\n1. Testing LEDs...")
    print("Blue LED:")
    turn_on_LED(blue_pin)
    time.sleep(2)
    turn_off_LED(blue_pin)
    
    print("\nGreen LED:")
    turn_on_LED(green_pin)
    time.sleep(2)
    turn_off_LED(green_pin)
    
    print("\nRed LED:")
    turn_on_LED(red_pin)
    time.sleep(2)
    turn_off_LED(red_pin)
    
    print("\n2. Testing Servo...")
    test_servo(servo_pin)
    
    print("\n" + "="*50)
    print("All tests complete!")
    print("="*50)

except KeyboardInterrupt:
    print("\nTest interrupted")

finally:
    GPIO.cleanup()
    print("GPIO cleaned up")
