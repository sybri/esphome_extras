import os
import re
import clang.cindex

index = clang.cindex.Index.create()
tu = index.parse('ctx.h')

method_names = [
    "ctx_apply_transform",
    "ctx_arc_to",
    "ctx_arc",
    "ctx_begin_path",
    "ctx_clip",
    "ctx_close_path",
    "ctx_compositing_mode",
    "ctx_conic_gradient",
    "ctx_curve_to",
    "ctx_draw_texture_clipped",
    "ctx_draw_texture",
    "ctx_end_group",
    "ctx_fill_rule",
    "ctx_fill_text",
    "ctx_fill",
    "ctx_font_family",
    "ctx_font_size",
    "ctx_font",
    "ctx_global_alpha",
    "ctx_gradient_add_stop_u8",
    "ctx_gradient_add_stop",
    "ctx_gray_stroke",
    "ctx_gray",
    "ctx_identity",
    "ctx_image_smoothing",
    "ctx_line_cap",
    "ctx_line_dash_offset",
    "ctx_line_dash",
    "ctx_line_height",
    "ctx_line_join",
    "ctx_line_to",
    "ctx_line_width",
    "ctx_linear_gradient",
    "ctx_logo",
    "ctx_miter_limit",
    "ctx_move_to",
    "ctx_paint",
    "ctx_parse",
    "ctx_preserve",
    "ctx_quad_to",
    "ctx_radial_gradient",
    "ctx_rectangle",
    "ctx_rel_arc_to",
    "ctx_rel_curve_to",
    "ctx_rel_line_to",
    "ctx_rel_move_to",
    "ctx_rel_quad_to",
    "ctx_restore",
    "ctx_rgb_stroke",
    "ctx_rgb",
    "ctx_rgba_stroke",
    "ctx_rgba",
    "ctx_rgba8_stroke",
    "ctx_rgba8",
    "ctx_rotate",
    "ctx_round_rectangle",
    "ctx_save",
    "ctx_scale",
    "ctx_set_pixel_u8",
    "ctx_set_transform",
    "ctx_shadow_blur",
    "ctx_shadow_offset_x",
    "ctx_shadow_offset_y",
    "ctx_shadow_rgba",
    "ctx_source_transform",
    "ctx_start_group",
    "ctx_stroke_source",
    "ctx_stroke",
    "ctx_text_align",
    "ctx_text_baseline",
    "ctx_text_direction",
    "ctx_text",
    "ctx_texture",
    "ctx_translate",
    "ctx_wrap_left",
    "ctx_wrap_right",
]

enum_names = [
    "CtxFlags",
    "CtxFillRule",
    "CtxCompositingMode",
    "CtxBlend",
    "CtxLineJoin",
    "CtxLineCap",
    "CtxExtend",
    "CtxTextBaseline",
    "CtxTextAlign",
    "CtxTextDirection",
    "CtxColorModel"
]

def build_functions_dict(node,functions):
    if node.kind == clang.cindex.CursorKind.FUNCTION_DECL and node.spelling in method_names:
        functions[node.spelling] = [(arg.type.spelling,arg.spelling) for arg in node.get_arguments()  if arg.type.spelling != "Ctx *"]
    else:
        for c in node.get_children():
            functions = build_functions_dict(c, functions)
    return functions

def build_enums_dict(node,enums):
    if node.kind == clang.cindex.CursorKind.ENUM_DECL and node.spelling in enum_names:
        enums[node.spelling] = [e.spelling for e in node.get_children()]
    else:
        for c in node.get_children():
            enums = build_enums_dict(c, enums)
    return enums    


f = {}
build_functions_dict(tu.cursor,f)

def fixup_color(args):
    args = list(args)
    for i in range(len(args)-1):
        subset = args[i:i+3]
        if len(subset) == 3:
            (type1, arg1), (type2, arg2), (type3, arg3) = subset
            if arg1 == "r" and arg2 == "g" and arg3 == "b":
                #print(arg1, arg2)
                start = args[:i]
                end = args[i+3:]
                start.append((f"Color","c"))
                start.extend(end)
                print(start)
                return start
    return args
    
def fixup_vector(args):
    args = list(args)
    for i in range(len(args)-1):
        (type1, arg1), (type2, arg2) = args[i:i+2]
        if type1.endswith("*") and type2 == "int":
            #print(arg1, arg2)
            start = args[:i]
            end = args[i+3:]
            clean_type = type1[:-2]
            start.append((f"std::vector<{clean_type}>",arg1))
            start.extend(end)
            print(start)
            return start
    return args

def fixup_string(args):
    args = list(args)
    for i in range(len(args)):
        (type1, arg1) = args[i]
        if type1 == "const char *":
            args[i] = ("TemplatableValue<std::string>",arg1)
        else:
            print(f"type |{type1}|")
    return args


def fixup(args):
    return fixup_vector(fixup_string(fixup_color(args)))

def unfixup_color(args):
    args = list(args)
    for i in range(len(args)-1):
        subset = args[i:i+3]
        if len(subset) == 3:
            (type1, arg1), (type2, arg2), (type3, arg3) = subset
            if arg1 == "r" and arg2 == "g" and arg3 == "b":
                if (type1 == "float"):
                    args[i] = (type1, "c.red/255.f")
                    args[i+1] = (type2, "c.green/255.f")
                    args[i+2] = (type2, "c.blue/255.f")
                elif (type1 == "uint8_t"):
                    args[i] = (type1, "c.red")
                    args[i+1] = (type2, "c.green")
                    args[i+2] = (type2, "c.blue")
    return args


def unfixup_vector(args):
    args = list(args)
    for i in range(len(args)-1):
        (type1, arg1), (type2, arg2) = args[i:i+2]
        print(f"{type1} {arg1}, {type2} {arg2}")
        if type1.endswith("*") and type2 == "int":
            args[i] = (type1, f"{arg1}.data()")
            args[i+1] = (type2, f"{arg1}.size()")
    return args

def unfixup_string(args):
    args = list(args)
    for i in range(len(args)):
        (type1, arg1) = args[i]
        if type1 == "const char *":
            args[i] = ("TemplatableValue<std::string>",f"{arg1}.value().c_str()")
    return args


def unfixup(args):
    return unfixup_vector(unfixup_string(unfixup_color(args)))

##fixup method dict
#for k,v in f.items():
#    f[k] = fixup_vector(v)

print(f["ctx_line_dash"]) # vector<float>
ctx_shadow_rgba = f["ctx_shadow_rgba"] # rgb - Color
ctx_rgb_stroke = f["ctx_rgb_stroke"] # rgb - Color
ctx_rgb = f["ctx_rgb"], # rgb - Color
ctx_rgba_stroke = f["ctx_rgba_stroke"], # rgb - Color
ctx_rgba = f["ctx_rgba"], # rgb - Color
ctx_rgba8_stroke = f["ctx_rgba8_stroke"], # rgb - Color
ctx_rgba8 = f["ctx_rgba8"], # rgb - Color
ctx_set_pixel_u8 = f["ctx_set_pixel_u8"] # rgb - Color
ctx_gradient_add_stop = f["ctx_gradient_add_stop"] # rgb - Color
ctx_gradient_add_stop_u8 = f["ctx_gradient_add_stop_u8"] # rgb - Color

e = {}
build_enums_dict(tu.cursor,e)

class Indentor(object):
    def __init__(self):
        self.level = 0
    def add(self):
        self.level = self.level + 2
        return " " * self.level
    def sub(self):
        self.level = self.level - 2
        if self.level < 0:
            self.level = 0
        return " " * self.level
    @property
    def curr(self):
        return " " * self.level

def camel_to_snake(name):
    name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()
      
def to_camel_case(snake_str):
    return "".join(x.capitalize() for x in snake_str.lower().split("_"))

def to_camel_case_member(snake_str):
    return snake_str[0] + "".join(x.capitalize() for x in snake_str.lower().split("_"))[1:]

def to_schema_name(snake_str: str):
    return snake_str.upper()

def to_members(members):
    return [f"{tpe} {mem};" for tpe,mem in members if tpe != "Ctx *"]

def to_args(members, pref = []):
    pref.extend([mem for tpe,mem in members if tpe != "Ctx *"])

    return ",".join(pref)

def to_signature(members):
    return ",".join([f"{tpe} {mem}" for tpe,mem in members if tpe != "Ctx *"])

cpp_in = Indentor()

def make_struct(name: str, members):
    name = name.removeprefix("ctx_")
    cpp_in.add()
    return [
        f"struct {to_camel_case(name)} {{",
        *[f"{cpp_in.curr}{m}" for m in to_members(fixup(members))],
        f"{cpp_in.curr}operator std::function<void(CtxDrawing &dr)>() const {{",
        f"{cpp_in.add()}return [this](CtxDrawing &dr) {{",
        f"{cpp_in.add()}dr.{to_camel_case_member(name)}({to_args(fixup(members),[])});",
        f"{cpp_in.sub()} }};",
        f"{cpp_in.sub()} }}",
        f"{cpp_in.sub()}}};",
    ]

def make_fluent_member(name,members):
    ctx_name = name
    name = name.removeprefix("ctx_")
    return f"{cpp_in.curr}CtxDrawing &{to_camel_case_member(name)}({to_signature(fixup(members))}) {{ {ctx_name}({to_args(unfixup(members),["this->ctx_"])});  return *this;}}"

py_in = Indentor()
def make_arg_dict(members):
    def config_reader(name, type):
        if type == "char *" or type == "const char *":
            return f"await cg.templatable(config[\"{name}\"], [], cg.std_string)"
        return f"config[\"{name}\"]" 
    
    return ",".join([(f"(\"{name}\", {config_reader(name, type)})") for type,name in members if type != "Ctx *"])

def map_validator(type):
    if type == "float":
        return "cv.float_"
    if type == "uint16_t":
        return "cv.uint16_t"
    if type == "uint8_t":
        return "cv.uint8_t"
    if type == "int":
        return "cv.int_"
    if type == "bool":
        return "cv.boolean"
    if type == "char *" or type == "const char *":
        return "cv.templatable(cv.string)"
    if type == "Color":
        return "color.validate_color"
    if type == "float *":
        return "cv.ensure_list(cv.float_)"
    if type.startswith("Ctx"):
        snake_name = camel_to_snake(name).upper()
        return f"cv.enum(ENUM_{to_schema_name(snake_name)})"

    raise Exception(f"invaliid type {type}")

def make_schema_types(name,members):
    name = name.removeprefix("ctx_")
    lines = []
    lines.append(f"{to_camel_case(name)} = ctx_graphics_ns.class_(\"{to_camel_case(name)}\")")
    lines.append(f"{to_schema_name(name)}_SCHEMA = cv.Schema({{")
    py_in.add()
    for index, (type, member) in enumerate(members):
        if type != "Ctx *":
            lines.append(f"{py_in.curr}cv.Required(\"{member}\"): {map_validator(type)},")
    lines.append(f"{py_in.sub()}}})")
    lines.append(f"@register_ctx_draw_command(\"{name}\", {to_camel_case(name)}, {to_schema_name(name)}_SCHEMA)")
    lines.append(f"async def make{to_camel_case(name)}(config,typeid):")
    if len(members) == 0:
        lines.append(f"{py_in.add()}return cg.StructInitializer(typeid.type)")
    else:
        lines.append(f"{py_in.add()}return cg.StructInitializer(typeid.type, {make_arg_dict(members)})")
    py_in.sub()
    return lines

def make_schema_enums(name,values):
        snake_name = camel_to_snake(name).upper()
        lines = []
        lines.append(f"{name} = ctx_graphics_ns.enum(\"{name}\")")
        lines.append(f"ENUM_{snake_name} = {{")
        py_in.add()
        prefix = os.path.commonprefix(values)
        for value in values:
            str_val = value.removeprefix(f"{prefix}")
            lines.append(f"{py_in.curr}\"{str_val.lower()}\": { name}.{value},")
        py_in.sub()
        lines.append("}")
        return lines 

py_output_lines =  [

]

py_output_lines.append("""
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
                                       
""")
for name,values in e.items():
    py_output_lines.extend(make_schema_enums(name,values))
    py_output_lines.append("\n")
for name,args in f.items():
    py_output_lines.extend(make_schema_types(name, args))
    py_output_lines.append("\n")


cpp_output_lines =  [
        "#pragma once",
        "#include <functional>",
        "#include <vector>",
        "#include <string>",
        "#include \"ctx.h\"",
        "#include \"esphome/core/helpers.h\"",
        "#include \"esphome/core/automation.h\"",
        "#include \"esphome/core/color.h\"",
        "namespace esphome::ctx_graphics {",
        "class CtxDrawing {",
        f"{cpp_in.add()}private:",
        f"{cpp_in.add()}Ctx *ctx_ = nullptr;",
        f"{cpp_in.sub()}public:",
        f"{cpp_in.add()}CtxDrawing(Ctx *ctx)  : ctx_(ctx) {{}}",
        f"{cpp_in.curr}~CtxDrawing() {{}}",
        f"{cpp_in.curr}CtxDrawing() = delete;",
        f"{cpp_in.curr}void operator=(const CtxDrawing &) = delete;",
]

for name,args in f.items():
    cpp_output_lines.append(make_fluent_member(name, args))
cpp_in.sub()
cpp_output_lines.append("};")
cpp_output_lines.append("\n")
for name,args in f.items():
    cpp_output_lines.extend(make_struct(name, args))
    cpp_output_lines.append("\n")
cpp_output_lines.append("}")

with open("ctx_drawing.h", "w") as cpp:
    cpp.write("\n".join(cpp_output_lines))
with open("ctx_schema.py", "w") as py:
    py.writelines("\n".join(py_output_lines))

