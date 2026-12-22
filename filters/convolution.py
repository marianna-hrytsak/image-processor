import numpy as np

def convolve2d(channel, kernel) -> np.ndarray:
    if kernel.ndim != 2 or kernel.shape[0] % 2 == 0 or kernel.shape[1] % 2 == 0:
        raise ValueError("Kernel musi być macierzą 2D o nieparzystych wymiarach.")

    if channel.ndim != 2:
        raise ValueError("Kanał wejściowy musi być macierzą 2D.")

    kh, kw = kernel.shape
    pad_h, pad_w = kh // 2, kw // 2

    padded_channel = np.pad(channel, ((pad_h, pad_h), (pad_w, pad_w)), mode='edge')
    
    output = np.zeros_like(channel, dtype=np.float32)
    for i in range(kh):
        for j in range(kw):
            output += kernel[i, j] * padded_channel[i : i+channel.shape[0], j : j+channel.shape[1]]
    
    return output