from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import HolyArrsAuthError, HolyArrsClient, HolyArrsError
from .const import CONF_API_KEY, CONF_URL, DOMAIN


class HolyArrsConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            url = user_input[CONF_URL].rstrip("/")
            await self.async_set_unique_id(url)
            self._abort_if_unique_id_configured()
            try:
                await HolyArrsClient(
                    async_get_clientsession(self.hass), url, user_input[CONF_API_KEY]
                ).health()
            except HolyArrsAuthError:
                errors["base"] = "invalid_auth"
            except HolyArrsError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title="HolyArrs", data={CONF_URL: url, CONF_API_KEY: user_input[CONF_API_KEY]}
                )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_URL): str, vol.Required(CONF_API_KEY): str}),
            errors=errors,
        )
