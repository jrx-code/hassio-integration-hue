"""Storage helper for Hue Dynamic Scenes."""

from __future__ import annotations

import uuid
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import STORAGE_KEY, STORAGE_VERSION, SPEED_DEFAULT, PALETTE_VIBRANT


class DynamicScenesStore:
    """Manage persisted scene data."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._scenes: dict[str, dict[str, Any]] = {}

    async def async_load(self) -> None:
        """Load data from disk."""
        data = await self._store.async_load()
        if data and "scenes" in data:
            self._scenes = data["scenes"]

    async def _async_save(self) -> None:
        await self._store.async_save({"scenes": self._scenes})

    @property
    def scenes(self) -> dict[str, dict[str, Any]]:
        return self._scenes

    def get_scene(self, scene_id: str) -> dict[str, Any] | None:
        return self._scenes.get(scene_id)

    async def async_add_scene(
        self,
        name: str,
        area_id: str,
        palettes: dict[str, list[list[int]]],
        active_palette: str = PALETTE_VIBRANT,
        speed: float = SPEED_DEFAULT,
        image_thumbnail: str = "",
    ) -> str:
        """Add a new scene and return its ID."""
        scene_id = uuid.uuid4().hex[:8]
        self._scenes[scene_id] = {
            "name": name,
            "area_id": area_id,
            "palettes": palettes,
            "active_palette": active_palette,
            "speed": speed,
            "image_thumbnail": image_thumbnail,
        }
        await self._async_save()
        return scene_id

    _ALLOWED_UPDATE_FIELDS = {"active_palette", "speed", "palettes", "name", "area_id", "image_thumbnail"}

    async def async_update_scene(self, scene_id: str, **kwargs: Any) -> None:
        """Update fields of an existing scene."""
        if scene_id not in self._scenes:
            return
        filtered = {k: v for k, v in kwargs.items() if k in self._ALLOWED_UPDATE_FIELDS}
        if not filtered:
            return
        self._scenes[scene_id].update(filtered)
        await self._async_save()

    async def async_delete_scene(self, scene_id: str) -> None:
        """Delete a scene."""
        self._scenes.pop(scene_id, None)
        await self._async_save()
