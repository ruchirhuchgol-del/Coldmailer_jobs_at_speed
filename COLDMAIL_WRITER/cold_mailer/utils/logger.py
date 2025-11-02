# cold_mailer/utils/logger.py

import logging
import sys
import os
from typing import Union
from datetime import datetime

from cold_mailer.utils.config import settings

def setup_logger(name: str, add_file_handler: bool = True) -> logging.Logger:
    """
    Configures and returns a logger instance with both console and file handlers.

    This function should be called at the beginning of each module to get a
    logger for that module. Using the module's `__name__` is standard practice
    and helps in tracing log messages back to their source.

    Args:
        name: The name of the logger, typically `__name__`.
        add_file_handler: Whether to add a file handler for persistent logging.

    Returns:
        A configured logger instance.
    """
    
    # Create a logger
    logger = logging.getLogger(name)

    # Set the logging level from our configuration
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    logger.setLevel(log_level)

    # Avoid adding multiple handlers if the function is called multiple times
    if not logger.handlers:
        # Create a console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)

        # Create a formatter and set it for the handler
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)

        # Add the handler to the logger
        logger.addHandler(console_handler)

        # Add file handler for persistent logging if requested
        if add_file_handler:
            # Ensure logs directory exists
            logs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
            if not os.path.exists(logs_dir):
                os.makedirs(logs_dir)
            
            # Create file handler
            log_file = os.path.join(logs_dir, f'cold_mailer_{datetime.now().strftime("%Y%m%d")}.log')
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(log_level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

    return logger

def log_exception(logger: logging.Logger, exception: Exception, context: str = ""):
    """
    Log an exception with full traceback information.
    
    Args:
        logger: The logger instance to use.
        exception: The exception to log.
        context: Additional context information about where the exception occurred.
    """
    if context:
        logger.error(f"{context}: {str(exception)}", exc_info=True)
    else:
        logger.error(str(exception), exc_info=True)