"""Number entity for Hue Dynamic Scenes — controls animation speed."""

from __future__ import annotations

from typing import Any

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DATA_ANIMATORS,
    DATA_STORE,
    DOMAIN,
    SPEED_DEFAULT,
    SPEED_MAX,
    SPEED_MIN,
    SPEED_STEP,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up number entities for each scene."""
    store = hass.data[DOMAIN][DATA_STORE]
    entities = [
        DynamicSceneSpeed(hass, scene_id, scene_data)
        for scene_id, scene_data in store.scenes.items()
    ]
    async_add_entities(entities)


class DynamicSceneSpeed(NumberEntity):
    """Number entity to control animation speed (seconds per step)."""

    _attr_has_entity_name = True
    _attr_native_min_value = SPEED_MIN
    _attr_native_max_value = SPEED_MAX
    _attr_native_step = SPEED_STEP
    _attr_mode = NumberMode.SLIDER
    _attr_native_unit_of_measurement = "s"

    def __init__(
        self,
        hass: HomeAssistant,
        scene_id: str,
        scene_data: dict[str, Any],
    ) -> None:
        self._hass_ref = hass
        self._scene_id = scene_id
        self._scene_data = scene_data
        self._attr_unique_id = f"hue_ds_{scene_id}_speed"
        self._attr_name = f"{scene_data['name']} Speed"
        self._attr_native_value = scene_data.get("speed", SPEED_DEFAULT)

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._scene_id)},
            name=f"Hue DS: {self._scene_data['name']}",
            manufacturer="Hue Dynamic Scenes",
        )

    async def async_set_native_value(self, value: float) -> None:
        """Update speed value."""
        self._attr_native_value = value

        # Persist to store
        store = self._hass_ref.data[DOMAIN][DATA_STORE]
        await store.async_update_scene(self._scene_id, speed=value)

        # Update running animator
        animators = self._hass_ref.data[DOMAIN][DATA_ANIMATORS]
        animator = animators.get(self._scene_id)
        if animator is not None and animator.is_running:
            animator.update_speed(value)

        self.async_write_ha_state()
