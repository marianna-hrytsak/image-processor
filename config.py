from pathlib import Path
import os

NAME = "Marianna Hrytsak"
INDEX_NUMBER = "47705"

BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"
LOGS_DIR = BASE_DIR / "logs"
LOG_FILE = LOGS_DIR / "app.log"

NUM_WORKERS = os.cpu_count() if os.cpu_count() is not None else 1
EXTENSIONS = [".jpg", ".jpeg", ".png"]