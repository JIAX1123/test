from __future__ import annotations

from .base import StoreBackend
from .factory import create_store

STORE: StoreBackend = create_store()

__all__ = ["STORE", "StoreBackend", "create_store"]
