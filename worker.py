import time
import numpy as np

from in_out import load_image, ImageLoadError
from shared_memory import attach_shared_array, release_shared

def process_one_shm(task: dict) -> dict:
    start = time.perf_counter()

    shm = None
    view = None

    try:
        img = load_image(task["path"])
        result = task["filter_func"](img)
        del img

        if result.shape != tuple(task["shape"]) or result.dtype != np.uint8:
            raise ValueError(
                f"Nieprawidłowy shape wyniku: {result.shape}, dtype={result.dtype}. "
                f"Oczekiwano: {task['shape']}."
            )

        shm, view = attach_shared_array(task["shm_name"], task["shape"], dtype=np.uint8)
        np.copyto(view, result)

        return {
            "path": task["path"],
            "ok": True,
            "seconds": time.perf_counter() - start,
            "error": None,
            "shape": result.shape
        }
    except (ImageLoadError, OSError, ValueError) as e:
        return {
            "path": task.get("path"),
            "ok": False,
            "seconds": time.perf_counter() - start,
            "error": str(e),
            "shape": None
        }
    except Exception as e:
        return {
            "path": task.get("path"),
            "ok": False,
            "seconds": time.perf_counter() - start,
            "error": f"Nieoczekiwany błąd: {e}",
            "shape": None
        }
    finally:
        if view is not None:
            del view

        if shm is not None:
            release_shared(shm, unlink=False)