"""Config flow for Hue Bridge Pro integration."""

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import CONF_BRIDGE_IP, DOMAIN

DATA_SCHEMA = vol.Schema({vol.Required(CONF_BRIDGE_IP): str})


class HueBridgeProConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Hue Bridge Pro."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        if user_input is not None:
            bridge_ip = user_input[CONF_BRIDGE_IP]
            await self.async_set_unique_id(bridge_ip)
            self._abort_if_unique_id_configured()

            return self.async_create_entry(
                title=f"Hue Bridge ({bridge_ip})",
                data=user_input,
            )

        return self.async_show_form(step_id="user", data_schema=DATA_SCHEMA)
