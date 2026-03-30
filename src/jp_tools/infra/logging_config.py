"""Logging configuration for jp_tools."""

import logging
import sys
from typing import Optional


def get_logger(name: str) -> logging.Logger:
    """Get or create a logger for the given module name.

    Args:
        name: Logger name (typically __name__)

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    # Only configure if not already configured
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stderr)
        # Format: [LEVEL] message for concise, readable output
        formatter = logging.Formatter("[%(levelname)s] %(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)

    return logger


def log_command_execution(
    logger: logging.Logger,
    cmd: list,
    returncode: Optional[int] = None,
    stdout: Optional[str] = None,
    stderr: Optional[str] = None,
    level: int = logging.DEBUG,
) -> None:
    """Log command execution details for debugging.

    Useful for tracking command execution in Docker operations and other subprocess calls.

    Args:
        logger: Logger instance
        cmd: Command as list of strings
        returncode: Exit code (None if not yet executed)
        stdout: Standard output (None if not captured)
        stderr: Standard error (None if not captured)
        level: Logging level to use (DEBUG for normal, INFO for important)
    """
    cmd_str = " ".join(cmd)

    if returncode is None:
        # Pre-execution logging
        logger.log(level, f"Running: {cmd_str}")
    else:
        # Post-execution logging
        logger.log(level, f"Command completed: {cmd_str}")
        logger.log(level, f"Return code: {returncode}")

        if stdout is not None:
            stdout_str = stdout.strip()
            if stdout_str:
                logger.log(level, f"Stdout:\n{stdout_str}")

        if stderr is not None:
            stderr_str = stderr.strip()
            if stderr_str:
                # Use WARNING level for stderr to make it more visible
                logger.log(
                    logging.WARNING if returncode != 0 else level,
                    f"Stderr:\n{stderr_str}",
                )
