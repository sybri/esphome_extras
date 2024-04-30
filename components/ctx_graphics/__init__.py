import esphome.config_validation as cv
import esphome.codegen as cg
from esphome.const import  CONF_ID
from esphome.components.display import DisplayBuffer
from .. import ctx_font 

DEPENDENCIES = ["display"]
MULTI_CONF = True

CONF_FONTS = "fonts"
CONF_DISPLAY = "display"

ctx_graphics_ns = cg.esphome_ns.namespace("ctx_graphics")
CtxGraphicsComponent = ctx_graphics_ns.class_("CtxGraphicsComponent", cg.Component)

CONFIG_SCHEMA = cv.Schema({
    cv.GenerateID(): cv.declare_id(CtxGraphicsComponent),
    cv.Required(CONF_FONTS): cv.All(cv.ensure_list(cv.use_id(ctx_font.Font)), cv.Length(min=1))
}).extend(cv.COMPONENT_SCHEMA)

# Generate fonts at top of impl
# #define CTX_STATIC_FONT(font) ctx_load_font_ctx(ctx_font_##font##_name, ctx_font_##font, sizeof(ctx_font_##font))
# #define CTX_FONT_1 CTX_STATIC_FONT(name)
async def to_code(config):
    glyph_to_font_map = {}
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
