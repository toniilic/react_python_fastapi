"""Minimal Redis-ready interface placeholder.

In a production deployment, this module would expose a Redis client
instance for caching or rate limiting. For this example project, we keep
it as a documented placeholder to show where such integration would live.
"""

from typing import Any


class RedisClientPlaceholder:
    def __init__(self) -> None:
        self._store: dict[str, Any] = {}

    async def get(self, key: str) -> Any | None:
        return self._store.get(key)

    async def set(self, key: str, value: Any, ex: int | None = None) -> None:  # noqa: ARG002
        self._store[key] = value


redis_client = RedisClientPlaceholder()
