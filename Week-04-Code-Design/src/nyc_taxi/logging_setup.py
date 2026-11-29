"""One place to configure logging for the whole project."""

from __future__ import annotations

import logging


def configure_logging(level: str = "INFO") -> None:
    """Send log messages to the console in a consistent format."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )
