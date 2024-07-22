import logging

from pyparsing import line

from esphome import core
from esphome.components.color import ColorStruct
from esphome.components.font import TYPE_WEB
from esphome.components.image import (
    FILE_SCHEMA,
    IMAGE_TYPE,
    LOCAL_SCHEMA,
    MDI_SCHEMA,
    SOURCE_LOCAL,
    SOURCE_MDI,
    SOURCE_WEB,
    WEB_SCHEMA,
    _compute_local_icon_path,
    compute_local_image_path,
)
import esphome.config_validation as cv
import esphome.codegen as cg
from esphome.const import CONF_FILE, CONF_HEIGHT, CONF_PATH, CONF_SOURCE, CONF_TYPE, CONF_URL, CONF_WIDTH, TYPE_LOCAL
from esphome.core import CORE, Lambda
from esphome.cpp_generator import LambdaExpression, LineComment, RawExpression, RawStatement, CallExpression, StructInitializer
from . import svgelements as vg
from . import ctx_schema as ctx

_LOGGER = logging.getLogger(__name__)

ctx_graphics_ns = cg.esphome_ns.namespace("ctx_graphics")
SvgFile = ctx_graphics_ns.class_("SvgFile")

CONF_CTX_TEXT = "ctx_text"
SVG_IMAGE_SCHEMA = cv.Schema(
    cv.All({
            cv.Required(CONF_FILE): FILE_SCHEMA,
            cv.Optional(CONF_HEIGHT): cv.positive_not_null_int,
            cv.Optional(CONF_WIDTH): cv.positive_not_null_int,
            cv.Optional(CONF_CTX_TEXT): cv.boolean,
            
        },
    )
)
def process_svg(root: vg.SVG, it: ctx.CtxDrawingRef):
    def fl(number: float):
        #return float(f"{number:.4f}")
        return number
    lines = []
    dlines = []

    def process_graphic_properties(e: vg.GraphicObject):
        st  = False
        fil = False

        if (val := e.stroke) is not None:
            if val.red != None and val.green != None and val.blue != None:
                if (al := val.alpha) is None:
                    al = 255
                dlines.append(f"_ rgba {val.red} {val.green} {val.blue} {al/255}")
                lines.append(it.rgbaStroke(StructInitializer(ColorStruct, ("red", val.red), ("green", val.green),("blue", val.blue)), al/255))
                st = True
            
        if (val := e.stroke_width) is not None:
            if st == False:
                lines.append(it.rgbStroke(StructInitializer(ColorStruct, ("red", 0), ("green", 0),("blue", 0))))
            dlines.append(f"lineWidth {val}")
            lines.append(it.lineWidth(fl(val)))    
            st = True
            
        if (val := e.fill) is not None:
            if val.red != None and val.green != None and val.blue != None:
                if (al := val.alpha) is None:
                    al = 255
                fil = True
                dlines.append(f"rgba {val.red} {val.green} {val.blue} {al/255}")
                lines.append(it.rgba(StructInitializer(ColorStruct, ("red", val.red), ("green", val.green),("blue", val.blue)), al/255))
        return (st,fil)
    
    def process_transform(e: vg.Transformable):
        if e.apply == True:
            if (val := e.transform) is not None:
                lines.append(it.applyTransform(fl(val.a),fl(val.b),fl(val.c),fl(val.d),fl(val.e),fl(val.f),0,0,1))
        else:
            if (val := e.transform) is not None:
                lines.append(it.setTransform(fl(val.a),fl(val.b),fl(val.c),fl(val.d),fl(val.e),fl(val.f),0,0,1))
    
    def process_path(e: vg.Path, subpath = False):
        if subpath == False:
            lines.append(it.beginPath())
        op: vg.PathSegment
        for op in e:
            # path op
            if isinstance(op, vg.Move):
                dlines.append(f"M {op.end.x},{op.end.y}")
                lines.append(it.moveTo(fl(op.end.x),fl(op.end.y)))
            elif isinstance(op, vg.Arc):
                lines.append(LineComment(f"begin shape {type(op).__name__}"))
                process_path(op.as_cubic_curves(), True)
                lines.append(LineComment(f"end shape {type(op).__name__}"))
            elif isinstance(op, vg.CubicBezier):
                dlines.append(f"C {op.control1.x},{op.control1.y} {op.control2.x},{op.control2.y} {op.end.x},{op.end.y}")
                lines.append( it.curveTo(fl(op.control1.x), fl(op.control1.y), fl(op.control2.x), fl(op.control2.y),fl(op.start.x), fl(op.start.y)))
            elif isinstance(op, vg.QuadraticBezier):
                dlines.append(f"Q {op.control.x},{op.control.y}, {op.end.x},{op.end.y}")
                lines.append( it.quadTo(fl(op.control.x),fl(op.control.y),fl(op.start.x),fl(op.start.y)))
            elif isinstance(op, vg.Line):
                dlines.append(f"L {op.end.x},{op.end.y}")
                lines.append( it.lineTo(fl(op.end.x),fl(op.end.y)))
            elif isinstance(op, vg.Close):
                dlines.append(f"Z")
                lines.append( it.closePath())
            else:
                _LOGGER.warning(f"vg path element {op} is not supported")
        

    def process_shape(e: vg.Shape):
        lines.append(LineComment(f"begin shape {type(e).__name__}"))
        process_path (e.segments(transformed=True), subpath=False)
        lines.append(LineComment(f"end shape {type(e).__name__}"))

    def process_elements(e):

        if e.id != None:
            lines.append(LineComment(f"begin {type(e).__name__} {e.id}"))
        else:
            lines.append(LineComment(f"begin {type(e).__name__}"))
        for element in e:
            try:
                if element.values['visibility'] == 'hidden':
                    continue
            except (KeyError, AttributeError):
                pass
            if isinstance(element, vg.GraphicObject):
                st,fil = process_graphic_properties(element)
            else:
                st = False 
                fil = False 

            if isinstance(element, vg.Text):
                #_LOGGER.info(f"{type(element)} {element}")
                if element.id != None:
                    lines.append(LineComment(f"text {element.id}"))
                element.font_family #fontFamily 
                if (val := element.font_family) is not None:
                    lines.append(it.fontFamily(val))
                if (val := element.font_size) is not None:
                    lines.append(it.fontSize(val))
                if (val := element.anchor) is not None:
                    lines.append(it.textAlign(ctx.ENUM_CTX_TEXT_ALIGN[val]))
                if (val := element.line_height) is not None:
                    lines.append(it.lineHeight(val))
                if element.width != 0 and element.height != 0:
                    lines.append(it.fillText(element.text, fl(element.width), fl(element.height)))
                else:
                    lines.append(it.text(element.text))
            elif isinstance(element, vg.Path):
                #_LOGGER.info(f"{type(element)} {element}")
                process_path(element)
            elif isinstance(element, vg.Shape):
                #_LOGGER.info(f"{type(element)} {element}")
                process_shape(element)
            elif isinstance(element, vg.ClipPath):
                _LOGGER.warning(f"vg element {type(element)}")
            elif isinstance(element, vg.Pattern):
                _LOGGER.warning(f"vg element {type(element)}")
            elif isinstance(element, vg.Group):
                #if isinstance(element, vg.Transformable):
                #    process_transform(element)
                process_elements(element)
            else:
                _LOGGER.warning(f"vg element {type(element)} is not supported")

            if st:
                dlines.append("u")
                lines.append(it.stroke())
            if fil:
                dlines.append("F")
                lines.append(it.fill())

        if e.id != None:
            lines.append(LineComment(f"end {type(e).__name__} {e.id}"))
        else:
            lines.append(LineComment(f"end {type(e).__name__}"))
    process_elements(root)
    
    return (lines," ".join(dlines))


async def generate_draw_commands(config, it: ctx.CtxDrawingRef):
    conf_file = config[CONF_FILE]
    if CONF_HEIGHT in config:
        height = config[CONF_HEIGHT]
    else:
        height = 1
    if CONF_WIDTH in config:
        width = config[CONF_WIDTH]
    else:
        width = 1

    if conf_file[CONF_SOURCE] == SOURCE_LOCAL:
        path = CORE.relative_config_path(conf_file[CONF_PATH])

    elif conf_file[CONF_SOURCE] == SOURCE_MDI:
        path = _compute_local_icon_path(conf_file).as_posix()

    elif conf_file[CONF_SOURCE] == SOURCE_WEB:
        path = compute_local_image_path(conf_file).as_posix()
    lines = [ ]
    lines.append(it.save())
    try:
        with open(path, "rb") as f:
            svg: vg.SVG = vg.SVG.parse(f,width=width, height=height, on_error="raise",reify=True)
            svg.render()
    except Exception as e:
        raise core.EsphomeError(f"Could not load image file {path}: {e}")
    code,text = process_svg(svg,it)
    if CONF_CTX_TEXT in config and config[CONF_CTX_TEXT] == True:
        lines.append(it.parse(text))
    else:
        lines.extend(code)
    lines.append(it.restore())

    return lines
