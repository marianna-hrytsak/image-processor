import numpy as np
from filters.convolution import convolve2d

def gaussian_kernel(size, sigma) -> np.ndarray:
    if size % 2 == 0:
        raise ValueError("Rozmiar kernela musi być nieparzysty.")

    if size <= 0:
        raise ValueError("Rozmiar kernela musi być większy od zera.")

    if sigma <= 0:
        raise ValueError("Sigma musi być większa od zera.")

    x = np.arange(size) - size // 2
    x, y = np.meshgrid(x, x)
    
    kernel = np.exp(-(x**2 + y**2) / (2 * sigma**2))
    kernel /= np.sum(kernel)

    return kernel.astype(np.float32)

def gaussian_blur(img, size=5, sigma=1.4) -> np.ndarray:
        if img.ndim != 3 or img.shape[2] != 3:
            raise ValueError("Obraz musi być w formacie RGB.")

        kernel = gaussian_kernel(size, sigma)
        blurred_img = np.zeros_like(img, dtype=np.float32)

        for c in range(3):
            blurred_img[:, :, c] = convolve2d(img[:, :, c].astype(np.float32), kernel)

        blurred_img = np.clip(np.rint(blurred_img), 0, 255)

        return blurred_img.astype(np.uint8)