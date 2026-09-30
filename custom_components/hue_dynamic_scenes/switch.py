"""Switch entity for Hue Dynamic Scenes — toggles animation on/off."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .animation import WaveAnimator
from .const import DATA_ANIMATORS, DATA_STORE, DOMAIN

_LOGGER = logging.getLogger(__name__)


def _get_area_light_entities(hass: HomeAssistant, area_id: str) -> list[str]:
    """Get light entity IDs for an area, checking both entity and device areas."""
    from homeassistant.helpers import (
        device_registry as dr,
        entity_registry as er,
    )

    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)

    entities: list[str] = []
    for entry in ent_reg.entities.values():
        if entry.domain != "light":
            continue
        # Direct area assignment on entity
        if entry.area_id == area_id:
            entities.append(entry.entity_id)
            continue
        # Inherit area from device
        if entry.device_id:
            device = dev_reg.async_get(entry.device_id)
            if device and device.area_id == area_id:
                entities.append(entry.entity_id)
    return entities


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up switch entities for each scene."""
    store = hass.data[DOMAIN][DATA_STORE]
    entities = [
        DynamicSceneSwitch(hass, scene_id, scene_data)
        for scene_id, scene_data in store.scenes.items()
    ]
    async_add_entities(entities)


class DynamicSceneSwitch(SwitchEntity):
    """Switch to start/stop a dynamic scene animation."""

    _attr_has_entity_name = True

    def __init__(
        self,
        hass: HomeAssistant,
        scene_id: str,
        scene_data: dict[str, Any],
    ) -> None:
        self._hass_ref = hass
        self._scene_id = scene_id
        self._scene_data = scene_data
        self._attr_unique_id = f"hue_ds_{scene_id}_switch"
        self._attr_name = scene_data["name"]
        self._attr_is_on = False

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._scene_id)},
            name=f"Hue DS: {self._scene_data['name']}",
            manufacturer="Hue Dynamic Scenes",
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Start the wave animation."""
        store = self._hass_ref.data[DOMAIN][DATA_STORE]
        scene = store.get_scene(self._scene_id)
        if scene is None:
            return

        light_ids = _get_area_light_entities(
            self._hass_ref, scene["area_id"]
        )
        if not light_ids:
            _LOGGER.warning(
                "No lights found in area %s for scene %s",
                scene["area_id"],
                scene["name"],
            )
            return

        palette_name = scene["active_palette"]
        palette_colors = scene["palettes"].get(palette_name, [])

        animator = WaveAnimator(
            hass=self._hass_ref,
            scene_id=self._scene_id,
            light_entity_ids=light_ids,
            palette_colors=palette_colors,
            speed=scene["speed"],
        )

        animators = self._hass_ref.data[DOMAIN][DATA_ANIMATORS]
        # Stop existing if any
        old = animators.get(self._scene_id)
        if old is not None:
            await old.stop()

        animators[self._scene_id] = animator
        animator.start()

        self._attr_is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Stop the wave animation."""
        animators = self._hass_ref.data[DOMAIN][DATA_ANIMATORS]
        animator = animators.pop(self._scene_id, None)
        if animator is not None:
            await animator.stop()

        self._attr_is_on = False
        self.async_write_ha_state()
