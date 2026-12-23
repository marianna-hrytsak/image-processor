import logging
import config

def setup_logger(logfile, level=logging.INFO):
    logfile.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("image_processor")
    logger.setLevel(level)

    if logger.hasHandlers():
        logger.handlers.clear()

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(processName)s | %(message)s")

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = logging.FileHandler(logfile, encoding="utf-8")
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    logger.info(f"Student: {config.NAME} - Index Number: {config.INDEX_NUMBER}")

    return logger