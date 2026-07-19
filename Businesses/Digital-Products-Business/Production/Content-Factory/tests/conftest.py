"""Shared fixtures for Content Factory pipeline tests."""

import sys
from pathlib import Path

# Add scripts/ dir to path so we can import the modules
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

# Add parent for config module access
PARENT = Path(__file__).resolve().parent.parent.parent.parent.parent  # Business-OS root
if str(PARENT) not in sys.path:
    sys.path.insert(0, str(PARENT))
