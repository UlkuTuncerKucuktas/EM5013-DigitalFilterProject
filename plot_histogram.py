"""
Histogram with Optimal Threshold and Accuracy
EM5013
"""
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import os

# Config
DATASET_PATH = "dataset"
R_CUTOFF = 20

# Get energy from image
def get_energy(image_path):
    img = np.array(Image.open(image_path).convert('L'), dtype=np.float64)
    rows, cols = img.shape
    crow, ccol = rows // 2, cols // 2
    
    F = np.fft.fftshift(np.fft.fft2(img))
    
    u, v = np.ogrid[-crow:rows-crow, -ccol:cols-ccol]
    D = np.sqrt(u**2 + v**2)
    H = (D >= R_CUTOFF).astype(float)
    
    G = F * H
    energy = np.sum(np.abs(G)**2) / (rows * cols)
    return energy

# Load ALL files
pos_path = os.path.join(DATASET_PATH, "Positive")
neg_path = os.path.join(DATASET_PATH, "Negative")

pos_files = [f for f in os.listdir(pos_path) if f.endswith(('.jpg', '.png', '.jpeg'))]
neg_files = [f for f in os.listdir(neg_path) if f.endswith(('.jpg', '.png', '.jpeg'))]

print(f"Loading {len(pos_files)} crack + {len(neg_files)} no-crack images...")

# Calculate energies
print("Processing crack images...")
pos_energies = np.array([get_energy(os.path.join(pos_path, f)) for f in pos_files])
print("Processing no-crack images...")
neg_energies = np.array([get_energy(os.path.join(neg_path, f)) for f in neg_files])

# Find OPTIMAL threshold (test many values)
all_energies = np.concatenate([pos_energies, neg_energies])
thresholds = np.linspace(all_energies.min(), all_energies.max(), 1000)

best_accuracy = 0
best_threshold = 0

for t in thresholds:
    TP = np.sum(pos_energies > t)
    TN = np.sum(neg_energies <= t)
    acc = (TP + TN) / (len(pos_energies) + len(neg_energies))
    if acc > best_accuracy:
        best_accuracy = acc
        best_threshold = t

print(f"\nOptimal Threshold: {best_threshold:.0f}")
print(f"Best Accuracy: {best_accuracy*100:.2f}%")

# Plot
plt.figure(figsize=(10, 6))
plt.hist(pos_energies, bins=50, alpha=0.7, color='red', label='Crack', edgecolor='black')
plt.hist(neg_energies, bins=50, alpha=0.7, color='blue', label='No Crack', edgecolor='black')
plt.axvline(x=best_threshold, color='green', linestyle='--', linewidth=2, label=f'Threshold = {best_threshold:.0f}')

plt.xlabel('High-Frequency Energy', fontsize=12)
plt.ylabel('Count', fontsize=12)
plt.title('Crack Detection: Energy Distribution', fontsize=14)
plt.legend(loc='upper left', fontsize=11)
plt.grid(True, alpha=0.3)

# Accuracy on top right
plt.text(0.97, 0.95, f'Accuracy: {best_accuracy*100:.2f}%', 
         transform=plt.gca().transAxes, fontsize=14, fontweight='bold',
         ha='right', va='top', bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.8))

plt.tight_layout()
plt.savefig('histogram.png', dpi=150)
plt.show()

print("\nSaved: histogram.png")