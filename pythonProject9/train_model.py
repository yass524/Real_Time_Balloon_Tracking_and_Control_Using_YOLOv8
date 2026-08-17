from ultralytics import YOLO

# Load YOLOv8 model
model = YOLO("yolov8n.pt")  # You can also try yolov8s.pt for better accuracy

# Train on the Balloon dataset
model.train(data="balloon_dataset/data.yaml", epochs=50, imgsz=640)
