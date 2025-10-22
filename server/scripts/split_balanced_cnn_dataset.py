import os
import shutil
import random
from pathlib import Path
from tqdm import tqdm

SOURCE_DIR = "cnn_dataset_balanced/train"
DEST_DIR = "cnn_dataset_balanced/split"
TEST_RATIO = 0.2  # 20% for testing

def split_dataset():
    print("Splitting balanced dataset...")

    for class_name in os.listdir(SOURCE_DIR):
        class_dir = os.path.join(SOURCE_DIR, class_name)
        if not os.path.isdir(class_dir):
            continue

        images = list(Path(class_dir).glob("*.png"))
        random.shuffle(images)

        split_index = int(len(images) * TEST_RATIO)
        test_images = images[:split_index]
        train_images = images[split_index:]

        for split_name, split_images in zip(["train", "test"], [train_images, test_images]):
            split_dir = os.path.join(DEST_DIR, split_name, class_name)
            os.makedirs(split_dir, exist_ok=True)
            for img in split_images:
                shutil.copy(str(img), split_dir)

    print("Balanced dataset split into cnn_dataset_balanced/split/train and test!")

if __name__ == "__main__":
    split_dataset()
