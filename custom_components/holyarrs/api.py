"""Minimal async client for the HolyArrs REST API (/api/v1)."""
from __future__ import annotations

from typing import Any

import aiohttp


class HolyArrsError(Exception):
    """Cannot reach HolyArrs."""


class HolyArrsAuthError(HolyArrsError):
    """API key rejected."""


class HolyArrsClient:
    def __init__(self, session: aiohttp.ClientSession, url: str, api_key: str) -> None:
        self._session = session
        self._url = url.rstrip("/")
        self._headers = {"X-Api-Key": api_key}

    async def _get(self, path: str) -> Any:
        try:
            async with self._session.get(
                f"{self._url}/api/v1/{path}",
                headers=self._headers,
                timeout=aiohttp.ClientTimeout(total=20),
            ) as resp:
                if resp.status in (401, 403):
                    raise HolyArrsAuthError("Invalid API key")
                resp.raise_for_status()
                return await resp.json()
        except HolyArrsError:
            raise
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise HolyArrsError(str(err)) from err

    async def health(self) -> dict[str, Any]:
        return await self._get("health")

    async def titles(self) -> list[dict[str, Any]]:
        return (await self._get("titles")).get("titles", [])

    async def downloads(self) -> list[dict[str, Any]]:
        return (await self._get("downloads")).get("downloads", [])

    async def calendar(self) -> list[dict[str, Any]]:
        return (await self._get("calendar")).get("dates", [])
