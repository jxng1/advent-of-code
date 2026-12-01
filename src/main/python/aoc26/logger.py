import logging
import sys

class ConsoleColor:
    RESET = "\033[0m"
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    PURPLE = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"

class _ColorFormatter(logging.Formatter):
    _COLORS = {
        logging.DEBUG: ConsoleColor.BLUE,
        logging.INFO: ConsoleColor.CYAN,
        logging.WARNING: ConsoleColor.YELLOW,
        logging.ERROR: ConsoleColor.RED,
        logging.CRITICAL: ConsoleColor.PURPLE
    }

    def format(self, record: logging.LogRecord) -> str:
        message = super().format(record)
        if sys.stderr.isatty():
            color = self._COLORS.get(record.levelno, ConsoleColor.WHITE)
            return f"{color}{message}{ConsoleColor.RESET}"
        return message

def get_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            _ColorFormatter("%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")
        )
        logger.addHandler(handler)
        logger.propagate = False
    logger.setLevel(level)
    return logger
