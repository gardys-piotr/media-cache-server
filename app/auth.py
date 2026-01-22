import logging
from dataclasses import dataclass
from datetime import datetime, timedelta

import httpx

from app.core.settings import settings

logger = logging.getLogger(__name__)


@dataclass
class AuthToken:
    access_token: str
    refresh_token: str
    expires_at: datetime


_current_token: AuthToken | None = None


async def get_valid_token() -> AuthToken:
    global _current_token

    if _current_token is None or is_expired(_current_token):
        logger.info("Token expired or missing, refreshing")
        _current_token = await login_or_refresh(_current_token)

    return _current_token


def is_expired(token: AuthToken) -> bool:
    return datetime.now() >= token.expires_at


async def login_or_refresh(token: AuthToken | None) -> AuthToken:
    async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
        if token and token.refresh_token:
            resp = await client.post(
                f"{settings.API_BASE_URL}/api/v1/refresh",
                json={"refresh_token": token.refresh_token},
            )
        else:
            resp = await client.post(
                f"{settings.API_BASE_URL}/api/v1/login",
                json={
                    "username": settings.API_USERNAME,
                    "password": settings.API_PASSWORD,
                },
            )

        resp.raise_for_status()
        data = resp.json()

        return AuthToken(
            access_token=data["access_token"],
            refresh_token=data["refresh_token"],
            expires_at=datetime.now() + timedelta(seconds=data["expires_in"] - 30),
        )
