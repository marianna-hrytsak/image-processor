import time
from in_out import load_image, save_image, output_path, ImageLoadError, ImageSaveError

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


def log_summary(results, total_seconds, mode_name, logger) -> None:
    ok = [r for r in results if r["ok"]]
    failed = len(results) - len(ok)
    logger.info("=== PODSUMOWANIE (%s) ===", mode_name)
    logger.info("Pliki: %d | sukcesy: %d | błędy: %d", len(results), len(ok), failed)
    logger.info("Czas całkowity: %.3f s", total_seconds)