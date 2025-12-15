"""Realtime utilities shared between SSE and WebSocket layers."""
from __future__ import annotations

import json
import queue
import threading
from typing import Dict, Iterator, List

from flask import Response, current_app


class EventBroadcaster:
    """Simple in-memory pub/sub for SSE clients."""

    def __init__(self) -> None:
        self._listeners: List[queue.Queue] = []
        self._lock = threading.Lock()

    def register(self) -> queue.Queue:
        client_queue: queue.Queue = queue.Queue()
        with self._lock:
            self._listeners.append(client_queue)
        return client_queue

    def unregister(self, client_queue: queue.Queue) -> None:
        with self._lock:
            if client_queue in self._listeners:
                self._listeners.remove(client_queue)

    def push(self, event: str, payload: Dict) -> None:
        data = json.dumps({"event": event, "payload": payload})
        with self._lock:
            listeners = list(self._listeners)
        for listener in listeners:
            try:
                listener.put_nowait(data)
            except queue.Full:
                continue


broadcaster = EventBroadcaster()


def stream_response() -> Response:
    """Create an SSE streaming response backed by EventBroadcaster."""

    def event_stream() -> Iterator[str]:
        q = broadcaster.register()
        try:
            while True:
                data = q.get()
                yield f"data: {data}\n\n"
        finally:
            broadcaster.unregister(q)

    headers = {
        "Cache-Control": "no-cache",
        "Content-Type": "text/event-stream",
        "X-Accel-Buffering": "no",
        "Connection": "keep-alive",
    }
    return Response(event_stream(), headers=headers)


def emit_realtime(event: str, payload: Dict) -> None:
    """Emit data to both SSE listeners and Socket.IO clients."""
    broadcaster.push(event, payload)
    from app.extensions import socketio

    socketio.emit(event, payload)

    if current_app.config.get("SENTRY_DSN"):
        current_app.logger.debug("Realtime event emitted", extra={"event": event})
