from __future__ import annotations

# Backwards-compatible import shim. New code should use `app.store`.
from .store import STORE
from .store.memory import MemoryStore

__all__ = ["STORE", "MemoryStore"]
