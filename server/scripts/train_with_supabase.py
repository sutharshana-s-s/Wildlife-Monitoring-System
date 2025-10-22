"""
Complete Training Pipeline with Supabase Storage
Handles: Audio Download → Spectrogram Generation → Dataset Balancing → Training
"""

import os
import shutil
import tempfile
import numpy as np
import librosa
import librosa.display
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
from PIL import Image
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
from sklearn.utils.class_weight import compute_class_weight
from collections import Counter, defaultdict
from pathlib import Path
from tqdm import tqdm
import random
import json
from datetime import datetime

from services.supabase_storage import storage_manager

# Configuration
IMG_SIZE = (128, 128)
BATCH_SIZE = 16
EPOCHS = 20
TEST_RATIO = 0.2
LEARNING_RATE = 0.001

# Temporary local directories for processing
TEMP_BASE_DIR = "temp_training_data"
TEMP_AUDIO_DIR = os.path.join(TEMP_BASE_DIR, "audio")
TEMP_SPECTROGRAMS_DIR = os.path.join(TEMP_BASE_DIR, "spectrograms")
TEMP_BALANCED_DIR = os.path.join(TEMP_BASE_DIR, "balanced")
TEMP_SPLIT_DIR = os.path.join(TEMP_BASE_DIR, "split")
TEMP_MODELS_DIR = os.path.join(TEMP_BASE_DIR, "models")

# Local models directory (persisted)
LOCAL_MODELS_DIR = "models"

# Class merge mapping (consolidate similar classes)
CLASS_MERGE_MAP = {
    "birds/call": "birds",
    "birds/song": "birds",
    "insects/ambient": "insects",
    "insects/repetitive": "insects",
    "insects/buzzing": "insects",
    "mammals/distress/vocal": "mammals_distress",
    "mammals/distress/physical": "mammals_distress",
    "mammals/ambient": "mammals_ambient",
    "mammals/aggressive": "mammals_aggressive",
    "mammals/alert": "mammals_alert",
}


def setup_directories():
    """Create temporary and persistent directories for processing"""
    dirs = [TEMP_BASE_DIR, TEMP_AUDIO_DIR, TEMP_SPECTROGRAMS_DIR, 
            TEMP_BALANCED_DIR, TEMP_SPLIT_DIR, TEMP_MODELS_DIR, LOCAL_MODELS_DIR]
    for dir_path in dirs:
        os.makedirs(dir_path, exist_ok=True)
    print("✅ Created directories")


def cleanup_directories():
    """Clean up temporary directories"""
    if os.path.exists(TEMP_BASE_DIR):
        shutil.rmtree(TEMP_BASE_DIR)
        print("✅ Cleaned up temporary directories")


def generate_spectrogram(audio_path, output_path):
    """Generate and save spectrogram from audio file"""
    try:
        y, sr = librosa.load(audio_path, sr=22050)
        S = librosa.feature.melspectrogram(y=y, sr=sr, n_fft=2048, hop_length=512)
        S_DB = librosa.power_to_db(S, ref=np.max)

        plt.figure(figsize=(1.28, 1.28), dpi=100)  # 128x128 pixels
        librosa.display.specshow(S_DB, sr=sr, cmap='gray_r')
        plt.axis('off')
        plt.tight_layout(pad=0)
        plt.savefig(output_path, bbox_inches='tight', pad_inches=0)
        plt.close()
        
        return True
    except Exception as e:
        print(f"❌ Error generating spectrogram for {audio_path}: {e}")
        return False


def step1_download_audio_from_supabase():
    """Step 1: Download all folders and files from Supabase audios bucket"""
    print("\n" + "="*60)
    print("STEP 1: Downloading Audio Files from Supabase")
    print("="*60)
    print(f"Bucket: {storage_manager.SOUNDS_BUCKET}")
    print(f"Downloading complete folder structure recursively...")
    
    try:
        # Download entire bucket recursively, preserving folder structure
        downloaded_count = storage_manager.download_bucket_recursively(
            storage_manager.SOUNDS_BUCKET,
            TEMP_AUDIO_DIR
        )
        
        if downloaded_count == 0:
            print("❌ No files downloaded from bucket")
            return []
        
        # Collect all downloaded audio files
        audio_files = []
        for root, dirs, files in os.walk(TEMP_AUDIO_DIR):
            for file in files:
                if file.lower().endswith(('.wav', '.mp3', '.flac', '.ogg', '.m4a')):
                    audio_files.append(os.path.join(root, file))
        
        print(f"✅ Downloaded {downloaded_count} files, found {len(audio_files)} audio files")
        
        # Show folder structure
        if audio_files:
            folders = set()
            for audio_file in audio_files:
                rel_path = os.path.relpath(audio_file, TEMP_AUDIO_DIR)
                folder = os.path.dirname(rel_path)
                if folder and folder != '.':
                    folders.add(folder)
            
            if folders:
                print(f"\n📁 Found {len(folders)} class folders:")
                for folder in sorted(folders):
                    count = sum(1 for f in audio_files if folder in os.path.relpath(f, TEMP_AUDIO_DIR))
                    print(f"   - {folder}: {count} files")
            else:
                print(f"\n⚠️  Warning: All files are in root directory (no subfolders detected)")
                print(f"   For multi-class classification, organize files into class-specific subfolders")
        
        return audio_files
    except Exception as e:
        print(f"❌ Error downloading audio files: {e}")
        import traceback
        traceback.print_exc()
        return []


def step2_generate_spectrograms(audio_files):
    """Step 2: Generate spectrograms and upload to Supabase"""
    print("\n" + "="*60)
    print("STEP 2: Generating Spectrograms")
    print("="*60)
    
    spectrogram_count = 0
    local_spec_count = 0
    
    for audio_path in tqdm(audio_files, desc="Generating spectrograms"):
        # Get relative path to preserve structure
        rel_path = os.path.relpath(audio_path, TEMP_AUDIO_DIR)
        spec_path = os.path.join(TEMP_SPECTROGRAMS_DIR, rel_path.replace('.wav', '.png'))
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(spec_path), exist_ok=True)
        
        # Generate spectrogram
        if generate_spectrogram(audio_path, spec_path):
            local_spec_count += 1
            # Upload to Supabase
            remote_path = rel_path.replace('.wav', '.png').replace("\\", "/")
            if storage_manager.upload_file(storage_manager.SPECTROGRAMS_BUCKET, spec_path, remote_path):
                spectrogram_count += 1
    
    print(f"✅ Generated {local_spec_count} spectrograms locally")
    print(f"✅ Uploaded {spectrogram_count} spectrograms to Supabase")
    
    # Verify local spectrograms exist
    if local_spec_count > 0:
        print(f"📁 Spectrograms saved to: {TEMP_SPECTROGRAMS_DIR}")
        # List sample files
        all_specs = []
        for root, dirs, files in os.walk(TEMP_SPECTROGRAMS_DIR):
            for file in files:
                if file.endswith('.png'):
                    all_specs.append(os.path.join(root, file))
        print(f"📊 Total .png files found: {len(all_specs)}")
        if all_specs:
            print(f"📄 Sample files: {[os.path.basename(f) for f in all_specs[:3]]}")
    
    return spectrogram_count


def step3_balance_dataset():
    """Step 3: Balance dataset by class"""
    print("\n" + "="*60)
    print("STEP 3: Balancing Dataset")
    print("="*60)
    
    # Collect images by class
    class_images = defaultdict(list)
    
    for root, dirs, files in os.walk(TEMP_SPECTROGRAMS_DIR):
        for file in files:
            if file.endswith('.png'):
                local_path = os.path.join(root, file)
                rel_path = os.path.relpath(root, TEMP_SPECTROGRAMS_DIR)
                
                # If files are in root directory, assign to a default class
                if rel_path == ".":
                    new_class = "wildlife_sounds"
                else:
                    # Apply class merging
                    new_class = CLASS_MERGE_MAP.get(rel_path, rel_path.replace("\\", "_").replace("/", "_"))
                
                class_images[new_class].append(local_path)
    
    # Check if we found any images
    if not class_images:
        print(f"❌ No spectrogram images found in {TEMP_SPECTROGRAMS_DIR}")
        print(f"Checking directory contents...")
        if os.path.exists(TEMP_SPECTROGRAMS_DIR):
            all_files = []
            for root, dirs, files in os.walk(TEMP_SPECTROGRAMS_DIR):
                all_files.extend(files)
            print(f"Total files in directory: {len(all_files)}")
            if all_files:
                print(f"Sample files: {all_files[:5]}")
        return []
    
    # Show class distribution before balancing
    print("\n📊 Class distribution before balancing:")
    for class_name, images in sorted(class_images.items()):
        print(f"  {class_name}: {len(images)} images")
    
    # Determine max class size for balancing
    max_count = max(len(imgs) for imgs in class_images.values())
    print(f"\n🎯 Target count per class: {max_count}")
    
    # Balance and copy to balanced directory
    balanced_count = 0
    for class_label, images in tqdm(class_images.items(), desc="Balancing classes"):
        dest_dir = os.path.join(TEMP_BALANCED_DIR, class_label)
        os.makedirs(dest_dir, exist_ok=True)
        
        # Copy original images
        for img_path in images:
            shutil.copy(img_path, os.path.join(dest_dir, os.path.basename(img_path)))
            balanced_count += 1
        
        # Upsample if needed
        if len(images) < max_count:
            upsampled = random.choices(images, k=max_count - len(images))
            for i, img_path in enumerate(upsampled):
                basename = f"aug_{i}_{os.path.basename(img_path)}"
                shutil.copy(img_path, os.path.join(dest_dir, basename))
                balanced_count += 1
    
    # Upload balanced dataset to Supabase
    print("\n📤 Uploading balanced dataset to Supabase...")
    uploaded = storage_manager.upload_directory(
        TEMP_BALANCED_DIR, 
        storage_manager.BALANCED_DATASET_BUCKET
    )
    
    print(f"✅ Balanced dataset: {balanced_count} images across {len(class_images)} classes")
    print(f"✅ Uploaded {uploaded} files to Supabase")
    
    return class_images.keys()


def step4_split_dataset(class_labels):
    """Step 4: Split dataset into train/test sets"""
    print("\n" + "="*60)
    print("STEP 4: Splitting Dataset (Train/Test)")
    print("="*60)
    
    train_count = 0
    test_count = 0
    
    for class_name in tqdm(class_labels, desc="Splitting dataset"):
        class_dir = os.path.join(TEMP_BALANCED_DIR, class_name)
        if not os.path.isdir(class_dir):
            continue
        
        images = list(Path(class_dir).glob("*.png"))
        random.shuffle(images)
        
        split_index = int(len(images) * TEST_RATIO)
        test_images = images[:split_index]
        train_images = images[split_index:]
        
        # Copy to split directories
        for split_name, split_images in [("train", train_images), ("test", test_images)]:
            split_dir = os.path.join(TEMP_SPLIT_DIR, split_name, class_name)
            os.makedirs(split_dir, exist_ok=True)
            
            for img in split_images:
                shutil.copy(str(img), split_dir)
                if split_name == "train":
                    train_count += 1
                else:
                    test_count += 1
    
    # Upload split dataset to Supabase
    print("\n📤 Uploading split dataset to Supabase...")
    uploaded = storage_manager.upload_directory(
        TEMP_SPLIT_DIR,
        storage_manager.SPLIT_DATASET_BUCKET
    )
    
    print(f"✅ Dataset split: {train_count} training, {test_count} testing images")
    print(f"✅ Uploaded {uploaded} files to Supabase")
    
    return train_count, test_count


def step5_train_model():
    """Step 5: Train CNN model"""
    print("\n" + "="*60)
    print("STEP 5: Training CNN Model")
    print("="*60)
    
    train_dir = os.path.join(TEMP_SPLIT_DIR, "train")
    test_dir = os.path.join(TEMP_SPLIT_DIR, "test")
    
    # Data generators
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=10,
        width_shift_range=0.1,
        height_shift_range=0.1,
        horizontal_flip=True
    )
    
    test_datagen = ImageDataGenerator(rescale=1./255)
    
    train_generator = train_datagen.flow_from_directory(
        train_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        shuffle=True
    )
    
    test_generator = test_datagen.flow_from_directory(
        test_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        shuffle=False
    )
    
    # Compute class weights (fix for NumPy compatibility)
    try:
        unique_classes = np.unique(train_generator.classes)
        class_weights = compute_class_weight(
            class_weight='balanced',
            classes=unique_classes,
            y=train_generator.classes
        )
        class_weight_dict = dict(zip(unique_classes.astype(int), class_weights))
    except Exception as e:
        print(f"⚠️ Warning: Could not compute class weights: {e}")
        print("Using equal weights for all classes")
        class_weight_dict = None
    
    print(f"\n🎯 Number of classes: {train_generator.num_classes}")
    print(f"🎯 Training samples: {train_generator.samples}")
    print(f"🎯 Testing samples: {test_generator.samples}")
    if class_weight_dict:
        print(f"🎯 Class weights: {class_weight_dict}")
    else:
        print(f"🎯 Using equal class weights")
    
    # Build model
    model = Sequential([
        Conv2D(32, (3, 3), activation='relu', input_shape=(128, 128, 3)),
        MaxPooling2D(2, 2),
        Conv2D(64, (3, 3), activation='relu'),
        MaxPooling2D(2, 2),
        Conv2D(128, (3, 3), activation='relu'),
        MaxPooling2D(2, 2),
        Flatten(),
        Dense(256, activation='relu'),
        Dropout(0.5),
        Dense(128, activation='relu'),
        Dropout(0.3),
        Dense(train_generator.num_classes, activation='softmax')
    ])
    
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    print("\n📋 Model Summary:")
    model.summary()
    
    # Callbacks
    model_path = os.path.join(TEMP_MODELS_DIR, 'wildlife_model.h5')
    checkpoint = ModelCheckpoint(
        model_path,
        save_best_only=True,
        monitor='val_accuracy',
        mode='max',
        verbose=1
    )
    
    early_stopping = EarlyStopping(
        monitor='val_loss',
        patience=5,
        restore_best_weights=True,
        verbose=1
    )
    
    # Train model
    print(f"\n🚀 Starting training for {EPOCHS} epochs...")
    history = model.fit(
        train_generator,
        epochs=EPOCHS,
        validation_data=test_generator,
        callbacks=[checkpoint, early_stopping],
        class_weight=class_weight_dict,
        verbose=1
    )
    
    # Save training history
    history_path = os.path.join(TEMP_MODELS_DIR, 'training_history.json')
    history_dict = {
        'accuracy': [float(x) for x in history.history['accuracy']],
        'val_accuracy': [float(x) for x in history.history['val_accuracy']],
        'loss': [float(x) for x in history.history['loss']],
        'val_loss': [float(x) for x in history.history['val_loss']]
    }
    with open(history_path, 'w') as f:
        json.dump(history_dict, f, indent=2)
    
    # Evaluate model
    print("\n" + "="*60)
    print("EVALUATING MODEL")
    print("="*60)
    
    test_generator.reset()
    preds = model.predict(test_generator, verbose=1)
    y_pred = np.argmax(preds, axis=1)
    y_true = test_generator.classes
    
    # Classification report
    class_names = list(train_generator.class_indices.keys())
    report = classification_report(y_true, y_pred, target_names=class_names)
    accuracy = accuracy_score(y_true, y_pred)
    
    print("\n📊 Classification Report:")
    print(report)
    print(f"\n🎯 Final Accuracy: {accuracy:.4f}")
    
    # Save classification report
    report_path = os.path.join(TEMP_MODELS_DIR, 'classification_report.txt')
    with open(report_path, 'w') as f:
        f.write(f"Training Date: {datetime.now().isoformat()}\n")
        f.write(f"Accuracy: {accuracy:.4f}\n\n")
        f.write(report)
    
    # Save class labels
    labels_path = os.path.join(TEMP_MODELS_DIR, 'class_labels.json')
    with open(labels_path, 'w') as f:
        json.dump(class_names, f, indent=2)
    
    print("\n✅ Model training complete - saved as .h5 format")
    
    # Copy models to local persistent directory
    print("\n� Copying models to local directory...")
    files_to_save = [
        ('wildlife_model.h5', 'wildlife_model.h5'),
        ('training_history.json', 'training_history.json'),
        ('classification_report.txt', 'classification_report.txt'),
        ('class_labels.json', 'class_labels.json')
    ]
    
    local_saved_count = 0
    for temp_name, final_name in files_to_save:
        temp_path = os.path.join(TEMP_MODELS_DIR, temp_name)
        local_path = os.path.join(LOCAL_MODELS_DIR, final_name)
        if os.path.exists(temp_path):
            shutil.copy(temp_path, local_path)
            print(f"   ✅ Saved locally: {local_path}")
            local_saved_count += 1
    
    print(f"✅ Saved {local_saved_count} files to local models directory")
    
    # Upload models to Supabase
    print("\n📤 Uploading models to Supabase...")
    uploaded_count = 0
    for local_name, remote_name in files_to_save:
        local_path = os.path.join(LOCAL_MODELS_DIR, local_name)
        if os.path.exists(local_path):
            if storage_manager.upload_file(storage_manager.MODELS_BUCKET, local_path, remote_name):
                uploaded_count += 1
                print(f"   ✅ Uploaded: {remote_name}")
        else:
            print(f"   ⏭️  Skipped (not found): {local_name}")
    
    print(f"✅ Uploaded {uploaded_count} files to Supabase")
    
    return accuracy, history


def main():
    """Main training pipeline"""
    print("\n" + "="*60)
    print("WILDLIFE MONITORING - COMPLETE TRAINING PIPELINE")
    print("Using Supabase Cloud Storage")
    print("="*60)
    
    start_time = datetime.now()
    
    try:
        # Initialize
        print("\n🔧 Initializing...")
        storage_manager.create_buckets_if_not_exist()
        setup_directories()
        
        # Step 1: Download audio
        audio_files = step1_download_audio_from_supabase()
        if not audio_files:
            print("❌ No audio files found. Exiting.")
            return
        
        # Step 2: Generate spectrograms
        spec_count = step2_generate_spectrograms(audio_files)
        if spec_count == 0:
            print("❌ No spectrograms generated. Exiting.")
            return
        
        # Step 3: Balance dataset
        class_labels = step3_balance_dataset()
        if not class_labels:
            print("❌ No classes found in dataset. Cannot proceed with training.")
            print("💡 Please check:")
            print("   1. Audio files were downloaded correctly")
            print("   2. Spectrograms were generated successfully")
            print("   3. Files are organized properly")
            return
        
        # Step 4: Split dataset
        train_count, test_count = step4_split_dataset(class_labels)
        if train_count == 0:
            print("❌ No training data created. Cannot proceed with training.")
            return
        
        # Step 5: Train model
        accuracy, history = step5_train_model()
        
        # Summary
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print("\n" + "="*60)
        print("TRAINING COMPLETE!")
        print("="*60)
        print(f"⏱️  Total time: {duration:.2f} seconds ({duration/60:.2f} minutes)")
        print(f"📊 Final accuracy: {accuracy:.4f}")
        print(f"🗂️  Classes: {len(class_labels)}")
        print(f"📚 Training samples: {train_count}")
        print(f"🧪 Testing samples: {test_count}")
        print(f"☁️  All data uploaded to Supabase")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Error during training: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        print("\n🧹 Cleaning up temporary files...")
        cleanup_directories()
        print("✅ Done!")


if __name__ == "__main__":
    main()
