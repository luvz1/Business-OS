"""Shared test fixtures and path configuration for Publishing test suite."""

import sys
from pathlib import Path


# Add Publishing component directories to Python path so tests can import them
PUBLISHING_DIR = Path(__file__).resolve().parent.parent
COMPONENT_DIRS = [
    PUBLISHING_DIR / "Media-Manager",
    PUBLISHING_DIR / "Hashtag-Generator",
    PUBLISHING_DIR / "Analytics-Collector",
    PUBLISHING_DIR / "Learning-Loop",
    PUBLISHING_DIR / "UTM-Link-Manager",
]

for d in COMPONENT_DIRS:
    if d.exists() and str(d) not in sys.path:
        sys.path.insert(0, str(d))
