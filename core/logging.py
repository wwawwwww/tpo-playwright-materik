import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from core.config import settings

LOG_DIR = Path(__file__).resolve().parents[1] / "logs"
LOG_FILE = LOG_DIR / "autotests.log"
_configured = False


def get_logger(name: str) -> logging.Logger:
    global _configured
    if not _configured:
        LOG_DIR.mkdir(exist_ok=True)
        level = getattr(logging, settings.log_level, logging.INFO)
        formatter = logging.Formatter(
            "%(asctime)s %(levelname)s %(name)s: %(message)s"
        )
        root = logging.getLogger()
        root.setLevel(level)
        console = logging.StreamHandler()
        console.setFormatter(formatter)
        file_handler = RotatingFileHandler(
            LOG_FILE, maxBytes=1_000_000, backupCount=2, encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        root.handlers[:] = [console, file_handler]
        _configured = True
    return logging.getLogger(name)


def mask(value: str) -> str:
    if not value:
        return "<empty>"
    if "@" in value:
        local, domain = value.split("@", 1)
        return f"{local[:2]}***@{domain}"
    return "***"


def safe_log_tail(max_chars: int = 20_000) -> str:
    if not LOG_FILE.exists():
        return "Log file is not available."
    return LOG_FILE.read_text(encoding="utf-8")[-max_chars:]


