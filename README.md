# Hue Dynamic Scenes — Home Assistant Custom Integration

Recreates the Philips Hue "Dynamic Scene" feature as a Home Assistant custom integration. Upload an image, extract color palettes, and animate your Hue lights in a wave pattern.

## Features

- Upload any image to extract 5 color palette variants (vibrant, muted, warm, cool, pastel)
- Create dynamic scenes tied to rooms/zones from your existing Hue integration
- Wave animation smoothly cycles colors across all lights in the room
- Live control: adjust speed and switch palettes without restarting the animation
- Per-scene entities: switch (on/off), number (speed), select (palette)

## Installation

### HACS (recommended)

1. Add this repository as a custom repository in HACS.
2. Install "Hue Dynamic Scenes".
3. Restart Home Assistant.

### Manual

1. Copy `custom_components/hue_dynamic_scenes/` to your Home Assistant `custom_components/` directory.
2. Restart Home Assistant.

## Setup

1. Go to **Settings > Devices & Services > Add Integration** and search for "Hue Dynamic Scenes".
2. Confirm the setup (single step).
3. Click **Configure** on the integration to add scenes.

## Creating a Scene

1. **Configure** → "Add new scene"
2. Enter a scene name and select a room/zone
3. Upload a `.jpg` or `.png` image
4. Choose a palette variant and animation speed
5. Turn on the scene switch to start the animation

## Entities

Each scene creates three entities:

| Entity | Type | Description |
|--------|------|-------------|
| `switch.hue_ds_<name>` | Switch | Start/stop animation |
| `number.hue_ds_<name>_speed` | Number | Animation speed (1–30 seconds) |
| `select.hue_ds_<name>_palette` | Select | Active palette variant |

## Requirements

- Home Assistant with the official Hue integration configured (lights must be assigned to areas)
- `colorthief` Python package (installed automatically)

## License

MIT
