"""Async Redis cache helper."""

from __future__ import annotations

import json
from typing import Any, Optional

from redis.asyncio import Redis


class RedisClient:
    def __init__(self) -> None:
        self._client: Optional[Redis] = None

    async def connect(self, url: str) -> None:
        if self._client is None:
            self._client = Redis.from_url(url, decode_responses=True)

    async def close(self) -> None:
        if self._client is not None:
            await self._client.close()
            self._client = None

    @property
    def client(self) -> Redis:
        if not self._client:
            raise RuntimeError("Redis client not initialized")
        return self._client

    async def set_json(self, key: str, value: Any, expire: int | None = None) -> None:
        payload = json.dumps(value)
        await self.client.set(key, payload, ex=expire)

    async def get_json(self, key: str) -> Optional[Any]:
        data = await self.client.get(key)
        return json.loads(data) if data else None


redis_client = RedisClient()
