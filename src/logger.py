import logging
import sys
import os

class StreamToLogger:
    """
    Fake file-like stream object that redirects writes to a logger instance,
    intelligently parsing log levels from message prefixes.
    """
    def __init__(self, logger, default_level=logging.INFO):
        self.logger = logger
        self.default_level = default_level

    def write(self, buf):
        for line in buf.rstrip().splitlines():
            clean_line = line.strip()
            if not clean_line: continue
            
            level = self.default_level
            if "INFO:" in clean_line: level = logging.INFO
            elif "WARNING:" in clean_line: level = logging.WARNING
            elif "ERROR:" in clean_line: level = logging.ERROR
            
            self.logger.log(level, clean_line)

    def flush(self):
        pass

    def isatty(self):
        return False

def setup_logging(log_file="app.log"):
    """
    Configures professional logging to both console and file.
    """
    # Create logger
    logger = logging.getLogger("landing_page_agent")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        # File Handler
        fh = logging.FileHandler(log_file, encoding="utf-8")
        fh.setFormatter(formatter)
        logger.addHandler(fh)

        # Console Handler
        ch = logging.StreamHandler(sys.__stdout__)
        ch.setFormatter(formatter)
        logger.addHandler(ch)

    return logger

logger = setup_logging()

# Global redirection
sys.stdout = StreamToLogger(logger, logging.INFO)
sys.stderr = StreamToLogger(logger, logging.ERROR)
