"""
FFT Visualization: Vertical vs Horizontal Crack vs No Crack
EM5013
"""
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import os

# ============================================================
# CONFIG
# ============================================================
DATASET = "dataset"
R_CUTOFF = 20

VERTICAL_CRACK = "00005.jpg"
HORIZONTAL_CRACK = "00182.jpg"

# ============================================================
# FFT FUNCTION
# ============================================================
def analyze_image(path):
    img = np.array(Image.open(path).convert('L'), dtype=np.float64)
    rows, cols = img.shape
    center_row, center_col = rows // 2, cols // 2
    
    fft_raw = np.fft.fft2(img)
    fft_shifted = np.fft.fftshift(fft_raw)
    
    u, v = np.ogrid[-center_row:rows-center_row, -center_col:cols-center_col]
    distance = np.sqrt(u**2 + v**2)
    mask = (distance >= R_CUTOFF).astype(float)
    
    filtered = fft_shifted * mask
    energy = np.sum(np.abs(filtered)**2) / (rows * cols)
    
    return img, fft_raw, fft_shifted, mask, filtered, energy

# ============================================================
# MAIN
# ============================================================
vertical_path = os.path.join(DATASET, "Positive", VERTICAL_CRACK)
horizontal_path = os.path.join(DATASET, "Positive", HORIZONTAL_CRACK)

nocrack_files = os.listdir(os.path.join(DATASET, "Negative"))
nocrack_file = [f for f in nocrack_files if f.endswith(('.jpg', '.png'))][0]
nocrack_path = os.path.join(DATASET, "Negative", nocrack_file)

print(f"Vertical crack:   {VERTICAL_CRACK}")
print(f"Horizontal crack: {HORIZONTAL_CRACK}")
print(f"No crack:         {nocrack_file}")

v_img, v_raw, v_shift, v_mask, v_filt, v_energy = analyze_image(vertical_path)
h_img, h_raw, h_shift, h_mask, h_filt, h_energy = analyze_image(horizontal_path)
n_img, n_raw, n_shift, n_mask, n_filt, n_energy = analyze_image(nocrack_path)

# ============================================================
# PLOT
# ============================================================
fig, axes = plt.subplots(3, 5, figsize=(18, 11))

col_titles = ['Original', 'FFT (Before Shift)', 'FFT (After Shift)', 
              f'Filter (R={R_CUTOFF})', 'Result']

rows_data = [
    (v_img, v_raw, v_shift, v_mask, v_filt, v_energy, 'VERTICAL CRACK'),
    (h_img, h_raw, h_shift, h_mask, h_filt, h_energy, 'HORIZONTAL CRACK'),
    (n_img, n_raw, n_shift, n_mask, n_filt, n_energy, 'NO CRACK')
]

energies = []

for i, (img, raw, shift, mask, filt, energy, label) in enumerate(rows_data):
    energies.append(energy)
    
    axes[i, 0].imshow(img, cmap='gray')
    axes[i, 0].set_ylabel(label, fontsize=12, fontweight='bold')
    axes[i, 0].set_xticks([])
    axes[i, 0].set_yticks([])
    
    axes[i, 1].imshow(np.log(1 + np.abs(raw)), cmap='hot')
    axes[i, 1].axis('off')
    
    axes[i, 2].imshow(np.log(1 + np.abs(shift)), cmap='hot')
    axes[i, 2].axis('off')
    
    axes[i, 3].imshow(mask, cmap='gray')
    axes[i, 3].axis('off')
    
    axes[i, 4].imshow(np.log(1 + np.abs(filt)), cmap='hot')
    axes[i, 4].axis('off')

# Add column titles
for j, title in enumerate(col_titles):
    axes[0, j].set_title(title, fontsize=11, fontweight='bold', pad=10)

# Add energy labels AFTER the loop (so all are visible)
for i, energy in enumerate(energies):
    color = 'red' if energy > 1000000 else 'green'
    axes[i, 4].text(0.5, -0.05, f'Energy: {energy:,.0f}', 
                    transform=axes[i, 4].transAxes,
                    ha='center', va='top',
                    fontsize=13, fontweight='bold', color=color)

plt.suptitle('FFT Before vs After Shift', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('fft_comparison.png', dpi=150, bbox_inches='tight')
print(f"\nSaved: fft_comparison.png")

print(f"\n{'='*40}")
print("ENERGY RESULTS")
print(f"{'='*40}")
print(f"Vertical Crack:   {v_energy:>12,.0f}")
print(f"Horizontal Crack: {h_energy:>12,.0f}")
print(f"No Crack:         {n_energy:>12,.0f}")
print(f"{'='*40}")

plt.show()