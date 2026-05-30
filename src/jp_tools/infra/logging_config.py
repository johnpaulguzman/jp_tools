"""Logging configuration for jp_tools."""

import logging
import sys

_ROOT_LOGGER_NAME = "jp_tools"


def _configure_root_logger() -> logging.Logger:
    root = logging.getLogger(_ROOT_LOGGER_NAME)
    if not root.handlers:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
        root.addHandler(handler)
        root.setLevel(logging.INFO)
    return root


def get_logger(name: str) -> logging.Logger:
    """Return a child logger under the jp_tools root logger.

    Args:
        name: Logger name (typically __name__)
    """
    _configure_root_logger()
    return logging.getLogger(name)


def set_log_level(level: int) -> None:
    """Set the log level for all jp_tools loggers.

    Args:
        level: A logging level constant (e.g., logging.DEBUG, logging.INFO)
    """
    _configure_root_logger().setLevel(level)
