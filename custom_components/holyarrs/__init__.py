"""HolyArrs integration (movies + shows manager replacing Sonarr/Radarr)."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import HolyArrsAuthError, HolyArrsClient, HolyArrsError
from .const import CONF_API_KEY, CONF_URL, DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)
PLATFORMS = ["sensor", "binary_sensor"]


class HolyArrsCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, client: HolyArrsClient) -> None:
        super().__init__(hass, _LOGGER, name=DOMAIN, config_entry=entry, update_interval=SCAN_INTERVAL)
        self.client = client
        self.base_url = entry.data[CONF_URL].rstrip("/")

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return {
                "health": await self.client.health(),
                "titles": await self.client.titles(),
                "downloads": await self.client.downloads(),
                "calendar": await self.client.calendar(),
            }
        except HolyArrsAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except HolyArrsError as err:
            raise UpdateFailed(str(err)) from err


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    client = HolyArrsClient(async_get_clientsession(hass), entry.data[CONF_URL], entry.data[CONF_API_KEY])
    coordinator = HolyArrsCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
