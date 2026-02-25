# AI-Powered Smart Dog Feeder
**Raspberry Pi 3 Implementation**

This is a fully functional code implementation for the smart dog feeder prototype documented in the technical specification.

---

## Quick Start Guide

### 1. Hardware Setup

Connect components as specified in your motor/LED connection documentation:

**Servo Motor (MG996R):**
- Red wire → External 5V power supply (+)
- Brown/Black wire → External power supply GND + Pi GND (shared ground)
- Yellow/Orange wire → GPIO12 (Physical Pin 32)

**LEDs (with 330-ohm resistors):**
- Red LED → GPIO16 (Physical Pin 36)
- Green LED → GPIO20 (Physical Pin 38)  
- Blue LED → GPIO21 (Physical Pin 40)
- All cathodes → GND

**Camera:**
- USB Webcam → Any USB port
- OR Pi Camera Module → CSI ribbon cable port

### 2. Software Installation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install system dependencies
sudo apt install -y python3-pip python3-venv
sudo apt install -y libopencv-dev python3-opencv
sudo apt install -y libatlas-base-dev

# Create virtual environment
python3 -m venv ~/feeder_env
source ~/feeder_env/bin/activate

# Install Python packages
pip install opencv-python
pip install numpy
pip install RPi.GPIO

# Try to install tflite-runtime (for AI model)
pip install tflite-runtime
# If above fails, code will run in simulation mode
```

### 3. Run Individual Tests

Test each component separately before running the full system:

```bash
cd ~/smart_dog_feeder

# Test LEDs
python3 led_control.py

# Test servo (calibration mode)
python3 servo_control.py

# Test camera
python3 camera_capture.py

# Test AI recognition (requires model file)
python3 dog_recognition.py
```

### 4. Run Full System

```bash
python3 main_controller.py
```

The system will:
1. Initialize all hardware (LEDs flash to confirm)
2. Turn on blue LED (system ready)
3. Continuously scan for authorized dog
4. Turn on green LED and dispense food when authorized dog detected
5. Flash red LED when unauthorized detection
6. Log all events to `logs/feeder_log.txt`

Press `Ctrl+C` to stop.

---

## Configuration

Edit `config.py` to customize:

- **Servo angles:** Calibrate `SERVO_CLOSE_ANGLE` and `SERVO_OPEN_ANGLE`
- **Dispense duration:** Adjust `DISPENSE_DURATION` (seconds gate stays open)
- **Cooldown period:** Set `COOLDOWN_PERIOD` (seconds between dispenses)
- **AI threshold:** Change `CONFIDENCE_THRESHOLD` (0.0-1.0)
- **Consecutive frames:** Set `CONSECUTIVE_FRAMES` (reduces false positives)

---

## Training the AI Model

The system runs in **simulation mode** until you provide a trained model.

### Training Steps (on a separate computer):

1. Collect 20-50 images of your authorized dog
2. Collect 20-50 images of other dogs/animals/empty scenes
3. Train a MobileNetV2 binary classifier
4. Export to TensorFlow Lite format
5. Copy `model.tflite` to `smart_dog_feeder/models/`

See the technical documentation for detailed training instructions.

---

## File Structure

```
smart_dog_feeder/
├── config.py              # All configuration constants
├── led_control.py         # LED control (red/green/blue)
├── servo_control.py       # Servo motor control
├── camera_capture.py      # Camera frame capture
├── dog_recognition.py     # AI model inference
├── main_controller.py     # Main system loop
├── requirements.txt       # Python dependencies
├── README.md             # This file
│
├── models/
│   └── model.tflite      # Trained AI model (you provide)
│
├── logs/
│   └── feeder_log.txt    # System event log
│
└── data/
    ├── authorized_dog/   # Training images
    └── not_authorized/   # Training images
```

---

## Troubleshooting

**Camera not found:**
- Check USB connection or CSI cable
- Try: `ls /dev/video*` to see available cameras
- Enable camera in `sudo raspi-config` (for Pi Camera)

**Servo not moving:**
- Verify external power supply is 5-6V
- Check shared ground connection
- Run `servo_control.py` calibration test

**LEDs not working:**
- Verify GPIO pin numbers in `config.py`
- Check resistor connections (330 ohms)
- Test with your original working LED code

**AI model errors:**
- System runs in simulation mode without model file
- Place `model.tflite` in `models/` directory
- Check model input/output shapes match expectations

**Permission denied on GPIO:**
- Add user to gpio group: `sudo usermod -a -G gpio $USER`
- Reboot after adding to group

---

## Running on Startup

To start the feeder automatically on boot:

```bash
# Create systemd service
sudo nano /etc/systemd/system/dogfeeder.service
```

Paste this content:

```ini
[Unit]
Description=Smart Dog Feeder
After=network.target

[Service]
ExecStart=/home/pi/feeder_env/bin/python3 /home/pi/smart_dog_feeder/main_controller.py
Restart=always
User=pi
WorkingDirectory=/home/pi/smart_dog_feeder

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable dogfeeder.service
sudo systemctl start dogfeeder.service

# Check status
sudo systemctl status dogfeeder.service

# View logs
sudo journalctl -u dogfeeder.service -f
```

---

## Safety Notes

- Never power servo from Pi's 5V pin
- Always use external power supply for servo
- Ensure shared ground between Pi and servo power
- Test servo movement before installing food container
- Monitor first few feeding cycles
- Check log file regularly

---

## License

Educational/Prototype Use - Based on technical documentation v1.0

---

## Support

Check the full technical documentation for:
- Detailed hardware assembly instructions
- AI model training procedures
- Advanced configuration options
- Troubleshooting guide
- Future enhancement ideas
