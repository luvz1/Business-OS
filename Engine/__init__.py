"""
Business-OS Pipeline Engine.

Orchestrates the 5-agent shared architecture:
  Research → Content → Media → Publishing → Analytics

Each agent runs as an independent subprocess. Contracts are file-based (JSON on disk).
State is tracked for resume support. Failures are handled per-step with retry logic.
"""

__version__ = "1.0.0"
