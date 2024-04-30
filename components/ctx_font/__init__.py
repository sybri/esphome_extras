import esphome.config_validation as cv
import esphome.codegen as cg
from esphome.components.font import CONF_GLYPHS, CONF_ITALIC, DEFAULT_GLYPHS, GFONTS_SCHEMA, LOCAL_SCHEMA, TYPE_GFONTS, TYPE_LOCAL, TYPE_WEB, WEB_FONT_SCHEMA, validate_file_shorthand, validate_weight_name, validate_glyphs
from esphome.const import CONF_FILE, CONF_ID, CONF_WEIGHT

MULTI_CONF = True

ctx_graphics_ns = cg.esphome_ns.namespace("ctx_graphics")
Font = ctx_graphics_ns.class_("Font", cg.Component)

TYPED_FILE_SCHEMA = cv.typed_schema({
        TYPE_LOCAL: LOCAL_SCHEMA,
        TYPE_GFONTS: GFONTS_SCHEMA,
        TYPE_WEB: WEB_FONT_SCHEMA,
})

def _file_schema(value):
    if isinstance(value, str):
        return validate_file_shorthand(value)
    return TYPED_FILE_SCHEMA(value)

FILE_SCHEMA = cv.All(_file_schema)

CONFIG_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.declare_id(Font),
    cv.Optional(CONF_WEIGHT, default="regular"): cv.Any(cv.int_, validate_weight_name),
    cv.Optional(CONF_ITALIC, default=False): cv.boolean,
    cv.Optional(CONF_GLYPHS, default=DEFAULT_GLYPHS): validate_glyphs,
    cv.Required(CONF_FILE): FILE_SCHEMA,
}).extend(cv.COMPONENT_SCHEMA)

async def to_code(config):
    glyph_to_font_map = {}
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
