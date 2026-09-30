"""Palette extraction from images for Hue Dynamic Scenes."""

from __future__ import annotations

import colorsys
import io
from typing import Any

from colorthief import ColorThief

from .const import NUM_COLORS, PALETTE_NAMES


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _rgb_to_hsv(r: int, g: int, b: int) -> tuple[float, float, float]:
    return colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)


def _hsv_to_rgb(h: float, s: float, v: float) -> list[int]:
    r, g, b = colorsys.hsv_to_rgb(_clamp(h % 1.0), _clamp(s), _clamp(v))
    return [int(r * 255), int(g * 255), int(b * 255)]


def rgb_to_hs(r: int, g: int, b: int) -> tuple[float, float]:
    """Convert RGB to Home Assistant hs_color (hue 0-360, saturation 0-100)."""
    h, s, _ = _rgb_to_hsv(r, g, b)
    return (round(h * 360, 2), round(s * 100, 2))


def _make_variant(
    colors: list[tuple[int, int, int]],
    hue_shift: float = 0.0,
    sat_mult: float = 1.0,
    val_mult: float = 1.0,
) -> list[list[int]]:
    result = []
    for r, g, b in colors:
        h, s, v = _rgb_to_hsv(r, g, b)
        h = (h + hue_shift / 360.0) % 1.0
        s = _clamp(s * sat_mult)
        v = _clamp(v * val_mult)
        result.append(_hsv_to_rgb(h, s, v))
    return result


def extract_palettes(image_bytes: bytes) -> dict[str, list[list[int]]]:
    """Extract 5 palette variants from image bytes.

    Returns dict mapping palette name to list of RGB triplets.
    """
    ct = ColorThief(io.BytesIO(image_bytes))
    # Get 8 dominant colors, take first NUM_COLORS
    try:
        raw_colors = ct.get_palette(color_count=8, quality=5)
    except (ValueError, IndexError, TypeError):
        # Fallback: single dominant color repeated (e.g. single-color images)
        dominant = ct.get_color(quality=5)
        raw_colors = [dominant] * NUM_COLORS

    colors = list(raw_colors[:NUM_COLORS])
    # Pad if fewer colors returned
    while len(colors) < NUM_COLORS:
        colors.append(colors[-1])

    return {
        "vibrant": _make_variant(colors, sat_mult=1.4),
        "muted": _make_variant(colors, sat_mult=0.6),
        "warm": _make_variant(colors, hue_shift=-18, sat_mult=1.2),
        "cool": _make_variant(colors, hue_shift=54, sat_mult=1.1),
        "pastel": _make_variant(colors, sat_mult=0.4, val_mult=1.3),
    }
