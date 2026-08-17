from ultralytics import YOLO
import cv2


model = YOLO("runs/detect/train3/weights/best.pt")


image = cv2.imread("balloon_dataset/balloon/val/14898532020_ba6199dd22_k.jpg")


results = model(image)

for result in results:
    result.show()  # Show each detected image


