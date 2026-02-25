# config.py
# Configuration file for AI-Powered Smart Dog Feeder
# Raspberry Pi 3 - GPIO Pin Assignments and System Constants

# ============================================================
# GPIO PIN ASSIGNMENTS (BCM numbering)
# ============================================================
SERVO_GPIO_PIN = 12      # GPIO12 (Physical Pin 32) - Servo signal wire
LED_RED_PIN = 16         # GPIO16 (Physical Pin 36) - Red LED (not authorized)
LED_GREEN_PIN = 20       # GPIO20 (Physical Pin 38) - Green LED (authorized)
LED_BLUE_PIN = 21        # GPIO21 (Physical Pin 40) - Blue LED (system ready)

# ============================================================
# SERVO CONTROL SETTINGS
# ============================================================
# Servo angles - CALIBRATE THESE based on your physical setup
SERVO_CLOSE_ANGLE = 0    # Degrees - gate closed (no food)
SERVO_OPEN_ANGLE = 90    # Degrees - gate open (dispense food)

# Dispense timing
DISPENSE_DURATION = 2.0  # Seconds the gate stays open
SERVO_MOVE_DELAY = 0.5   # Seconds to wait for servo to reach position

# ============================================================
# AI MODEL SETTINGS
# ============================================================
MODEL_PATH = 'models/model.tflite'
CONFIDENCE_THRESHOLD = 0.80  # 80% confidence required to authorize
INPUT_IMAGE_SIZE = 224       # Model expects 224x224 images

# ============================================================
# CAMERA SETTINGS
# ============================================================
CAMERA_INDEX = 0         # 0 for /dev/video0 (USB webcam or Pi Camera)
CAPTURE_WIDTH = 640      # Camera resolution width
CAPTURE_HEIGHT = 480     # Camera resolution height
CAPTURE_INTERVAL = 2.0   # Seconds between frame captures

# ============================================================
# SYSTEM BEHAVIOR SETTINGS
# ============================================================
COOLDOWN_PERIOD = 60     # Seconds before allowing next dispense
CONSECUTIVE_FRAMES = 3   # Number of consecutive positive detections required

# ============================================================
# LOGGING SETTINGS
# ============================================================
LOG_FILE = 'logs/feeder_log.txt'
ENABLE_DEBUG_OUTPUT = True

# ============================================================
# CLASS LABELS
# ============================================================
CLASS_LABELS = {
    0: 'authorized_dog',
    1: 'not_authorized'
}
