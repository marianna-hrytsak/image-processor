import numpy as np

def gaussian_kernel(size, sigma) -> np.ndarray:
    if size % 2 == 0:
        raise ValueError("Rozmiar kernela musi być nieparzysty.")

    if sigma <= 0:
        raise ValueError("Sigma musi być większa od zera.")

    x = np.arange(size) - size // 2
    kernel = np.exp(-(x**2) / (2 * sigma**2))
    kernel /= np.sum(kernel)

    return kernel.astype(np.float32)