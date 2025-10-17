"""Logging configuration and setup."""

import logging
import sys
from typing import Optional
from rich.logging import RichHandler
from rich.console import Console


def setup_logger(name: str = "bot_debate", 
                level: str = "INFO",
                use_rich: bool = True) -> logging.Logger:
    """Set up a logger with optional Rich formatting."""
    
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Remove existing handlers to avoid duplicates
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    if use_rich:
        # Use Rich handler for beautiful console output
        console = Console()
        handler = RichHandler(
            console=console,
            show_time=True,
            show_path=True,
            markup=True
        )
        handler.setFormatter(logging.Formatter(
            fmt="%(message)s",
            datefmt="[%X]"
        ))
    else:
        # Use standard handler
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(
            fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        ))
    
    logger.addHandler(handler)
    logger.propagate = False
    
    return logger
