"""
Centralized, environment-driven configuration.

All tunables live here so deployment behaviour can be changed via env vars
without touching code. Import `settings` anywhere in the app.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _get_int(name: str, default: int) -> int:
    """Read an int env var, falling back safely on missing/invalid values."""
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _get_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw)
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    # --- Credentials ---
    mistral_api_key: str | None = os.getenv("MISTRAL_API_KEY")
    tavily_api_key: str | None = os.getenv("TAVILY_API_KEY")

    # --- LLM ---
    llm_model: str = os.getenv("LLM_MODEL", "mistral-small-latest")
    llm_provider: str = os.getenv("LLM_PROVIDER", "mistralai")
    llm_temperature: float = _get_float("LLM_TEMPERATURE", 0.7)
    llm_timeout: int = _get_int("LLM_TIMEOUT", 60)        # seconds
    llm_max_retries: int = _get_int("LLM_MAX_RETRIES", 2)

    # --- Search / scrape ---
    search_max_results: int = _get_int("SEARCH_MAX_RESULTS", 5)
    scrape_timeout: int = _get_int("SCRAPE_TIMEOUT", 8)   # seconds
    scrape_max_chars: int = _get_int("SCRAPE_MAX_CHARS", 3000)

    # --- Pipeline ---
    node_pause_seconds: float = _get_float("NODE_PAUSE_SECONDS", 5.0)
    report_research_chars: int = _get_int("REPORT_RESEARCH_CHARS", 5000)

    # --- Rate limiting ---
    # Minimum seconds between two runs from the same browser session.
    session_cooldown_seconds: float = _get_float("SESSION_COOLDOWN_SECONDS", 8.0)
    # Per-session sliding window.
    session_rate_max: int = _get_int("SESSION_RATE_MAX", 5)
    session_rate_window: int = _get_int("SESSION_RATE_WINDOW", 300)
    # Global sliding window across ALL sessions (protects API spend).
    global_rate_max: int = _get_int("GLOBAL_RATE_MAX", 30)
    global_rate_window: int = _get_int("GLOBAL_RATE_WINDOW", 3600)
    # Max allowed length of a research topic.
    max_topic_length: int = _get_int("MAX_TOPIC_LENGTH", 300)

    def require_keys(self) -> list[str]:
        """Return the names of any required credentials that are missing."""
        missing = []
        if not self.mistral_api_key:
            missing.append("MISTRAL_API_KEY")
        if not self.tavily_api_key:
            missing.append("TAVILY_API_KEY")
        return missing


settings = Settings()
