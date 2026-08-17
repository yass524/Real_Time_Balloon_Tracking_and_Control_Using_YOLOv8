# Balloon Tracking System

A real-time computer-vision and embedded-systems project that detects a balloon with a camera, calculates its position, and drives a two-axis tracking mechanism.

![Balloon tracking hardware prototype](assets/hardware-prototype.jpg)

▶️ [Watch the hardware demonstration](assets/balloon-tracking-demo.mov)

## How it works

```mermaid
flowchart LR
    Camera[Camera feed] --> Jetson[Jetson Nano\nYOLOv8 detection]
    Jetson -->|Balloon center: x, y\nUART| Arduino[Arduino]
    Arduino --> X[X-axis stepper motor]
    Arduino --> Y[Y-axis stepper motor]
```

1. A camera provides a live video stream to an NVIDIA Jetson Nano.
2. A YOLOv8 model detects the balloon and calculates the center of its bounding box.
3. The Jetson sends the balloon's `x,y` coordinates to an Arduino through UART.
4. The Arduino converts the coordinates into X- and Y-axis motor movement for the stepper-motor drivers.

## Project highlights

- Real-time balloon detection using YOLOv8.
- NVIDIA Jetson Nano deployment for on-device inference.
- UART communication between the Jetson Nano and Arduino.
- Two-axis stepper-motor control for object tracking.
- Adjustable confidence threshold, center dead zone, coordinate offsets, and automatic recentering.

## Repository layout

```text
.
├── assets/
│   ├── hardware-prototype.jpg
│   └── balloon-tracking-demo.mov
├── motors.ino                 # Arduino stepper-motor controller
├── pythonProject9/
│   ├── main.py                # Jetson Nano detection and UART script
│   └── runs/detect/train3/weights/best.pt
├── requirements.txt
└── README.md
```

## Running the detection script

The script expects the trained YOLOv8 weights at `pythonProject9/runs/detect/train3/weights/best.pt`.

```bash
python3 -m pip install -r requirements.txt
python3 pythonProject9/main.py
```

On macOS, the script runs in camera-only mode for testing. On the Jetson Nano, it enables the Arduino UART connection automatically.

Press `q` to close the camera window.

## Hardware and communication

| Component | Role |
| --- | --- |
| Camera | Captures the balloon video stream |
| NVIDIA Jetson Nano | Runs YOLOv8 inference and calculates balloon coordinates |
| Arduino | Receives coordinates over UART and controls the motors |
| X-axis stepper motor | Horizontal tracking movement |
| Y-axis stepper motor | Vertical tracking movement |
| Stepper drivers | Drive the two stepper motors from Arduino signals |

## Configuration

The main values for calibration are in `pythonProject9/main.py` and `motors.ino`:

- YOLO model path and confidence threshold
- Camera index and 320 × 320 tracking resolution
- UART serial port and baud rate
- Center dead zone
- Camera-to-mechanism X/Y offsets
- Stepper movement calibration and recenter timeout

## Notes

- The included model weights are required for inference. If you decide not to publish them, place a compatible YOLOv8 `.pt` model at the documented model path.
- The `pythonProject9` folder also contains recovered training and experiment files retained from project development.
