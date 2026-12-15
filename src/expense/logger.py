"""Logging: errors and rejected records go to output/tracker.log."""
import logging
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parents[2] / "output" / "tracker.log"


def get_logger(name: str = "expense") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s"))
    logger.addHandler(handler)
    return logger
