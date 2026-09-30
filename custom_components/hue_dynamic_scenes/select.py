"""Select entity for Hue Dynamic Scenes — palette picker."""

from __future__ import annotations

from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DATA_ANIMATORS, DATA_IMAGE_ENTITIES, DATA_STORE, DOMAIN, PALETTE_NAMES, PALETTE_VIBRANT


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up select entities for each scene."""
    store = hass.data[DOMAIN][DATA_STORE]
    entities = [
        DynamicScenePaletteSelect(hass, scene_id, scene_data)
        for scene_id, scene_data in store.scenes.items()
    ]
    async_add_entities(entities)


class DynamicScenePaletteSelect(SelectEntity):
    """Select entity for choosing the active palette variant."""

    _attr_has_entity_name = True
    _attr_options = PALETTE_NAMES

    def __init__(
        self,
        hass: HomeAssistant,
        scene_id: str,
        scene_data: dict[str, Any],
    ) -> None:
        self._hass_ref = hass
        self._scene_id = scene_id
        self._scene_data = scene_data
        self._attr_unique_id = f"hue_ds_{scene_id}_palette"
        self._attr_name = f"{scene_data['name']} Palette"
        self._attr_current_option = scene_data.get(
            "active_palette", PALETTE_VIBRANT
        )

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._scene_id)},
            name=f"Hue DS: {self._scene_data['name']}",
            manufacturer="Hue Dynamic Scenes",
        )

    async def async_select_option(self, option: str) -> None:
        """Change the active palette."""
        self._attr_current_option = option

        # Persist to store
        store = self._hass_ref.data[DOMAIN][DATA_STORE]
        await store.async_update_scene(
            self._scene_id, active_palette=option
        )

        # Update running animator
        animators = self._hass_ref.data[DOMAIN][DATA_ANIMATORS]
        animator = animators.get(self._scene_id)
        if animator is not None and animator.is_running:
            scene = store.get_scene(self._scene_id)
            if scene:
                palette_colors = scene["palettes"].get(option, [])
                animator.update_palette(palette_colors)

        # Refresh palette image entity
        image_entities = self._hass_ref.data[DOMAIN].get(
            DATA_IMAGE_ENTITIES, {}
        )
        image_entity = image_entities.get(self._scene_id)
        if image_entity is not None:
            image_entity.refresh()

        self.async_write_ha_state()
