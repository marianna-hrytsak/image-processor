import time
from functools import partial

import config
from logger import setup_logger
from in_out import find_images
from pipeline import run_sequential, run_parallel, log_summary
from filters.grayscale import to_grayscale
from filters.sepia import to_sepia
from filters.gauss_blur import gaussian_blur
from filters.edge_detection import sobel_edge_detection

def main():
    logger = setup_logger(config.LOG_FILE)

    try:
        paths = find_images(config.INPUT_DIR)
    except (FileNotFoundError, NotADirectoryError) as e:
        logger.error("Nie można odczytać folderu wejściowego: %s", e)
        return

    if not paths:
        logger.warning("Brak obrazów w %s (obsługiwane: %s)", config.INPUT_DIR, ", ".join(config.EXTENSIONS))
        return

    workers = min(config.NUM_WORKERS, len(paths))

    filters = [
        ("grayscale", to_grayscale),
        ("sepia", to_sepia),
        ("gauss_blur", partial(gaussian_blur, size=15, sigma=3)),
        ("sobel", sobel_edge_detection),
    ]

    table = []

    for filter_name, filter_func in filters:
        logger.info("Start: %d plików, filtr=%s", len(paths), filter_name)

        # Sekwencyjnie
        start = time.perf_counter()
        results = run_sequential(paths, filter_name, filter_func, config.OUTPUT_DIR, logger)
        total_seq = time.perf_counter() - start
        log_summary(results, total_seq, "sekwencyjnie", logger)

        # Równoległe
        start = time.perf_counter()
        results = run_parallel(paths, filter_name, filter_func, config.OUTPUT_DIR, workers, logger)
        total_par = time.perf_counter() - start
        log_summary(results, total_par, f"równolegle, workers={workers}", logger)

        # Równoległe z pamiéciá współdzieloną
        start = time.perf_counter()
        results = run_parallel(paths, filter_name, filter_func, config.OUTPUT_DIR, workers, logger)
        total_par = time.perf_counter() - start
        log_summary(results, total_par, f"równolegle, workers={workers}", logger)

        speedup = total_seq / total_par if total_par > 0 else 0
        logger.info("Uzyskano przyspieszenie: %.2fx", filter_name, speedup)
        table.append((filter_name, total_seq, total_par, speedup))

    logger.info("=== PODSUMOWANIE WSZYSTKICH FILTRÓW ===")
    for name, total_seq, total_par, speedup in table:
        logger.info("%s | %.3f s | %.3f s | %.2fx", name, total_seq, total_par, speedup)

if __name__ == "__main__":
    main()