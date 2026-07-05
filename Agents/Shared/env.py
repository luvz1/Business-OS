"""Shared environment loader for all agents.

Loads .env from Business-OS root, framework dirs, and system env vars.
"""

import os
from pathlib import Path
from typing import Optional


def find_project_root() -> Path:
    """Find Business-OS root by walking up from this file."""
    current = Path(__file__).resolve().parent  # Agents/Shared/
    for parent in [current.parent, current.parent.parent, current.parent.parent.parent]:
        if (parent / ".env.example").exists() or (parent / ".env").exists():
            return parent
    return current.parent  # fallback to Agents/


def load_env(agent_name: str) -> dict[str, str]:
    """Load environment variables, returning detected status."""
    project_root = find_project_root()

    # Try loading .env files
    for env_path in [
        project_root / ".env",
        project_root / ".env.local",
        project_root / "Agent-Frameworks" / "PydanticAI" / ".env",
    ]:
        if env_path.exists():
            try:
                with open(env_path) as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#") and "=" in line:
                            k, v = line.split("=", 1)
                            os.environ.setdefault(k.strip(), v.strip())
            except Exception:
                pass

    return {
        "openai": os.environ.get("OPENAI_API_KEY", ""),
        "anthropic": os.environ.get("ANTHROPIC_API_KEY", ""),
        "nvidia": os.environ.get("NVIDIA_API_KEY", ""),
        "openrouter": os.environ.get("OPENROUTER_API_KEY", ""),
        "gemini": os.environ.get("GEMINI_API_KEY", ""),
        "firecrawl": os.environ.get("FIRECRAWL_API_KEY", ""),
        "muapi": os.environ.get("MUAPI_API_KEY", ""),
        "project_root": str(project_root),
    }


def check_keys(keys: dict[str, str]) -> tuple[str, str]:
    """Return (status, message) for API key readiness."""
    if keys.get("openai"):
        return ("ready", "OPENAI_API_KEY found")
    if keys.get("anthropic"):
        return ("ready", "ANTHROPIC_API_KEY found")
    return (
        "blocked",
        "No API keys found. Set OPENAI_API_KEY or ANTHROPIC_API_KEY in .env or system env.",
    )


def status_banner(keys: dict[str, str], agent_name: str) -> None:
    """Print a readiness banner for the agent."""
    openai_ok = bool(keys.get("openai"))
    anthropic_ok = bool(keys.get("anthropic"))
    nvidia_ok = bool(keys.get("nvidia"))
    openrouter_ok = bool(keys.get("openrouter"))
    firecrawl_ok = bool(keys.get("firecrawl"))

    print(f"\n{'='*60}")
    print(f"  {agent_name}")
    print(f"{'='*60}")
    print(f"  API Keys: OPENAI={'OK' if openai_ok else 'MISSING'}, "
          f"ANTHROPIC={'OK' if anthropic_ok else 'MISSING'}")
    print(f"  LLM Provider: NVIDIA={'OK' if nvidia_ok else 'MISSING'}, "
          f"OPENROUTER={'OK' if openrouter_ok else 'MISSING'}")
    print(f"  Firecrawl: {'OK' if firecrawl_ok else 'MISSING (optional)'}")
    print(f"{'='*60}\n")
