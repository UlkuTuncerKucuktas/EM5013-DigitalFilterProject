"""
Simple Accuracy Check for Crack Detection
EM5013
"""
import numpy as np
from PIL import Image
import os

# Config
DATASET_PATH = "dataset"
R_CUTOFF = 20

# Get energy from image
def get_energy(image_path):
    img = np.array(Image.open(image_path).convert('L'), dtype=np.float64)
    rows, cols = img.shape
    crow, ccol = rows // 2, cols // 2
    
    # FFT
    F = np.fft.fftshift(np.fft.fft2(img))
    
    # High-pass filter
    u, v = np.ogrid[-crow:rows-crow, -ccol:cols-ccol]
    D = np.sqrt(u**2 + v**2)
    H = (D >= R_CUTOFF).astype(float)
    
    # Energy
    G = F * H
    energy = np.sum(np.abs(G)**2) / (rows * cols)
    return energy

# Load dataset
pos_path = os.path.join(DATASET_PATH, "Positive")
neg_path = os.path.join(DATASET_PATH, "Negative")

pos_files = [f for f in os.listdir(pos_path) if f.endswith(('.jpg', '.png', '.jpeg'))]
neg_files = [f for f in os.listdir(neg_path) if f.endswith(('.jpg', '.png', '.jpeg'))]

print(f"Dataset: {len(pos_files)} crack, {len(neg_files)} no-crack")
print(f"Filter: High-Pass, R = {R_CUTOFF}")
print("\nProcessing...")

# Calculate energies
pos_energies = [get_energy(os.path.join(pos_path, f)) for f in pos_files]
neg_energies = [get_energy(os.path.join(neg_path, f)) for f in neg_files]

# Find threshold (mean of means)
threshold = (np.mean(pos_energies) + np.mean(neg_energies)) / 2

# Classify
TP = sum(e > threshold for e in pos_energies)  # Correct crack
TN = sum(e <= threshold for e in neg_energies)  # Correct no-crack
FP = sum(e > threshold for e in neg_energies)  # False alarm
FN = sum(e <= threshold for e in pos_energies)  # Missed crack

# Accuracy
accuracy = (TP + TN) / (TP + TN + FP + FN) * 100

print(f"\n{'='*40}")
print(f"RESULTS")
print(f"{'='*40}")
print(f"Threshold: {threshold:.2f}")
print(f"\nTP={TP}, TN={TN}, FP={FP}, FN={FN}")
print(f"\n>>> ACCURACY: {accuracy:.2f}% <<<")