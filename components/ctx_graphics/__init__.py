import esphome.config_validation as cv
import esphome.codegen as cg
from esphome.components.font import CONF_GLYPHS, CONF_ITALIC, CONF_PATH, DEFAULT_GLYPHS, validate_weight_name, validate_glyphs, validate_truetype_file
from esphome.const import CONF_ID, CONF_WEIGHT

DEPENDENCIES = ["display"]
MULTI_CONF = True

ctx_graphics_ns = cg.esphome_ns.namespace("ctx_graphics")
RendererComponent = ctx_graphics_ns.class_("RendererComponent", cg.Component)
Font = ctx_graphics_ns.class_("Font")

FONT_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.declare_id(Font),
    cv.Optional(CONF_WEIGHT, default="regular"): cv.Any(
        cv.int_, validate_weight_name
    ),
    cv.Optional(CONF_ITALIC, default=False): cv.boolean,
    cv.Optional(CONF_GLYPHS, default=DEFAULT_GLYPHS): validate_glyphs,
    cv.Required(CONF_PATH): validate_truetype_file,
})

CONFIG_SCHEMA = cv.Schema({
    cv.GenerateID(): cv.declare_id(RendererComponent),
}).extend(cv.COMPONENT_SCHEMA)

# Generate fonts at top of impl
# #define CTX_STATIC_FONT(font) ctx_load_font_ctx(ctx_font_##font##_name, ctx_font_##font, sizeof(ctx_font_##font))
# #define CTX_FONT_1 CTX_STATIC_FONT(name)