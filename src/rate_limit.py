"""
Thread-safe in-memory sliding-window rate limiter.

Used to cap how often research runs can be triggered, both per browser
session and globally across all sessions (to protect API spend). No external
store required — state lives in the process and is shared across Streamlit
sessions via a single cached instance.
"""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque


class SlidingWindowRateLimiter:
    """Allow at most `max_requests` per `window_seconds` for each key."""

    def __init__(self, max_requests: int, window_seconds: float) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def acquire(self, key: str = "global") -> tuple[bool, float]:
        """
        Atomically check-and-record one hit for `key`.

        Returns (allowed, retry_after_seconds). When allowed is False the hit
        is NOT recorded and retry_after_seconds estimates when a slot frees up.
        """
        now = time.monotonic()
        with self._lock:
            dq = self._hits[key]
            # Drop timestamps that have aged out of the window.
            cutoff = now - self.window_seconds
            while dq and dq[0] <= cutoff:
                dq.popleft()

            if len(dq) >= self.max_requests:
                retry_after = self.window_seconds - (now - dq[0])
                return False, max(0.0, retry_after)

            dq.append(now)
            return True, 0.0
