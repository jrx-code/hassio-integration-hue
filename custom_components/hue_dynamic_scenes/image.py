"""Image entity for Hue Dynamic Scenes — palette swatch & source preview."""

from __future__ import annotations

import base64
import io
import logging
from typing import Any

from PIL import Image as PILImage, ImageDraw

from homeassistant.components.image import ImageEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import DATA_IMAGE_ENTITIES, DATA_STORE, DOMAIN, PALETTE_VIBRANT

_LOGGER = logging.getLogger(__name__)

SWATCH_WIDTH = 360  # 6 colors × 60px each
SWATCH_HEIGHT = 60


def _generate_swatch(colors: list[list[int]]) -> bytes:
    """Generate a PNG swatch image from a list of RGB colors."""
    num = len(colors) if colors else 1
    block_w = SWATCH_WIDTH // num
    img = PILImage.new("RGB", (SWATCH_WIDTH, SWATCH_HEIGHT), (0, 0, 0))
    draw = ImageDraw.Draw(img)
    for i, rgb in enumerate(colors):
        x0 = i * block_w
        x1 = (i + 1) * block_w if i < num - 1 else SWATCH_WIDTH
        draw.rectangle([x0, 0, x1, SWATCH_HEIGHT], fill=tuple(rgb))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up image entities for each scene."""
    store = hass.data[DOMAIN][DATA_STORE]
    image_entities: dict[str, DynamicScenePaletteImage] = {}
    entities: list[ImageEntity] = []
    for scene_id, scene_data in store.scenes.items():
        palette_entity = DynamicScenePaletteImage(hass, scene_id, scene_data)
        entities.append(palette_entity)
        image_entities[scene_id] = palette_entity

        source_entity = DynamicSceneSourceImage(hass, scene_id, scene_data)
        entities.append(source_entity)

    hass.data[DOMAIN][DATA_IMAGE_ENTITIES] = image_entities
    async_add_entities(entities)


class DynamicScenePaletteImage(ImageEntity):
    """Image entity showing the active palette as colored swatches."""

    _attr_has_entity_name = True
    _attr_content_type = "image/png"

    def __init__(
        self,
        hass: HomeAssistant,
        scene_id: str,
        scene_data: dict[str, Any],
    ) -> None:
        super().__init__(hass)
        self._hass_ref = hass
        self._scene_id = scene_id
        self._scene_data = scene_data
        self._attr_unique_id = f"hue_ds_{scene_id}_palette_image"
        self._attr_name = f"{scene_data['name']} Palette"
        self._attr_image_last_updated = dt_util.utcnow()

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._scene_id)},
            name=f"Hue DS: {self._scene_data['name']}",
            manufacturer="Hue Dynamic Scenes",
        )

    async def async_image(self) -> bytes | None:
        """Return the current palette swatch PNG."""
        store = self._hass_ref.data[DOMAIN][DATA_STORE]
        scene = store.get_scene(self._scene_id)
        if scene is None:
            return None
        palette_name = scene.get("active_palette", PALETTE_VIBRANT)
        colors = scene.get("palettes", {}).get(palette_name, [])
        if not colors:
            return None
        return await self._hass_ref.async_add_executor_job(
            _generate_swatch, colors
        )

    def refresh(self) -> None:
        """Mark image as updated so HA refetches it."""
        self._attr_image_last_updated = dt_util.utcnow()
        self.async_write_ha_state()


class DynamicSceneSourceImage(ImageEntity):
    """Image entity showing the original source image thumbnail."""

    _attr_has_entity_name = True
    _attr_content_type = "image/jpeg"

    def __init__(
        self,
        hass: HomeAssistant,
        scene_id: str,
        scene_data: dict[str, Any],
    ) -> None:
        super().__init__(hass)
        self._hass_ref = hass
        self._scene_id = scene_id
        self._scene_data = scene_data
        self._attr_unique_id = f"hue_ds_{scene_id}_source_image"
        self._attr_name = f"{scene_data['name']} Source"
        self._attr_image_last_updated = dt_util.utcnow()

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._scene_id)},
            name=f"Hue DS: {self._scene_data['name']}",
            manufacturer="Hue Dynamic Scenes",
        )

    async def async_image(self) -> bytes | None:
        """Return the source image thumbnail JPEG."""
        store = self._hass_ref.data[DOMAIN][DATA_STORE]
        scene = store.get_scene(self._scene_id)
        if scene is None:
            return None
        thumbnail_b64 = scene.get("image_thumbnail", "")
        if not thumbnail_b64:
            return None
        return base64.b64decode(thumbnail_b64)
