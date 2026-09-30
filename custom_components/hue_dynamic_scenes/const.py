"""Constants for Hue Dynamic Scenes."""

DOMAIN = "hue_dynamic_scenes"

STORAGE_KEY = "hue_dynamic_scenes"
STORAGE_VERSION = 1

CONF_SCENE_NAME = "scene_name"
CONF_AREA_ID = "area_id"
CONF_IMAGE = "image"
CONF_PALETTE = "palette"
CONF_SPEED = "speed"
CONF_SCENE_ID = "scene_id"

PALETTE_VIBRANT = "vibrant"
PALETTE_MUTED = "muted"
PALETTE_WARM = "warm"
PALETTE_COOL = "cool"
PALETTE_PASTEL = "pastel"

PALETTE_NAMES = [
    PALETTE_VIBRANT,
    PALETTE_MUTED,
    PALETTE_WARM,
    PALETTE_COOL,
    PALETTE_PASTEL,
]

SPEED_MIN = 1.0
SPEED_MAX = 30.0
SPEED_STEP = 0.5
SPEED_DEFAULT = 5.0

NUM_COLORS = 6
THUMBNAIL_MAX_SIZE = 360

DATA_STORE = "store"
DATA_ANIMATORS = "animators"
DATA_IMAGE_ENTITIES = "image_entities"

PLATFORMS = ["switch", "number", "select", "image"]
