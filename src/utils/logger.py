"""
Logger Utility
Centralized logging configuration using settings.
"""

import logging
from pathlib import Path
from config.settings import settings


def setup_logger(name: str = None) -> logging.Logger:
    """
    Set up and configure logger.

    Args:
        name: Logger name (defaults to APP_NAME from settings)

    Returns:
        logging.Logger: Configured logger
    """
    logger_name = name or settings.APP_NAME
    logger = logging.getLogger(logger_name)

    # Set level from settings
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    logger.setLevel(log_level)

    # Create logs directory
    Path(settings.LOG_DIRECTORY).mkdir(exist_ok=True)

    # File handler
    log_file_path = Path(settings.LOG_DIRECTORY) / settings.LOG_FILE
    file_handler = logging.FileHandler(log_file_path)
    file_handler.setLevel(log_level)

    # Console handler (warnings and errors only)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)

    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # Add handlers if not already added
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger