import os
import librosa
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from tqdm import tqdm

# Paths
DATA_DIR = "data"
SPEC_DIR = "spectrograms"
os.makedirs(SPEC_DIR, exist_ok=True)

# Function to generate and save spectrogram
def save_spectrogram(audio_path, save_path):
    y, sr = librosa.load(audio_path, sr=None)
    S = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128)
    S_dB = librosa.power_to_db(S, ref=np.max)

    plt.figure(figsize=(2.24, 2.24), dpi=100)
    plt.axis('off')
    librosa.display.specshow(S_dB, sr=sr, cmap='gray_r')
    plt.tight_layout(pad=0)
    plt.savefig(save_path, bbox_inches='tight', pad_inches=0)
    plt.close()

# Walk through data dir and generate spectrograms
for root, dirs, files in os.walk(DATA_DIR):
    for file in files:
        if file.endswith(".wav"):
            audio_path = os.path.join(root, file)
            relative_path = os.path.relpath(audio_path, DATA_DIR)
            save_path = os.path.join(SPEC_DIR, relative_path).replace(".wav", ".png")
            Path(os.path.dirname(save_path)).mkdir(parents=True, exist_ok=True)

            try:
                save_spectrogram(audio_path, save_path)
                print(f"Saved: {save_path}")
            except Exception as e:
                print(f"Failed on {audio_path}: {e}")
