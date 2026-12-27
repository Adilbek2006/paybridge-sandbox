# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""Authentication (FR-01, FR-02). Owner: Adilbek."""
import hmac
import os

import psycopg
from fastapi import Depends, Header, HTTPException

from ..db import get_conn
from ..services.merchants import find_by_key


def _bearer(authorization: str | None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid API key")
    return authorization[7:]


def current_merchant(authorization: str | None = Header(default=None),
                     conn: psycopg.Connection = Depends(get_conn)) -> str:
    merchant = find_by_key(conn, _bearer(authorization))
    if merchant is None:
        raise HTTPException(status_code=401, detail="Missing or invalid API key")
    return merchant


def require_admin(authorization: str | None = Header(default=None)) -> None:
    expected = os.getenv("PAYBRIDGE_ADMIN_TOKEN", "")
    if not expected or not hmac.compare_digest(_bearer(authorization).encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="Missing or invalid admin token")
