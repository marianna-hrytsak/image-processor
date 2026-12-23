import time

import config
from logger import setup_logger
from in_out import find_images
from pipeline import run_sequential, log_summary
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

    filter_name = "sobel"
    filter_func = sobel_edge_detection

    logger.info("Start: %d plików, filtr=%s", len(paths), filter_name)

    start = time.perf_counter()
    results = run_sequential(paths, filter_name, filter_func, config.OUTPUT_DIR, logger)
    total_seconds = time.perf_counter() - start

    log_summary(results, total_seconds, "sekwencyjnie", logger)


if __name__ == "__main__":
    main()