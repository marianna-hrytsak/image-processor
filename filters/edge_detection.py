import numpy as np
from filters.convolution import convolve2d

def sobel_edge_detection(img) -> np.ndarray:
    if img.ndim != 3 or img.shape[2] != 3:
        raise ValueError("Obraz musi być w formacie RGB.")

    img = img.astype(np.float32)

    gray = np.dot(img, [0.299, 0.587, 0.114])

    sobel_x = np.array([[1, 0, -1], 
                        [2, 0, -2], 
                        [1, 0, -1]], dtype=np.float32)

    sobel_y = np.array([[1, 2, 1],
                        [0, 0, 0],
                        [-1, -2, -1]], dtype=np.float32)

    grad_x = convolve2d(gray, sobel_x)
    grad_y = convolve2d(gray, sobel_y)

    magnitude = np.sqrt(grad_x**2 + grad_y**2)
    magnitude = np.clip(np.rint(magnitude), 0, 255)

    edge_img = np.stack([magnitude] * 3, axis=-1).astype(np.uint8)

    return edge_img