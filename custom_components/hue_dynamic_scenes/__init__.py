"""Hue Dynamic Scenes — dynamic color animation for Philips Hue lights."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DATA_ANIMATORS, DATA_STORE, DOMAIN, PLATFORMS
from .store import DynamicScenesStore

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Hue Dynamic Scenes from a config entry."""
    store = DynamicScenesStore(hass)
    await store.async_load()

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][DATA_STORE] = store
    hass.data[DOMAIN][DATA_ANIMATORS] = {}

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    # Stop all running animators
    animators = hass.data[DOMAIN].get(DATA_ANIMATORS, {})
    for animator in animators.values():
        if animator is not None:
            await animator.stop()

    unload_ok = await hass.config_entries.async_unload_platforms(
        entry, PLATFORMS
    )

    if unload_ok:
        hass.data.pop(DOMAIN, None)

    return unload_ok
