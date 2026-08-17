"""Detect balloons with YOLOv8 and send their 320 x 320 coordinates to an Arduino."""

from pathlib import Path
import sys
import time

import cv2
import serial
import torch
from ultralytics import YOLO


PROJECT_DIR = Path(__file__).resolve().parent
MODEL_PATH = PROJECT_DIR / "runs/detect/train3/weights/best.pt"
SERIAL_PORT = "/dev/ttyACM0"
BAUD_RATE = 115200
CAMERA_INDEX = 0
FRAME_SIZE = 320
CONFIDENCE_THRESHOLD = 0.5
CENTER_THRESHOLD = 80
SHOW_WINDOW = True
# The Jetson uses Linux and an Arduino serial connection; a Mac demo uses camera-only mode.
ENABLE_ARDUINO = sys.platform.startswith("linux")


def select_device():
    """Return the best supported inference device on this computer."""
    if torch.cuda.is_available():
        torch.backends.cudnn.benchmark = True
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def connect_to_arduino():
    """Connect to the Arduino, or continue in camera-only mode."""
    if not ENABLE_ARDUINO:
        print("Arduino disabled; running in camera-only mode.")
        return None

    if not hasattr(serial, "Serial"):
        print("PySerial is not installed correctly; running in camera-only mode.")
        return None

    try:
        connection = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)  # Arduino boards commonly reset when their serial port opens.
        print(f"Connected to Arduino at {SERIAL_PORT}")
        return connection
    except Exception as error:
        print(f"Arduino unavailable ({error}); running in camera-only mode.")
        return None


def send_coordinates(connection, x, y):
    """Send one newline-terminated x,y coordinate pair to the Arduino."""
    message = f"{x},{y}\n"
    if connection is not None:
        connection.write(message.encode())
    print("Sent coordinates:", message.strip())


def main():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model weights were not found: {MODEL_PATH}")

    device = select_device()
    print(f"Using device: {device}")

    arduino = connect_to_arduino()
    model = YOLO(MODEL_PATH)
    camera = cv2.VideoCapture(CAMERA_INDEX)

    if not camera.isOpened():
        raise RuntimeError(f"Could not open camera {CAMERA_INDEX}.")

    try:
        while True:
            start_time = time.time()
            success, frame = camera.read()
            if not success:
                print("Could not read from the camera.")
                break

            # The Arduino sketch expects coordinates in a 320 x 320 image.
            display_frame = cv2.resize(frame, (FRAME_SIZE, FRAME_SIZE))
            results = model(display_frame, device=device, stream=True, verbose=False)

            for result in results:
                for box in result.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    confidence = box.conf[0].item()
                    class_id = int(box.cls[0].item())

                    if class_id != 0 or confidence < CONFIDENCE_THRESHOLD:
                        continue

                    balloon_x = (x1 + x2) // 2
                    balloon_y = (y1 + y2) // 2
                    frame_center = FRAME_SIZE // 2

                    cv2.rectangle(display_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.putText(
                        display_frame,
                        f"Balloon {confidence:.0%}",
                        (x1, max(y1 - 10, 20)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        (0, 255, 0),
                        2,
                    )

                    if (
                        abs(balloon_x - frame_center) > CENTER_THRESHOLD
                        or abs(balloon_y - frame_center) > CENTER_THRESHOLD
                    ):
                        send_coordinates(arduino, balloon_x, balloon_y)

            elapsed = time.time() - start_time
            if elapsed > 0:
                print(f"FPS: {1 / elapsed:.2f}")

            if SHOW_WINDOW:
                cv2.imshow("Balloon Tracking", display_frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        camera.release()
        if arduino is not None:
            arduino.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
