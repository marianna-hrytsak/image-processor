import numpy as np
from pathlib import Path
from PIL import Image

from config import EXTENSIONS

class ImageLoadError(Exception):
    pass

class ImageSaveError(Exception):
    pass


def find_images(folder_path: Path) -> list[Path]: #config
    if not folder_path.exists():
        raise FileNotFoundError(f"Folder {folder_path} nie istnieje.")

    if not folder_path.is_dir():
        raise NotADirectoryError(f"{folder_path} nie jest folderem.")

    images = [file for file in folder_path.iterdir() if file.is_file() and file.suffix.lower() in EXTENSIONS]

    return sorted(images, key=lambda x: x.name)


def load_image(path: Path) -> np.ndarray:
    try:
        with Image.open(path) as img:
            rgb = img.convert("RGB")
            arr = np.array(rgb)

            return arr
    except (OSError, ValueError) as e:
        raise ImageLoadError(f"Nie można wczytać obrazu z {path}: {e}") from e


def save_image(array: np.ndarray, path: Path):
    if array.dtype != np.uint8:
        raise ValueError("Tablica musi być typu uint8.")

    if array.ndim != 3 or array.shape[2] != 3:
        raise ValueError("Tablica musi mieć wymiary (wysokość, szerokość, 3).")
    
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        
        img = Image.fromarray(array)
        img.save(path)
    except (OSError, ValueError) as e:
        raise ImageSaveError(f"Nie można zapisać obrazu do {path}: {e}") from e


def output_path(input_path, filter_name, output_dir) -> Path:
    stem = input_path.stem
    ext_without_dot = input_path.suffix[1:]
    output_filename = f"{stem}_{ext_without_dot}_{filter_name}.png"

    return output_dir / output_filename


def get_image_shape(path) -> tuple[int, int, int]:
    with Image.open(path) as img:
        width, height = img.size 
    return (height, width, 3)