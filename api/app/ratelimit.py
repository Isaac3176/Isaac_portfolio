"""In-memory sliding-window rate limit keyed by a salted IP hash.

The salt is random per process and never written anywhere, so the hash can't
be reversed or joined to anything, and nothing about the IP reaches the
database. A restart forgets every key, which is fine for a rate limit.
"""

from __future__ import annotations

import hashlib
import os
import time
from collections import deque
from threading import Lock
from typing import Callable


class RateLimiter:
    def __init__(self, limit: int, window_s: float, clock: Callable[[], float] = time.monotonic):
        self.limit = limit
        self.window_s = window_s
        self._clock = clock
        self._salt = os.urandom(16)
        self._hits: dict[str, deque[float]] = {}
        self._lock = Lock()

    def _key(self, ip: str) -> str:
        return hashlib.sha256(self._salt + ip.encode()).hexdigest()

    def allow(self, ip: str) -> bool:
        now = self._clock()
        cutoff = now - self.window_s
        key = self._key(ip)
        with self._lock:
            if len(self._hits) > 10_000:
                self._prune(cutoff)
            hits = self._hits.setdefault(key, deque())
            while hits and hits[0] <= cutoff:
                hits.popleft()
            if len(hits) >= self.limit:
                return False
            hits.append(now)
            return True

    def _prune(self, cutoff: float) -> None:
        stale = [k for k, q in self._hits.items() if not q or q[-1] <= cutoff]
        for k in stale:
            del self._hits[k]
