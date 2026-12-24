import time
from concurrent.futures import ProcessPoolExecutor, as_completed

from in_out import load_image, save_image, output_path, ImageLoadError, ImageSaveError
from config import NUM_WORKERS
from in_out import get_image_shape
from shared_memory import create_shared_array
from worker import process_one_shm, release_shared

def process_one(path, filter_name, filter_func, output_dir) -> dict:
    start = time.perf_counter()
    try:
        img = load_image(path)
        result = filter_func(img)
        out = output_path(path, filter_name, output_dir)
        save_image(result, out)
    except (ImageLoadError, ImageSaveError, ValueError) as e:
        return {
            "path": path,
            "ok": False,
            "seconds": time.perf_counter() - start,
            "error": str(e),
            "output_path": None,
        }
    except Exception as e:
        return {
            "path": path,
            "ok": False,
            "seconds": time.perf_counter() - start,
            "error": f"Nieoczekiwany błąd: {e}",
            "output_path": None,
        }

    return {
        "path": path,
        "ok": True,
        "seconds": time.perf_counter() - start,
        "error": None,
        "output_path": out,
    }

# Sekwencyjnie
def run_sequential(paths, filter_name, filter_func, output_dir, logger) -> list[dict]:
    results = []
    
    for index, path in enumerate(paths, start=1):
        r = process_one(path, filter_name, filter_func, output_dir)
        
        results.append(r)
        
        if r["ok"]:
            logger.info("[%d/%d] %s | %s | %.3f s", index, len(paths), path.name, filter_name, r["seconds"])
        else:
            logger.error("[%d/%d] %s | BŁĄD: %s", index, len(paths), path.name, r["error"])
    
    return results

# Równoległe 
def run_parallel(paths, filter_name, filter_func, output_dir, workers, logger) -> list[dict]:
    results = []
    
    with ProcessPoolExecutor(max_workers=workers) as executor:
        futures = { executor.submit(process_one, path, filter_name, filter_func, output_dir): path for path in paths }
        
        for done, future in enumerate(as_completed(futures), start=1):
            path = futures[future]
            try:
                r = future.result()
            except Exception as e:
                r = {
                    "path": path,
                    "ok": False,
                    "seconds": 0.0,
                    "error": f"Nieoczekiwany błąd: {e}",
                    "output_path": None,
                }
            
            results.append(r)
            
            if r["ok"]:
                logger.info("[%d/%d] %s | %s | %.3f s", done, len(paths), r["path"].name, filter_name, r["seconds"])
            else:
                logger.error("[%d/%d] %s | BŁĄD: %s", done, len(paths), r["path"].name, r["error"])
    
    return results

#Równoległe + pamięć współdzielona
def run_parallel_shm(paths, filter_name, filter_func, output_dir, workers, logger) -> list[dict]:
    results = []
    blocks = {}
    total = len(paths)

    try:
        with ProcessPoolExecutor(max_workers=workers) as executor:
            for path in paths:
                try:
                    shape = get_image_shape(path)
                    shm, arr = create_shared_array(shape)
                except (ImageLoadError, OSError, ValueError, MemoryError) as e:
                    r = {
                            "path": path,
                            "ok": False,
                            "seconds": 0.0,
                            "error": str(e),
                            "output_path": None
                        }
                    results.append(r)
                    if r["ok"]:
                        logger.info("[%d/%d] %s | %s | %.3f s", len(paths), r["path"].name, filter_name, r["seconds"])
                    else:
                        logger.error("[%d/%d] %s | BŁĄD: %s", len(paths), r["path"].name, r["error"])

                    continue

                task = {
                    "path": path,
                    "filter_func": filter_func,
                    "shm_name": shm.name,
                    "shape": shape,
                }

                try:
                    future = executor.submit(process_one_shm, task)
                except Exception as e:
                    del arr
                    release_shared(shm, unlink=True)
                    r = {
                        "path": path,
                        "ok": False, "seconds": 0.0,
                        "error": str(e), 
                        "output_path": None
                        }
                    results.append(r)
                    if r["ok"]:
                        logger.info("[%d/%d] %s | %s | %.3f s", len(paths), r["path"].name, filter_name, r["seconds"])
                    else:
                        logger.error("[%d/%d] %s | BŁĄD: %s", len(paths), r["path"].name, r["error"])
                    
                    continue

                blocks[future] = (shm, arr, path)


            for future in as_completed(list(blocks)):
                shm, arr, path = blocks.pop(future)
                try:
                    r = future.result()
                    if r["ok"]:
                        save_start = time.perf_counter()
                        try:
                            out = output_path(path, filter_name, output_dir)
                            save_image(arr, out)
                            r["output_path"] = out
                            r["seconds"] += time.perf_counter() - save_start
                        except ImageSaveError as e:
                            r = {
                            "path": path,
                            "ok": False,
                            "seconds": 0.0,
                            "error": str(e),
                            "output_path": None
                        }
                except Exception as e:
                    r = {
                        "path": path,
                        "ok": False,
                        "seconds": 0.0,
                        "error": f"{type(e).__name__}: {e}",
                        "output_path": None
                    }

                finally:
                    del arr
                    release_shared(shm, unlink=True)

                results.append(r)
                if r["ok"]:
                    logger.info("[%d/%d] %s | %s | %.3f s", len(paths), r["path"].name, filter_name, r["seconds"])
                else:
                    logger.error("[%d/%d] %s | BŁĄD: %s", len(paths), r["path"].name, r["error"])

    finally:
        while blocks:
            _, (shm, arr, _path) = blocks.popitem()
            del arr 
            release_shared(shm, unlink=True)

    return results

def log_summary(results, total_seconds, mode_name, logger) -> None:
    ok = [r for r in results if r["ok"]]
    failed = len(results) - len(ok)
    
    logger.info("=== PODSUMOWANIE (%s) ===", mode_name)
    logger.info("Pliki: %d | sukcesy: %d | błędy: %d", len(results), len(ok), failed)
    logger.info("Czas całkowity: %.3f s", total_seconds)