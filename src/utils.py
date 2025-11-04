"""
Utility functions for ensuring project directory structure.
"""

import os


def ensure_directories() -> None:
    """Ensure all required data and documentation directories exist."""
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("docs", exist_ok=True)
