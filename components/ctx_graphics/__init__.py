import importlib
import logging
import shlex
from esphome.components import display, color, text, text_sensor, image, text_sensor, sensor, binary_sensor, select, number
from esphome.config import Config
import esphome.config_validation as cv
import esphome.codegen as cg
from esphome.const import  CONF_ID,CONF_FILE, CONF_ID, CONF_PATH, CONF_TYPE, CONF_TYPE_ID, CONF_WEIGHT
from esphome.components.font import CONF_GLYPHS, CONF_ITALIC, DEFAULT_GLYPHS, GFONTS_SCHEMA, LOCAL_SCHEMA, TYPE_GFONTS, TYPE_LOCAL, TYPE_WEB, WEB_FONT_SCHEMA, get_font_path, validate_file_shorthand, validate_weight_name, validate_glyphs
from esphome.components.display import DisplayBuffer
from esphome.core import CORE, Lambda
from esphome.cpp_helpers import extract_registry_entry_config
from esphome.cpp_types import EntityBase
from esphome.helpers import cpp_string_escape
from esphome.util import Registry, run_external_process
from esphome.components.image import Image_

_LOGGER = logging.getLogger(__name__)

DEPENDENCIES = ["display"]
MULTI_CONF = False

CONF_DISPLAY = "display"
CONF_MAX_SCANLINE_LENGTH = "max_scanline_length"
CONF_DRAW_COMMAND_TEMPLATE = "draw_command_template"
CONF_DRAW_COMMAND_ARGS = "draw_command_args"
CONF_RESOURCES = "resources"
CONF_IMAGE = "image"
CONF_TEST_SCREEN = "test_screen"
CONF_SCRATCH_SIZE = "scratch_size"

ctx_graphics_ns = cg.esphome_ns.namespace("ctx_graphics")
CtxGraphicsComponent = ctx_graphics_ns.class_("CtxGraphicsComponent", cg.Component)
Font = ctx_graphics_ns.class_("Font")
Texture = ctx_graphics_ns.class_("Texture")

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
        elif ftype in (TYPE_GFONTS, TYPE_WEB):
            return get_font_path(file, ftype)
        else:
            raise cv.Invalid(f"Could not load font: unknown type: {ftype}")
        

FILE_SCHEMA = cv.All(_file_schema)

FONT_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.declare_id(Font),
    cv.Optional(CONF_WEIGHT, default="regular"): cv.Any(cv.int_, validate_weight_name),
    cv.Optional(CONF_ITALIC, default=False): cv.boolean,
    cv.Optional(CONF_GLYPHS, default=DEFAULT_GLYPHS): validate_glyphs,
    cv.Required(CONF_FILE): FILE_SCHEMA,
})

TEXTURE_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.declare_id(Texture),
    cv.Required(CONF_IMAGE): cv.use_id(Image_)
})

CTX_RESOURCE_REGISTRY = Registry()
def register_ctx_resource(name, type, schema, *kwargs):
    schema = cv.All(cv.Schema({cv.GenerateID(): cv.declare_id(type)}).extend(schema), *kwargs)
    _LOGGER.debug(f"Register {name}")
    return CTX_RESOURCE_REGISTRY.register(name, type, schema)

@register_ctx_resource("font", Font, FONT_SCHEMA)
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

@register_ctx_resource("texture", Texture, TEXTURE_SCHEMA)
async def generate_texture_code(config, type_id):
    var = cg.new_Pvariable(type_id)
    img = await cg.get_variable(config[CONF_IMAGE])
    cg.add(var.set_image(img))
    return var

def resourse_types(config, mock_type):
    cells = [d[CONF_TYPE_ID].type.inherits_from(mock_type) for d in config]
    _LOGGER.info(cells)
    return cells

def resource_count(config, mock_type):
    return resourse_types(config, mock_type).count(True)


async def generate_resource_code(config):
    res = await cg.build_registry_list(
        CTX_RESOURCE_REGISTRY, config[CONF_RESOURCES]
    )
    return res

validate_resources = cv.validate_registry_entry(CONF_RESOURCES, CTX_RESOURCE_REGISTRY)

CONFIG_SCHEMA = cv.Schema({
    cv.GenerateID(): cv.declare_id(CtxGraphicsComponent),
    cv.Required(CONF_RESOURCES): cv.All(cv.ensure_list(validate_resources), cv.Length(min=1)),
    cv.Required(CONF_DRAW_COMMAND_TEMPLATE): cv.string,
    cv.Optional(CONF_DRAW_COMMAND_ARGS): cv.All(cv.ensure_list(cv.use_id(cg.EntityBase)), cv.Length(min=1)),
    cv.Optional(CONF_MAX_SCANLINE_LENGTH, default=480): cv.positive_int,  
    cv.GenerateID(CONF_DISPLAY): cv.use_id(display.Display),
    cv.Optional(CONF_TEST_SCREEN): cv.boolean,
    cv.Optional(CONF_SCRATCH_SIZE): cv.validate_bytes,

}).extend(cv.COMPONENT_SCHEMA)

async def state_extractor(id):
    full_id, obj = await cg.get_variable_with_full_id(id)
    _LOGGER.info(f"Get {id} {obj}")
    if full_id.type.inherits_from(text_sensor.TextSensor):
        return f"fmt::arg(\"{id}\", {id}->get_state())"
    if full_id.type.inherits_from(sensor.Sensor):
        return f"fmt::arg(\"{id}\", {id}->get_state())"
    if full_id.type.inherits_from(binary_sensor.BinarySensor):
        return f"fmt::arg(\"{id}\", {id}->state)"
    if full_id.type.inherits_from(number.Number):
        return f"fmt::arg(\"{id}\", {id}->state)"
    if full_id.type.inherits_from(select.Select):
        return f"fmt::arg(\"{id}\", {id}->state)"
    if full_id.type.inherits_from(text.Text):
        return f"fmt::arg(\"{id}\", {id}->state)"   
    return "blah"     
    

async def to_code(config):
    cg.add_library("fmtlib/fmt", "8.1.1")
    cg.add_global(cg.RawStatement('#undef B1'))
    cg.add_global(cg.RawStatement('#include <fmt/format.h>')) 
    cg.add_define("CTX_ESP",0)
    cg.add_define("CTX_TINYVG",1)
    cg.add_define("CTX_VT",0)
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
    cg.add_define("CTX_EVENTS",0) # dont use events from itk
    cg.add_define("CTX_FORCE_INLINES",0)
    cg.add_define("CTX_THREADS",0)
    cg.add_define("CTX_TILED",0)
    cg.add_define("CTX_BAREMETAL",0)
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
    cg.add_define("CTX_MAX_FONTS", resource_count(config[CONF_RESOURCES], Font))
    if resource_count(config[CONF_RESOURCES], Texture) > 0:
        cg.add_define("CTX_MAX_TEXTURES", resource_count(config[CONF_RESOURCES], Texture))
        cg.add_define("CTX_USE_IMAGE")

    resources =  await generate_resource_code(config)
    
    var = cg.new_Pvariable(config[CONF_ID])

    for res in resources:
        cg.add(var.add_resource(res))

    disp = await cg.get_variable(config[CONF_DISPLAY])
    cg.add(var.set_height(disp.get_height()))
    cg.add(var.set_width(disp.get_width()))

    if CONF_TEST_SCREEN in config:
        cg.add(var.set_test_screen(config[CONF_TEST_SCREEN]))

    if CONF_SCRATCH_SIZE in config:
        cg.add(var.set_scratch_size(config[CONF_SCRATCH_SIZE]))


    if CONF_DRAW_COMMAND_ARGS in config:
        args = []
        for v in config[CONF_DRAW_COMMAND_ARGS]:
            code = await state_extractor(v)
            args.append(code)
        
        cd = Lambda(f"return fmt::format({cpp_string_escape(config[CONF_DRAW_COMMAND_TEMPLATE])},{','.join(args)});")
    else:
        cd = Lambda(f"return fmt::format({cpp_string_escape(config[CONF_DRAW_COMMAND_TEMPLATE])});")
    formatter = await cg.process_lambda(cd, [],"=", cg.std_string)
    cg.add(var.set_draw_commands(formatter))
    await cg.register_component(var, config)
