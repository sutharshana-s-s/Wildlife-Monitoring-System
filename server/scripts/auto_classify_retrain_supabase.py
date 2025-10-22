"""
Auto-Classify and Retrain with Supabase Storage
Continuously learns from new audio inputs
"""

import os
import numpy as np
import librosa
import librosa.display
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
from PIL import Image
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping
from sklearn.metrics import classification_report, accuracy_score
from sklearn.utils.class_weight import compute_class_weight
from collections import Counter
import tempfile
import shutil
from tqdm import tqdm
import json
from datetime import datetime

from services.supabase_storage import storage_manager

# Configuration
IMG_SIZE = (128, 128)
BATCH_SIZE = 16
EPOCHS = 10

# Temporary directories
TEMP_DIR = "temp_retrain"
TEMP_NEW_AUDIO = os.path.join(TEMP_DIR, "new_audio")
TEMP_TRAIN_DIR = os.path.join(TEMP_DIR, "train")
TEMP_TEST_DIR = os.path.join(TEMP_DIR, "test")
TEMP_MODEL_DIR = os.path.join(TEMP_DIR, "models")


def setup_directories():
    """Create temporary directories"""
    for dir_path in [TEMP_DIR, TEMP_NEW_AUDIO, TEMP_TRAIN_DIR, TEMP_TEST_DIR, TEMP_MODEL_DIR]:
        os.makedirs(dir_path, exist_ok=True)


def cleanup_directories():
    """Cleanup temporary directories"""
    if os.path.exists(TEMP_DIR):
        shutil.rmtree(TEMP_DIR)


def generate_spectrogram(audio_path):
    """Generate spectrogram from audio file"""
    try:
        y, sr = librosa.load(audio_path, sr=22050)
        S = librosa.feature.melspectrogram(y=y, sr=sr, n_fft=2048, hop_length=512)
        S_DB = librosa.power_to_db(S, ref=np.max)

        plt.figure(figsize=(1.28, 1.28), dpi=100)
        librosa.display.specshow(S_DB, sr=sr, cmap='gray_r')
        plt.axis('off')
        plt.tight_layout(pad=0)
        
        temp_path = f"temp_spec_{os.getpid()}.png"
        plt.savefig(temp_path, bbox_inches='tight', pad_inches=0)
        plt.close()

        img = Image.open(temp_path).convert("RGB")
        os.remove(temp_path)
        return img
    except Exception as e:
        print(f"❌ Error generating spectrogram: {e}")
        return None


def load_tflite_model():
    """Load TFLite model from Supabase"""
    print("📥 Downloading TFLite model from Supabase...")
    
    model_data = storage_manager.download_file_to_memory(
        storage_manager.MODELS_BUCKET,
        "wildlife_model_quant.tflite"
    )
    
    if not model_data:
        raise Exception("Failed to download TFLite model from Supabase")
    
    # Save temporarily
    temp_model_path = os.path.join(TEMP_MODEL_DIR, "model.tflite")
    with open(temp_model_path, 'wb') as f:
        f.write(model_data)
    
    # Load interpreter
    interpreter = tf.lite.Interpreter(model_path=temp_model_path)
    interpreter.allocate_tensors()
    
    print("✅ TFLite model loaded")
    return interpreter


def load_class_labels():
    """Load class labels from Supabase"""
    print("📥 Downloading class labels from Supabase...")
    
    labels_data = storage_manager.download_file_to_memory(
        storage_manager.MODELS_BUCKET,
        "class_labels.json"
    )
    
    if not labels_data:
        raise Exception("Failed to download class labels from Supabase")
    
    class_labels = json.loads(labels_data.decode('utf-8'))
    print(f"✅ Loaded {len(class_labels)} class labels: {class_labels}")
    return class_labels


def classify_new_audio():
    """Classify new audio files from new-audio-inputs bucket"""
    print("\n" + "="*60)
    print("STEP 1: Classifying New Audio Files")
    print("="*60)
    
    # Load model and labels
    interpreter = load_tflite_model()
    class_labels = load_class_labels()
    
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    
    # Download new audio files
    print("\n📥 Downloading new audio files...")
    files = storage_manager.list_files(storage_manager.NEW_AUDIO_BUCKET)
    
    new_audio_files = []
    for file_info in files:
        if isinstance(file_info, dict):
            file_name = file_info.get('name', '')
        else:
            file_name = getattr(file_info, 'name', '')
        
        if file_name.lower().endswith('.wav'):
            local_path = os.path.join(TEMP_NEW_AUDIO, file_name)
            if storage_manager.download_file(storage_manager.NEW_AUDIO_BUCKET, file_name, local_path):
                new_audio_files.append((file_name, local_path))
    
    print(f"✅ Downloaded {len(new_audio_files)} new audio files")
    
    if not new_audio_files:
        print("⚠️ No new audio files to classify")
        return {}
    
    # Classify each file
    predicted_classes = []
    
    print("\n🔍 Classifying audio files...")
    for filename, audio_path in tqdm(new_audio_files):
        # Generate spectrogram
        img = generate_spectrogram(audio_path)
        if img is None:
            continue
        
        img = img.resize(IMG_SIZE)
        img_array = np.array(img).astype(np.float32) / 255.0
        img_array = np.expand_dims(img_array, axis=0)

        # Predict with TFLite
        interpreter.set_tensor(input_details[0]['index'], img_array)
        interpreter.invoke()
        predictions = interpreter.get_tensor(output_details[0]['index'])
        
        predicted_index = np.argmax(predictions)
        predicted_class = class_labels[predicted_index]
        confidence = predictions[0][predicted_index]
        
        predicted_classes.append(predicted_class)
        
        print(f"  {filename} => {predicted_class} (confidence: {confidence:.2%})")
        
        # Save spectrogram to split dataset bucket
        img_filename = filename.replace('.wav', '.png')
        remote_path = f"train/{predicted_class}/{img_filename}"
        
        # Save locally first
        local_spec_path = os.path.join(TEMP_DIR, img_filename)
        img.save(local_spec_path)
        
        # Upload to Supabase split-dataset bucket
        storage_manager.upload_file(
            storage_manager.SPLIT_DATASET_BUCKET,
            local_spec_path,
            remote_path
        )
        
        # Clean up local file
        os.remove(local_spec_path)
    
    # Show class distribution
    class_dist = dict(Counter(predicted_classes))
    print(f"\n📊 Classification results: {class_dist}")
    
    # Move processed audio to archive (optional)
    # You could create an 'archived' folder in new-audio-inputs
    
    return class_dist


def download_training_data():
    """Download training and test data from Supabase"""
    print("\n" + "="*60)
    print("STEP 2: Downloading Training Data from Supabase")
    print("="*60)
    
    # Download train data
    print("\n📥 Downloading training data...")
    files = storage_manager.list_files(storage_manager.SPLIT_DATASET_BUCKET, "train")
    
    train_count = 0
    for file_info in tqdm(files, desc="Downloading training data"):
        if isinstance(file_info, dict):
            file_name = file_info.get('name', '')
        else:
            file_name = getattr(file_info, 'name', '')
        
        if file_name and file_name.lower().endswith('.png'):
            # This is a class folder, need to list its contents
            # Note: Supabase storage structure might need adjustment here
            pass
    
    # Alternative: Download entire directory structure
    # For now, let's use a simpler approach by listing all files recursively
    
    # Get all classes from split dataset
    try:
        # List root of train folder to get classes
        items = storage_manager.list_files(storage_manager.SPLIT_DATASET_BUCKET, "train")
        
        for item in items:
            if isinstance(item, dict):
                item_name = item.get('name', '')
            else:
                item_name = getattr(item, 'name', '')
            
            # Check if this is a folder (class name)
            if '.' not in item_name:  # Likely a folder
                class_name = item_name
                
                # List files in this class
                class_files = storage_manager.list_files(
                    storage_manager.SPLIT_DATASET_BUCKET, 
                    f"train/{class_name}"
                )
                
                for file_info in class_files:
                    if isinstance(file_info, dict):
                        file_name = file_info.get('name', '')
                    else:
                        file_name = getattr(file_info, 'name', '')
                    
                    if file_name.lower().endswith('.png'):
                        remote_path = f"train/{class_name}/{file_name}"
                        local_path = os.path.join(TEMP_TRAIN_DIR, class_name, file_name)
                        os.makedirs(os.path.dirname(local_path), exist_ok=True)
                        
                        if storage_manager.download_file(
                            storage_manager.SPLIT_DATASET_BUCKET,
                            remote_path,
                            local_path
                        ):
                            train_count += 1
        
        print(f"✅ Downloaded {train_count} training images")
        
    except Exception as e:
        print(f"⚠️ Error downloading training data: {e}")
        print("Attempting alternative download method...")
    
    # Download test data
    print("\n📥 Downloading test data...")
    test_count = 0
    
    try:
        items = storage_manager.list_files(storage_manager.SPLIT_DATASET_BUCKET, "test")
        
        for item in items:
            if isinstance(item, dict):
                item_name = item.get('name', '')
            else:
                item_name = getattr(item, 'name', '')
            
            if '.' not in item_name:  # Likely a folder
                class_name = item_name
                
                class_files = storage_manager.list_files(
                    storage_manager.SPLIT_DATASET_BUCKET,
                    f"test/{class_name}"
                )
                
                for file_info in class_files:
                    if isinstance(file_info, dict):
                        file_name = file_info.get('name', '')
                    else:
                        file_name = getattr(file_info, 'name', '')
                    
                    if file_name.lower().endswith('.png'):
                        remote_path = f"test/{class_name}/{file_name}"
                        local_path = os.path.join(TEMP_TEST_DIR, class_name, file_name)
                        os.makedirs(os.path.dirname(local_path), exist_ok=True)
                        
                        if storage_manager.download_file(
                            storage_manager.SPLIT_DATASET_BUCKET,
                            remote_path,
                            local_path
                        ):
                            test_count += 1
        
        print(f"✅ Downloaded {test_count} test images")
        
    except Exception as e:
        print(f"⚠️ Error downloading test data: {e}")
    
    return train_count, test_count


def retrain_model():
    """Retrain model with updated dataset"""
    print("\n" + "="*60)
    print("STEP 3: Retraining Model")
    print("="*60)
    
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
        TEMP_TRAIN_DIR,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        shuffle=True
    )
    
    test_generator = test_datagen.flow_from_directory(
        TEMP_TEST_DIR,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        shuffle=False
    )
    
    print(f"\n🎯 Training samples: {train_generator.samples}")
    print(f"🎯 Test samples: {test_generator.samples}")
    print(f"🎯 Number of classes: {train_generator.num_classes}")
    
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
        optimizer='adam',
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    # Callbacks
    model_path = os.path.join(TEMP_MODEL_DIR, 'retrained_model.h5')
    checkpoint = ModelCheckpoint(
        model_path,
        save_best_only=True,
        monitor='val_accuracy',
        mode='max',
        verbose=1
    )
    
    early_stopping = EarlyStopping(
        monitor='val_loss',
        patience=3,
        restore_best_weights=True,
        verbose=1
    )
    
    # Train
    print(f"\n🚀 Training for {EPOCHS} epochs...")
    history = model.fit(
        train_generator,
        epochs=EPOCHS,
        validation_data=test_generator,
        callbacks=[checkpoint, early_stopping],
        class_weight=class_weight_dict,
        verbose=1
    )
    
    # Evaluate
    print("\n📊 Evaluating model...")
    test_generator.reset()
    preds = model.predict(test_generator)
    y_pred = np.argmax(preds, axis=1)
    y_true = test_generator.classes
    
    class_names = list(train_generator.class_indices.keys())
    report = classification_report(y_true, y_pred, target_names=class_names)
    accuracy = accuracy_score(y_true, y_pred)
    
    print("\n" + report)
    print(f"\n🎯 Accuracy after retraining: {accuracy:.4f}")
    
    # Save artifacts
    labels_path = os.path.join(TEMP_MODEL_DIR, 'class_labels.json')
    with open(labels_path, 'w') as f:
        json.dump(class_names, f, indent=2)
    
    report_path = os.path.join(TEMP_MODEL_DIR, 'retrain_report.txt')
    with open(report_path, 'w') as f:
        f.write(f"Retrain Date: {datetime.now().isoformat()}\n")
        f.write(f"Accuracy: {accuracy:.4f}\n\n")
        f.write(report)
    
    # Convert to TFLite
    print("\n🔧 Converting to TensorFlow Lite...")
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    tflite_model = converter.convert()
    
    tflite_path = os.path.join(TEMP_MODEL_DIR, 'wildlife_model_quant.tflite')
    with open(tflite_path, 'wb') as f:
        f.write(tflite_model)
    
    # Upload to Supabase
    print("\n📤 Uploading updated models to Supabase...")
    files_to_upload = [
        'retrained_model.h5',
        'wildlife_model_quant.tflite',
        'class_labels.json',
        'retrain_report.txt'
    ]
    
    for filename in files_to_upload:
        local_path = os.path.join(TEMP_MODEL_DIR, filename)
        if os.path.exists(local_path):
            # Use consistent names in storage
            remote_name = filename.replace('retrained_model', 'wildlife_model')
            storage_manager.upload_file(
                storage_manager.MODELS_BUCKET,
                local_path,
                remote_name
            )
    
    print("✅ Models uploaded to Supabase")
    
    return accuracy


def main():
    """Main retraining pipeline"""
    print("\n" + "="*60)
    print("AUTO-CLASSIFY AND RETRAIN WITH SUPABASE")
    print("="*60)
    
    try:
        # Setup
        setup_directories()
        
        # Step 1: Classify new audio
        class_dist = classify_new_audio()
        
        if not class_dist:
            print("\n⚠️ No new audio to process. Skipping retraining.")
            return
        
        # Step 2: Download training data
        train_count, test_count = download_training_data()
        
        if train_count == 0:
            print("\n⚠️ No training data available. Cannot retrain.")
            return
        
        # Step 3: Retrain model
        accuracy = retrain_model()
        
        print("\n" + "="*60)
        print("RETRAINING COMPLETE!")
        print("="*60)
        print(f"🎯 New accuracy: {accuracy:.4f}")
        print(f"📊 Processed {len(class_dist)} new samples")
        print(f"☁️  Updated models uploaded to Supabase")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Error during retraining: {e}")
        import traceback
        traceback.print_exc()
    finally:
        cleanup_directories()
        print("\n✅ Cleanup complete")


if __name__ == "__main__":
    main()
