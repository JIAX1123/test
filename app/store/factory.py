from __future__ import annotations

import os

from .base import StoreBackend
from .dynamodb import DynamoDbStore
from .memory import MemoryStore


def create_store() -> StoreBackend:
    backend = os.getenv("APP_STORE_BACKEND", "memory").strip().lower()
    if backend == "memory":
        return MemoryStore()
    if backend == "dynamodb":
        profiles_table = os.getenv("APP_DYNAMODB_PROFILES_TABLE", "").strip()
        runs_table = os.getenv("APP_DYNAMODB_RUNS_TABLE", "").strip()
        if not profiles_table or not runs_table:
            raise RuntimeError(
                "APP_DYNAMODB_PROFILES_TABLE and APP_DYNAMODB_RUNS_TABLE are required "
                "when APP_STORE_BACKEND='dynamodb'."
            )
        return DynamoDbStore(
            profiles_table_name=profiles_table,
            runs_table_name=runs_table,
            region_name=os.getenv("AWS_REGION"),
            endpoint_url=os.getenv("APP_DYNAMODB_ENDPOINT_URL"),
        )
    raise RuntimeError(
        f"Unsupported APP_STORE_BACKEND={backend!r}. "
        "Supported backends are 'memory' and 'dynamodb'."
    )
