"""Opaque pagination cursor: base64url of the last listed position (plan S3)."""

import base64
import binascii
import datetime as dt
from uuid import UUID

from app.entries.domain.errors import CursorInvalidError
from app.entries.domain.ports import Position


def encode_cursor(position: Position) -> str:
    raw = f"{position.date.isoformat()}|{position.id}".encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def decode_cursor(cursor: str) -> Position:
    try:
        raw = base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4)).decode()
        day, ident = raw.split("|")
        return Position(dt.date.fromisoformat(day), UUID(ident))
    except (binascii.Error, UnicodeDecodeError, ValueError):
        raise CursorInvalidError from None
