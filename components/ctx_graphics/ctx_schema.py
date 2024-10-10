import importlib
import logging
import re
import shlex
from esphome.components import display, color, text, text_sensor, image, text_sensor, sensor, binary_sensor, select, number
from esphome.config import Config
import esphome.config_validation as cv
import esphome.codegen as cg
from esphome.const import  CONF_ID,CONF_FILE, CONF_ID, CONF_LAMBDA, CONF_PATH, CONF_TYPE, CONF_TYPE_ID, CONF_WEIGHT
from esphome.components.font import CONF_GLYPHS, CONF_ITALIC, DEFAULT_GLYPHS, GFONTS_SCHEMA, LOCAL_SCHEMA, TYPE_GFONTS, TYPE_LOCAL, TYPE_WEB, WEB_FONT_SCHEMA, get_font_path, validate_file_shorthand, validate_weight_name, validate_glyphs
from esphome.components.display import DisplayBuffer
from esphome.core import CORE, Lambda
from esphome.cpp_generator import ArrayInitializer, LambdaExpression, MockObj, CallExpression
from esphome.cpp_helpers import extract_registry_entry_config
from esphome.cpp_types import EntityBase
from esphome.helpers import cpp_string_escape, snake_case
from esphome.util import Registry, run_external_process
from esphome.components.image import Image_               

CONF_PRECISION = "precision"

ctx_graphics_ns = cg.esphome_ns.namespace("ctx_graphics")
CtxDrawing = ctx_graphics_ns.class_("CtxDrawing")
CtxDrawingRef = CtxDrawing.operator("ref")                     
CONF_DRAW_COMMANDS = "draw_commands"
                                                                     
CTX_DRAW_COMMAND_REGISTRY = Registry()
def register_ctx_draw_command(name, clazz, schema, *kwargs):
    return CTX_DRAW_COMMAND_REGISTRY.register(name, clazz, schema)

async def generate_draw_command_code(config):
    res = await cg.build_registry_list(
        CTX_DRAW_COMMAND_REGISTRY, config[CONF_DRAW_COMMANDS]
    )
    return res

validate_draw_commands = cv.validate_registry_entry(CONF_DRAW_COMMANDS, CTX_DRAW_COMMAND_REGISTRY)

def ctx_color_validator(value):
    if isinstance(value, int):
        value = str(value)
    if not isinstance(value, str):
        raise cv.Invalid("Invalid value for hex color")
    if len(value) != 6:
        raise cv.Invalid("Hex color must have six digits")
    try:
        return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))
    except ValueError as exc:
        raise cv.Invalid("Color must be hexadecimal") from exc

CtxSensor = ctx_graphics_ns.class_("Sensor")
SENSOR_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.use_id(sensor.Sensor),
    cv.Optional(CONF_PRECISION, 2): cv.positive_int,
    cv.Optional("show_units", True): cv.boolean
})
@register_ctx_draw_command("sensor", CtxSensor, SENSOR_SCHEMA)
async def makeSensor(config,typeid):
  s = await cg.get_variable(config[CONF_ID])
  return [MockObj("it").sensors(config[CONF_PRECISION], config["show_units"])]

CtxBinarySensor = ctx_graphics_ns.class_("BinarySensor")
BINARY_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.use_id(binary_sensor.BinarySensor),
    cv.Optional("true_string", "on"): cv.string_strict,
    cv.Optional("false_string", "off"): cv.string_strict
})
@register_ctx_draw_command("binary_sensor", CtxSensor, BINARY_SCHEMA)
async def makeBinarySensor(config,typeid):
  s = await cg.get_variable(config[CONF_ID])
  return [ MockObj("it").sensor(s, config["true_string"], config["false_string"])]

CtxTextSensor = ctx_graphics_ns.class_("TextSensor")
TEXT_SENSOR_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.use_id(text_sensor.TextSensor),
})
@register_ctx_draw_command("text_sensor", CtxTextSensor, TEXT_SENSOR_SCHEMA)
async def makeTextSensor(config,typeid):
  s = await cg.get_variable(config[CONF_ID])
  return [MockObj("it").sensor(s)]

CtxSelect = ctx_graphics_ns.class_("Select")
SELECT_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.use_id(select.Select),
})
@register_ctx_draw_command("select", CtxSelect, SELECT_SCHEMA)
async def makeSelectSensor(config,typeid):
  s = await cg.get_variable(config[CONF_ID])
  return [MockObj("it").sensor(s)]

CtxNumber = ctx_graphics_ns.class_("Number")
NUMBER_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.use_id(number.Number),
    cv.Optional(CONF_PRECISION, 2): cv.positive_int,
})
@register_ctx_draw_command("number", CtxNumber, NUMBER_SCHEMA)
async def makeNumber(config,typeid):
  s = await cg.get_variable(config[CONF_ID])
  return [MockObj("it").sensor(s, config[CONF_PRECISION])]

CtxTextValue = ctx_graphics_ns.class_("TextValue")
TEXT_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.use_id(text.Text),
})
@register_ctx_draw_command("text_value", CtxTextValue, TEXT_SCHEMA)
async def makeTextValue(config,typeid):
  s = await cg.get_variable(config[CONF_ID])
  return [MockObj("it").sensor(s)]

CtxLambda = ctx_graphics_ns.class_("Lambda")
@register_ctx_draw_command(CONF_LAMBDA, CtxLambda, cv.lambda_)
async def makeLambdaValue(config,typeid):
  s = await cg.process_lambda(config, [(CtxDrawingRef, "it")], return_type=cg.void)
  return [MockObj("it")._lambda(s)]
CtxFillRule = ctx_graphics_ns.enum("CtxFillRule")
ENUM_FILL_RULE = {
  "winding": CtxFillRule.CTX_FILL_RULE_WINDING,
  "even_odd": CtxFillRule.CTX_FILL_RULE_EVEN_ODD,
}


CtxCompositingMode = ctx_graphics_ns.enum("CtxCompositingMode")
ENUM_COMPOSITING_MODE = {
  "source_over": CtxCompositingMode.CTX_COMPOSITE_SOURCE_OVER,
  "copy": CtxCompositingMode.CTX_COMPOSITE_COPY,
  "source_in": CtxCompositingMode.CTX_COMPOSITE_SOURCE_IN,
  "source_out": CtxCompositingMode.CTX_COMPOSITE_SOURCE_OUT,
  "source_atop": CtxCompositingMode.CTX_COMPOSITE_SOURCE_ATOP,
  "clear": CtxCompositingMode.CTX_COMPOSITE_CLEAR,
  "destination_over": CtxCompositingMode.CTX_COMPOSITE_DESTINATION_OVER,
  "destination": CtxCompositingMode.CTX_COMPOSITE_DESTINATION,
  "destination_in": CtxCompositingMode.CTX_COMPOSITE_DESTINATION_IN,
  "destination_out": CtxCompositingMode.CTX_COMPOSITE_DESTINATION_OUT,
  "destination_atop": CtxCompositingMode.CTX_COMPOSITE_DESTINATION_ATOP,
  "xor": CtxCompositingMode.CTX_COMPOSITE_XOR,
}


CtxBlend = ctx_graphics_ns.enum("CtxBlend")
ENUM_BLEND = {
  "normal": CtxBlend.CTX_BLEND_NORMAL,
  "multiply": CtxBlend.CTX_BLEND_MULTIPLY,
  "screen": CtxBlend.CTX_BLEND_SCREEN,
  "overlay": CtxBlend.CTX_BLEND_OVERLAY,
  "darken": CtxBlend.CTX_BLEND_DARKEN,
  "lighten": CtxBlend.CTX_BLEND_LIGHTEN,
  "color_dodge": CtxBlend.CTX_BLEND_COLOR_DODGE,
  "color_burn": CtxBlend.CTX_BLEND_COLOR_BURN,
  "hard_light": CtxBlend.CTX_BLEND_HARD_LIGHT,
  "soft_light": CtxBlend.CTX_BLEND_SOFT_LIGHT,
  "difference": CtxBlend.CTX_BLEND_DIFFERENCE,
  "exclusion": CtxBlend.CTX_BLEND_EXCLUSION,
  "hue": CtxBlend.CTX_BLEND_HUE,
  "saturation": CtxBlend.CTX_BLEND_SATURATION,
  "color": CtxBlend.CTX_BLEND_COLOR,
  "luminosity": CtxBlend.CTX_BLEND_LUMINOSITY,
  "divide": CtxBlend.CTX_BLEND_DIVIDE,
  "addition": CtxBlend.CTX_BLEND_ADDITION,
  "subtract": CtxBlend.CTX_BLEND_SUBTRACT,
}


CtxFlags = ctx_graphics_ns.enum("CtxFlags")
ENUM_FLAGS = {
  "gray8": CtxFlags.CTX_FLAG_GRAY8,
  "hash_cache": CtxFlags.CTX_FLAG_HASH_CACHE,
  "lowfi": CtxFlags.CTX_FLAG_LOWFI,
  "rgb332": CtxFlags.CTX_FLAG_RGB332,
  "gray2": CtxFlags.CTX_FLAG_GRAY2,
  "gray4": CtxFlags.CTX_FLAG_GRAY4,
  "show_fps": CtxFlags.CTX_FLAG_SHOW_FPS,
  "keep_data": CtxFlags.CTX_FLAG_KEEP_DATA,
  "intra_update": CtxFlags.CTX_FLAG_INTRA_UPDATE,
  "stay_low": CtxFlags.CTX_FLAG_STAY_LOW,
  "double_buffer": CtxFlags.CTX_FLAG_DOUBLE_BUFFER,
  "pointer": CtxFlags.CTX_FLAG_POINTER,
  "handle_escapes": CtxFlags.CTX_FLAG_HANDLE_ESCAPES,
  "forward_events": CtxFlags.CTX_FLAG_FORWARD_EVENTS,
  "sync": CtxFlags.CTX_FLAG_SYNC,
}


CtxLineJoin = ctx_graphics_ns.enum("CtxLineJoin")
ENUM_LINE_JOIN = {
  "bevel": CtxLineJoin.CTX_JOIN_BEVEL,
  "round": CtxLineJoin.CTX_JOIN_ROUND,
  "miter": CtxLineJoin.CTX_JOIN_MITER,
}


CtxLineCap = ctx_graphics_ns.enum("CtxLineCap")
ENUM_LINE_CAP = {
  "none": CtxLineCap.CTX_CAP_NONE,
  "round": CtxLineCap.CTX_CAP_ROUND,
  "square": CtxLineCap.CTX_CAP_SQUARE,
}


CtxExtend = ctx_graphics_ns.enum("CtxExtend")
ENUM_EXTEND = {
  "none": CtxExtend.CTX_EXTEND_NONE,
  "repeat": CtxExtend.CTX_EXTEND_REPEAT,
  "reflect": CtxExtend.CTX_EXTEND_REFLECT,
  "pad": CtxExtend.CTX_EXTEND_PAD,
}


CtxTextAlign = ctx_graphics_ns.enum("CtxTextAlign")
ENUM_TEXT_ALIGN = {
  "start": CtxTextAlign.CTX_TEXT_ALIGN_START,
  "end": CtxTextAlign.CTX_TEXT_ALIGN_END,
  "justify": CtxTextAlign.CTX_TEXT_ALIGN_JUSTIFY,
  "center": CtxTextAlign.CTX_TEXT_ALIGN_CENTER,
  "left": CtxTextAlign.CTX_TEXT_ALIGN_LEFT,
  "right": CtxTextAlign.CTX_TEXT_ALIGN_RIGHT,
}


CtxTextBaseline = ctx_graphics_ns.enum("CtxTextBaseline")
ENUM_TEXT_BASELINE = {
  "alphabetic": CtxTextBaseline.CTX_TEXT_BASELINE_ALPHABETIC,
  "top": CtxTextBaseline.CTX_TEXT_BASELINE_TOP,
  "hanging": CtxTextBaseline.CTX_TEXT_BASELINE_HANGING,
  "middle": CtxTextBaseline.CTX_TEXT_BASELINE_MIDDLE,
  "ideographic": CtxTextBaseline.CTX_TEXT_BASELINE_IDEOGRAPHIC,
  "bottom": CtxTextBaseline.CTX_TEXT_BASELINE_BOTTOM,
}


CtxTextDirection = ctx_graphics_ns.enum("CtxTextDirection")
ENUM_TEXT_DIRECTION = {
  "inherit": CtxTextDirection.CTX_TEXT_DIRECTION_INHERIT,
  "ltr": CtxTextDirection.CTX_TEXT_DIRECTION_LTR,
  "rtl": CtxTextDirection.CTX_TEXT_DIRECTION_RTL,
}


CtxBackendType = ctx_graphics_ns.enum("CtxBackendType")
ENUM_BACKEND_TYPE = {
  "none": CtxBackendType.CTX_BACKEND_NONE,
  "ctx": CtxBackendType.CTX_BACKEND_CTX,
  "rasterizer": CtxBackendType.CTX_BACKEND_RASTERIZER,
  "hasher": CtxBackendType.CTX_BACKEND_HASHER,
  "term": CtxBackendType.CTX_BACKEND_TERM,
  "drawlist": CtxBackendType.CTX_BACKEND_DRAWLIST,
  "pdf": CtxBackendType.CTX_BACKEND_PDF,
  "cb": CtxBackendType.CTX_BACKEND_CB,
}


CtxClientFlags = ctx_graphics_ns.enum("CtxClientFlags")
ENUM_CLIENT_FLAGS = {
  "ui_resizable": CtxClientFlags.CSS_CLIENT_UI_RESIZABLE,
  "can_launch": CtxClientFlags.CSS_CLIENT_CAN_LAUNCH,
  "maximized": CtxClientFlags.CSS_CLIENT_MAXIMIZED,
  "iconified": CtxClientFlags.CSS_CLIENT_ICONIFIED,
  "shaded": CtxClientFlags.CSS_CLIENT_SHADED,
  "titlebar": CtxClientFlags.CSS_CLIENT_TITLEBAR,
  "layer2": CtxClientFlags.CSS_CLIENT_LAYER2,
  "keep_alive": CtxClientFlags.CSS_CLIENT_KEEP_ALIVE,
  "finished": CtxClientFlags.CSS_CLIENT_FINISHED,
  "preload": CtxClientFlags.CSS_CLIENT_PRELOAD,
  "live": CtxClientFlags.CSS_CLIENT_LIVE,
}


CtxColorModel = ctx_graphics_ns.enum("CtxColorModel")
ENUM_COLOR_MODEL = {
  "gray": CtxColorModel.CTX_GRAY,
  "rgb": CtxColorModel.CTX_RGB,
  "drgb": CtxColorModel.CTX_DRGB,
  "cmyk": CtxColorModel.CTX_CMYK,
  "dcmyk": CtxColorModel.CTX_DCMYK,
  "lab": CtxColorModel.CTX_LAB,
  "lch": CtxColorModel.CTX_LCH,
  "graya": CtxColorModel.CTX_GRAYA,
  "rgba": CtxColorModel.CTX_RGBA,
  "drgba": CtxColorModel.CTX_DRGBA,
  "cmyka": CtxColorModel.CTX_CMYKA,
  "dcmyka": CtxColorModel.CTX_DCMYKA,
  "laba": CtxColorModel.CTX_LABA,
  "lcha": CtxColorModel.CTX_LCHA,
  "graya_a": CtxColorModel.CTX_GRAYA_A,
  "rgba_a": CtxColorModel.CTX_RGBA_A,
  "rgba_a_device": CtxColorModel.CTX_RGBA_A_DEVICE,
  "cmyka_a": CtxColorModel.CTX_CMYKA_A,
  "dcmyka_a": CtxColorModel.CTX_DCMYKA_A,
}


CtxMediaTypeClass = ctx_graphics_ns.enum("CtxMediaTypeClass")
ENUM_MEDIA_TYPE_CLASS = {
  "none": CtxMediaTypeClass.CTX_MEDIA_TYPE_NONE,
  "text": CtxMediaTypeClass.CTX_MEDIA_TYPE_TEXT,
  "html": CtxMediaTypeClass.CTX_MEDIA_TYPE_HTML,
  "image": CtxMediaTypeClass.CTX_MEDIA_TYPE_IMAGE,
  "video": CtxMediaTypeClass.CTX_MEDIA_TYPE_VIDEO,
  "audio": CtxMediaTypeClass.CTX_MEDIA_TYPE_AUDIO,
  "inode": CtxMediaTypeClass.CTX_MEDIA_TYPE_INODE,
  "application": CtxMediaTypeClass.CTX_MEDIA_TYPE_APPLICATION,
}


CtxCode = ctx_graphics_ns.enum("CtxCode")
ENUM_CODE = {
  "cont": CtxCode.CTX_CONT,
  "nop": CtxCode.CTX_NOP,
  "data": CtxCode.CTX_DATA,
  "data_rev": CtxCode.CTX_DATA_REV,
  "set_rgba_u8": CtxCode.CTX_SET_RGBA_U8,
  "set_pixel": CtxCode.CTX_SET_PIXEL,
  "rel_line_to_x4": CtxCode.CTX_REL_LINE_TO_X4,
  "rel_line_to_rel_curve_to": CtxCode.CTX_REL_LINE_TO_REL_CURVE_TO,
  "rel_curve_to_rel_line_to": CtxCode.CTX_REL_CURVE_TO_REL_LINE_TO,
  "rel_curve_to_rel_move_to": CtxCode.CTX_REL_CURVE_TO_REL_MOVE_TO,
  "rel_line_to_x2": CtxCode.CTX_REL_LINE_TO_X2,
  "move_to_rel_line_to": CtxCode.CTX_MOVE_TO_REL_LINE_TO,
  "rel_line_to_rel_move_to": CtxCode.CTX_REL_LINE_TO_REL_MOVE_TO,
  "fill_move_to": CtxCode.CTX_FILL_MOVE_TO,
  "rel_quad_to_rel_quad_to": CtxCode.CTX_REL_QUAD_TO_REL_QUAD_TO,
  "rel_quad_to_s16": CtxCode.CTX_REL_QUAD_TO_S16,
  "end_frame": CtxCode.CTX_END_FRAME,
  "define_font": CtxCode.CTX_DEFINE_FONT,
  "define_glyph": CtxCode.CTX_DEFINE_GLYPH,
  "arc_to": CtxCode.CTX_ARC_TO,
  "arc": CtxCode.CTX_ARC,
  "curve_to": CtxCode.CTX_CURVE_TO,
  "paint": CtxCode.CTX_PAINT,
  "fill": CtxCode.CTX_FILL,
  "restore": CtxCode.CTX_RESTORE,
  "hor_line_to": CtxCode.CTX_HOR_LINE_TO,
  "define_texture": CtxCode.CTX_DEFINE_TEXTURE,
  "rotate": CtxCode.CTX_ROTATE,
  "color": CtxCode.CTX_COLOR,
  "line_to": CtxCode.CTX_LINE_TO,
  "move_to": CtxCode.CTX_MOVE_TO,
  "reset_path": CtxCode.CTX_RESET_PATH,
  "scale": CtxCode.CTX_SCALE,
  "new_page": CtxCode.CTX_NEW_PAGE,
  "quad_to": CtxCode.CTX_QUAD_TO,
  "view_box": CtxCode.CTX_VIEW_BOX,
  "smooth_to": CtxCode.CTX_SMOOTH_TO,
  "smoothq_to": CtxCode.CTX_SMOOTHQ_TO,
  "conic_gradient": CtxCode.CTX_CONIC_GRADIENT,
  "ver_line_to": CtxCode.CTX_VER_LINE_TO,
  "apply_transform": CtxCode.CTX_APPLY_TRANSFORM,
  "translate": CtxCode.CTX_TRANSLATE,
  "close_path2": CtxCode.CTX_CLOSE_PATH2,
  "start_frame": CtxCode.CTX_START_FRAME,
  "kerning_pair": CtxCode.CTX_KERNING_PAIR,
  "color_space": CtxCode.CTX_COLOR_SPACE,
  "stroke_source": CtxCode.CTX_STROKE_SOURCE,
  "source_transform": CtxCode.CTX_SOURCE_TRANSFORM,
  "rel_arc_to": CtxCode.CTX_REL_ARC_TO,
  "clip": CtxCode.CTX_CLIP,
  "rel_curve_to": CtxCode.CTX_REL_CURVE_TO,
  "line_dash": CtxCode.CTX_LINE_DASH,
  "linear_gradient": CtxCode.CTX_LINEAR_GRADIENT,
  "save": CtxCode.CTX_SAVE,
  "rel_hor_line_to": CtxCode.CTX_REL_HOR_LINE_TO,
  "texture": CtxCode.CTX_TEXTURE,
  "preserve": CtxCode.CTX_PRESERVE,
  "set_key": CtxCode.CTX_SET_KEY,
  "rel_line_to": CtxCode.CTX_REL_LINE_TO,
  "rel_move_to": CtxCode.CTX_REL_MOVE_TO,
  "font": CtxCode.CTX_FONT,
  "radial_gradient": CtxCode.CTX_RADIAL_GRADIENT,
  "gradient_stop": CtxCode.CTX_GRADIENT_STOP,
  "rel_quad_to": CtxCode.CTX_REL_QUAD_TO,
  "rectangle": CtxCode.CTX_RECTANGLE,
  "rel_smooth_to": CtxCode.CTX_REL_SMOOTH_TO,
  "rel_smoothq_to": CtxCode.CTX_REL_SMOOTHQ_TO,
  "stroke": CtxCode.CTX_STROKE,
  "rel_ver_line_to": CtxCode.CTX_REL_VER_LINE_TO,
  "glyph": CtxCode.CTX_GLYPH,
  "text": CtxCode.CTX_TEXT,
  "identity": CtxCode.CTX_IDENTITY,
  "close_path": CtxCode.CTX_CLOSE_PATH,
  "start_group": CtxCode.CTX_START_GROUP,
  "end_group": CtxCode.CTX_END_GROUP,
  "round_rectangle": CtxCode.CTX_ROUND_RECTANGLE,
  "fill_rule": CtxCode.CTX_FILL_RULE,
  "blend_mode": CtxCode.CTX_BLEND_MODE,
  "miter_limit": CtxCode.CTX_MITER_LIMIT,
  "line_join": CtxCode.CTX_LINE_JOIN,
  "line_cap": CtxCode.CTX_LINE_CAP,
  "line_width": CtxCode.CTX_LINE_WIDTH,
  "global_alpha": CtxCode.CTX_GLOBAL_ALPHA,
  "compositing_mode": CtxCode.CTX_COMPOSITING_MODE,
  "font_size": CtxCode.CTX_FONT_SIZE,
  "text_align": CtxCode.CTX_TEXT_ALIGN,
  "text_baseline": CtxCode.CTX_TEXT_BASELINE,
  "text_direction": CtxCode.CTX_TEXT_DIRECTION,
  "shadow_blur": CtxCode.CTX_SHADOW_BLUR,
  "shadow_color": CtxCode.CTX_SHADOW_COLOR,
  "shadow_offset_x": CtxCode.CTX_SHADOW_OFFSET_X,
  "shadow_offset_y": CtxCode.CTX_SHADOW_OFFSET_Y,
  "image_smoothing": CtxCode.CTX_IMAGE_SMOOTHING,
  "line_dash_offset": CtxCode.CTX_LINE_DASH_OFFSET,
  "extend": CtxCode.CTX_EXTEND,
  "wrap_left": CtxCode.CTX_WRAP_LEFT,
  "wrap_right": CtxCode.CTX_WRAP_RIGHT,
  "line_height": CtxCode.CTX_LINE_HEIGHT,
  "stroke_pos": CtxCode.CTX_STROKE_POS,
  "feather": CtxCode.CTX_FEATHER,
  "stroke_rect": CtxCode.CTX_STROKE_RECT,
  "fill_rect": CtxCode.CTX_FILL_RECT,
}


CtxOutputmode = ctx_graphics_ns.enum("CtxOutputmode")
ENUM_OUTPUTMODE = {
  "quarter": CtxOutputmode.CTX_OUTPUT_MODE_QUARTER,
  "braille": CtxOutputmode.CTX_OUTPUT_MODE_BRAILLE,
  "sixels": CtxOutputmode.CTX_OUTPUT_MODE_SIXELS,
  "grays": CtxOutputmode.CTX_OUTPUT_MODE_GRAYS,
  "ctx": CtxOutputmode.CTX_OUTPUT_MODE_CTX,
  "ctx_compact": CtxOutputmode.CTX_OUTPUT_MODE_CTX_COMPACT,
  "ctx_file": CtxOutputmode.CTX_OUTPUT_MODE_CTX_FILE,
  "ctx_compact_file": CtxOutputmode.CTX_OUTPUT_MODE_CTX_COMPACT_FILE,
  "ui": CtxOutputmode.CTX_OUTPUT_MODE_UI,
}


CtxPCM = ctx_graphics_ns.enum("CtxPCM")
ENUM_PCM = {
  "f32": CtxPCM.CTX_F32,
  "f32s": CtxPCM.CTX_F32S,
  "s16": CtxPCM.CTX_S16,
  "s16s": CtxPCM.CTX_S16S,
}


CtxRasterizerCode = ctx_graphics_ns.enum("CtxRasterizerCode")
ENUM_RASTERIZER_CODE = {
  "edge": CtxRasterizerCode.CTX_EDGE,
  "edge_flipped": CtxRasterizerCode.CTX_EDGE_FLIPPED,
  "new_edge": CtxRasterizerCode.CTX_NEW_EDGE,
  "close_edge": CtxRasterizerCode.CTX_CLOSE_EDGE,
}


CtxTransformation = ctx_graphics_ns.enum("CtxTransformation")
ENUM_TRANSFORMATION = {
  "none": CtxTransformation.CTX_TRANSFORMATION_NONE,
  "screen_space": CtxTransformation.CTX_TRANSFORMATION_SCREEN_SPACE,
  "relative": CtxTransformation.CTX_TRANSFORMATION_RELATIVE,
  "bitpack": CtxTransformation.CTX_TRANSFORMATION_BITPACK,
  "store_clear": CtxTransformation.CTX_TRANSFORMATION_STORE_CLEAR,
}


CtxCovPath = ctx_graphics_ns.enum("CtxCovPath")
ENUM_COV_PATH = {
  "fallback": CtxCovPath.CTX_COV_PATH_FALLBACK,
  "rgba8_over": CtxCovPath.CTX_COV_PATH_RGBA8_OVER,
  "rgba8_copy": CtxCovPath.CTX_COV_PATH_RGBA8_COPY,
  "rgba8_copy_fragment": CtxCovPath.CTX_COV_PATH_RGBA8_COPY_FRAGMENT,
  "rgba8_over_fragment": CtxCovPath.CTX_COV_PATH_RGBA8_OVER_FRAGMENT,
  "graya8_copy": CtxCovPath.CTX_COV_PATH_GRAYA8_COPY,
  "gray1_copy": CtxCovPath.CTX_COV_PATH_GRAY1_COPY,
  "gray2_copy": CtxCovPath.CTX_COV_PATH_GRAY2_COPY,
  "gray4_copy": CtxCovPath.CTX_COV_PATH_GRAY4_COPY,
  "rgb565_copy": CtxCovPath.CTX_COV_PATH_RGB565_COPY,
  "rgb332_copy": CtxCovPath.CTX_COV_PATH_RGB332_COPY,
  "gray8_copy": CtxCovPath.CTX_COV_PATH_GRAY8_COPY,
  "rgbaf_copy": CtxCovPath.CTX_COV_PATH_RGBAF_COPY,
  "rgb8_copy": CtxCovPath.CTX_COV_PATH_RGB8_COPY,
  "cmyk8_copy": CtxCovPath.CTX_COV_PATH_CMYK8_COPY,
  "cmyka8_copy": CtxCovPath.CTX_COV_PATH_CMYKA8_COPY,
  "cmykaf_copy": CtxCovPath.CTX_COV_PATH_CMYKAF_COPY,
  "grayaf_copy": CtxCovPath.CTX_COV_PATH_GRAYAF_COPY,
}


CtxPorterDuffFactor = ctx_graphics_ns.enum("CtxPorterDuffFactor")
ENUM_PORTER_DUFF_FACTOR = {
  "0": CtxPorterDuffFactor.CTX_PORTER_DUFF_0,
  "1": CtxPorterDuffFactor.CTX_PORTER_DUFF_1,
  "alpha": CtxPorterDuffFactor.CTX_PORTER_DUFF_ALPHA,
  "1_minus_alpha": CtxPorterDuffFactor.CTX_PORTER_DUFF_1_MINUS_ALPHA,
}


CtxFloat = ctx_graphics_ns.enum("CtxFloat")
ENUM_FLOAT = {
  "none": CtxFloat.CTX_FLOAT_NONE,
  "left": CtxFloat.CTX_FLOAT_LEFT,
  "right": CtxFloat.CTX_FLOAT_RIGHT,
  "fixed": CtxFloat.CTX_FLOAT_FIXED,
}


CtxDisplay = ctx_graphics_ns.enum("CtxDisplay")
ENUM_DISPLAY = {
  "inline": CtxDisplay.CTX_DISPLAY_INLINE,
  "block": CtxDisplay.CTX_DISPLAY_BLOCK,
  "list_item": CtxDisplay.CTX_DISPLAY_LIST_ITEM,
  "none": CtxDisplay.CTX_DISPLAY_NONE,
  "inline_block": CtxDisplay.CTX_DISPLAY_INLINE_BLOCK,
  "flow_root": CtxDisplay.CTX_DISPLAY_FLOW_ROOT,
  "flex": CtxDisplay.CTX_DISPLAY_FLEX,
  "grid": CtxDisplay.CTX_DISPLAY_GRID,
  "inline_flex": CtxDisplay.CTX_DISPLAY_INLINE_FLEX,
  "inline_grid": CtxDisplay.CTX_DISPLAY_INLINE_GRID,
  "inline_table": CtxDisplay.CTX_DISPLAY_INLINE_TABLE,
  "run_in": CtxDisplay.CTX_DISPLAY_RUN_IN,
  "table": CtxDisplay.CTX_DISPLAY_TABLE,
  "table_caption": CtxDisplay.CTX_DISPLAY_TABLE_CAPTION,
  "table_column_group": CtxDisplay.CTX_DISPLAY_TABLE_COLUMN_GROUP,
  "table_header_group": CtxDisplay.CTX_DISPLAY_TABLE_HEADER_GROUP,
  "table_footer_group": CtxDisplay.CTX_DISPLAY_TABLE_FOOTER_GROUP,
  "table_row_group": CtxDisplay.CTX_DISPLAY_TABLE_ROW_GROUP,
  "table_cell": CtxDisplay.CTX_DISPLAY_TABLE_CELL,
  "table_column": CtxDisplay.CTX_DISPLAY_TABLE_COLUMN,
}


CtxFontWeight = ctx_graphics_ns.enum("CtxFontWeight")
ENUM_FONT_WEIGHT = {
  "normal": CtxFontWeight.CTX_FONT_WEIGHT_NORMAL,
  "bold": CtxFontWeight.CTX_FONT_WEIGHT_BOLD,
}


CtxFontStyle = ctx_graphics_ns.enum("CtxFontStyle")
ENUM_FONT_STYLE = {
  "normal": CtxFontStyle.CTX_FONT_STYLE_NORMAL,
  "italic": CtxFontStyle.CTX_FONT_STYLE_ITALIC,
  "oblique": CtxFontStyle.CTX_FONT_STYLE_OBLIQUE,
}


CtxBoxSizing = ctx_graphics_ns.enum("CtxBoxSizing")
ENUM_BOX_SIZING = {
  "content_box": CtxBoxSizing.CTX_BOX_SIZING_CONTENT_BOX,
  "border_box": CtxBoxSizing.CTX_BOX_SIZING_BORDER_BOX,
}


CtxTextDecoration = ctx_graphics_ns.enum("CtxTextDecoration")
ENUM_TEXT_DECORATION = {
  "regular": CtxTextDecoration.CTX_TEXT_DECORATION_REGULAR,
  "bold": CtxTextDecoration.CTX_TEXT_DECORATION_BOLD,
  "dim": CtxTextDecoration.CTX_TEXT_DECORATION_DIM,
  "underline": CtxTextDecoration.CTX_TEXT_DECORATION_UNDERLINE,
  "reverse": CtxTextDecoration.CTX_TEXT_DECORATION_REVERSE,
  "overline": CtxTextDecoration.CTX_TEXT_DECORATION_OVERLINE,
  "linethrough": CtxTextDecoration.CTX_TEXT_DECORATION_LINETHROUGH,
  "blink": CtxTextDecoration.CTX_TEXT_DECORATION_BLINK,
}


CtxPosition = ctx_graphics_ns.enum("CtxPosition")
ENUM_POSITION = {
  "static": CtxPosition.CTX_POSITION_STATIC,
  "relative": CtxPosition.CTX_POSITION_RELATIVE,
  "fixed": CtxPosition.CTX_POSITION_FIXED,
  "absolute": CtxPosition.CTX_POSITION_ABSOLUTE,
}


CtxOverflow = ctx_graphics_ns.enum("CtxOverflow")
ENUM_OVERFLOW = {
  "visible": CtxOverflow.CTX_OVERFLOW_VISIBLE,
  "hidden": CtxOverflow.CTX_OVERFLOW_HIDDEN,
  "scroll": CtxOverflow.CTX_OVERFLOW_SCROLL,
  "auto": CtxOverflow.CTX_OVERFLOW_AUTO,
}


CtxClear = ctx_graphics_ns.enum("CtxClear")
ENUM_CLEAR = {
  "none": CtxClear.CTX_CLEAR_NONE,
  "left": CtxClear.CTX_CLEAR_LEFT,
  "right": CtxClear.CTX_CLEAR_RIGHT,
  "both": CtxClear.CTX_CLEAR_BOTH,
}


CtxWhiteSpace = ctx_graphics_ns.enum("CtxWhiteSpace")
ENUM_WHITE_SPACE = {
  "normal": CtxWhiteSpace.CTX_WHITE_SPACE_NORMAL,
  "nowrap": CtxWhiteSpace.CTX_WHITE_SPACE_NOWRAP,
  "pre": CtxWhiteSpace.CTX_WHITE_SPACE_PRE,
  "pre_line": CtxWhiteSpace.CTX_WHITE_SPACE_PRE_LINE,
  "pre_wrap": CtxWhiteSpace.CTX_WHITE_SPACE_PRE_WRAP,
}


CtxVerticalAlign = ctx_graphics_ns.enum("CtxVerticalAlign")
ENUM_VERTICAL_ALIGN = {
  "baseline": CtxVerticalAlign.CTX_VERTICAL_ALIGN_BASELINE,
  "middle": CtxVerticalAlign.CTX_VERTICAL_ALIGN_MIDDLE,
  "bottom": CtxVerticalAlign.CTX_VERTICAL_ALIGN_BOTTOM,
  "top": CtxVerticalAlign.CTX_VERTICAL_ALIGN_TOP,
  "sub": CtxVerticalAlign.CTX_VERTICAL_ALIGN_SUB,
  "super": CtxVerticalAlign.CTX_VERTICAL_ALIGN_SUPER,
}


CtxUnicodeBidi = ctx_graphics_ns.enum("CtxUnicodeBidi")
ENUM_UNICODE_BIDI = {
  "normal": CtxUnicodeBidi.CTX_UNICODE_BIDI_NORMAL,
  "embed": CtxUnicodeBidi.CTX_UNICODE_BIDI_EMBED,
  "bidi_override": CtxUnicodeBidi.CTX_UNICODE_BIDI_BIDI_OVERRIDE,
}


CtxVisibility = ctx_graphics_ns.enum("CtxVisibility")
ENUM_VISIBILITY = {
  "visible": CtxVisibility.CTX_VISIBILITY_VISIBLE,
  "hidden": CtxVisibility.CTX_VISIBILITY_HIDDEN,
}


CtxListStyle = ctx_graphics_ns.enum("CtxListStyle")
ENUM_LIST_STYLE = {
  "outside": CtxListStyle.CTX_LIST_STYLE_OUTSIDE,
  "inside": CtxListStyle.CTX_LIST_STYLE_INSIDE,
}


CSS_STYLE_COLOR_SCHEMA = cv.templatable(cv.string)


CTX_APPLY_TRANSFORM_SCHEMA = cv.Schema({
   cv.Required("a"): cv.templatable(cv.float_),
   cv.Required("b"): cv.templatable(cv.float_),
   cv.Required("c"): cv.templatable(cv.float_),
   cv.Required("d"): cv.templatable(cv.float_),
   cv.Required("e"): cv.templatable(cv.float_),
   cv.Required("f"): cv.templatable(cv.float_),
   cv.Required("g"): cv.templatable(cv.float_),
   cv.Required("h"): cv.templatable(cv.float_),
   cv.Required("i"): cv.templatable(cv.float_),
})


CTX_ARC_SCHEMA = cv.Schema({
   cv.Required("x0"): cv.templatable(cv.float_),
   cv.Required("y0"): cv.templatable(cv.float_),
   cv.Required("radius"): cv.templatable(cv.float_),
   cv.Required("angle1"): cv.templatable(cv.float_),
   cv.Required("angle2"): cv.templatable(cv.float_),
   cv.Required("direction"): cv.templatable(cv.int_),
})


CTX_ARC_TO_SCHEMA = cv.Schema({
   cv.Required("x1"): cv.templatable(cv.float_),
   cv.Required("y1"): cv.templatable(cv.float_),
   cv.Required("x2"): cv.templatable(cv.float_),
   cv.Required("y2"): cv.templatable(cv.float_),
   cv.Required("radius"): cv.templatable(cv.float_),
})


CTX_BLEND_MODE_SCHEMA = cv.enum(ENUM_BLEND)


CTX_CB_SET_MEMORY_BUDGET_SCHEMA = cv.templatable(cv.int_)


CTX_CLIP_SCHEMA = cv.Schema({})


CTX_CLOSE_PATH_SCHEMA = cv.Schema({})


CTX_CMYK_SCHEMA = cv.Schema({
   cv.Required("c"): cv.templatable(cv.float_),
   cv.Required("m"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
   cv.Required("k"): cv.templatable(cv.float_),
})


CTX_CMYK_STROKE_SCHEMA = cv.Schema({
   cv.Required("c"): cv.templatable(cv.float_),
   cv.Required("m"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
   cv.Required("k"): cv.templatable(cv.float_),
})


CTX_CMYKA_SCHEMA = cv.Schema({
   cv.Required("c"): cv.templatable(cv.float_),
   cv.Required("m"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
   cv.Required("k"): cv.templatable(cv.float_),
   cv.Required("a"): cv.templatable(cv.float_),
})


CTX_CMYKA_STROKE_SCHEMA = cv.Schema({
   cv.Required("c"): cv.templatable(cv.float_),
   cv.Required("m"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
   cv.Required("k"): cv.templatable(cv.float_),
   cv.Required("a"): cv.templatable(cv.float_),
})


CTX_COMPOSITING_MODE_SCHEMA = cv.enum(ENUM_COMPOSITING_MODE)


CTX_CONIC_GRADIENT_SCHEMA = cv.Schema({
   cv.Required("cx"): cv.templatable(cv.float_),
   cv.Required("cy"): cv.templatable(cv.float_),
   cv.Required("start_angle"): cv.templatable(cv.float_),
   cv.Required("cycles"): cv.templatable(cv.float_),
})


CTX_CURVE_TO_SCHEMA = cv.Schema({
   cv.Required("x0"): cv.templatable(cv.float_),
   cv.Required("y0"): cv.templatable(cv.float_),
   cv.Required("x1"): cv.templatable(cv.float_),
   cv.Required("y1"): cv.templatable(cv.float_),
   cv.Required("x2"): cv.templatable(cv.float_),
   cv.Required("y2"): cv.templatable(cv.float_),
})


CTX_DCMYK_SCHEMA = cv.Schema({
   cv.Required("c"): cv.templatable(cv.float_),
   cv.Required("m"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
   cv.Required("k"): cv.templatable(cv.float_),
})


CTX_DCMYK_STROKE_SCHEMA = cv.Schema({
   cv.Required("c"): cv.templatable(cv.float_),
   cv.Required("m"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
   cv.Required("k"): cv.templatable(cv.float_),
})


CTX_DCMYKA_SCHEMA = cv.Schema({
   cv.Required("c"): cv.templatable(cv.float_),
   cv.Required("m"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
   cv.Required("k"): cv.templatable(cv.float_),
   cv.Required("a"): cv.templatable(cv.float_),
})


CTX_DCMYKA_STROKE_SCHEMA = cv.Schema({
   cv.Required("c"): cv.templatable(cv.float_),
   cv.Required("m"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
   cv.Required("k"): cv.templatable(cv.float_),
   cv.Required("a"): cv.templatable(cv.float_),
})


CTX_DRAW_TEXTURE_SCHEMA = cv.Schema({
   cv.Required("eid"): cv.templatable(cv.string),
   cv.Required("x"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
   cv.Required("w"): cv.templatable(cv.float_),
   cv.Required("h"): cv.templatable(cv.float_),
})


CTX_DRAW_TEXTURE_CLIPPED_SCHEMA = cv.Schema({
   cv.Required("eid"): cv.templatable(cv.string),
   cv.Required("x"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
   cv.Required("width"): cv.templatable(cv.float_),
   cv.Required("height"): cv.templatable(cv.float_),
   cv.Required("clip_x"): cv.templatable(cv.float_),
   cv.Required("clip_y"): cv.templatable(cv.float_),
   cv.Required("clip_width"): cv.templatable(cv.float_),
   cv.Required("clip_height"): cv.templatable(cv.float_),
})


CTX_DRGBA_SCHEMA = cv.Schema({
   cv.Required("c"): cv.use_id(color.ColorStruct),
   cv.Required("a"): cv.templatable(cv.float_),
})


CTX_DRGBA_STROKE_SCHEMA = cv.Schema({
   cv.Required("c"): cv.use_id(color.ColorStruct),
   cv.Required("a"): cv.templatable(cv.float_),
})


CTX_END_GROUP_SCHEMA = cv.Schema({})


CTX_EXTEND_SCHEMA = cv.enum(ENUM_EXTEND)


CTX_FILL_SCHEMA = cv.Schema({})


CTX_FILL_RULE_SCHEMA = cv.enum(ENUM_FILL_RULE)


CTX_FONT_SCHEMA = cv.templatable(cv.string)


CTX_FONT_FAMILY_SCHEMA = cv.templatable(cv.string)


CTX_FONT_SIZE_SCHEMA = cv.templatable(cv.float_)


CTX_GLOBAL_ALPHA_SCHEMA = cv.templatable(cv.float_)


CTX_GRADIENT_ADD_STOP_RGBA_SCHEMA = cv.Schema({
   cv.Required("pos"): cv.templatable(cv.float_),
   cv.Required("c"): cv.use_id(color.ColorStruct),
   cv.Required("a"): cv.templatable(cv.float_),
})


CTX_GRADIENT_ADD_STOP_STRING_SCHEMA = cv.Schema({
   cv.Required("pos"): cv.templatable(cv.float_),
   cv.Required("string"): cv.templatable(cv.string),
})


CTX_GRADIENT_ADD_STOP_U8_SCHEMA = cv.Schema({
   cv.Required("pos"): cv.templatable(cv.float_),
   cv.Required("c"): cv.use_id(color.ColorStruct),
   cv.Required("a"): cv.templatable(cv.uint8_t),
})


CTX_GRAY_SCHEMA = cv.templatable(cv.float_)


CTX_GRAY_STROKE_SCHEMA = cv.templatable(cv.float_)


CTX_IDENTITY_SCHEMA = cv.Schema({})


CTX_IMAGE_SMOOTHING_SCHEMA = cv.templatable(cv.int_)


CTX_LINE_CAP_SCHEMA = cv.enum(ENUM_LINE_CAP)


CTX_LINE_DASH_SCHEMA = cv.ensure_list(cv.float_)


CTX_LINE_DASH_OFFSET_SCHEMA = cv.templatable(cv.float_)


CTX_LINE_HEIGHT_SCHEMA = cv.templatable(cv.float_)


CTX_LINE_JOIN_SCHEMA = cv.enum(ENUM_LINE_JOIN)


CTX_LINE_TO_SCHEMA = cv.Schema({
   cv.Required("x"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
})


CTX_LINE_WIDTH_SCHEMA = cv.templatable(cv.float_)


CTX_LINEAR_GRADIENT_SCHEMA = cv.Schema({
   cv.Required("x0"): cv.templatable(cv.float_),
   cv.Required("y0"): cv.templatable(cv.float_),
   cv.Required("x1"): cv.templatable(cv.float_),
   cv.Required("y1"): cv.templatable(cv.float_),
})


CTX_LOGO_SCHEMA = cv.Schema({
   cv.Required("x"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
   cv.Required("dim"): cv.templatable(cv.float_),
})


CTX_MITER_LIMIT_SCHEMA = cv.templatable(cv.float_)


CTX_MOVE_TO_SCHEMA = cv.Schema({
   cv.Required("x"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
})


CTX_PAINT_SCHEMA = cv.Schema({})


CTX_PARSE_SCHEMA = cv.templatable(cv.string)


CTX_PRESERVE_SCHEMA = cv.Schema({})


CTX_QUAD_TO_SCHEMA = cv.Schema({
   cv.Required("cx"): cv.templatable(cv.float_),
   cv.Required("cy"): cv.templatable(cv.float_),
   cv.Required("x"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
})


CTX_RADIAL_GRADIENT_SCHEMA = cv.Schema({
   cv.Required("x0"): cv.templatable(cv.float_),
   cv.Required("y0"): cv.templatable(cv.float_),
   cv.Required("r0"): cv.templatable(cv.float_),
   cv.Required("x1"): cv.templatable(cv.float_),
   cv.Required("y1"): cv.templatable(cv.float_),
   cv.Required("r1"): cv.templatable(cv.float_),
})


CTX_RECTANGLE_SCHEMA = cv.Schema({
   cv.Required("x0"): cv.templatable(cv.float_),
   cv.Required("y0"): cv.templatable(cv.float_),
   cv.Required("w"): cv.templatable(cv.float_),
   cv.Required("h"): cv.templatable(cv.float_),
})


CTX_REL_ARC_TO_SCHEMA = cv.Schema({
   cv.Required("x1"): cv.templatable(cv.float_),
   cv.Required("y1"): cv.templatable(cv.float_),
   cv.Required("x2"): cv.templatable(cv.float_),
   cv.Required("y2"): cv.templatable(cv.float_),
   cv.Required("radius"): cv.templatable(cv.float_),
})


CTX_REL_CURVE_TO_SCHEMA = cv.Schema({
   cv.Required("x0"): cv.templatable(cv.float_),
   cv.Required("y0"): cv.templatable(cv.float_),
   cv.Required("x1"): cv.templatable(cv.float_),
   cv.Required("y1"): cv.templatable(cv.float_),
   cv.Required("x2"): cv.templatable(cv.float_),
   cv.Required("y2"): cv.templatable(cv.float_),
})


CTX_REL_LINE_TO_SCHEMA = cv.Schema({
   cv.Required("x"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
})


CTX_REL_MOVE_TO_SCHEMA = cv.Schema({
   cv.Required("x"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
})


CTX_REL_QUAD_TO_SCHEMA = cv.Schema({
   cv.Required("cx"): cv.templatable(cv.float_),
   cv.Required("cy"): cv.templatable(cv.float_),
   cv.Required("x"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
})


CTX_RESET_PATH_SCHEMA = cv.Schema({})


CTX_RESTORE_SCHEMA = cv.Schema({})


CTX_RGB_SCHEMA = cv.use_id(color.ColorStruct)


CTX_RGB_STROKE_SCHEMA = cv.use_id(color.ColorStruct)


CTX_RGBA_SCHEMA = cv.Schema({
   cv.Required("c"): cv.use_id(color.ColorStruct),
   cv.Required("a"): cv.templatable(cv.float_),
})


CTX_RGBA8_SCHEMA = cv.Schema({
   cv.Required("c"): cv.use_id(color.ColorStruct),
   cv.Required("a"): cv.templatable(cv.uint8_t),
})


CTX_RGBA8_STROKE_SCHEMA = cv.Schema({
   cv.Required("c"): cv.use_id(color.ColorStruct),
   cv.Required("a"): cv.templatable(cv.uint8_t),
})


CTX_RGBA_STROKE_SCHEMA = cv.Schema({
   cv.Required("c"): cv.use_id(color.ColorStruct),
   cv.Required("a"): cv.templatable(cv.float_),
})


CTX_ROTATE_SCHEMA = cv.templatable(cv.float_)


CTX_ROUND_RECTANGLE_SCHEMA = cv.Schema({
   cv.Required("x0"): cv.templatable(cv.float_),
   cv.Required("y0"): cv.templatable(cv.float_),
   cv.Required("w"): cv.templatable(cv.float_),
   cv.Required("h"): cv.templatable(cv.float_),
   cv.Required("radius"): cv.templatable(cv.float_),
})


CTX_SAVE_SCHEMA = cv.Schema({})


CTX_SCALE_SCHEMA = cv.Schema({
   cv.Required("x"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
})


CTX_SET_PIXEL_U8_SCHEMA = cv.Schema({
   cv.Required("x"): cv.templatable(cv.uint16_t),
   cv.Required("y"): cv.templatable(cv.uint16_t),
   cv.Required("c"): cv.use_id(color.ColorStruct),
   cv.Required("a"): cv.templatable(cv.uint8_t),
})


CTX_SET_SIZE_SCHEMA = cv.Schema({
   cv.Required("width"): cv.templatable(cv.int_),
   cv.Required("height"): cv.templatable(cv.int_),
})


CTX_SHADOW_BLUR_SCHEMA = cv.templatable(cv.float_)


CTX_SHADOW_OFFSET_X_SCHEMA = cv.templatable(cv.float_)


CTX_SHADOW_OFFSET_Y_SCHEMA = cv.templatable(cv.float_)


CTX_SHADOW_RGBA_SCHEMA = cv.Schema({
   cv.Required("c"): cv.use_id(color.ColorStruct),
   cv.Required("a"): cv.templatable(cv.float_),
})


CTX_SOURCE_TRANSFORM_SCHEMA = cv.Schema({
   cv.Required("a"): cv.templatable(cv.float_),
   cv.Required("b"): cv.templatable(cv.float_),
   cv.Required("c"): cv.templatable(cv.float_),
   cv.Required("d"): cv.templatable(cv.float_),
   cv.Required("e"): cv.templatable(cv.float_),
   cv.Required("f"): cv.templatable(cv.float_),
   cv.Required("g"): cv.templatable(cv.float_),
   cv.Required("h"): cv.templatable(cv.float_),
   cv.Required("i"): cv.templatable(cv.float_),
})


CTX_START_GROUP_SCHEMA = cv.Schema({})


CTX_STROKE_SCHEMA = cv.Schema({})


CTX_STROKE_POS_SCHEMA = cv.templatable(cv.float_)


CTX_STROKE_SOURCE_SCHEMA = cv.Schema({})


CTX_TEXT_SCHEMA = cv.templatable(cv.string)


CTX_TEXT_ALIGN_SCHEMA = cv.enum(ENUM_TEXT_ALIGN)


CTX_TEXT_BASELINE_SCHEMA = cv.enum(ENUM_TEXT_BASELINE)


CTX_TEXT_DIRECTION_SCHEMA = cv.enum(ENUM_TEXT_DIRECTION)


CTX_TEXTURE_SCHEMA = cv.Schema({
   cv.Required("eid"): cv.templatable(cv.string),
   cv.Required("x"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
})


CTX_TRANSLATE_SCHEMA = cv.Schema({
   cv.Required("x"): cv.templatable(cv.float_),
   cv.Required("y"): cv.templatable(cv.float_),
})


CTX_VIEW_BOX_SCHEMA = cv.Schema({
   cv.Required("x0"): cv.templatable(cv.float_),
   cv.Required("y0"): cv.templatable(cv.float_),
   cv.Required("w"): cv.templatable(cv.float_),
   cv.Required("h"): cv.templatable(cv.float_),
})


CTX_WRAP_LEFT_SCHEMA = cv.templatable(cv.float_)


CTX_WRAP_RIGHT_SCHEMA = cv.templatable(cv.float_)


CssStyleColor = ctx_graphics_ns.class_("CssStyleColor")
@register_ctx_draw_command("css_style_color", CssStyleColor, CSS_STYLE_COLOR_SCHEMA)
async def makeCssStyleColor(config,typeid):
   name = await cg.templatable(config, [], cg.std_string)
   return [MockObj("it").cssStyleColor(name)]


CtxApplyTransform = ctx_graphics_ns.class_("CtxApplyTransform")
@register_ctx_draw_command("apply_transform", CtxApplyTransform, CTX_APPLY_TRANSFORM_SCHEMA)
async def makeCtxApplyTransform(config,typeid):
   a = await cg.templatable(config["a"], [], cg.float_)
   b = await cg.templatable(config["b"], [], cg.float_)
   c = await cg.templatable(config["c"], [], cg.float_)
   d = await cg.templatable(config["d"], [], cg.float_)
   e = await cg.templatable(config["e"], [], cg.float_)
   f = await cg.templatable(config["f"], [], cg.float_)
   g = await cg.templatable(config["g"], [], cg.float_)
   h = await cg.templatable(config["h"], [], cg.float_)
   i = await cg.templatable(config["i"], [], cg.float_)
   return [MockObj("it").applyTransform(a,b,c,d,e,f,g,h,i)]


CtxArc = ctx_graphics_ns.class_("CtxArc")
@register_ctx_draw_command("arc", CtxArc, CTX_ARC_SCHEMA)
async def makeCtxArc(config,typeid):
   x0 = await cg.templatable(config["x0"], [], cg.float_)
   y0 = await cg.templatable(config["y0"], [], cg.float_)
   radius = await cg.templatable(config["radius"], [], cg.float_)
   angle1 = await cg.templatable(config["angle1"], [], cg.float_)
   angle2 = await cg.templatable(config["angle2"], [], cg.float_)
   direction = await cg.templatable(config["direction"], [], cg.int_)
   return [MockObj("it").arc(x0,y0,radius,angle1,angle2,direction)]


CtxArcTo = ctx_graphics_ns.class_("CtxArcTo")
@register_ctx_draw_command("arc_to", CtxArcTo, CTX_ARC_TO_SCHEMA)
async def makeCtxArcTo(config,typeid):
   x1 = await cg.templatable(config["x1"], [], cg.float_)
   y1 = await cg.templatable(config["y1"], [], cg.float_)
   x2 = await cg.templatable(config["x2"], [], cg.float_)
   y2 = await cg.templatable(config["y2"], [], cg.float_)
   radius = await cg.templatable(config["radius"], [], cg.float_)
   return [MockObj("it").arcTo(x1,y1,x2,y2,radius)]


CtxBlendMode = ctx_graphics_ns.class_("CtxBlendMode")
@register_ctx_draw_command("blend_mode", CtxBlendMode, CTX_BLEND_MODE_SCHEMA)
async def makeCtxBlendMode(config,typeid):
   mode = config
   return [MockObj("it").blendMode(mode)]


CtxCbSetMemoryBudget = ctx_graphics_ns.class_("CtxCbSetMemoryBudget")
@register_ctx_draw_command("cb_set_memory_budget", CtxCbSetMemoryBudget, CTX_CB_SET_MEMORY_BUDGET_SCHEMA)
async def makeCtxCbSetMemoryBudget(config,typeid):
   buffer_size = await cg.templatable(config, [], cg.int_)
   return [MockObj("it").cbSetMemoryBudget(buffer_size)]


CtxClip = ctx_graphics_ns.class_("CtxClip")
@register_ctx_draw_command("clip", CtxClip, CTX_CLIP_SCHEMA)
async def makeCtxClip(config,typeid):
   return [MockObj("it").clip()]


CtxClosePath = ctx_graphics_ns.class_("CtxClosePath")
@register_ctx_draw_command("close_path", CtxClosePath, CTX_CLOSE_PATH_SCHEMA)
async def makeCtxClosePath(config,typeid):
   return [MockObj("it").closePath()]


CtxCmyk = ctx_graphics_ns.class_("CtxCmyk")
@register_ctx_draw_command("cmyk", CtxCmyk, CTX_CMYK_SCHEMA)
async def makeCtxCmyk(config,typeid):
   c = await cg.templatable(config["c"], [], cg.float_)
   m = await cg.templatable(config["m"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   k = await cg.templatable(config["k"], [], cg.float_)
   return [MockObj("it").cmyk(c,m,y,k)]


CtxCmykStroke = ctx_graphics_ns.class_("CtxCmykStroke")
@register_ctx_draw_command("cmyk_stroke", CtxCmykStroke, CTX_CMYK_STROKE_SCHEMA)
async def makeCtxCmykStroke(config,typeid):
   c = await cg.templatable(config["c"], [], cg.float_)
   m = await cg.templatable(config["m"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   k = await cg.templatable(config["k"], [], cg.float_)
   return [MockObj("it").cmykStroke(c,m,y,k)]


CtxCmyka = ctx_graphics_ns.class_("CtxCmyka")
@register_ctx_draw_command("cmyka", CtxCmyka, CTX_CMYKA_SCHEMA)
async def makeCtxCmyka(config,typeid):
   c = await cg.templatable(config["c"], [], cg.float_)
   m = await cg.templatable(config["m"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   k = await cg.templatable(config["k"], [], cg.float_)
   a = await cg.templatable(config["a"], [], cg.float_)
   return [MockObj("it").cmyka(c,m,y,k,a)]


CtxCmykaStroke = ctx_graphics_ns.class_("CtxCmykaStroke")
@register_ctx_draw_command("cmyka_stroke", CtxCmykaStroke, CTX_CMYKA_STROKE_SCHEMA)
async def makeCtxCmykaStroke(config,typeid):
   c = await cg.templatable(config["c"], [], cg.float_)
   m = await cg.templatable(config["m"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   k = await cg.templatable(config["k"], [], cg.float_)
   a = await cg.templatable(config["a"], [], cg.float_)
   return [MockObj("it").cmykaStroke(c,m,y,k,a)]


CtxCompositingMode = ctx_graphics_ns.class_("CtxCompositingMode")
@register_ctx_draw_command("compositing_mode", CtxCompositingMode, CTX_COMPOSITING_MODE_SCHEMA)
async def makeCtxCompositingMode(config,typeid):
   mode = config
   return [MockObj("it").compositingMode(mode)]


CtxConicGradient = ctx_graphics_ns.class_("CtxConicGradient")
@register_ctx_draw_command("conic_gradient", CtxConicGradient, CTX_CONIC_GRADIENT_SCHEMA)
async def makeCtxConicGradient(config,typeid):
   cx = await cg.templatable(config["cx"], [], cg.float_)
   cy = await cg.templatable(config["cy"], [], cg.float_)
   start_angle = await cg.templatable(config["start_angle"], [], cg.float_)
   cycles = await cg.templatable(config["cycles"], [], cg.float_)
   return [MockObj("it").conicGradient(cx,cy,start_angle,cycles)]


CtxCurveTo = ctx_graphics_ns.class_("CtxCurveTo")
@register_ctx_draw_command("curve_to", CtxCurveTo, CTX_CURVE_TO_SCHEMA)
async def makeCtxCurveTo(config,typeid):
   x0 = await cg.templatable(config["x0"], [], cg.float_)
   y0 = await cg.templatable(config["y0"], [], cg.float_)
   x1 = await cg.templatable(config["x1"], [], cg.float_)
   y1 = await cg.templatable(config["y1"], [], cg.float_)
   x2 = await cg.templatable(config["x2"], [], cg.float_)
   y2 = await cg.templatable(config["y2"], [], cg.float_)
   return [MockObj("it").curveTo(x0,y0,x1,y1,x2,y2)]


CtxDcmyk = ctx_graphics_ns.class_("CtxDcmyk")
@register_ctx_draw_command("dcmyk", CtxDcmyk, CTX_DCMYK_SCHEMA)
async def makeCtxDcmyk(config,typeid):
   c = await cg.templatable(config["c"], [], cg.float_)
   m = await cg.templatable(config["m"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   k = await cg.templatable(config["k"], [], cg.float_)
   return [MockObj("it").dcmyk(c,m,y,k)]


CtxDcmykStroke = ctx_graphics_ns.class_("CtxDcmykStroke")
@register_ctx_draw_command("dcmyk_stroke", CtxDcmykStroke, CTX_DCMYK_STROKE_SCHEMA)
async def makeCtxDcmykStroke(config,typeid):
   c = await cg.templatable(config["c"], [], cg.float_)
   m = await cg.templatable(config["m"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   k = await cg.templatable(config["k"], [], cg.float_)
   return [MockObj("it").dcmykStroke(c,m,y,k)]


CtxDcmyka = ctx_graphics_ns.class_("CtxDcmyka")
@register_ctx_draw_command("dcmyka", CtxDcmyka, CTX_DCMYKA_SCHEMA)
async def makeCtxDcmyka(config,typeid):
   c = await cg.templatable(config["c"], [], cg.float_)
   m = await cg.templatable(config["m"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   k = await cg.templatable(config["k"], [], cg.float_)
   a = await cg.templatable(config["a"], [], cg.float_)
   return [MockObj("it").dcmyka(c,m,y,k,a)]


CtxDcmykaStroke = ctx_graphics_ns.class_("CtxDcmykaStroke")
@register_ctx_draw_command("dcmyka_stroke", CtxDcmykaStroke, CTX_DCMYKA_STROKE_SCHEMA)
async def makeCtxDcmykaStroke(config,typeid):
   c = await cg.templatable(config["c"], [], cg.float_)
   m = await cg.templatable(config["m"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   k = await cg.templatable(config["k"], [], cg.float_)
   a = await cg.templatable(config["a"], [], cg.float_)
   return [MockObj("it").dcmykaStroke(c,m,y,k,a)]


CtxDrawTexture = ctx_graphics_ns.class_("CtxDrawTexture")
@register_ctx_draw_command("draw_texture", CtxDrawTexture, CTX_DRAW_TEXTURE_SCHEMA)
async def makeCtxDrawTexture(config,typeid):
   eid = await cg.templatable(config["eid"], [], cg.std_string)
   x = await cg.templatable(config["x"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   w = await cg.templatable(config["w"], [], cg.float_)
   h = await cg.templatable(config["h"], [], cg.float_)
   return [MockObj("it").drawTexture(eid,x,y,w,h)]


CtxDrawTextureClipped = ctx_graphics_ns.class_("CtxDrawTextureClipped")
@register_ctx_draw_command("draw_texture_clipped", CtxDrawTextureClipped, CTX_DRAW_TEXTURE_CLIPPED_SCHEMA)
async def makeCtxDrawTextureClipped(config,typeid):
   eid = await cg.templatable(config["eid"], [], cg.std_string)
   x = await cg.templatable(config["x"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   width = await cg.templatable(config["width"], [], cg.float_)
   height = await cg.templatable(config["height"], [], cg.float_)
   clip_x = await cg.templatable(config["clip_x"], [], cg.float_)
   clip_y = await cg.templatable(config["clip_y"], [], cg.float_)
   clip_width = await cg.templatable(config["clip_width"], [], cg.float_)
   clip_height = await cg.templatable(config["clip_height"], [], cg.float_)
   return [MockObj("it").drawTextureClipped(eid,x,y,width,height,clip_x,clip_y,clip_width,clip_height)]


CtxDrgba = ctx_graphics_ns.class_("CtxDrgba")
@register_ctx_draw_command("drgba", CtxDrgba, CTX_DRGBA_SCHEMA)
async def makeCtxDrgba(config,typeid):
   c = await cg.get_variable(config["c"])
   a = await cg.templatable(config["a"], [], cg.float_)
   return [MockObj("it").drgba(c,a)]


CtxDrgbaStroke = ctx_graphics_ns.class_("CtxDrgbaStroke")
@register_ctx_draw_command("drgba_stroke", CtxDrgbaStroke, CTX_DRGBA_STROKE_SCHEMA)
async def makeCtxDrgbaStroke(config,typeid):
   c = await cg.get_variable(config["c"])
   a = await cg.templatable(config["a"], [], cg.float_)
   return [MockObj("it").drgbaStroke(c,a)]


CtxEndGroup = ctx_graphics_ns.class_("CtxEndGroup")
@register_ctx_draw_command("end_group", CtxEndGroup, CTX_END_GROUP_SCHEMA)
async def makeCtxEndGroup(config,typeid):
   return [MockObj("it").endGroup()]


CtxExtend = ctx_graphics_ns.class_("CtxExtend")
@register_ctx_draw_command("extend", CtxExtend, CTX_EXTEND_SCHEMA)
async def makeCtxExtend(config,typeid):
   extend = config
   return [MockObj("it").extend(extend)]


CtxFill = ctx_graphics_ns.class_("CtxFill")
@register_ctx_draw_command("fill", CtxFill, CTX_FILL_SCHEMA)
async def makeCtxFill(config,typeid):
   return [MockObj("it").fill()]


CtxFillRule = ctx_graphics_ns.class_("CtxFillRule")
@register_ctx_draw_command("fill_rule", CtxFillRule, CTX_FILL_RULE_SCHEMA)
async def makeCtxFillRule(config,typeid):
   fill_rule = config
   return [MockObj("it").fillRule(fill_rule)]


CtxFont = ctx_graphics_ns.class_("CtxFont")
@register_ctx_draw_command("font", CtxFont, CTX_FONT_SCHEMA)
async def makeCtxFont(config,typeid):
   family_name = await cg.templatable(config, [], cg.std_string)
   return [MockObj("it").font(family_name)]


CtxFontFamily = ctx_graphics_ns.class_("CtxFontFamily")
@register_ctx_draw_command("font_family", CtxFontFamily, CTX_FONT_FAMILY_SCHEMA)
async def makeCtxFontFamily(config,typeid):
   name = await cg.templatable(config, [], cg.std_string)
   return [MockObj("it").fontFamily(name)]


CtxFontSize = ctx_graphics_ns.class_("CtxFontSize")
@register_ctx_draw_command("font_size", CtxFontSize, CTX_FONT_SIZE_SCHEMA)
async def makeCtxFontSize(config,typeid):
   x = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").fontSize(x)]


CtxGlobalAlpha = ctx_graphics_ns.class_("CtxGlobalAlpha")
@register_ctx_draw_command("global_alpha", CtxGlobalAlpha, CTX_GLOBAL_ALPHA_SCHEMA)
async def makeCtxGlobalAlpha(config,typeid):
   global_alpha = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").globalAlpha(global_alpha)]


CtxGradientAddStopRgba = ctx_graphics_ns.class_("CtxGradientAddStopRgba")
@register_ctx_draw_command("gradient_add_stop_rgba", CtxGradientAddStopRgba, CTX_GRADIENT_ADD_STOP_RGBA_SCHEMA)
async def makeCtxGradientAddStopRgba(config,typeid):
   pos = await cg.templatable(config["pos"], [], cg.float_)
   c = await cg.get_variable(config["c"])
   a = await cg.templatable(config["a"], [], cg.float_)
   return [MockObj("it").gradientAddStopRgba(pos,c,a)]


CtxGradientAddStopString = ctx_graphics_ns.class_("CtxGradientAddStopString")
@register_ctx_draw_command("gradient_add_stop_string", CtxGradientAddStopString, CTX_GRADIENT_ADD_STOP_STRING_SCHEMA)
async def makeCtxGradientAddStopString(config,typeid):
   pos = await cg.templatable(config["pos"], [], cg.float_)
   string = await cg.templatable(config["string"], [], cg.std_string)
   return [MockObj("it").gradientAddStopString(pos,string)]


CtxGradientAddStopU8 = ctx_graphics_ns.class_("CtxGradientAddStopU8")
@register_ctx_draw_command("gradient_add_stop_u8", CtxGradientAddStopU8, CTX_GRADIENT_ADD_STOP_U8_SCHEMA)
async def makeCtxGradientAddStopU8(config,typeid):
   pos = await cg.templatable(config["pos"], [], cg.float_)
   c = await cg.get_variable(config["c"])
   a = await cg.templatable(config["a"], [], cg.uint8_t)
   return [MockObj("it").gradientAddStopU8(pos,c,a)]


CtxGray = ctx_graphics_ns.class_("CtxGray")
@register_ctx_draw_command("gray", CtxGray, CTX_GRAY_SCHEMA)
async def makeCtxGray(config,typeid):
   gray = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").gray(gray)]


CtxGrayStroke = ctx_graphics_ns.class_("CtxGrayStroke")
@register_ctx_draw_command("gray_stroke", CtxGrayStroke, CTX_GRAY_STROKE_SCHEMA)
async def makeCtxGrayStroke(config,typeid):
   gray = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").grayStroke(gray)]


CtxIdentity = ctx_graphics_ns.class_("CtxIdentity")
@register_ctx_draw_command("identity", CtxIdentity, CTX_IDENTITY_SCHEMA)
async def makeCtxIdentity(config,typeid):
   return [MockObj("it").identity()]


CtxImageSmoothing = ctx_graphics_ns.class_("CtxImageSmoothing")
@register_ctx_draw_command("image_smoothing", CtxImageSmoothing, CTX_IMAGE_SMOOTHING_SCHEMA)
async def makeCtxImageSmoothing(config,typeid):
   enabled = await cg.templatable(config, [], cg.int_)
   return [MockObj("it").imageSmoothing(enabled)]


CtxLineCap = ctx_graphics_ns.class_("CtxLineCap")
@register_ctx_draw_command("line_cap", CtxLineCap, CTX_LINE_CAP_SCHEMA)
async def makeCtxLineCap(config,typeid):
   cap = config
   return [MockObj("it").lineCap(cap)]


CtxLineDash = ctx_graphics_ns.class_("CtxLineDash")
@register_ctx_draw_command("line_dash", CtxLineDash, CTX_LINE_DASH_SCHEMA)
async def makeCtxLineDash(config,typeid):
   dashes = config
   return [MockObj("it").lineDash(dashes)]


CtxLineDashOffset = ctx_graphics_ns.class_("CtxLineDashOffset")
@register_ctx_draw_command("line_dash_offset", CtxLineDashOffset, CTX_LINE_DASH_OFFSET_SCHEMA)
async def makeCtxLineDashOffset(config,typeid):
   x = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").lineDashOffset(x)]


CtxLineHeight = ctx_graphics_ns.class_("CtxLineHeight")
@register_ctx_draw_command("line_height", CtxLineHeight, CTX_LINE_HEIGHT_SCHEMA)
async def makeCtxLineHeight(config,typeid):
   x = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").lineHeight(x)]


CtxLineJoin = ctx_graphics_ns.class_("CtxLineJoin")
@register_ctx_draw_command("line_join", CtxLineJoin, CTX_LINE_JOIN_SCHEMA)
async def makeCtxLineJoin(config,typeid):
   join = config
   return [MockObj("it").lineJoin(join)]


CtxLineTo = ctx_graphics_ns.class_("CtxLineTo")
@register_ctx_draw_command("line_to", CtxLineTo, CTX_LINE_TO_SCHEMA)
async def makeCtxLineTo(config,typeid):
   x = await cg.templatable(config["x"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   return [MockObj("it").lineTo(x,y)]


CtxLineWidth = ctx_graphics_ns.class_("CtxLineWidth")
@register_ctx_draw_command("line_width", CtxLineWidth, CTX_LINE_WIDTH_SCHEMA)
async def makeCtxLineWidth(config,typeid):
   x = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").lineWidth(x)]


CtxLinearGradient = ctx_graphics_ns.class_("CtxLinearGradient")
@register_ctx_draw_command("linear_gradient", CtxLinearGradient, CTX_LINEAR_GRADIENT_SCHEMA)
async def makeCtxLinearGradient(config,typeid):
   x0 = await cg.templatable(config["x0"], [], cg.float_)
   y0 = await cg.templatable(config["y0"], [], cg.float_)
   x1 = await cg.templatable(config["x1"], [], cg.float_)
   y1 = await cg.templatable(config["y1"], [], cg.float_)
   return [MockObj("it").linearGradient(x0,y0,x1,y1)]


CtxLogo = ctx_graphics_ns.class_("CtxLogo")
@register_ctx_draw_command("logo", CtxLogo, CTX_LOGO_SCHEMA)
async def makeCtxLogo(config,typeid):
   x = await cg.templatable(config["x"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   dim = await cg.templatable(config["dim"], [], cg.float_)
   return [MockObj("it").logo(x,y,dim)]


CtxMiterLimit = ctx_graphics_ns.class_("CtxMiterLimit")
@register_ctx_draw_command("miter_limit", CtxMiterLimit, CTX_MITER_LIMIT_SCHEMA)
async def makeCtxMiterLimit(config,typeid):
   limit = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").miterLimit(limit)]


CtxMoveTo = ctx_graphics_ns.class_("CtxMoveTo")
@register_ctx_draw_command("move_to", CtxMoveTo, CTX_MOVE_TO_SCHEMA)
async def makeCtxMoveTo(config,typeid):
   x = await cg.templatable(config["x"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   return [MockObj("it").moveTo(x,y)]


CtxPaint = ctx_graphics_ns.class_("CtxPaint")
@register_ctx_draw_command("paint", CtxPaint, CTX_PAINT_SCHEMA)
async def makeCtxPaint(config,typeid):
   return [MockObj("it").paint()]


CtxParse = ctx_graphics_ns.class_("CtxParse")
@register_ctx_draw_command("parse", CtxParse, CTX_PARSE_SCHEMA)
async def makeCtxParse(config,typeid):
   string = await cg.templatable(config, [], cg.std_string)
   return [MockObj("it").parse(string)]


CtxPreserve = ctx_graphics_ns.class_("CtxPreserve")
@register_ctx_draw_command("preserve", CtxPreserve, CTX_PRESERVE_SCHEMA)
async def makeCtxPreserve(config,typeid):
   return [MockObj("it").preserve()]


CtxQuadTo = ctx_graphics_ns.class_("CtxQuadTo")
@register_ctx_draw_command("quad_to", CtxQuadTo, CTX_QUAD_TO_SCHEMA)
async def makeCtxQuadTo(config,typeid):
   cx = await cg.templatable(config["cx"], [], cg.float_)
   cy = await cg.templatable(config["cy"], [], cg.float_)
   x = await cg.templatable(config["x"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   return [MockObj("it").quadTo(cx,cy,x,y)]


CtxRadialGradient = ctx_graphics_ns.class_("CtxRadialGradient")
@register_ctx_draw_command("radial_gradient", CtxRadialGradient, CTX_RADIAL_GRADIENT_SCHEMA)
async def makeCtxRadialGradient(config,typeid):
   x0 = await cg.templatable(config["x0"], [], cg.float_)
   y0 = await cg.templatable(config["y0"], [], cg.float_)
   r0 = await cg.templatable(config["r0"], [], cg.float_)
   x1 = await cg.templatable(config["x1"], [], cg.float_)
   y1 = await cg.templatable(config["y1"], [], cg.float_)
   r1 = await cg.templatable(config["r1"], [], cg.float_)
   return [MockObj("it").radialGradient(x0,y0,r0,x1,y1,r1)]


CtxRectangle = ctx_graphics_ns.class_("CtxRectangle")
@register_ctx_draw_command("rectangle", CtxRectangle, CTX_RECTANGLE_SCHEMA)
async def makeCtxRectangle(config,typeid):
   x0 = await cg.templatable(config["x0"], [], cg.float_)
   y0 = await cg.templatable(config["y0"], [], cg.float_)
   w = await cg.templatable(config["w"], [], cg.float_)
   h = await cg.templatable(config["h"], [], cg.float_)
   return [MockObj("it").rectangle(x0,y0,w,h)]


CtxRelArcTo = ctx_graphics_ns.class_("CtxRelArcTo")
@register_ctx_draw_command("rel_arc_to", CtxRelArcTo, CTX_REL_ARC_TO_SCHEMA)
async def makeCtxRelArcTo(config,typeid):
   x1 = await cg.templatable(config["x1"], [], cg.float_)
   y1 = await cg.templatable(config["y1"], [], cg.float_)
   x2 = await cg.templatable(config["x2"], [], cg.float_)
   y2 = await cg.templatable(config["y2"], [], cg.float_)
   radius = await cg.templatable(config["radius"], [], cg.float_)
   return [MockObj("it").relArcTo(x1,y1,x2,y2,radius)]


CtxRelCurveTo = ctx_graphics_ns.class_("CtxRelCurveTo")
@register_ctx_draw_command("rel_curve_to", CtxRelCurveTo, CTX_REL_CURVE_TO_SCHEMA)
async def makeCtxRelCurveTo(config,typeid):
   x0 = await cg.templatable(config["x0"], [], cg.float_)
   y0 = await cg.templatable(config["y0"], [], cg.float_)
   x1 = await cg.templatable(config["x1"], [], cg.float_)
   y1 = await cg.templatable(config["y1"], [], cg.float_)
   x2 = await cg.templatable(config["x2"], [], cg.float_)
   y2 = await cg.templatable(config["y2"], [], cg.float_)
   return [MockObj("it").relCurveTo(x0,y0,x1,y1,x2,y2)]


CtxRelLineTo = ctx_graphics_ns.class_("CtxRelLineTo")
@register_ctx_draw_command("rel_line_to", CtxRelLineTo, CTX_REL_LINE_TO_SCHEMA)
async def makeCtxRelLineTo(config,typeid):
   x = await cg.templatable(config["x"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   return [MockObj("it").relLineTo(x,y)]


CtxRelMoveTo = ctx_graphics_ns.class_("CtxRelMoveTo")
@register_ctx_draw_command("rel_move_to", CtxRelMoveTo, CTX_REL_MOVE_TO_SCHEMA)
async def makeCtxRelMoveTo(config,typeid):
   x = await cg.templatable(config["x"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   return [MockObj("it").relMoveTo(x,y)]


CtxRelQuadTo = ctx_graphics_ns.class_("CtxRelQuadTo")
@register_ctx_draw_command("rel_quad_to", CtxRelQuadTo, CTX_REL_QUAD_TO_SCHEMA)
async def makeCtxRelQuadTo(config,typeid):
   cx = await cg.templatable(config["cx"], [], cg.float_)
   cy = await cg.templatable(config["cy"], [], cg.float_)
   x = await cg.templatable(config["x"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   return [MockObj("it").relQuadTo(cx,cy,x,y)]


CtxResetPath = ctx_graphics_ns.class_("CtxResetPath")
@register_ctx_draw_command("reset_path", CtxResetPath, CTX_RESET_PATH_SCHEMA)
async def makeCtxResetPath(config,typeid):
   return [MockObj("it").resetPath()]


CtxRestore = ctx_graphics_ns.class_("CtxRestore")
@register_ctx_draw_command("restore", CtxRestore, CTX_RESTORE_SCHEMA)
async def makeCtxRestore(config,typeid):
   return [MockObj("it").restore()]


CtxRgb = ctx_graphics_ns.class_("CtxRgb")
@register_ctx_draw_command("rgb", CtxRgb, CTX_RGB_SCHEMA)
async def makeCtxRgb(config,typeid):
   c = await cg.get_variable(config)
   return [MockObj("it").rgb(c)]


CtxRgbStroke = ctx_graphics_ns.class_("CtxRgbStroke")
@register_ctx_draw_command("rgb_stroke", CtxRgbStroke, CTX_RGB_STROKE_SCHEMA)
async def makeCtxRgbStroke(config,typeid):
   c = await cg.get_variable(config)
   return [MockObj("it").rgbStroke(c)]


CtxRgba = ctx_graphics_ns.class_("CtxRgba")
@register_ctx_draw_command("rgba", CtxRgba, CTX_RGBA_SCHEMA)
async def makeCtxRgba(config,typeid):
   c = await cg.get_variable(config["c"])
   a = await cg.templatable(config["a"], [], cg.float_)
   return [MockObj("it").rgba(c,a)]


CtxRgba8 = ctx_graphics_ns.class_("CtxRgba8")
@register_ctx_draw_command("rgba8", CtxRgba8, CTX_RGBA8_SCHEMA)
async def makeCtxRgba8(config,typeid):
   c = await cg.get_variable(config["c"])
   a = await cg.templatable(config["a"], [], cg.uint8_t)
   return [MockObj("it").rgba8(c,a)]


CtxRgba8Stroke = ctx_graphics_ns.class_("CtxRgba8Stroke")
@register_ctx_draw_command("rgba8_stroke", CtxRgba8Stroke, CTX_RGBA8_STROKE_SCHEMA)
async def makeCtxRgba8Stroke(config,typeid):
   c = await cg.get_variable(config["c"])
   a = await cg.templatable(config["a"], [], cg.uint8_t)
   return [MockObj("it").rgba8Stroke(c,a)]


CtxRgbaStroke = ctx_graphics_ns.class_("CtxRgbaStroke")
@register_ctx_draw_command("rgba_stroke", CtxRgbaStroke, CTX_RGBA_STROKE_SCHEMA)
async def makeCtxRgbaStroke(config,typeid):
   c = await cg.get_variable(config["c"])
   a = await cg.templatable(config["a"], [], cg.float_)
   return [MockObj("it").rgbaStroke(c,a)]


CtxRotate = ctx_graphics_ns.class_("CtxRotate")
@register_ctx_draw_command("rotate", CtxRotate, CTX_ROTATE_SCHEMA)
async def makeCtxRotate(config,typeid):
   x = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").rotate(x)]


CtxRoundRectangle = ctx_graphics_ns.class_("CtxRoundRectangle")
@register_ctx_draw_command("round_rectangle", CtxRoundRectangle, CTX_ROUND_RECTANGLE_SCHEMA)
async def makeCtxRoundRectangle(config,typeid):
   x0 = await cg.templatable(config["x0"], [], cg.float_)
   y0 = await cg.templatable(config["y0"], [], cg.float_)
   w = await cg.templatable(config["w"], [], cg.float_)
   h = await cg.templatable(config["h"], [], cg.float_)
   radius = await cg.templatable(config["radius"], [], cg.float_)
   return [MockObj("it").roundRectangle(x0,y0,w,h,radius)]


CtxSave = ctx_graphics_ns.class_("CtxSave")
@register_ctx_draw_command("save", CtxSave, CTX_SAVE_SCHEMA)
async def makeCtxSave(config,typeid):
   return [MockObj("it").save()]


CtxScale = ctx_graphics_ns.class_("CtxScale")
@register_ctx_draw_command("scale", CtxScale, CTX_SCALE_SCHEMA)
async def makeCtxScale(config,typeid):
   x = await cg.templatable(config["x"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   return [MockObj("it").scale(x,y)]


CtxSetPixelU8 = ctx_graphics_ns.class_("CtxSetPixelU8")
@register_ctx_draw_command("set_pixel_u8", CtxSetPixelU8, CTX_SET_PIXEL_U8_SCHEMA)
async def makeCtxSetPixelU8(config,typeid):
   x = await cg.templatable(config["x"], [], cg.uint16_t)
   y = await cg.templatable(config["y"], [], cg.uint16_t)
   c = await cg.get_variable(config["c"])
   a = await cg.templatable(config["a"], [], cg.uint8_t)
   return [MockObj("it").setPixelU8(x,y,c,a)]


CtxSetSize = ctx_graphics_ns.class_("CtxSetSize")
@register_ctx_draw_command("set_size", CtxSetSize, CTX_SET_SIZE_SCHEMA)
async def makeCtxSetSize(config,typeid):
   width = await cg.templatable(config["width"], [], cg.int_)
   height = await cg.templatable(config["height"], [], cg.int_)
   return [MockObj("it").setSize(width,height)]


CtxShadowBlur = ctx_graphics_ns.class_("CtxShadowBlur")
@register_ctx_draw_command("shadow_blur", CtxShadowBlur, CTX_SHADOW_BLUR_SCHEMA)
async def makeCtxShadowBlur(config,typeid):
   x = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").shadowBlur(x)]


CtxShadowOffsetX = ctx_graphics_ns.class_("CtxShadowOffsetX")
@register_ctx_draw_command("shadow_offset_x", CtxShadowOffsetX, CTX_SHADOW_OFFSET_X_SCHEMA)
async def makeCtxShadowOffsetX(config,typeid):
   x = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").shadowOffsetX(x)]


CtxShadowOffsetY = ctx_graphics_ns.class_("CtxShadowOffsetY")
@register_ctx_draw_command("shadow_offset_y", CtxShadowOffsetY, CTX_SHADOW_OFFSET_Y_SCHEMA)
async def makeCtxShadowOffsetY(config,typeid):
   x = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").shadowOffsetY(x)]


CtxShadowRgba = ctx_graphics_ns.class_("CtxShadowRgba")
@register_ctx_draw_command("shadow_rgba", CtxShadowRgba, CTX_SHADOW_RGBA_SCHEMA)
async def makeCtxShadowRgba(config,typeid):
   c = await cg.get_variable(config["c"])
   a = await cg.templatable(config["a"], [], cg.float_)
   return [MockObj("it").shadowRgba(c,a)]


CtxSourceTransform = ctx_graphics_ns.class_("CtxSourceTransform")
@register_ctx_draw_command("source_transform", CtxSourceTransform, CTX_SOURCE_TRANSFORM_SCHEMA)
async def makeCtxSourceTransform(config,typeid):
   a = await cg.templatable(config["a"], [], cg.float_)
   b = await cg.templatable(config["b"], [], cg.float_)
   c = await cg.templatable(config["c"], [], cg.float_)
   d = await cg.templatable(config["d"], [], cg.float_)
   e = await cg.templatable(config["e"], [], cg.float_)
   f = await cg.templatable(config["f"], [], cg.float_)
   g = await cg.templatable(config["g"], [], cg.float_)
   h = await cg.templatable(config["h"], [], cg.float_)
   i = await cg.templatable(config["i"], [], cg.float_)
   return [MockObj("it").sourceTransform(a,b,c,d,e,f,g,h,i)]


CtxStartGroup = ctx_graphics_ns.class_("CtxStartGroup")
@register_ctx_draw_command("start_group", CtxStartGroup, CTX_START_GROUP_SCHEMA)
async def makeCtxStartGroup(config,typeid):
   return [MockObj("it").startGroup()]


CtxStroke = ctx_graphics_ns.class_("CtxStroke")
@register_ctx_draw_command("stroke", CtxStroke, CTX_STROKE_SCHEMA)
async def makeCtxStroke(config,typeid):
   return [MockObj("it").stroke()]


CtxStrokePos = ctx_graphics_ns.class_("CtxStrokePos")
@register_ctx_draw_command("stroke_pos", CtxStrokePos, CTX_STROKE_POS_SCHEMA)
async def makeCtxStrokePos(config,typeid):
   x = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").strokePos(x)]


CtxStrokeSource = ctx_graphics_ns.class_("CtxStrokeSource")
@register_ctx_draw_command("stroke_source", CtxStrokeSource, CTX_STROKE_SOURCE_SCHEMA)
async def makeCtxStrokeSource(config,typeid):
   return [MockObj("it").strokeSource()]


CtxText = ctx_graphics_ns.class_("CtxText")
@register_ctx_draw_command("text", CtxText, CTX_TEXT_SCHEMA)
async def makeCtxText(config,typeid):
   string = await cg.templatable(config, [], cg.std_string)
   return [MockObj("it").text(string)]


CtxTextAlign = ctx_graphics_ns.class_("CtxTextAlign")
@register_ctx_draw_command("text_align", CtxTextAlign, CTX_TEXT_ALIGN_SCHEMA)
async def makeCtxTextAlign(config,typeid):
   text_align = config
   return [MockObj("it").textAlign(text_align)]


CtxTextBaseline = ctx_graphics_ns.class_("CtxTextBaseline")
@register_ctx_draw_command("text_baseline", CtxTextBaseline, CTX_TEXT_BASELINE_SCHEMA)
async def makeCtxTextBaseline(config,typeid):
   text_baseline = config
   return [MockObj("it").textBaseline(text_baseline)]


CtxTextDirection = ctx_graphics_ns.class_("CtxTextDirection")
@register_ctx_draw_command("text_direction", CtxTextDirection, CTX_TEXT_DIRECTION_SCHEMA)
async def makeCtxTextDirection(config,typeid):
   text_direction = config
   return [MockObj("it").textDirection(text_direction)]


CtxTexture = ctx_graphics_ns.class_("CtxTexture")
@register_ctx_draw_command("texture", CtxTexture, CTX_TEXTURE_SCHEMA)
async def makeCtxTexture(config,typeid):
   eid = await cg.templatable(config["eid"], [], cg.std_string)
   x = await cg.templatable(config["x"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   return [MockObj("it").texture(eid,x,y)]


CtxTranslate = ctx_graphics_ns.class_("CtxTranslate")
@register_ctx_draw_command("translate", CtxTranslate, CTX_TRANSLATE_SCHEMA)
async def makeCtxTranslate(config,typeid):
   x = await cg.templatable(config["x"], [], cg.float_)
   y = await cg.templatable(config["y"], [], cg.float_)
   return [MockObj("it").translate(x,y)]


CtxViewBox = ctx_graphics_ns.class_("CtxViewBox")
@register_ctx_draw_command("view_box", CtxViewBox, CTX_VIEW_BOX_SCHEMA)
async def makeCtxViewBox(config,typeid):
   x0 = await cg.templatable(config["x0"], [], cg.float_)
   y0 = await cg.templatable(config["y0"], [], cg.float_)
   w = await cg.templatable(config["w"], [], cg.float_)
   h = await cg.templatable(config["h"], [], cg.float_)
   return [MockObj("it").viewBox(x0,y0,w,h)]


CtxWrapLeft = ctx_graphics_ns.class_("CtxWrapLeft")
@register_ctx_draw_command("wrap_left", CtxWrapLeft, CTX_WRAP_LEFT_SCHEMA)
async def makeCtxWrapLeft(config,typeid):
   x = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").wrapLeft(x)]


CtxWrapRight = ctx_graphics_ns.class_("CtxWrapRight")
@register_ctx_draw_command("wrap_right", CtxWrapRight, CTX_WRAP_RIGHT_SCHEMA)
async def makeCtxWrapRight(config,typeid):
   x = await cg.templatable(config, [], cg.float_)
   return [MockObj("it").wrapRight(x)]

