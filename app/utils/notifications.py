"""WebSocket notification manager."""

from collections import defaultdict
from typing import Dict, Set

from fastapi import WebSocket


class NotificationManager:
    """Tracks websocket connections per user and sends notifications."""

    def __init__(self) -> None:
        self._connections: Dict[str, Set[WebSocket]] = defaultdict(set)

    async def connect(self, user_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections[user_id].add(websocket)

    def disconnect(self, user_id: str, websocket: WebSocket) -> None:
        if user_id in self._connections:
            self._connections[user_id].discard(websocket)
            if not self._connections[user_id]:
                self._connections.pop(user_id, None)

    async def push(self, user_id: str, payload: dict) -> None:
        connections = self._connections.get(user_id, set())
        for connection in list(connections):
            try:
                await connection.send_json(payload)
            except Exception:  # pragma: no cover - defensive
                self.disconnect(user_id, connection)


notification_manager = NotificationManager()
