import logging
from esphome.components import display, color, text_sensor, image, text_sensor, sensor, binary_sensor, select, number
import esphome.config_validation as cv
import esphome.codegen as cg
from esphome.const import  CONF_ID
from esphome.components.display import DisplayBuffer
from esphome.core import Lambda
from esphome.cpp_types import EntityBase
from esphome.helpers import cpp_string_escape
from .. import ctx_font, ctx_texture

_LOGGER = logging.getLogger(__name__)

DEPENDENCIES = ["display"]
MULTI_CONF = False

CONF_FONTS = "fonts"
CONF_DISPLAY = "display"
CONF_TEXTURES = "textures"
CONF_MAX_SCANLINE_LENGTH = "max_scanline_length"
CONF_DRAW_COMMAND_TEMPLATE = "draw_command_template"
CONF_DRAW_COMMAND_ARGS = "draw_command_args"

ctx_graphics_ns = cg.esphome_ns.namespace("ctx_graphics")
CtxGraphicsComponent = ctx_graphics_ns.class_("CtxGraphicsComponent", cg.Component)

CONFIG_SCHEMA = cv.Schema({
    cv.GenerateID(): cv.declare_id(CtxGraphicsComponent),
    cv.Required(CONF_FONTS): cv.All(cv.ensure_list(cv.use_id(ctx_font.Font)), cv.Length(min=1)),
    cv.Required(CONF_DRAW_COMMAND_TEMPLATE): cv.string,
    cv.Optional(CONF_DRAW_COMMAND_ARGS): cv.All(cv.ensure_list(cv.use_id(cg.EntityBase)), cv.Length(min=1)),
    cv.Optional(CONF_TEXTURES): cv.All(cv.ensure_list(cv.use_id(ctx_texture.Texture)), cv.Length(min=1)),
    cv.Optional(CONF_MAX_SCANLINE_LENGTH, default=480): cv.positive_int,  
    cv.GenerateID(CONF_DISPLAY): cv.use_id(display.Display),
}).extend(cv.COMPONENT_SCHEMA)

# Generate fonts at top of impl
# #define CTX_STATIC_FONT(font) ctx_load_font_ctx(ctx_font_##font##_name, ctx_font_##font, sizeof(ctx_font_##font))
# #define CTX_FONT_1 CTX_STATIC_FONT(name)
async def to_code(config):
    cg.add_library("fmtlib/fmt", "8.1.1")
    cg.add_global(cg.RawStatement('#undef B1'))
    cg.add_global(cg.RawStatement('#include <fmt/format.h>'))    
    cg.add_define("CTX_ESP",1)
    cg.add_define("CTX_TINYVG",1)
    cg.add_define("CTX_VT",1)
    cg.add_define("CTX_PTY",0)
    cg.add_define("CTX_THREAD",1)
    cg.add_define("CTX_HASH_COLS",5)
    cg.add_define("CTX_HASH_ROWS",5)
    cg.add_define("CTX_DITHER",1)
    cg.add_define("CTX_PARSER",1)
    cg.add_define("CTX_FORMATTER",1)
    cg.add_define("CTX_PROTOCOL_U8_COLOR",1)
    cg.add_define("CTX_LIMIT_FORMATS",1)
    cg.add_define("CTX_32BIT_SEGMENTS",0)
    cg.add_define("CTX_RASTERIZER",1)
    cg.add_define("CTX_RASTERIZER_AA",3)
    cg.add_define("CTX_ENABLE_GRAY1",1)
    cg.add_define("CTX_ENABLE_GRAY2",1)
    cg.add_define("CTX_ENABLE_GRAY4",1)
    cg.add_define("CTX_ENABLE_GRAY8",0)
    cg.add_define("CTX_ENABLE_RGB332",0)
    cg.add_define("CTX_ENABLE_RGB565",1)
    cg.add_define("CTX_ENABLE_RGB565_BYTESWAPPED",1)
    cg.add_define("CTX_COMPOSITING_GROUPS",0)
    cg.add_define("CTX_ALWAYS_USE_NEAREST_FOR_SCALE1",1)
    cg.add_define("CTX_EVENTS",1)
    cg.add_define("CTX_FORCE_INLINES",0)
    cg.add_define("CTX_THREADS",0)
    cg.add_define("CTX_TILED",0)
    cg.add_define("CTX_BAREMETAL",1)
    cg.add_define("CTX_ONE_FONT_ENGINE",1)
    cg.add_define("CTX_MAX_SCANLINE_LENGTH", config[CONF_MAX_SCANLINE_LENGTH])
    cg.add_define("CTX_MAX_JOURNAL_SIZE", 32768)
    cg.add_define("CTX_MIN_EDGE_LIST_SIZE",512)
    cg.add_define("CTX_MAX_DASHES",32)
    cg.add_define("CTX_MAX_GRADIENT_STOPS",10)
    cg.add_define("CTX_MAX_STATES",16)
    cg.add_define("CTX_MAX_EDGES",127)
    cg.add_define("CTX_MAX_PENDING",64)
    cg.add_define("CTX_VT_STYLE_SIZE",32)
    cg.add_define("CTX_GRADIENT_CACHE_ELEMENTS",128)
    cg.add_define("CTX_RASTERIZER_MAX_CIRCLE_SEGMENTS",64)
    cg.add_define("CTX_MAX_KEYDB",16)
    cg.add_define("CTX_PARSER_MAXLEN",512)
    cg.add_define("CTX_PARSER_FIXED_TEMP",1)
    cg.add_define("CTX_STRINGPOOL_SIZE",256)
    cg.add_define("CTX_MAX_DEVICES",1)
    cg.add_define("CTX_MAX_KEYBINDINGS",24)
    cg.add_define("CTX_MAX_CBS",32) 
    cg.add_define("CTX_MAX_LISTEN_FDS",1)
    cg.add_define("CTX_TERMINAL_EVENTS",0)
    cg.add_define("CTX_FRAGMENT_SPECIALIZE",1)       
    cg.add_define("CTX_BLENDING_AND_COMPOSITING",0) 
    cg.add_define("CTX_GSTATE_PROTECT",1)
    cg.add_define("CTX_COMPOSITE_O2",1)
    cg.add_define("CTX_NATIVE_GRAYA8",0)
    cg.add_define("CTX_AVOID_CLIPPED_SUBDIVISION",0)
    cg.add_define("CTX_MAX_FONTS", len(config[CONF_FONTS]))
    if CONF_TEXTURES in config:
        cg.add_define("CTX_MAX_TEXTURES",len(config[CONF_TEXTURES]))

    var = cg.new_Pvariable(config[CONF_ID])

    for fontid in config[CONF_FONTS]:
        fnt = await cg.get_variable(fontid)
        await cg.register_parented(fnt,var)
    disp = await cg.get_variable(config[CONF_DISPLAY])
    cg.add(var.set_height(disp.get_height()))
    cg.add(var.set_width(disp.get_width()))
    if CONF_TEXTURES in config:
        for textid in config[CONF_TEXTURES]:
            tex = await cg.get_variable(textid)
            await cg.register_parented(tex,var)

    if CONF_DRAW_COMMAND_ARGS in config:
        args = ",".join([f"{var}->get_state()" for var in config[CONF_DRAW_COMMAND_ARGS]])
        cd = Lambda(f"return fmt::format({cpp_string_escape(config[CONF_DRAW_COMMAND_TEMPLATE])},{args});")
    else:
        cd = Lambda(f"return fmt::format({cpp_string_escape(config[CONF_DRAW_COMMAND_TEMPLATE])});")
    formatter = await cg.process_lambda(cd, [],"=", cg.std_string)
    cg.add(var.set_draw_commands(formatter))
    await cg.register_component(var, config)
