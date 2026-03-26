import asyncio
import json

from fastapi import WebSocket
from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.repositories import notification_repo

_connections: dict[int, WebSocket] = {}


def register_ws(user_id: int, websocket: WebSocket) -> None:
    _connections[user_id] = websocket


def unregister_ws(user_id: int) -> None:
    _connections.pop(user_id, None)


async def push(user_id: int, payload_dict: dict) -> None:
    ws = _connections.get(user_id)
    if ws:
        try:
            await ws.send_text(json.dumps(payload_dict))
        except Exception:
            _connections.pop(user_id, None)


def send(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    ntype: str,
    related_order_id: int | None = None,
) -> None:
    notification_repo.create(db, user_id, title, message, ntype, related_order_id)
    payload = {"title": title, "message": message, "type": ntype}
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            asyncio.ensure_future(push(user_id, payload))
        else:
            loop.run_until_complete(push(user_id, payload))
    except RuntimeError:
        pass


def get_user_notifications(db: Session, user_id: int) -> list[Notification]:
    return notification_repo.get_for_user(db, user_id)
