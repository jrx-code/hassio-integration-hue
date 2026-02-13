"""Constants for the Hue Bridge Pro integration."""

DOMAIN = "hue_bridge_pro"

CONF_BRIDGE_IP = "bridge_ip"

MOCK_LIGHTS = [
    {"id": "light_1", "name": "Living Room", "brightness": 255, "hs_color": (30.0, 50.0), "color_temp_kelvin": 4000},
    {"id": "light_2", "name": "Bedroom", "brightness": 180, "hs_color": (220.0, 60.0), "color_temp_kelvin": 3000},
    {"id": "light_3", "name": "Kitchen", "brightness": 200, "hs_color": (0.0, 0.0), "color_temp_kelvin": 5000},
]
