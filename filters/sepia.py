import numpy as np

SEPIA_MATRIX = np.array([[0.393, 0.769, 0.189],
                        [0.349, 0.686, 0.168],
                        [0.272, 0.534, 0.131]], 
                        dtype=np.float32)

def to_sepia(img) -> np.ndarray:
    img_float = img.astype(np.float32)

    sepia = np.dot(img_float, SEPIA_MATRIX.T)
    sepia = np.clip(np.rint(sepia), 0, 255).astype(np.uint8)

    return sepia 