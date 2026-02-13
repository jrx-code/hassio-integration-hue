# Hue Bridge Pro - Home Assistant Custom Component

Custom integration for Home Assistant that connects to a Philips Hue Bridge Pro.

> **Note:** This is currently a mock implementation with 3 simulated lights. Real API communication will be added later.

## Installation

1. Copy `custom_components/hue_bridge_pro/` to your Home Assistant `custom_components/` directory.
2. Restart Home Assistant.
3. Go to **Settings > Devices & Services > Add Integration** and search for "Hue Bridge Pro".
4. Enter the IP address of your bridge (mock: any value is accepted).

## Mock Lights

The integration creates 3 simulated lights:

- **Living Room** - full color support (HS + color temperature)
- **Bedroom** - full color support (HS + color temperature)
- **Kitchen** - full color support (HS + color temperature)

## License

MIT
