"""Wave animation engine for Hue Dynamic Scenes."""

from __future__ import annotations

import asyncio
import logging

from homeassistant.core import HomeAssistant

from .palette import rgb_to_hs

_LOGGER = logging.getLogger(__name__)

DEFAULT_BRIGHTNESS = 255


class WaveAnimator:
    """Animate lights in a wave pattern across a color palette."""

    def __init__(
        self,
        hass: HomeAssistant,
        scene_id: str,
        light_entity_ids: list[str],
        palette_colors: list[list[int]],
        speed: float,
    ) -> None:
        self._hass = hass
        self._scene_id = scene_id
        self._lights = light_entity_ids
        self._palette = palette_colors
        self._speed = speed
        self._offset = 0
        self._task: asyncio.Task | None = None
        self._running = False
        self._pending_calls: list[asyncio.Task] = []

    @property
    def is_running(self) -> bool:
        return self._running

    def update_palette(self, palette_colors: list[list[int]]) -> None:
        """Update palette colors while running."""
        self._palette = palette_colors

    def update_speed(self, speed: float) -> None:
        """Update animation speed while running."""
        self._speed = speed

    def start(self) -> None:
        """Start the animation loop."""
        if self._running:
            return
        self._running = True
        self._offset = 0
        self._task = self._hass.async_create_task(self._run())

    async def stop(self) -> None:
        """Stop the animation loop."""
        self._running = False
        if self._task is not None:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None
        # Cancel any outstanding service calls
        for call_task in self._pending_calls:
            if not call_task.done():
                call_task.cancel()
        self._pending_calls.clear()

    def _cleanup_pending(self) -> None:
        """Remove completed tasks from the pending list."""
        self._pending_calls = [t for t in self._pending_calls if not t.done()]

    async def _run(self) -> None:
        """Main animation loop."""
        try:
            while self._running:
                if not self._palette or not self._lights:
                    await asyncio.sleep(1)
                    continue

                # Wait for previous round to finish before sending new commands
                self._cleanup_pending()

                palette_len = len(self._palette)
                transition = self._speed * 0.8

                for i, entity_id in enumerate(self._lights):
                    color_index = (self._offset + i) % palette_len
                    rgb = self._palette[color_index]
                    hs = rgb_to_hs(rgb[0], rgb[1], rgb[2])

                    task = self._hass.async_create_task(
                        self._hass.services.async_call(
                            "light",
                            "turn_on",
                            {
                                "entity_id": entity_id,
                                "hs_color": list(hs),
                                "brightness": DEFAULT_BRIGHTNESS,
                                "transition": transition,
                            },
                            blocking=False,
                        )
                    )
                    self._pending_calls.append(task)

                self._offset += 1
                await asyncio.sleep(self._speed)

        except asyncio.CancelledError:
            raise
        except Exception:
            _LOGGER.exception(
                "Error in wave animation for scene %s", self._scene_id
            )
            self._running = False
