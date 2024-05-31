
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
from esphome.cpp_generator import ArrayInitializer, LambdaExpression, MockObj, StructInitializer
from esphome.cpp_helpers import extract_registry_entry_config
from esphome.cpp_types import EntityBase
from esphome.helpers import cpp_string_escape, snake_case
from esphome.util import Registry, run_external_process
from esphome.components.image import Image_               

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
                                       

CtxFlags = ctx_graphics_ns.enum("CtxFlags")
ENUM_CTX_FLAGS = {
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
}


CtxFillRule = ctx_graphics_ns.enum("CtxFillRule")
ENUM_CTX_FILL_RULE = {
  "winding": CtxFillRule.CTX_FILL_RULE_WINDING,
  "even_odd": CtxFillRule.CTX_FILL_RULE_EVEN_ODD,
}


CtxCompositingMode = ctx_graphics_ns.enum("CtxCompositingMode")
ENUM_CTX_COMPOSITING_MODE = {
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
ENUM_CTX_BLEND = {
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


CtxLineJoin = ctx_graphics_ns.enum("CtxLineJoin")
ENUM_CTX_LINE_JOIN = {
  "bevel": CtxLineJoin.CTX_JOIN_BEVEL,
  "round": CtxLineJoin.CTX_JOIN_ROUND,
  "miter": CtxLineJoin.CTX_JOIN_MITER,
}


CtxLineCap = ctx_graphics_ns.enum("CtxLineCap")
ENUM_CTX_LINE_CAP = {
  "none": CtxLineCap.CTX_CAP_NONE,
  "round": CtxLineCap.CTX_CAP_ROUND,
  "square": CtxLineCap.CTX_CAP_SQUARE,
}


CtxExtend = ctx_graphics_ns.enum("CtxExtend")
ENUM_CTX_EXTEND = {
  "none": CtxExtend.CTX_EXTEND_NONE,
  "repeat": CtxExtend.CTX_EXTEND_REPEAT,
  "reflect": CtxExtend.CTX_EXTEND_REFLECT,
  "pad": CtxExtend.CTX_EXTEND_PAD,
}


CtxTextBaseline = ctx_graphics_ns.enum("CtxTextBaseline")
ENUM_CTX_TEXT_BASELINE = {
  "alphabetic": CtxTextBaseline.CTX_TEXT_BASELINE_ALPHABETIC,
  "top": CtxTextBaseline.CTX_TEXT_BASELINE_TOP,
  "hanging": CtxTextBaseline.CTX_TEXT_BASELINE_HANGING,
  "middle": CtxTextBaseline.CTX_TEXT_BASELINE_MIDDLE,
  "ideographic": CtxTextBaseline.CTX_TEXT_BASELINE_IDEOGRAPHIC,
  "bottom": CtxTextBaseline.CTX_TEXT_BASELINE_BOTTOM,
}


CtxTextAlign = ctx_graphics_ns.enum("CtxTextAlign")
ENUM_CTX_TEXT_ALIGN = {
  "start": CtxTextAlign.CTX_TEXT_ALIGN_START,
  "end": CtxTextAlign.CTX_TEXT_ALIGN_END,
  "justify": CtxTextAlign.CTX_TEXT_ALIGN_JUSTIFY,
  "center": CtxTextAlign.CTX_TEXT_ALIGN_CENTER,
  "left": CtxTextAlign.CTX_TEXT_ALIGN_LEFT,
  "right": CtxTextAlign.CTX_TEXT_ALIGN_RIGHT,
}


CtxTextDirection = ctx_graphics_ns.enum("CtxTextDirection")
ENUM_CTX_TEXT_DIRECTION = {
  "inherit": CtxTextDirection.CTX_TEXT_DIRECTION_INHERIT,
  "ltr": CtxTextDirection.CTX_TEXT_DIRECTION_LTR,
  "rtl": CtxTextDirection.CTX_TEXT_DIRECTION_RTL,
}


CtxColorModel = ctx_graphics_ns.enum("CtxColorModel")
ENUM_CTX_COLOR_MODEL = {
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


WrapLeft = ctx_graphics_ns.class_("WrapLeft")
WRAP_LEFT_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
})
@register_ctx_draw_command("wrap_left", WrapLeft, WRAP_LEFT_SCHEMA)
async def makeWrapLeft(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]))


WrapRight = ctx_graphics_ns.class_("WrapRight")
WRAP_RIGHT_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
})
@register_ctx_draw_command("wrap_right", WrapRight, WRAP_RIGHT_SCHEMA)
async def makeWrapRight(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]))


LineHeight = ctx_graphics_ns.class_("LineHeight")
LINE_HEIGHT_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
})
@register_ctx_draw_command("line_height", LineHeight, LINE_HEIGHT_SCHEMA)
async def makeLineHeight(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]))


BeginPath = ctx_graphics_ns.class_("BeginPath")
BEGIN_PATH_SCHEMA = cv.Schema({
})
@register_ctx_draw_command("begin_path", BeginPath, BEGIN_PATH_SCHEMA)
async def makeBeginPath(config,typeid):
  return cg.StructInitializer(typeid.type)


Save = ctx_graphics_ns.class_("Save")
SAVE_SCHEMA = cv.Schema({
})
@register_ctx_draw_command("save", Save, SAVE_SCHEMA)
async def makeSave(config,typeid):
  return cg.StructInitializer(typeid.type)


Restore = ctx_graphics_ns.class_("Restore")
RESTORE_SCHEMA = cv.Schema({
})
@register_ctx_draw_command("restore", Restore, RESTORE_SCHEMA)
async def makeRestore(config,typeid):
  return cg.StructInitializer(typeid.type)


StartGroup = ctx_graphics_ns.class_("StartGroup")
START_GROUP_SCHEMA = cv.Schema({
})
@register_ctx_draw_command("start_group", StartGroup, START_GROUP_SCHEMA)
async def makeStartGroup(config,typeid):
  return cg.StructInitializer(typeid.type)


EndGroup = ctx_graphics_ns.class_("EndGroup")
END_GROUP_SCHEMA = cv.Schema({
})
@register_ctx_draw_command("end_group", EndGroup, END_GROUP_SCHEMA)
async def makeEndGroup(config,typeid):
  return cg.StructInitializer(typeid.type)


Clip = ctx_graphics_ns.class_("Clip")
CLIP_SCHEMA = cv.Schema({
})
@register_ctx_draw_command("clip", Clip, CLIP_SCHEMA)
async def makeClip(config,typeid):
  return cg.StructInitializer(typeid.type)


ImageSmoothing = ctx_graphics_ns.class_("ImageSmoothing")
IMAGE_SMOOTHING_SCHEMA = cv.Schema({
  cv.Required("enabled"): cv.int_,
})
@register_ctx_draw_command("image_smoothing", ImageSmoothing, IMAGE_SMOOTHING_SCHEMA)
async def makeImageSmoothing(config,typeid):
  return cg.StructInitializer(typeid.type, ("enabled", config["enabled"]))


LineTo = ctx_graphics_ns.class_("LineTo")
LINE_TO_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
})
@register_ctx_draw_command("line_to", LineTo, LINE_TO_SCHEMA)
async def makeLineTo(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]),("y", config["y"]))


MoveTo = ctx_graphics_ns.class_("MoveTo")
MOVE_TO_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
})
@register_ctx_draw_command("move_to", MoveTo, MOVE_TO_SCHEMA)
async def makeMoveTo(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]),("y", config["y"]))


CurveTo = ctx_graphics_ns.class_("CurveTo")
CURVE_TO_SCHEMA = cv.Schema({
  cv.Required("cx0"): cv.float_,
  cv.Required("cy0"): cv.float_,
  cv.Required("cx1"): cv.float_,
  cv.Required("cy1"): cv.float_,
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
})
@register_ctx_draw_command("curve_to", CurveTo, CURVE_TO_SCHEMA)
async def makeCurveTo(config,typeid):
  return cg.StructInitializer(typeid.type, ("cx0", config["cx0"]),("cy0", config["cy0"]),("cx1", config["cx1"]),("cy1", config["cy1"]),("x", config["x"]),("y", config["y"]))


QuadTo = ctx_graphics_ns.class_("QuadTo")
QUAD_TO_SCHEMA = cv.Schema({
  cv.Required("cx"): cv.float_,
  cv.Required("cy"): cv.float_,
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
})
@register_ctx_draw_command("quad_to", QuadTo, QUAD_TO_SCHEMA)
async def makeQuadTo(config,typeid):
  return cg.StructInitializer(typeid.type, ("cx", config["cx"]),("cy", config["cy"]),("x", config["x"]),("y", config["y"]))


Arc = ctx_graphics_ns.class_("Arc")
ARC_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
  cv.Required("radius"): cv.float_,
  cv.Required("angle1"): cv.float_,
  cv.Required("angle2"): cv.float_,
  cv.Required("direction"): cv.int_,
})
@register_ctx_draw_command("arc", Arc, ARC_SCHEMA)
async def makeArc(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]),("y", config["y"]),("radius", config["radius"]),("angle1", config["angle1"]),("angle2", config["angle2"]),("direction", config["direction"]))


ArcTo = ctx_graphics_ns.class_("ArcTo")
ARC_TO_SCHEMA = cv.Schema({
  cv.Required("x1"): cv.float_,
  cv.Required("y1"): cv.float_,
  cv.Required("x2"): cv.float_,
  cv.Required("y2"): cv.float_,
  cv.Required("radius"): cv.float_,
})
@register_ctx_draw_command("arc_to", ArcTo, ARC_TO_SCHEMA)
async def makeArcTo(config,typeid):
  return cg.StructInitializer(typeid.type, ("x1", config["x1"]),("y1", config["y1"]),("x2", config["x2"]),("y2", config["y2"]),("radius", config["radius"]))


RelArcTo = ctx_graphics_ns.class_("RelArcTo")
REL_ARC_TO_SCHEMA = cv.Schema({
  cv.Required("x1"): cv.float_,
  cv.Required("y1"): cv.float_,
  cv.Required("x2"): cv.float_,
  cv.Required("y2"): cv.float_,
  cv.Required("radius"): cv.float_,
})
@register_ctx_draw_command("rel_arc_to", RelArcTo, REL_ARC_TO_SCHEMA)
async def makeRelArcTo(config,typeid):
  return cg.StructInitializer(typeid.type, ("x1", config["x1"]),("y1", config["y1"]),("x2", config["x2"]),("y2", config["y2"]),("radius", config["radius"]))


Rectangle = ctx_graphics_ns.class_("Rectangle")
RECTANGLE_SCHEMA = cv.Schema({
  cv.Required("x0"): cv.float_,
  cv.Required("y0"): cv.float_,
  cv.Required("w"): cv.float_,
  cv.Required("h"): cv.float_,
})
@register_ctx_draw_command("rectangle", Rectangle, RECTANGLE_SCHEMA)
async def makeRectangle(config,typeid):
  return cg.StructInitializer(typeid.type, ("x0", config["x0"]),("y0", config["y0"]),("w", config["w"]),("h", config["h"]))


RoundRectangle = ctx_graphics_ns.class_("RoundRectangle")
ROUND_RECTANGLE_SCHEMA = cv.Schema({
  cv.Required("x0"): cv.float_,
  cv.Required("y0"): cv.float_,
  cv.Required("w"): cv.float_,
  cv.Required("h"): cv.float_,
  cv.Required("radius"): cv.float_,
})
@register_ctx_draw_command("round_rectangle", RoundRectangle, ROUND_RECTANGLE_SCHEMA)
async def makeRoundRectangle(config,typeid):
  return cg.StructInitializer(typeid.type, ("x0", config["x0"]),("y0", config["y0"]),("w", config["w"]),("h", config["h"]),("radius", config["radius"]))


RelLineTo = ctx_graphics_ns.class_("RelLineTo")
REL_LINE_TO_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
})
@register_ctx_draw_command("rel_line_to", RelLineTo, REL_LINE_TO_SCHEMA)
async def makeRelLineTo(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]),("y", config["y"]))


RelMoveTo = ctx_graphics_ns.class_("RelMoveTo")
REL_MOVE_TO_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
})
@register_ctx_draw_command("rel_move_to", RelMoveTo, REL_MOVE_TO_SCHEMA)
async def makeRelMoveTo(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]),("y", config["y"]))


RelCurveTo = ctx_graphics_ns.class_("RelCurveTo")
REL_CURVE_TO_SCHEMA = cv.Schema({
  cv.Required("x0"): cv.float_,
  cv.Required("y0"): cv.float_,
  cv.Required("x1"): cv.float_,
  cv.Required("y1"): cv.float_,
  cv.Required("x2"): cv.float_,
  cv.Required("y2"): cv.float_,
})
@register_ctx_draw_command("rel_curve_to", RelCurveTo, REL_CURVE_TO_SCHEMA)
async def makeRelCurveTo(config,typeid):
  return cg.StructInitializer(typeid.type, ("x0", config["x0"]),("y0", config["y0"]),("x1", config["x1"]),("y1", config["y1"]),("x2", config["x2"]),("y2", config["y2"]))


RelQuadTo = ctx_graphics_ns.class_("RelQuadTo")
REL_QUAD_TO_SCHEMA = cv.Schema({
  cv.Required("cx"): cv.float_,
  cv.Required("cy"): cv.float_,
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
})
@register_ctx_draw_command("rel_quad_to", RelQuadTo, REL_QUAD_TO_SCHEMA)
async def makeRelQuadTo(config,typeid):
  return cg.StructInitializer(typeid.type, ("cx", config["cx"]),("cy", config["cy"]),("x", config["x"]),("y", config["y"]))


ClosePath = ctx_graphics_ns.class_("ClosePath")
CLOSE_PATH_SCHEMA = cv.Schema({
})
@register_ctx_draw_command("close_path", ClosePath, CLOSE_PATH_SCHEMA)
async def makeClosePath(config,typeid):
  return cg.StructInitializer(typeid.type)


Fill = ctx_graphics_ns.class_("Fill")
FILL_SCHEMA = cv.Schema({
})
@register_ctx_draw_command("fill", Fill, FILL_SCHEMA)
async def makeFill(config,typeid):
  return cg.StructInitializer(typeid.type)


Stroke = ctx_graphics_ns.class_("Stroke")
STROKE_SCHEMA = cv.Schema({
})
@register_ctx_draw_command("stroke", Stroke, STROKE_SCHEMA)
async def makeStroke(config,typeid):
  return cg.StructInitializer(typeid.type)


Paint = ctx_graphics_ns.class_("Paint")
PAINT_SCHEMA = cv.Schema({
})
@register_ctx_draw_command("paint", Paint, PAINT_SCHEMA)
async def makePaint(config,typeid):
  return cg.StructInitializer(typeid.type)


Preserve = ctx_graphics_ns.class_("Preserve")
PRESERVE_SCHEMA = cv.Schema({
})
@register_ctx_draw_command("preserve", Preserve, PRESERVE_SCHEMA)
async def makePreserve(config,typeid):
  return cg.StructInitializer(typeid.type)


Identity = ctx_graphics_ns.class_("Identity")
IDENTITY_SCHEMA = cv.Schema({
})
@register_ctx_draw_command("identity", Identity, IDENTITY_SCHEMA)
async def makeIdentity(config,typeid):
  return cg.StructInitializer(typeid.type)


Scale = ctx_graphics_ns.class_("Scale")
SCALE_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
})
@register_ctx_draw_command("scale", Scale, SCALE_SCHEMA)
async def makeScale(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]),("y", config["y"]))


Translate = ctx_graphics_ns.class_("Translate")
TRANSLATE_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
})
@register_ctx_draw_command("translate", Translate, TRANSLATE_SCHEMA)
async def makeTranslate(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]),("y", config["y"]))


Rotate = ctx_graphics_ns.class_("Rotate")
ROTATE_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
})
@register_ctx_draw_command("rotate", Rotate, ROTATE_SCHEMA)
async def makeRotate(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]))


ApplyTransform = ctx_graphics_ns.class_("ApplyTransform")
APPLY_TRANSFORM_SCHEMA = cv.Schema({
  cv.Required("a"): cv.float_,
  cv.Required("b"): cv.float_,
  cv.Required("c"): cv.float_,
  cv.Required("d"): cv.float_,
  cv.Required("e"): cv.float_,
  cv.Required("f"): cv.float_,
  cv.Required("g"): cv.float_,
  cv.Required("h"): cv.float_,
  cv.Required("i"): cv.float_,
})
@register_ctx_draw_command("apply_transform", ApplyTransform, APPLY_TRANSFORM_SCHEMA)
async def makeApplyTransform(config,typeid):
  return cg.StructInitializer(typeid.type, ("a", config["a"]),("b", config["b"]),("c", config["c"]),("d", config["d"]),("e", config["e"]),("f", config["f"]),("g", config["g"]),("h", config["h"]),("i", config["i"]))


SetTransform = ctx_graphics_ns.class_("SetTransform")
SET_TRANSFORM_SCHEMA = cv.Schema({
  cv.Required("a"): cv.float_,
  cv.Required("b"): cv.float_,
  cv.Required("c"): cv.float_,
  cv.Required("d"): cv.float_,
  cv.Required("e"): cv.float_,
  cv.Required("f"): cv.float_,
  cv.Required("g"): cv.float_,
  cv.Required("h"): cv.float_,
  cv.Required("i"): cv.float_,
})
@register_ctx_draw_command("set_transform", SetTransform, SET_TRANSFORM_SCHEMA)
async def makeSetTransform(config,typeid):
  return cg.StructInitializer(typeid.type, ("a", config["a"]),("b", config["b"]),("c", config["c"]),("d", config["d"]),("e", config["e"]),("f", config["f"]),("g", config["g"]),("h", config["h"]),("i", config["i"]))


MiterLimit = ctx_graphics_ns.class_("MiterLimit")
MITER_LIMIT_SCHEMA = cv.Schema({
  cv.Required("limit"): cv.float_,
})
@register_ctx_draw_command("miter_limit", MiterLimit, MITER_LIMIT_SCHEMA)
async def makeMiterLimit(config,typeid):
  return cg.StructInitializer(typeid.type, ("limit", config["limit"]))


LineWidth = ctx_graphics_ns.class_("LineWidth")
LINE_WIDTH_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
})
@register_ctx_draw_command("line_width", LineWidth, LINE_WIDTH_SCHEMA)
async def makeLineWidth(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]))


LineDashOffset = ctx_graphics_ns.class_("LineDashOffset")
LINE_DASH_OFFSET_SCHEMA = cv.Schema({
  cv.Required("line_dash"): cv.float_,
})
@register_ctx_draw_command("line_dash_offset", LineDashOffset, LINE_DASH_OFFSET_SCHEMA)
async def makeLineDashOffset(config,typeid):
  return cg.StructInitializer(typeid.type, ("line_dash", config["line_dash"]))


LineDash = ctx_graphics_ns.class_("LineDash")
LINE_DASH_SCHEMA = cv.Schema({
  cv.Required("dashes"): cv.ensure_list(cv.float_),
  cv.Required("count"): cv.int_,
})
@register_ctx_draw_command("line_dash", LineDash, LINE_DASH_SCHEMA)
async def makeLineDash(config,typeid):
  return cg.StructInitializer(typeid.type, ("dashes", config["dashes"]),("count", config["count"]))


FontSize = ctx_graphics_ns.class_("FontSize")
FONT_SIZE_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
})
@register_ctx_draw_command("font_size", FontSize, FONT_SIZE_SCHEMA)
async def makeFontSize(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]))


Font = ctx_graphics_ns.class_("Font")
FONT_SCHEMA = cv.Schema({
  cv.Required("font"): cv.templatable(cv.string),
})
@register_ctx_draw_command("font", Font, FONT_SCHEMA)
async def makeFont(config,typeid):
  return cg.StructInitializer(typeid.type, ("font", await cg.templatable(config["font"], [], cg.std_string)))


FontFamily = ctx_graphics_ns.class_("FontFamily")
FONT_FAMILY_SCHEMA = cv.Schema({
  cv.Required("font_family"): cv.templatable(cv.string),
})
@register_ctx_draw_command("font_family", FontFamily, FONT_FAMILY_SCHEMA)
async def makeFontFamily(config,typeid):
  return cg.StructInitializer(typeid.type, ("font_family", await cg.templatable(config["font_family"], [], cg.std_string)))


Parse = ctx_graphics_ns.class_("Parse")
PARSE_SCHEMA = cv.Schema({
  cv.Required("string"): cv.templatable(cv.string),
})
@register_ctx_draw_command("parse", Parse, PARSE_SCHEMA)
async def makeParse(config,typeid):
  return cg.StructInitializer(typeid.type, ("string", await cg.templatable(config["string"], [], cg.std_string)))


ShadowRgba = ctx_graphics_ns.class_("ShadowRgba")
SHADOW_RGBA_SCHEMA = cv.Schema({
  cv.Required("r"): cv.float_,
  cv.Required("g"): cv.float_,
  cv.Required("b"): cv.float_,
  cv.Required("a"): cv.float_,
})
@register_ctx_draw_command("shadow_rgba", ShadowRgba, SHADOW_RGBA_SCHEMA)
async def makeShadowRgba(config,typeid):
  return cg.StructInitializer(typeid.type, ("r", config["r"]),("g", config["g"]),("b", config["b"]),("a", config["a"]))


ShadowBlur = ctx_graphics_ns.class_("ShadowBlur")
SHADOW_BLUR_SCHEMA = cv.Schema({
  cv.Required("stddev_x_2"): cv.float_,
})
@register_ctx_draw_command("shadow_blur", ShadowBlur, SHADOW_BLUR_SCHEMA)
async def makeShadowBlur(config,typeid):
  return cg.StructInitializer(typeid.type, ("stddev_x_2", config["stddev_x_2"]))


ShadowOffsetX = ctx_graphics_ns.class_("ShadowOffsetX")
SHADOW_OFFSET_X_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
})
@register_ctx_draw_command("shadow_offset_x", ShadowOffsetX, SHADOW_OFFSET_X_SCHEMA)
async def makeShadowOffsetX(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]))


ShadowOffsetY = ctx_graphics_ns.class_("ShadowOffsetY")
SHADOW_OFFSET_Y_SCHEMA = cv.Schema({
  cv.Required("y"): cv.float_,
})
@register_ctx_draw_command("shadow_offset_y", ShadowOffsetY, SHADOW_OFFSET_Y_SCHEMA)
async def makeShadowOffsetY(config,typeid):
  return cg.StructInitializer(typeid.type, ("y", config["y"]))


SetPixelU8 = ctx_graphics_ns.class_("SetPixelU8")
SET_PIXEL_U8_SCHEMA = cv.Schema({
  cv.Required("x"): cv.uint16_t,
  cv.Required("y"): cv.uint16_t,
  cv.Required("r"): cv.uint8_t,
  cv.Required("g"): cv.uint8_t,
  cv.Required("b"): cv.uint8_t,
  cv.Required("a"): cv.uint8_t,
})
@register_ctx_draw_command("set_pixel_u8", SetPixelU8, SET_PIXEL_U8_SCHEMA)
async def makeSetPixelU8(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]),("y", config["y"]),("r", config["r"]),("g", config["g"]),("b", config["b"]),("a", config["a"]))


GlobalAlpha = ctx_graphics_ns.class_("GlobalAlpha")
GLOBAL_ALPHA_SCHEMA = cv.Schema({
  cv.Required("global_alpha"): cv.float_,
})
@register_ctx_draw_command("global_alpha", GlobalAlpha, GLOBAL_ALPHA_SCHEMA)
async def makeGlobalAlpha(config,typeid):
  return cg.StructInitializer(typeid.type, ("global_alpha", config["global_alpha"]))


StrokeSource = ctx_graphics_ns.class_("StrokeSource")
STROKE_SOURCE_SCHEMA = cv.Schema({
})
@register_ctx_draw_command("stroke_source", StrokeSource, STROKE_SOURCE_SCHEMA)
async def makeStrokeSource(config,typeid):
  return cg.StructInitializer(typeid.type)


RgbaStroke = ctx_graphics_ns.class_("RgbaStroke")
RGBA_STROKE_SCHEMA = cv.Schema({
  cv.Required("r"): cv.float_,
  cv.Required("g"): cv.float_,
  cv.Required("b"): cv.float_,
  cv.Required("a"): cv.float_,
})
@register_ctx_draw_command("rgba_stroke", RgbaStroke, RGBA_STROKE_SCHEMA)
async def makeRgbaStroke(config,typeid):
  return cg.StructInitializer(typeid.type, ("r", config["r"]),("g", config["g"]),("b", config["b"]),("a", config["a"]))


RgbStroke = ctx_graphics_ns.class_("RgbStroke")
RGB_STROKE_SCHEMA = cv.Schema({
  cv.Required("r"): cv.float_,
  cv.Required("g"): cv.float_,
  cv.Required("b"): cv.float_,
})
@register_ctx_draw_command("rgb_stroke", RgbStroke, RGB_STROKE_SCHEMA)
async def makeRgbStroke(config,typeid):
  return cg.StructInitializer(typeid.type, ("r", config["r"]),("g", config["g"]),("b", config["b"]))


Rgba8Stroke = ctx_graphics_ns.class_("Rgba8Stroke")
RGBA8_STROKE_SCHEMA = cv.Schema({
  cv.Required("r"): cv.uint8_t,
  cv.Required("g"): cv.uint8_t,
  cv.Required("b"): cv.uint8_t,
  cv.Required("a"): cv.uint8_t,
})
@register_ctx_draw_command("rgba8_stroke", Rgba8Stroke, RGBA8_STROKE_SCHEMA)
async def makeRgba8Stroke(config,typeid):
  return cg.StructInitializer(typeid.type, ("r", config["r"]),("g", config["g"]),("b", config["b"]),("a", config["a"]))


GrayStroke = ctx_graphics_ns.class_("GrayStroke")
GRAY_STROKE_SCHEMA = cv.Schema({
  cv.Required("gray"): cv.float_,
})
@register_ctx_draw_command("gray_stroke", GrayStroke, GRAY_STROKE_SCHEMA)
async def makeGrayStroke(config,typeid):
  return cg.StructInitializer(typeid.type, ("gray", config["gray"]))


Rgba = ctx_graphics_ns.class_("Rgba")
RGBA_SCHEMA = cv.Schema({
  cv.Required("r"): cv.float_,
  cv.Required("g"): cv.float_,
  cv.Required("b"): cv.float_,
  cv.Required("a"): cv.float_,
})
@register_ctx_draw_command("rgba", Rgba, RGBA_SCHEMA)
async def makeRgba(config,typeid):
  return cg.StructInitializer(typeid.type, ("r", config["r"]),("g", config["g"]),("b", config["b"]),("a", config["a"]))


Rgb = ctx_graphics_ns.class_("Rgb")
RGB_SCHEMA = cv.Schema({
  cv.Required("r"): cv.float_,
  cv.Required("g"): cv.float_,
  cv.Required("b"): cv.float_,
})
@register_ctx_draw_command("rgb", Rgb, RGB_SCHEMA)
async def makeRgb(config,typeid):
  return cg.StructInitializer(typeid.type, ("r", config["r"]),("g", config["g"]),("b", config["b"]))


Rgba8 = ctx_graphics_ns.class_("Rgba8")
RGBA8_SCHEMA = cv.Schema({
  cv.Required("r"): cv.uint8_t,
  cv.Required("g"): cv.uint8_t,
  cv.Required("b"): cv.uint8_t,
  cv.Required("a"): cv.uint8_t,
})
@register_ctx_draw_command("rgba8", Rgba8, RGBA8_SCHEMA)
async def makeRgba8(config,typeid):
  return cg.StructInitializer(typeid.type, ("r", config["r"]),("g", config["g"]),("b", config["b"]),("a", config["a"]))


Gray = ctx_graphics_ns.class_("Gray")
GRAY_SCHEMA = cv.Schema({
  cv.Required("gray"): cv.float_,
})
@register_ctx_draw_command("gray", Gray, GRAY_SCHEMA)
async def makeGray(config,typeid):
  return cg.StructInitializer(typeid.type, ("gray", config["gray"]))


LinearGradient = ctx_graphics_ns.class_("LinearGradient")
LINEAR_GRADIENT_SCHEMA = cv.Schema({
  cv.Required("x0"): cv.float_,
  cv.Required("y0"): cv.float_,
  cv.Required("x1"): cv.float_,
  cv.Required("y1"): cv.float_,
})
@register_ctx_draw_command("linear_gradient", LinearGradient, LINEAR_GRADIENT_SCHEMA)
async def makeLinearGradient(config,typeid):
  return cg.StructInitializer(typeid.type, ("x0", config["x0"]),("y0", config["y0"]),("x1", config["x1"]),("y1", config["y1"]))


RadialGradient = ctx_graphics_ns.class_("RadialGradient")
RADIAL_GRADIENT_SCHEMA = cv.Schema({
  cv.Required("x0"): cv.float_,
  cv.Required("y0"): cv.float_,
  cv.Required("r0"): cv.float_,
  cv.Required("x1"): cv.float_,
  cv.Required("y1"): cv.float_,
  cv.Required("r1"): cv.float_,
})
@register_ctx_draw_command("radial_gradient", RadialGradient, RADIAL_GRADIENT_SCHEMA)
async def makeRadialGradient(config,typeid):
  return cg.StructInitializer(typeid.type, ("x0", config["x0"]),("y0", config["y0"]),("r0", config["r0"]),("x1", config["x1"]),("y1", config["y1"]),("r1", config["r1"]))


ConicGradient = ctx_graphics_ns.class_("ConicGradient")
CONIC_GRADIENT_SCHEMA = cv.Schema({
  cv.Required("cx"): cv.float_,
  cv.Required("cy"): cv.float_,
  cv.Required("start_angle"): cv.float_,
  cv.Required("cycles"): cv.float_,
})
@register_ctx_draw_command("conic_gradient", ConicGradient, CONIC_GRADIENT_SCHEMA)
async def makeConicGradient(config,typeid):
  return cg.StructInitializer(typeid.type, ("cx", config["cx"]),("cy", config["cy"]),("start_angle", config["start_angle"]),("cycles", config["cycles"]))


GradientAddStop = ctx_graphics_ns.class_("GradientAddStop")
GRADIENT_ADD_STOP_SCHEMA = cv.Schema({
  cv.Required("pos"): cv.float_,
  cv.Required("r"): cv.float_,
  cv.Required("g"): cv.float_,
  cv.Required("b"): cv.float_,
  cv.Required("a"): cv.float_,
})
@register_ctx_draw_command("gradient_add_stop", GradientAddStop, GRADIENT_ADD_STOP_SCHEMA)
async def makeGradientAddStop(config,typeid):
  return cg.StructInitializer(typeid.type, ("pos", config["pos"]),("r", config["r"]),("g", config["g"]),("b", config["b"]),("a", config["a"]))


GradientAddStopU8 = ctx_graphics_ns.class_("GradientAddStopU8")
GRADIENT_ADD_STOP_U8_SCHEMA = cv.Schema({
  cv.Required("pos"): cv.float_,
  cv.Required("r"): cv.uint8_t,
  cv.Required("g"): cv.uint8_t,
  cv.Required("b"): cv.uint8_t,
  cv.Required("a"): cv.uint8_t,
})
@register_ctx_draw_command("gradient_add_stop_u8", GradientAddStopU8, GRADIENT_ADD_STOP_U8_SCHEMA)
async def makeGradientAddStopU8(config,typeid):
  return cg.StructInitializer(typeid.type, ("pos", config["pos"]),("r", config["r"]),("g", config["g"]),("b", config["b"]),("a", config["a"]))


SourceTransform = ctx_graphics_ns.class_("SourceTransform")
SOURCE_TRANSFORM_SCHEMA = cv.Schema({
  cv.Required("a"): cv.float_,
  cv.Required("b"): cv.float_,
  cv.Required("c"): cv.float_,
  cv.Required("d"): cv.float_,
  cv.Required("e"): cv.float_,
  cv.Required("f"): cv.float_,
  cv.Required("g"): cv.float_,
  cv.Required("h"): cv.float_,
  cv.Required("i"): cv.float_,
})
@register_ctx_draw_command("source_transform", SourceTransform, SOURCE_TRANSFORM_SCHEMA)
async def makeSourceTransform(config,typeid):
  return cg.StructInitializer(typeid.type, ("a", config["a"]),("b", config["b"]),("c", config["c"]),("d", config["d"]),("e", config["e"]),("f", config["f"]),("g", config["g"]),("h", config["h"]),("i", config["i"]))


Texture = ctx_graphics_ns.class_("Texture")
TEXTURE_SCHEMA = cv.Schema({
  cv.Required("eid"): cv.templatable(cv.string),
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
})
@register_ctx_draw_command("texture", Texture, TEXTURE_SCHEMA)
async def makeTexture(config,typeid):
  return cg.StructInitializer(typeid.type, ("eid", await cg.templatable(config["eid"], [], cg.std_string)),("x", config["x"]),("y", config["y"]))


DrawTexture = ctx_graphics_ns.class_("DrawTexture")
DRAW_TEXTURE_SCHEMA = cv.Schema({
  cv.Required("eid"): cv.templatable(cv.string),
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
  cv.Required("w"): cv.float_,
  cv.Required("h"): cv.float_,
})
@register_ctx_draw_command("draw_texture", DrawTexture, DRAW_TEXTURE_SCHEMA)
async def makeDrawTexture(config,typeid):
  return cg.StructInitializer(typeid.type, ("eid", await cg.templatable(config["eid"], [], cg.std_string)),("x", config["x"]),("y", config["y"]),("w", config["w"]),("h", config["h"]))


DrawTextureClipped = ctx_graphics_ns.class_("DrawTextureClipped")
DRAW_TEXTURE_CLIPPED_SCHEMA = cv.Schema({
  cv.Required("eid"): cv.templatable(cv.string),
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
  cv.Required("w"): cv.float_,
  cv.Required("h"): cv.float_,
  cv.Required("sx"): cv.float_,
  cv.Required("sy"): cv.float_,
  cv.Required("swidth"): cv.float_,
  cv.Required("sheight"): cv.float_,
})
@register_ctx_draw_command("draw_texture_clipped", DrawTextureClipped, DRAW_TEXTURE_CLIPPED_SCHEMA)
async def makeDrawTextureClipped(config,typeid):
  return cg.StructInitializer(typeid.type, ("eid", await cg.templatable(config["eid"], [], cg.std_string)),("x", config["x"]),("y", config["y"]),("w", config["w"]),("h", config["h"]),("sx", config["sx"]),("sy", config["sy"]),("swidth", config["swidth"]),("sheight", config["sheight"]))


TextAlign = ctx_graphics_ns.class_("TextAlign")
TEXT_ALIGN_SCHEMA = cv.Schema({
  cv.Required("align"): cv.enum(ENUM_CTX_TEXT_ALIGN),
})
@register_ctx_draw_command("text_align", TextAlign, TEXT_ALIGN_SCHEMA)
async def makeTextAlign(config,typeid):
  return cg.StructInitializer(typeid.type, ("align", config["align"]))


TextBaseline = ctx_graphics_ns.class_("TextBaseline")
TEXT_BASELINE_SCHEMA = cv.Schema({
  cv.Required("baseline"): cv.enum(ENUM_CTX_TEXT_BASELINE),
})
@register_ctx_draw_command("text_baseline", TextBaseline, TEXT_BASELINE_SCHEMA)
async def makeTextBaseline(config,typeid):
  return cg.StructInitializer(typeid.type, ("baseline", config["baseline"]))


TextDirection = ctx_graphics_ns.class_("TextDirection")
TEXT_DIRECTION_SCHEMA = cv.Schema({
  cv.Required("direction"): cv.enum(ENUM_CTX_TEXT_DIRECTION),
})
@register_ctx_draw_command("text_direction", TextDirection, TEXT_DIRECTION_SCHEMA)
async def makeTextDirection(config,typeid):
  return cg.StructInitializer(typeid.type, ("direction", config["direction"]))


FillRule = ctx_graphics_ns.class_("FillRule")
FILL_RULE_SCHEMA = cv.Schema({
  cv.Required("fill_rule"): cv.enum(ENUM_CTX_FILL_RULE),
})
@register_ctx_draw_command("fill_rule", FillRule, FILL_RULE_SCHEMA)
async def makeFillRule(config,typeid):
  return cg.StructInitializer(typeid.type, ("fill_rule", config["fill_rule"]))


LineCap = ctx_graphics_ns.class_("LineCap")
LINE_CAP_SCHEMA = cv.Schema({
  cv.Required("cap"): cv.enum(ENUM_CTX_LINE_CAP),
})
@register_ctx_draw_command("line_cap", LineCap, LINE_CAP_SCHEMA)
async def makeLineCap(config,typeid):
  return cg.StructInitializer(typeid.type, ("cap", config["cap"]))


LineJoin = ctx_graphics_ns.class_("LineJoin")
LINE_JOIN_SCHEMA = cv.Schema({
  cv.Required("join"): cv.enum(ENUM_CTX_LINE_JOIN),
})
@register_ctx_draw_command("line_join", LineJoin, LINE_JOIN_SCHEMA)
async def makeLineJoin(config,typeid):
  return cg.StructInitializer(typeid.type, ("join", config["join"]))


CompositingMode = ctx_graphics_ns.class_("CompositingMode")
COMPOSITING_MODE_SCHEMA = cv.Schema({
  cv.Required("mode"): cv.enum(ENUM_CTX_COMPOSITING_MODE),
})
@register_ctx_draw_command("compositing_mode", CompositingMode, COMPOSITING_MODE_SCHEMA)
async def makeCompositingMode(config,typeid):
  return cg.StructInitializer(typeid.type, ("mode", config["mode"]))


Text = ctx_graphics_ns.class_("Text")
TEXT_SCHEMA = cv.Schema({
  cv.Required("string"): cv.templatable(cv.string),
})
@register_ctx_draw_command("text", Text, TEXT_SCHEMA)
async def makeText(config,typeid):
  return cg.StructInitializer(typeid.type, ("string", await cg.templatable(config["string"], [], cg.std_string)))


FillText = ctx_graphics_ns.class_("FillText")
FILL_TEXT_SCHEMA = cv.Schema({
  cv.Required("string"): cv.templatable(cv.string),
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
})
@register_ctx_draw_command("fill_text", FillText, FILL_TEXT_SCHEMA)
async def makeFillText(config,typeid):
  return cg.StructInitializer(typeid.type, ("string", await cg.templatable(config["string"], [], cg.std_string)),("x", config["x"]),("y", config["y"]))


Logo = ctx_graphics_ns.class_("Logo")
LOGO_SCHEMA = cv.Schema({
  cv.Required("x"): cv.float_,
  cv.Required("y"): cv.float_,
  cv.Required("dim"): cv.float_,
})
@register_ctx_draw_command("logo", Logo, LOGO_SCHEMA)
async def makeLogo(config,typeid):
  return cg.StructInitializer(typeid.type, ("x", config["x"]),("y", config["y"]),("dim", config["dim"]))

