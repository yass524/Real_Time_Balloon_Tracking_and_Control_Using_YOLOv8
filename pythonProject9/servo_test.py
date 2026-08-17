import cv2
import numpy as np
import serial
from ultralytics import YOLO

# Load trained balloon detection model
model = YOLO("runs/detect/train3/weights/best.pt")

CENTER_THRESHOLD = 50  # Pixels

# Connect to ESP32 (update port name)
ser = serial.Serial("COM5", 115200)  # Replace "COMX" with your ESP32 port

# Track servo positions (0 to 180 degrees)
x_angle = 90
y_angle = 90
STEP = 10  # Degrees to move per update

def move_motor(x_dir, y_dir):
    global x_angle, y_angle, STEP

    if x_dir == "RIGHT":
        x_angle = min(x_angle + STEP, 180)
    elif x_dir == "LEFT":
        x_angle = max(x_angle - STEP, 0)

    if y_dir == "UP":
        y_angle = max(y_angle - STEP, 0)
    elif y_dir == "DOWN":
        y_angle = min(y_angle + STEP, 180)

    command = f"MOVE {x_angle} {y_angle}\n"
    ser.write(command.encode())

def shoot():
    ser.write(b"SHOOT\n")

cap = cv2.VideoCapture(0)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame)

    for result in results:
        for box in result.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            confidence = box.conf[0].item()
            class_id = int(box.cls[0].item())

            if class_id == 0 and confidence > 0.5:
                balloon_center_x = (x1 + x2) // 2
                balloon_center_y = (y1 + y2) // 2
                frame_center_x = frame.shape[1] // 2
                frame_center_y = frame.shape[0] // 2

                x_offset = balloon_center_x - frame_center_x
                y_offset = balloon_center_y - frame_center_y

                if abs(x_offset) > CENTER_THRESHOLD:
                    move_motor("RIGHT" if x_offset > 0 else "LEFT", "NONE")
                if abs(y_offset) > CENTER_THRESHOLD:
                    move_motor("NONE", "DOWN" if y_offset > 0 else "UP")

                if abs(x_offset) <= CENTER_THRESHOLD and abs(y_offset) <= CENTER_THRESHOLD:
                    shoot()

    cv2.imshow("Balloon Tracking", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
