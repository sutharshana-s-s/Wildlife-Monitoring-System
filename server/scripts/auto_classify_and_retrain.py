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
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.callbacks import ModelCheckpoint
from sklearn.metrics import classification_report, accuracy_score
from sklearn.utils.class_weight import compute_class_weight
from collections import Counter

# Paths
AUDIO_INPUT_DIR = "new_audio_inputs"
CLASSIFY_OUTPUT_DIR = "cnn_dataset_balanced/split/train"
TFLITE_MODEL_PATH = "models/cnn_model_final_quant.tflite"
UPDATED_MODEL_PATH = "models/cnn_model_updated_after_edge_retrain.h5"

IMG_SIZE = (128, 128)

# Load TFLite model
interpreter = tf.lite.Interpreter(model_path=TFLITE_MODEL_PATH)
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# Get class labels from training folder
class_labels = sorted(os.listdir(CLASSIFY_OUTPUT_DIR))

# Function to generate grayscale spectrogram
def generate_spectrogram(audio_path):
    y, sr = librosa.load(audio_path, sr=22050)
    S = librosa.feature.melspectrogram(y=y, sr=sr, n_fft=2048, hop_length=512)
    S_DB = librosa.power_to_db(S, ref=np.max)

    plt.figure(figsize=(1.28, 1.28), dpi=100)  # Produces 128x128 image
    librosa.display.specshow(S_DB, sr=sr, cmap='gray_r')  # Grayscale colormap
    plt.axis('off')
    plt.tight_layout(pad=0)
    plt.savefig("temp_spectrogram.png", bbox_inches='tight', pad_inches=0)
    plt.close()

    img = Image.open("temp_spectrogram.png").convert("RGB")  # Still use RGB for model input
    return img

print("Predicting and organizing raw audio files...")

predicted_classes = []

for filename in os.listdir(AUDIO_INPUT_DIR):
    if filename.lower().endswith(".wav"):
        audio_path = os.path.join(AUDIO_INPUT_DIR, filename)

        # Generate spectrogram
        img = generate_spectrogram(audio_path)
        img = img.resize(IMG_SIZE)
        img_array = np.array(img).astype(np.float32) / 255.0
        img_array = np.expand_dims(img_array, axis=0)

        # Predict with TFLite
        interpreter.set_tensor(input_details[0]['index'], img_array)
        interpreter.invoke()
        predictions = interpreter.get_tensor(output_details[0]['index'])
        predicted_index = np.argmax(predictions)
        predicted_class = class_labels[predicted_index]
        predicted_classes.append(predicted_class)

        print(f"{filename} => Predicted: {predicted_class}")

        # Save spectrogram image to predicted class folder
        save_path = os.path.join(CLASSIFY_OUTPUT_DIR, predicted_class, f"{filename.replace('.wav', '')}.png")
        img.save(save_path)

# Show class distribution
print("\nClass distribution after audio prediction:", dict(Counter(predicted_classes)))

# Retrain CNN with updated dataset
print("\nRetraining CNN with updated training data...")
train_datagen = ImageDataGenerator(rescale=1. / 255)
test_datagen = ImageDataGenerator(rescale=1. / 255)

train_generator = train_datagen.flow_from_directory(
    CLASSIFY_OUTPUT_DIR,
    target_size=IMG_SIZE,
    batch_size=8,
    class_mode='categorical',
    shuffle=True
)

test_generator = test_datagen.flow_from_directory(
    "cnn_dataset_balanced/split/test",
    target_size=IMG_SIZE,
    batch_size=8,
    class_mode='categorical',
    shuffle=False
)

# Compute class weights
class_weights = compute_class_weight(
    class_weight='balanced',
    classes=np.unique(train_generator.classes),
    y=train_generator.classes
)
class_weight_dict = dict(zip(np.unique(train_generator.classes), class_weights))
print("Class weights applied:", class_weight_dict)

# Build model
model = Sequential([
    Conv2D(32, (3, 3), activation='relu', input_shape=(128, 128, 3)),
    MaxPooling2D(2, 2),
    Conv2D(64, (3, 3), activation='relu'),
    MaxPooling2D(2, 2),
    Flatten(),
    Dense(128, activation='relu'),
    Dropout(0.5),
    Dense(train_generator.num_classes, activation='softmax')
])

model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
checkpoint = ModelCheckpoint(UPDATED_MODEL_PATH, save_best_only=True, monitor='val_accuracy', mode='max')

history = model.fit(
    train_generator,
    epochs=10,
    validation_data=test_generator,
    callbacks=[checkpoint],
    class_weight=class_weight_dict
)

# Evaluate model
print("\nEvaluating updated CNN model...")
test_generator.reset()
preds = model.predict(test_generator)
y_pred = np.argmax(preds, axis=1)
y_true = test_generator.classes

report = classification_report(y_true, y_pred, target_names=list(test_generator.class_indices.keys()))
acc = accuracy_score(y_true, y_pred)

print(report)
print(f"Accuracy after retraining: {acc:.4f}")
print(f"Updated model saved at: {UPDATED_MODEL_PATH}")
