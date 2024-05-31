import hashlib
import importlib
import io
import logging
import re
import shlex
from typing import Optional
from esphome import external_files
from esphome.components import display, color, text, text_sensor, image, text_sensor, sensor, binary_sensor, select, number
from esphome.components.sht4x.sensor import CONF_PRECISION
from esphome.config import Config
import esphome.config_validation as cv
import esphome.codegen as cg
from esphome.const import  CONF_ID,CONF_FILE, CONF_ID, CONF_LAMBDA, CONF_PATH, CONF_TYPE, CONF_TYPE_ID, CONF_WEIGHT
from esphome.components.font import CONF_GLYPHS, CONF_ITALIC, DEFAULT_GLYPHS, GFONTS_SCHEMA, LOCAL_SCHEMA, TYPE_GFONTS, TYPE_LOCAL, TYPE_WEB, WEB_FONT_SCHEMA, get_font_path, validate_file_shorthand, validate_weight_name, validate_glyphs
from esphome.components.display import DisplayBuffer
from esphome.core import CORE, Lambda
from esphome.cpp_generator import ArrayInitializer, LambdaExpression, MockObj, StructInitializer
from esphome.cpp_helpers import extract_registry_entry_config
from esphome.cpp_types import EntityBase
from esphome.helpers import cpp_string_escape, snake_case
from esphome.util import Registry, run_external_process
from esphome.components.image import Image_
from . import ctx_schema as ctx
from . import svg_support as svg



_LOGGER = logging.getLogger(__name__)



DEPENDENCIES = ["display"]
MULTI_CONF = False

CONF_DISPLAY = "display"
CONF_MAX_SCANLINE_LENGTH = "max_scanline_length"
CONF_SVG_FILE = "svg_file"
CONF_RESOURCES = "resources"
CONF_IMAGE = "image"
CONF_TEST_SCREEN = "test_screen"
CONF_SCRATCH_SIZE = "scratch_size"
CONF_TRACE_TIMES = "trace_times"
CONF_SHOW_FPS = "show_fps"
CONF_HASH_ROWS = "hash_rows"
CONF_HASH_COLS = "hash_cols"
CONF_DITHER = "enable_dither"
CONF_BLENDING_AND_COMPOSITING = "enable_blending_and_compositing"
CONF_PROTOCOL_U8_COLOR = "enable_u8_color"
CONF_COMPOSITING_GROUPS = "enable_compositing_groups"
CONF_RASTERIZER_AA = "rasterizer_aa"
CONF_ALWAYS_USE_NEAREST_FOR_SCALE1 = "always_use_nearest_for_scale1"
CONF_URL = "url"

ctx_graphics_ns = cg.esphome_ns.namespace("ctx_graphics")
CtxGraphicsComponent = ctx_graphics_ns.class_("CtxGraphicsComponent", cg.PollingComponent)
FontResource = ctx_graphics_ns.class_("FontResource")
TextureResource = ctx_graphics_ns.class_("TextureResource")

TYPED_FILE_SCHEMA = cv.typed_schema({
        TYPE_LOCAL: LOCAL_SCHEMA,
        TYPE_GFONTS: GFONTS_SCHEMA,
        TYPE_WEB: WEB_FONT_SCHEMA,
})

def _file_schema(value):
    if isinstance(value, str):
        return validate_file_shorthand(value)
    return TYPED_FILE_SCHEMA(value)

def get_font_local_path(file):
        ftype = file[CONF_TYPE]
        if ftype == TYPE_LOCAL:
            return CORE.relative_config_path(file[CONF_PATH])
        elif ftype in (TYPE_WEB, TYPE_GFONTS):
            return get_font_path(file, ftype)
        else:
            raise cv.Invalid(f"Could not load font: unknown type: {ftype}")


def camel_to_snake(name):
    name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()
      

FILE_SCHEMA = cv.All(_file_schema)

FONT_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.declare_id(FontResource),
    cv.Optional(CONF_WEIGHT, default="regular"): cv.Any(cv.int_, validate_weight_name),
    cv.Optional(CONF_ITALIC, default=False): cv.boolean,
    cv.Optional(CONF_GLYPHS, default=DEFAULT_GLYPHS): validate_glyphs,
    cv.Required(CONF_FILE): FILE_SCHEMA,
})

TEXTURE_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.declare_id(TextureResource),
    cv.Required(CONF_IMAGE): cv.use_id(Image_)
})

def requires_argument_list(args):
    def validate(value):
        if len(args) != len(value):
            raise cv.Invalid(f"Wrong numbr of arguments {len(args)} found, wanted {len(value)}")
        for idx, arg in enumerate(args):
            arg(value[idx])
        return value

    return validate

CTX_RESOURCE_REGISTRY = Registry()
def register_ctx_resource(name, type, schema, *kwargs):
    schema = cv.All(cv.Schema({cv.GenerateID(): cv.declare_id(type)}).extend(schema), *kwargs)
    _LOGGER.debug(f"Register {name}")
    return CTX_RESOURCE_REGISTRY.register(name, type, schema)


def resourse_types(config, mock_type):
    cells = [d[CONF_TYPE_ID].type.inherits_from(mock_type) for d in config]
    #_LOGGER.info(cells)
    return cells

def resource_count(config, mock_type):
    return resourse_types(config, mock_type).count(True)


async def generate_resource_code(config):
    res = await cg.build_registry_list(
        CTX_RESOURCE_REGISTRY, config[CONF_RESOURCES]
    )
    return res

validate_resources = cv.validate_registry_entry(CONF_RESOURCES, CTX_RESOURCE_REGISTRY)


@register_ctx_resource("font", FontResource, FONT_SCHEMA)
async def generate_font_code(config, type_id):
    _LOGGER.info(f"res f{importlib.resources.files(__package__)}")
    var = cg.new_Pvariable(type_id)
    path = get_font_local_path(config[CONF_FILE])
    
    escaped_glyphs = shlex.quote("".join(config[CONF_GLYPHS]))

    code = run_external_process(f"{importlib.resources.files(__package__)}/ctx-fontdef", str(path.absolute()), f"ctx_font_{config[CONF_ID]}",  f"\'{escaped_glyphs}\'", capture_stdout=True)
    cg.add(cg.RawExpression(code))
    cg.add(var.set_id(cg.RawExpression(f"\"{config[CONF_ID]}\"")))
    cg.add(var.set_glyphs(cg.RawExpression(f"&ctx_font_{config[CONF_ID]}, sizeof(ctx_font_{config[CONF_ID]})")))

    return var

@register_ctx_resource("texture", TextureResource, TEXTURE_SCHEMA)
async def generate_texture_code(config, type_id):
    var = cg.new_Pvariable(type_id)
    img = await cg.get_variable(config[CONF_IMAGE])
    cg.add(var.set_image(img))
    return var

@ctx.register_ctx_draw_command(CONF_LAMBDA, LambdaExpression, cv.lambda_)
async def makeLambdaCode(config,typeid):
    return await cg.process_lambda(config, [(ctx.CtxDrawingRef, "it")], return_type=cg.void)

@ctx.register_ctx_draw_command(CONF_SVG_FILE, svg.SvgFile, svg.SVG_IMAGE_SCHEMA)
async def makeSvgDrawing(config, typeid):
    commands = await svg.generate_draw_commands(config)
    return await cg.process_lambda(commands, [(ctx.CtxDrawingRef, "it")], return_type=cg.void)

CtxSensor = ctx_graphics_ns.class_("Sensor")
SENSOR_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.use_id(sensor.Sensor),
    cv.Optional(CONF_PRECISION, 2): cv.positive_int,
    cv.Optional("show_units", True): cv.boolean
})
@ctx.register_ctx_draw_command("sensor", CtxSensor, SENSOR_SCHEMA)
async def makeSensor(config,typeid):
  s = await cg.get_variable(config[CONF_ID])
  return cg.StructInitializer(typeid.type, ("content",s), ("precision", config[CONF_PRECISION]), ("show_units", config["show_units"]))

CtxBinarySensor = ctx_graphics_ns.class_("BinarySensor")
BINARY_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.use_id(binary_sensor.BinarySensor),
    cv.Optional("true_string", "on"): cv.string_strict,
    cv.Optional("false_string", "off"): cv.string_strict
})
@ctx.register_ctx_draw_command("binary_sensor", CtxSensor, BINARY_SCHEMA)
async def makeBinarySensor(config,typeid):
  s = await cg.get_variable(config[CONF_ID])
  return cg.StructInitializer(typeid.type, ("content",s), ("true_string", config["true_string"]), ("false_string", config["false_string"]))

CtxTextSensor = ctx_graphics_ns.class_("TextSensor")
TEXT_SENSOR_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.use_id(text_sensor.TextSensor),
})
@ctx.register_ctx_draw_command("test_sensor", CtxSensor, TEXT_SENSOR_SCHEMA)
async def makeTextSensor(config,typeid):
  s = await cg.get_variable(config[CONF_ID])
  return cg.StructInitializer(typeid.type, ("content",s))

CtxSelect = ctx_graphics_ns.class_("Select")
SELECT_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.use_id(select.Select),
})
@ctx.register_ctx_draw_command("select", CtxSelect, SELECT_SCHEMA)
async def makeSelectSensor(config,typeid):
  s = await cg.get_variable(config[CONF_ID])
  return cg.StructInitializer(typeid.type, ("content",s))


CtxNumber = ctx_graphics_ns.class_("Number")
NUMBER_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.use_id(number.Number),
    cv.Optional(CONF_PRECISION, 2): cv.positive_int,
    cv.Optional("show_units", True): cv.boolean
})
@ctx.register_ctx_draw_command("number", CtxNumber, NUMBER_SCHEMA)
async def makeNumber(config,typeid):
  s = await cg.get_variable(config[CONF_ID])
  return cg.StructInitializer(typeid.type, ("content",s), ("precision", config[CONF_PRECISION]), ("show_units", config["show_units"]))

CtxTextValue = ctx_graphics_ns.class_("TextValue")
TEXT_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.use_id(text.Text),
})
@ctx.register_ctx_draw_command("text_value", CtxTextValue, TEXT_SCHEMA)
async def makeTextValue(config,typeid):
  s = await cg.get_variable(config[CONF_ID])
  return cg.StructInitializer(typeid.type, ("content",s))



CONFIG_SCHEMA = cv.Schema({
    cv.GenerateID(): cv.declare_id(CtxGraphicsComponent),
    cv.GenerateID(CONF_DISPLAY): cv.use_id(display.Display),
    cv.Required(CONF_RESOURCES): cv.All(cv.ensure_list(validate_resources), cv.Length(min=1)),
    cv.Required(ctx.CONF_DRAW_COMMANDS): cv.All(cv.ensure_list(ctx.validate_draw_commands), cv.Length(min=1)),
    cv.Optional(CONF_MAX_SCANLINE_LENGTH, default=480): cv.positive_int,  
    cv.Optional(CONF_TEST_SCREEN): cv.boolean,
    cv.Optional(CONF_SCRATCH_SIZE,"4k"): cv.validate_bytes,
    cv.Optional(CONF_TRACE_TIMES): cv.boolean,
    cv.Optional(CONF_SHOW_FPS): cv.boolean,
    cv.Optional(CONF_HASH_COLS,5): cv.int_range(min=1,max=10),
    cv.Optional(CONF_HASH_ROWS,5): cv.int_range(min=1,max=10),
    cv.Optional(CONF_RASTERIZER_AA,3): cv.one_of(3,5,15),
    cv.Optional(CONF_DITHER): cv.boolean,
    cv.Optional(CONF_PROTOCOL_U8_COLOR): cv.boolean,
    cv.Optional(CONF_BLENDING_AND_COMPOSITING): cv.boolean,
    cv.Optional(CONF_COMPOSITING_GROUPS): cv.boolean,
    cv.Optional(CONF_ALWAYS_USE_NEAREST_FOR_SCALE1): cv.boolean,

}).extend(cv.polling_component_schema("5s"))
    
async def to_code(config):

    def maybe_enable(setting, flag, default_value = None):
        if setting in config:
            if config[setting] == True:
                cg.add_define(flag,1)
            else:
                cg.add_define(flag,0)
        elif default_value != None:
            cg.add_define(flag, default_value)

    maybe_enable(CONF_DITHER, "CTX_DITHER", 1)
    maybe_enable(CONF_PROTOCOL_U8_COLOR, "CTX_PROTOCOL_U8_COLOR", 1)
    maybe_enable(CONF_BLENDING_AND_COMPOSITING, "CTX_BLENDING_AND_COMPOSITING", 1)
    maybe_enable(CONF_COMPOSITING_GROUPS, "CTX_COMPOSITING_GROUPS", 0)
    maybe_enable(CONF_ALWAYS_USE_NEAREST_FOR_SCALE1,"CTX_ALWAYS_USE_NEAREST_FOR_SCALE1",1)

    if CORE.is_esp32 == True:
        cg.add_define("CTX_ESP",1)
    else:
        cg.add_define("CTX_ESP",0)
    if CORE.is_rp2040 == True:
        cg.add_define("CTX_PICO",1)
    else:
        cg.add_define("CTX_PICO",0)

    cg.add_define("CTX_TINYVG",1)
    cg.add_define("CTX_VT",0)
    cg.add_define("CTX_PTY",0)
    cg.add_define("CTX_THREAD",1)
    cg.add_define("CTX_HASH_COLS",config[CONF_HASH_COLS])
    cg.add_define("CTX_HASH_ROWS",config[CONF_HASH_ROWS])
    cg.add_define("CTX_PARSER",1)
    cg.add_define("CTX_LIMIT_FORMATS",1)
    cg.add_define("CTX_32BIT_SEGMENTS",0)
    cg.add_define("CTX_RASTERIZER",1)
    cg.add_define("CTX_RASTERIZER_AA",config[CONF_RASTERIZER_AA])
    cg.add_define("CTX_ENABLE_GRAY1",1)
    cg.add_define("CTX_ENABLE_GRAY2",1)
    cg.add_define("CTX_ENABLE_GRAY4",1)
    cg.add_define("CTX_ENABLE_RGB565",1)
    cg.add_define("CTX_ENABLE_RGB565_BYTESWAPPED",1)
    cg.add_define("CTX_EVENTS",0) # dont use events from itk
    cg.add_define("CTX_FORCE_INLINES",1)
    cg.add_define("CTX_THREADS",0)
    cg.add_define("CTX_TILED",0)
    cg.add_define("CTX_BAREMETAL",1)
    cg.add_define("CTX_ONE_FONT_ENGINE",1)
    cg.add_define("CTX_MAX_SCANLINE_LENGTH", config[CONF_MAX_SCANLINE_LENGTH])
    cg.add_define("CTX_MAX_FRAMEBUFFER_WIDTH", config[CONF_MAX_SCANLINE_LENGTH])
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
    cg.add_define("CTX_MAX_CBS",8) 
    cg.add_define("CTX_MAX_LISTEN_FDS",1)
    cg.add_define("CTX_TERMINAL_EVENTS",0)
    cg.add_define("CTX_FRAGMENT_SPECIALIZE",1)
    cg.add_define("CTX_GSTATE_PROTECT",1)
    cg.add_define("CTX_COMPOSITE_O2",1)
    cg.add_define("CTX_NATIVE_GRAYA8",0)
    cg.add_define("CTX_AVOID_CLIPPED_SUBDIVISION",1)
    cg.add_define("CTX_MAX_FONTS", resource_count(config[CONF_RESOURCES], FontResource) + 1)
    if resource_count(config[CONF_RESOURCES], TextureResource) > 0:
        cg.add_define("CTX_MAX_TEXTURES", resource_count(config[CONF_RESOURCES], TextureResource) + 1)
        cg.add_define("CTX_USE_IMAGE")

    resources =  await generate_resource_code(config)
    
    var = cg.new_Pvariable(config[CONF_ID])

    for res in resources:
        cg.add(var.add_resource(res))

    disp = await cg.get_variable(config[CONF_DISPLAY])

    cg.add(var.set_display(disp))

    if CONF_TEST_SCREEN in config:
        cg.add(var.set_test_screen(config[CONF_TEST_SCREEN]))
    if CONF_SCRATCH_SIZE in config:
        cg.add(var.set_scratch_size(config[CONF_SCRATCH_SIZE]))
    if CONF_TRACE_TIMES in config:
        cg.add(var.set_trace_times(config[CONF_TRACE_TIMES]))
    if CONF_SHOW_FPS in config:
        cg.add(var.set_show_fps(config[CONF_SHOW_FPS]))

  
    cmds = await ctx.generate_draw_command_code(config)
    cg.add(var.set_draw_commands(cg.ArrayInitializer(*[c for c in cmds],multiline=True)))
    await cg.register_component(var, config)
