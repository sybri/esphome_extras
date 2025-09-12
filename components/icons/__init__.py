import functools

import json
from esphome import core
from esphome.components import display, image, font
from esphome.components.font import validate_truetype_file
import esphome.config_validation as cv
import esphome.codegen as cg
import esphome.cpp_generator as ccpg
from esphome.const import CONF_ID, CONF_SIZE, CONF_RAW_DATA_ID, CONF_NAME, CONF_FONT
from esphome.core import CORE, HexInt

DEPENDENCIES = ["display"]
AUTO_LOAD = ["image"]
MULTI_CONF = True


def validate_icons(value):
    if isinstance(value, list):
        value = cv.Schema([cv.string])(value)
    value = cv.Schema([cv.string])(list(value))
    return value


CONF_FONT_FILE = "font_file"
CONF_METADATA_FILE = "metadata_file"
CONF_ICONS = "icons"
CONF_FONT_ID = "font_id"
CONF_PREFIX = "prefix"
CONF_IMAGE = "image"
CONF_GLYPH = "glyph"

icon_provider_ns = cg.esphome_ns.namespace("icon_provider")
IconProvider = icon_provider_ns.class_(
    "IconProvider", cg.Component
)
Icon = icon_provider_ns.struct(
    "Icon"
)

IMAGE_ICON_SCHEMA = cv.Schema(
    {
        cv.Required(CONF_NAME): cv.string_strict,
        cv.Required(CONF_IMAGE): cv.use_id(image.Image),
    }
)

FONT_ICON_SCHEMA = cv.Schema(
    {
        cv.Required(CONF_NAME): cv.string_strict,
        cv.Required(CONF_FONT): cv.use_id(font.Font),
        cv.Required(CONF_GLYPH): cv.string_strict,
    }
)

ICON_PROVIDER_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(IconProvider),
        cv.Required(CONF_ICONS): cv.ensure_list(IMAGE_ICON_SCHEMA),
    }
)
CONFIG_SCHEMA = ICON_PROVIDER_SCHEMA


async def to_code(config):

    lut_initializer = []

    for icon in config[CONF_ICONS]:

        img = await cg.get_variable(icon[CONF_IMAGE])

        lut_initializer.append(
            cg.StructInitializer(
                Icon,
                ("name", icon[CONF_NAME]),
                ("image", img),
            )
        )

    var = cg.new_Pvariable(config[CONF_ID], lut_initializer)

    await cg.register_component(var, config)
    cg.add_define("USE_ICON_PROVIDER")
