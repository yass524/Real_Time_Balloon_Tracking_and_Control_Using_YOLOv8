import json
import os
from PIL import Image

# Define dataset paths
dataset_path = r"C:\Users\LEGION\PycharmProjects\pythonProject9\balloon_dataset"
json_path_train = os.path.join(dataset_path, "balloon/train/via_region_data.json")
json_path_val = os.path.join(dataset_path, "balloon/val/via_region_data.json")

output_label_train = os.path.join(dataset_path, "labels/train")
output_label_val = os.path.join(dataset_path, "labels/val")

# Create label directories if they don’t exist
os.makedirs(output_label_train, exist_ok=True)
os.makedirs(output_label_val, exist_ok=True)

# Function to get image size if missing in JSON
def get_image_size(image_folder, filename):
    image_path = os.path.join(image_folder, filename)
    print(f"🔍 Checking for image: {image_path}")  # Debugging print

    if not os.path.exists(image_path):
        print(f"❌ Image NOT found: {image_path}")
    else:
        print(f"✅ Image found: {image_path}")

    if os.path.exists(image_path):
        with Image.open(image_path) as img:
            return img.size  # Returns (width, height)
    else:
        print(f"⚠️ Warning: Image not found -> {image_path}")
        return None, None  # Handle missing images gracefully

# Function to convert VIA JSON to YOLO format
def convert_annotations(json_file, output_dir, image_folder):
    with open(json_file) as f:
        data = json.load(f)

    for image_id, annotation in data.items():
        image_filename = annotation["filename"]
        image_w, image_h = None, None

        # Check if width/height exist in file_attributes, otherwise get from image
        if "file_attributes" in annotation and "width" in annotation["file_attributes"]:
            image_w = annotation["file_attributes"]["width"]
            image_h = annotation["file_attributes"]["height"]
        else:
            image_w, image_h = get_image_size(image_folder, image_filename)

        if image_w is None or image_h is None:
            print(f"❌ Skipping {image_filename} (Missing size info)")
            continue  # Skip images without size info

        label_filename = os.path.splitext(image_filename)[0] + ".txt"
        label_path = os.path.join(output_dir, label_filename)

        with open(label_path, "w") as label_file:
            for region in annotation["regions"].values():
                shape_attributes = region["shape_attributes"]
                if "all_points_x" in shape_attributes and "all_points_y" in shape_attributes:
                    x_min, x_max = min(shape_attributes["all_points_x"]), max(shape_attributes["all_points_x"])
                    y_min, y_max = min(shape_attributes["all_points_y"]), max(shape_attributes["all_points_y"])
                    bbox_w = x_max - x_min
                    bbox_h = y_max - y_min
                    x_center = x_min + bbox_w / 2
                    y_center = y_min + bbox_h / 2

                    # Normalize to YOLO format (0-1 range)
                    x_center /= image_w
                    y_center /= image_h
                    bbox_w /= image_w
                    bbox_h /= image_h

                    label_file.write(f"0 {x_center} {y_center} {bbox_w} {bbox_h}\n")

        print(f"✅ Converted {image_filename} -> {label_path}")

# Convert train and validation annotations
if os.path.exists(json_path_train):
    convert_annotations(json_path_train, output_label_train, os.path.join(dataset_path, "balloon/train"))
if os.path.exists(json_path_val):
    convert_annotations(json_path_val, output_label_val, os.path.join(dataset_path, "balloon/val"))

print("🎉 Conversion complete! YOLO labels saved in labels/train and labels/val")
