import os
import shutil
import random
from collections import defaultdict
from pathlib import Path
from tqdm import tqdm

original_dir = "cnn_dataset/train"
output_dir = "cnn_dataset_balanced/train"
os.makedirs(output_dir, exist_ok=True)

# Define merges: old path → new class
merge_map = {
    "birds\\call": "birds",
    "insects\\ambient": "insects",
    "insects\\repetitive": "insects",
    "mammals\\distress\\vocal": "mammals_distress",
    "mammals\\distress\\physical": "mammals_distress",
    "mammals\\ambient": "mammals_ambient",
    "mammals\\aggressive": "mammals_aggressive",
    "mammals\\alert": "mammals_alert",
}

# Step 1: Collect all image paths by new class
class_images = defaultdict(list)

for root, _, files in os.walk(original_dir):
    for file in files:
        if file.endswith(".png"):
            rel_path = os.path.relpath(root, original_dir)
            new_class = merge_map.get(rel_path, rel_path.replace("\\", "_"))
            class_images[new_class].append(os.path.join(root, file))

# Step 2: Determine max class size (for balancing)
max_count = max(len(imgs) for imgs in class_images.values())

# Step 3: Copy and balance
for class_label, images in tqdm(class_images.items(), desc="Balancing"):
    dest_dir = os.path.join(output_dir, class_label)
    os.makedirs(dest_dir, exist_ok=True)

    # Copy original images
    for img_path in images:
        shutil.copy(img_path, os.path.join(dest_dir, os.path.basename(img_path)))

    # Upsample if needed
    if len(images) < max_count:
        upsampled = random.choices(images, k=max_count - len(images))
        for i, img_path in enumerate(upsampled):
            basename = f"aug_{i}_{os.path.basename(img_path)}"
            shutil.copy(img_path, os.path.join(dest_dir, basename))

print("Balanced dataset created at:", output_dir)
