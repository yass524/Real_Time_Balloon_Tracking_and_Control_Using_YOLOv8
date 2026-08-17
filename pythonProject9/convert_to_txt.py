import cv2
import os
from ultralytics import YOLO

# Load your trained YOLO model
model = YOLO("runs/detect/train3/weights/best.pt")  # Replace with your trained model

# Paths
image_folder = "dataset/train/"  # Folder with new JPG images
output_label_folder = "dataset/label/"  # Folder to save YOLO TXT labels

# Ensure label folder exists
os.makedirs(output_label_folder, exist_ok=True)

# Process each image
for image_file in os.listdir(image_folder):
    if image_file.endswith(".jpg") or image_file.endswith(".png"):
        image_path = os.path.join(image_folder, image_file)
        img = cv2.imread(image_path)

        # Run YOLO detection
        results = model(img)

        # Get image dimensions
        img_h, img_w, _ = img.shape

        # Create a .txt label file for each image
        txt_filename = os.path.splitext(image_file)[0] + ".txt"
        txt_path = os.path.join(output_label_folder, txt_filename)

        with open(txt_path, "w") as label_file:
            for result in results:
                for box in result.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])  # Bounding box
                    class_id = int(box.cls[0].item())  # Class ID

                    # Convert to YOLO format (x_center, y_center, width, height)
                    x_center = (x1 + x2) / 2 / img_w
                    y_center = (y1 + y2) / 2 / img_h
                    width = (x2 - x1) / img_w
                    height = (y2 - y1) / img_h

                    # Write to file (class x_center y_center width height)
                    label_file.write(f"{class_id} {x_center} {y_center} {width} {height}\n")

        print(f"Processed {image_file} -> {txt_filename}")

print("✅ Labeling complete! Check 'labels/train/' folder.")
