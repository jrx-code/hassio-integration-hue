"""Config and options flow for Hue Dynamic Scenes."""

from __future__ import annotations

import base64
import io
import logging
from typing import Any

from PIL import Image as PILImage

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.core import callback
from homeassistant.helpers import area_registry as ar, entity_registry as er
from homeassistant.helpers.selector import (
    AreaSelector,
    AreaSelectorConfig,
    FileSelector,
    FileSelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from .const import (
    CONF_AREA_ID,
    CONF_IMAGE,
    CONF_PALETTE,
    CONF_SCENE_ID,
    CONF_SCENE_NAME,
    CONF_SPEED,
    DATA_ANIMATORS,
    DATA_STORE,
    DOMAIN,
    PALETTE_NAMES,
    PALETTE_VIBRANT,
    SPEED_DEFAULT,
    SPEED_MAX,
    SPEED_MIN,
    SPEED_STEP,
    THUMBNAIL_MAX_SIZE,
)
from .palette import extract_palettes

_LOGGER = logging.getLogger(__name__)


def _make_thumbnail(image_bytes: bytes) -> str:
    """Resize image to thumbnail and return base64-encoded JPEG."""
    img = PILImage.open(io.BytesIO(image_bytes))
    img.thumbnail((THUMBNAIL_MAX_SIZE, THUMBNAIL_MAX_SIZE))
    img = img.convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=80)
    return base64.b64encode(buf.getvalue()).decode("ascii")


class HueDynamicScenesConfigFlow(
    config_entries.ConfigFlow, domain=DOMAIN
):
    """Handle initial config flow — single confirmation step."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")

        if user_input is not None:
            return self.async_create_entry(
                title="Hue Dynamic Scenes", data={}
            )

        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> HueDynamicScenesOptionsFlow:
        return HueDynamicScenesOptionsFlow()


class HueDynamicScenesOptionsFlow(config_entries.OptionsFlow):
    """Options flow for managing scenes."""

    def __init__(self) -> None:
        self._scene_name: str | None = None
        self._area_id: str | None = None
        self._palettes: dict[str, list[list[int]]] | None = None
        self._image_thumbnail: str = ""
        self._edit_scene_id: str | None = None

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        return self.async_show_menu(
            step_id="init",
            menu_options=["add_scene_name", "edit_scene", "delete_scene"],
        )

    # ── Add scene: step 1 — name + area ──

    async def async_step_add_scene_name(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            self._scene_name = user_input[CONF_SCENE_NAME]
            self._area_id = user_input[CONF_AREA_ID]
            return await self.async_step_add_scene_image()

        return self.async_show_form(
            step_id="add_scene_name",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SCENE_NAME): TextSelector(),
                    vol.Required(CONF_AREA_ID): AreaSelector(
                        AreaSelectorConfig()
                    ),
                }
            ),
        )

    # ── Add scene: step 2 — image upload ──

    async def async_step_add_scene_image(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            file_id = user_input[CONF_IMAGE]
            try:
                uploaded = await self.hass.async_add_executor_job(
                    self._read_uploaded_file, file_id
                )
                self._palettes = await self.hass.async_add_executor_job(
                    extract_palettes, uploaded
                )
                self._image_thumbnail = await self.hass.async_add_executor_job(
                    _make_thumbnail, uploaded
                )
            except Exception:
                _LOGGER.exception("Failed to process uploaded image")
                return self.async_show_form(
                    step_id="add_scene_image",
                    data_schema=self._image_schema(),
                    errors={"base": "invalid_image"},
                )
            return await self.async_step_add_scene_palette()

        return self.async_show_form(
            step_id="add_scene_image",
            data_schema=self._image_schema(),
        )

    def _image_schema(self) -> vol.Schema:
        return vol.Schema(
            {
                vol.Required(CONF_IMAGE): FileSelector(
                    FileSelectorConfig(accept=".jpg,.jpeg,.png")
                ),
            }
        )

    def _read_uploaded_file(self, file_id: str) -> bytes:
        """Read an uploaded file via HA's file_upload component."""
        from homeassistant.components.file_upload import process_uploaded_file

        with process_uploaded_file(self.hass, file_id) as file_path:
            return file_path.read_bytes()

    # ── Add scene: step 3 — palette + speed ──

    async def async_step_add_scene_palette(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            store = self.hass.data[DOMAIN][DATA_STORE]
            scene_id = await store.async_add_scene(
                name=self._scene_name,
                area_id=self._area_id,
                palettes=self._palettes,
                active_palette=user_input[CONF_PALETTE],
                speed=user_input[CONF_SPEED],
                image_thumbnail=self._image_thumbnail,
            )
            # Trigger entity reload
            await self.hass.config_entries.async_reload(
                self.config_entry.entry_id
            )
            return self.async_abort(reason="scene_added")

        return self.async_show_form(
            step_id="add_scene_palette",
            data_schema=self._palette_speed_schema(),
        )

    def _palette_speed_schema(
        self,
        default_palette: str = PALETTE_VIBRANT,
        default_speed: float = SPEED_DEFAULT,
    ) -> vol.Schema:
        return vol.Schema(
            {
                vol.Required(
                    CONF_PALETTE, default=default_palette
                ): SelectSelector(
                    SelectSelectorConfig(
                        options=PALETTE_NAMES,
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Required(
                    CONF_SPEED, default=default_speed
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=SPEED_MIN,
                        max=SPEED_MAX,
                        step=SPEED_STEP,
                        mode=NumberSelectorMode.SLIDER,
                    )
                ),
            }
        )

    # ── Edit scene ──

    async def async_step_edit_scene(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        store = self.hass.data[DOMAIN][DATA_STORE]
        scenes = store.scenes
        if not scenes:
            return self.async_abort(reason="no_scenes")

        if user_input is not None:
            self._edit_scene_id = user_input[CONF_SCENE_ID]
            return await self.async_step_edit_scene_settings()

        options = [
            {"value": sid, "label": s["name"]}
            for sid, s in scenes.items()
        ]
        return self.async_show_form(
            step_id="edit_scene",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SCENE_ID): SelectSelector(
                        SelectSelectorConfig(
                            options=options,
                            mode=SelectSelectorMode.DROPDOWN,
                        )
                    ),
                }
            ),
        )

    async def async_step_edit_scene_settings(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        store = self.hass.data[DOMAIN][DATA_STORE]
        scene = store.get_scene(self._edit_scene_id)
        if scene is None:
            return self.async_abort(reason="no_scenes")

        if user_input is not None:
            await store.async_update_scene(
                self._edit_scene_id,
                active_palette=user_input[CONF_PALETTE],
                speed=user_input[CONF_SPEED],
            )
            await self.hass.config_entries.async_reload(
                self.config_entry.entry_id
            )
            return self.async_abort(reason="scene_updated")

        return self.async_show_form(
            step_id="edit_scene_settings",
            data_schema=self._palette_speed_schema(
                default_palette=scene["active_palette"],
                default_speed=scene["speed"],
            ),
        )

    # ── Delete scene ──

    async def async_step_delete_scene(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        store = self.hass.data[DOMAIN][DATA_STORE]
        scenes = store.scenes
        if not scenes:
            return self.async_abort(reason="no_scenes")

        if user_input is not None:
            self._edit_scene_id = user_input[CONF_SCENE_ID]
            scene = store.get_scene(self._edit_scene_id)
            self._scene_name = scene["name"] if scene else "Unknown"
            return await self.async_step_delete_confirm()

        options = [
            {"value": sid, "label": s["name"]}
            for sid, s in scenes.items()
        ]
        return self.async_show_form(
            step_id="delete_scene",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SCENE_ID): SelectSelector(
                        SelectSelectorConfig(
                            options=options,
                            mode=SelectSelectorMode.DROPDOWN,
                        )
                    ),
                }
            ),
        )

    async def async_step_delete_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            store = self.hass.data[DOMAIN][DATA_STORE]
            # Stop animator if running
            animators = self.hass.data[DOMAIN][DATA_ANIMATORS]
            animator = animators.pop(self._edit_scene_id, None)
            if animator is not None:
                await animator.stop()
            await store.async_delete_scene(self._edit_scene_id)
            await self.hass.config_entries.async_reload(
                self.config_entry.entry_id
            )
            return self.async_abort(reason="scene_deleted")

        return self.async_show_form(
            step_id="delete_confirm",
            data_schema=vol.Schema({}),
            description_placeholders={"scene_name": self._scene_name},
        )
