# Crack Detection: Mathematical Formulation

## Step 1: Input Image

The input is a 2D grayscale image represented as a matrix:

$$x[m, n]$$

where:
- $m = 0, 1, 2, \ldots, M-1$ (row index)
- $n = 0, 1, 2, \ldots, N-1$ (column index)
- $x[m,n] \in [0, 255]$ (pixel intensity)

---

## Step 2: 2D Discrete Fourier Transform (DFT)

Apply `fft2()` to transform from spatial domain to frequency domain:

$$X[k, l] = \sum_{m=0}^{M-1} \sum_{n=0}^{N-1} x[m,n] \cdot e^{-j2\pi\left(\frac{km}{M} + \frac{ln}{N}\right)}$$

where:
- $j = \sqrt{-1}$ (imaginary unit)
- $k = 0, 1, 2, \ldots, M-1$ (vertical frequency index)
- $l = 0, 1, 2, \ldots, N-1$ (horizontal frequency index)
- $X[k,l] \in \mathbb{C}$ (complex number)

Using Euler's formula:

$$e^{-j\theta} = \cos(\theta) - j\sin(\theta)$$

---

## Step 3: FFT Shift

Apply `fftshift()` to center the DC component:

$$X_{\text{shifted}}[k, l] = X\left[\left(k + \frac{M}{2}\right) \mod M, \left(l + \frac{N}{2}\right) \mod N\right]$$

After shifting:
- Center $(k, l) = \left(\frac{M}{2}, \frac{N}{2}\right)$ contains DC component (zero frequency)
- Edges contain high frequencies

---

## Step 4: High-Pass Filter Design

Define the center of the frequency plane:

$$k_c = \frac{M}{2}, \quad l_c = \frac{N}{2}$$

Calculate distance from center for each frequency point:

$$D[k, l] = \sqrt{(k - k_c)^2 + (l - l_c)^2}$$

Define the ideal high-pass filter with cutoff radius $R$:

$$H[k, l] = \begin{cases} 0, & D[k, l] < R \\ 1, & D[k, l] \geq R \end{cases}$$

where $R = 20$ (cutoff frequency in pixels).

---

## Step 5: Apply Filter

Multiply the spectrum with the filter (element-wise):

$$G[k, l] = X_{\text{shifted}}[k, l] \cdot H[k, l]$$

This operation:
- Blocks low frequencies (smooth regions): $G[k,l] = 0$ when $D[k,l] < R$
- Passes high frequencies (edges, cracks): $G[k,l] = X_{\text{shifted}}[k,l]$ when $D[k,l] \geq R$

---

## Step 6: Energy Calculation

Calculate the total energy in the high-frequency band using Parseval's theorem:

$$E = \frac{1}{M \cdot N} \sum_{k=0}^{M-1} \sum_{l=0}^{N-1} |G[k, l]|^2$$

where:

$$|G[k, l]|^2 = \text{Re}(G[k,l])^2 + \text{Im}(G[k,l])^2$$

- $\text{Re}(G)$ = real part
- $\text{Im}(G)$ = imaginary part

---

## Step 7: Classification

Given optimal threshold $T$, classify the image:

$$\text{Result} = \begin{cases} \text{Crack}, & E > T \\ \text{No Crack}, & E \leq T \end{cases}$$

---

## Optimal Threshold Selection

For a dataset with:
- Positive samples (crack): $\{E_1^+, E_2^+, \ldots, E_P^+\}$
- Negative samples (no crack): $\{E_1^-, E_2^-, \ldots, E_N^-\}$

The optimal threshold maximizes accuracy:

$$T^* = \arg\max_{T} \left( \frac{TP(T) + TN(T)}{P + N} \right)$$

where:

$$TP(T) = \sum_{i=1}^{P} \mathbf{1}(E_i^+ > T)$$

$$TN(T) = \sum_{i=1}^{N} \mathbf{1}(E_i^- \leq T)$$

- $TP$ = True Positives (correctly detected cracks)
- $TN$ = True Negatives (correctly detected no-cracks)
- $\mathbf{1}(\cdot)$ = indicator function (1 if true, 0 if false)

---

## Complete Pipeline

$$\boxed{x[m,n] \xrightarrow{\text{FFT2}} X[k,l] \xrightarrow{\text{shift}} X_{\text{shifted}} \xrightarrow{\times H} G[k,l] \xrightarrow{\text{energy}} E \xrightarrow{\text{threshold}} \text{Result}}$$

---

## Summary Table

| Step | Operation | Input | Output |
|------|-----------|-------|--------|
| 1 | Load Image | Image file | $x[m,n] \in \mathbb{R}^{M \times N}$ |
| 2 | FFT2 | $x[m,n]$ | $X[k,l] \in \mathbb{C}^{M \times N}$ |
| 3 | FFTShift | $X[k,l]$ | $X_{\text{shifted}}[k,l]$ |
| 4 | Create Filter | $R=20$ | $H[k,l] \in \{0,1\}^{M \times N}$ |
| 5 | Apply Filter | $X_{\text{shifted}}, H$ | $G[k,l] \in \mathbb{C}^{M \times N}$ |
| 6 | Calculate Energy | $G[k,l]$ | $E \in \mathbb{R}$ |
| 7 | Classify | $E, T$ | Crack / No Crack |