import numpy as np


def to_grayscale(img) -> np.ndarray:
    img_float = img.astype(np.float32)

    r, g, b = img_float[:, :, 0], img_float[:, :, 1], img_float[:, :, 2]
    grayscale = 0.299 * r + 0.587 * g + 0.114 * b

    grayscale = np.clip(np.rint(grayscale), 0, 255).astype(np.uint8)
    grayscale = np.stack((grayscale,) * 3, axis=-1)

    return grayscale 