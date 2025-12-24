"""
FFT Shift Visualization: Vertical Crack, Horizontal Crack, No Crack
EM5013
"""
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import os

# ============================================================
# CONFIG - CHANGE THESE PATHS
# ============================================================
DATASET_PATH = "/Users/ulkutuncerkucuktas/Desktop/codes/DigitalSignal/EM5013-DigitalFilterProject/dataset"
R_CUTOFF = 20

# Specific files
HORIZONTAL_CRACK = "00182.jpg"  # Horizontal crack file

# ============================================================
# FUNCTIONS
# ============================================================
def get_energy_with_details(image_path):
    img = np.array(Image.open(image_path).convert('L'), dtype=np.float64)
    rows, cols = img.shape
    crow, ccol = rows // 2, cols // 2
    
    # FFT (before shift)
    F_before_shift = np.fft.fft2(img)
    
    # FFT (after shift)
    F_after_shift = np.fft.fftshift(F_before_shift)
    
    # High-pass filter
    u, v = np.ogrid[-crow:rows-crow, -ccol:cols-ccol]
    D = np.sqrt(u**2 + v**2)
    H = (D >= R_CUTOFF).astype(float)
    
    # Apply filter and calculate energy
    G = F_after_shift * H
    energy = np.sum(np.abs(G)**2) / (rows * cols)
    
    return {
        'image': img,
        'fft_before_shift': F_before_shift,
        'fft_after_shift': F_after_shift,
        'filter': H,
        'filtered': G,
        'energy': energy
    }

# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    # Paths
    pos_path = os.path.join(DATASET_PATH, "Positive")
    neg_path = os.path.join(DATASET_PATH, "Negative")
    
    # Get file lists
    pos_files = [f for f in os.listdir(pos_path) if f.endswith(('.jpg', '.png', '.jpeg'))]
    neg_files = [f for f in os.listdir(neg_path) if f.endswith(('.jpg', '.png', '.jpeg'))]
    
    # Find a vertical crack (any file that's not the horizontal one)
    vertical_crack_file = None
    for f in pos_files:
        if f != HORIZONTAL_CRACK:
            vertical_crack_file = f
            break
    
    print(f"Vertical crack: {vertical_crack_file}")
    print(f"Horizontal crack: {HORIZONTAL_CRACK}")
    print(f"No crack: {neg_files[0]}")
    
    # Load data
    vertical_data = get_energy_with_details(os.path.join(pos_path, vertical_crack_file))
    horizontal_data = get_energy_with_details(os.path.join(pos_path, HORIZONTAL_CRACK))
    nocrack_data = get_energy_with_details(os.path.join(neg_path, neg_files[0]))
    
    # ============================================================
    # PLOT: 3 rows x 5 columns
    # ============================================================
    fig, axes = plt.subplots(3, 5, figsize=(20, 12))
    
    titles = ['Original', 'FFT\nBEFORE Shift', 'FFT\nAFTER Shift', 
              f'High-Pass Filter\nR={R_CUTOFF}', 'Filtered\nResult']
    
    row_labels = [
        f'VERTICAL CRACK\n({vertical_crack_file})',
        f'HORIZONTAL CRACK\n({HORIZONTAL_CRACK})',
        f'NO CRACK\n({neg_files[0]})'
    ]
    
    all_data = [
        (vertical_data, row_labels[0]),
        (horizontal_data, row_labels[1]),
        (nocrack_data, row_labels[2])
    ]
    
    for idx, (data, label) in enumerate(all_data):
        # Column 0: Original image
        axes[idx, 0].imshow(data['image'], cmap='gray')
        axes[idx, 0].set_ylabel(label, fontsize=11, fontweight='bold')
        axes[idx, 0].set_xticks([])
        axes[idx, 0].set_yticks([])
        
        # Column 1: FFT before shift
        mag_before = np.log(1 + np.abs(data['fft_before_shift']))
        axes[idx, 1].imshow(mag_before, cmap='hot')
        axes[idx, 1].axis('off')
        
        # Column 2: FFT after shift
        mag_after = np.log(1 + np.abs(data['fft_after_shift']))
        axes[idx, 2].imshow(mag_after, cmap='hot')
        axes[idx, 2].axis('off')
        
        # Column 3: High-pass filter
        axes[idx, 3].imshow(data['filter'], cmap='gray')
        axes[idx, 3].axis('off')
        
        # Column 4: Filtered result
        mag_filtered = np.log(1 + np.abs(data['filtered']))
        axes[idx, 4].imshow(mag_filtered, cmap='hot')
        axes[idx, 4].axis('off')
        
        # Add energy text below filtered result
        energy = data['energy']
        color = 'red' if energy > 1000000 else 'green'
        axes[idx, 4].text(0.5, -0.1, f'Energy: {energy:.0f}', 
                          transform=axes[idx, 4].transAxes,
                          ha='center', fontsize=12, fontweight='bold', color=color)
    
    # Add column titles
    for j, title in enumerate(titles):
        axes[0, j].set_title(title, fontsize=12, fontweight='bold')
    
    plt.suptitle('FFT Before/After Shift: Vertical Crack vs Horizontal Crack vs No Crack', 
                 fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig('fft_three_comparison.png', dpi=150, bbox_inches='tight')
    print("\nSaved: fft_three_comparison.png")
    
    # ============================================================
    # ENERGY SUMMARY
    # ============================================================
    print(f"\n{'='*50}")
    print("ENERGY SUMMARY")
    print(f"{'='*50}")
    print(f"Vertical Crack:   {vertical_data['energy']:.0f}")
    print(f"Horizontal Crack: {horizontal_data['energy']:.0f}")
    print(f"No Crack:         {nocrack_data['energy']:.0f}")
    print(f"{'='*50}")
    
    # Calculate threshold and show detection
    threshold = (vertical_data['energy'] + nocrack_data['energy']) / 2
    print(f"\nThreshold (V+N)/2: {threshold:.0f}")
    print(f"\nDetection Results:")
    print(f"  Vertical Crack:   {'CRACK ✓' if vertical_data['energy'] > threshold else 'NO CRACK ✗'}")
    print(f"  Horizontal Crack: {'CRACK ✓' if horizontal_data['energy'] > threshold else 'NO CRACK ✗'}")
    print(f"  No Crack:         {'NO CRACK ✓' if nocrack_data['energy'] <= threshold else 'CRACK ✗'}")
    
    plt.show()