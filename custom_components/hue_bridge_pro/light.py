"""Light platform for Hue Bridge Pro integration."""

from typing import Any

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_COLOR_TEMP_KELVIN,
    ATTR_HS_COLOR,
    ColorMode,
    LightEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, MOCK_LIGHTS


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Hue Bridge Pro lights from a config entry."""
    lights = []
    for light_def in MOCK_LIGHTS:
        state = {
            "is_on": True,
            "brightness": light_def["brightness"],
            "hs_color": light_def["hs_color"],
            "color_temp_kelvin": light_def["color_temp_kelvin"],
            "color_mode": ColorMode.HS,
        }
        hass.data[DOMAIN][entry.entry_id][light_def["id"]] = state
        lights.append(
            HueBridgeProLight(
                entry_id=entry.entry_id,
                light_id=light_def["id"],
                light_name=light_def["name"],
                hass_data=hass.data[DOMAIN],
            )
        )
    async_add_entities(lights)


class HueBridgeProLight(LightEntity):
    """Representation of a mock Hue light."""

    _attr_has_entity_name = True
    _attr_supported_color_modes = {ColorMode.HS, ColorMode.COLOR_TEMP}
    _attr_min_color_temp_kelvin = 2000
    _attr_max_color_temp_kelvin = 6500

    def __init__(
        self,
        entry_id: str,
        light_id: str,
        light_name: str,
        hass_data: dict,
    ) -> None:
        """Initialize the light."""
        self._entry_id = entry_id
        self._light_id = light_id
        self._hass_data = hass_data
        self._attr_unique_id = f"{entry_id}_{light_id}"
        self._attr_name = light_name

    @property
    def _state(self) -> dict:
        return self._hass_data[self._entry_id][self._light_id]

    @property
    def is_on(self) -> bool:
        """Return true if light is on."""
        return self._state["is_on"]

    @property
    def brightness(self) -> int | None:
        """Return the brightness of this light."""
        return self._state["brightness"]

    @property
    def hs_color(self) -> tuple[float, float] | None:
        """Return the hue and saturation color value."""
        if self._state["color_mode"] == ColorMode.HS:
            return self._state["hs_color"]
        return None

    @property
    def color_temp_kelvin(self) -> int | None:
        """Return the color temperature in Kelvin."""
        if self._state["color_mode"] == ColorMode.COLOR_TEMP:
            return self._state["color_temp_kelvin"]
        return None

    @property
    def color_mode(self) -> ColorMode:
        """Return the color mode of the light."""
        return self._state["color_mode"]

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on the light."""
        self._state["is_on"] = True

        if ATTR_BRIGHTNESS in kwargs:
            self._state["brightness"] = kwargs[ATTR_BRIGHTNESS]

        if ATTR_HS_COLOR in kwargs:
            self._state["hs_color"] = kwargs[ATTR_HS_COLOR]
            self._state["color_mode"] = ColorMode.HS

        if ATTR_COLOR_TEMP_KELVIN in kwargs:
            self._state["color_temp_kelvin"] = kwargs[ATTR_COLOR_TEMP_KELVIN]
            self._state["color_mode"] = ColorMode.COLOR_TEMP

        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off the light."""
        self._state["is_on"] = False
        self.async_write_ha_state()
