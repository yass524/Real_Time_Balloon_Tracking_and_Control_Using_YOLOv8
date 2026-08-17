from ultralytics import YOLO

# Load YOLO model
model = YOLO("last.pt")  # Change to "best.pt" if needed

# Export to ONNX format
model.export(format="onnx")
