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


class Command(object):
    def __init__(self) -> None:
        self.return_type = ""
        self.function_name = "" 
        self.args = []

    def simplify_simplify(self):
        simple_args = []
        for i in range(len(self.args)-1):
            subset = self.args[i:i+3]
            if len(subset) == 3:
                (type1, arg1), (type2, arg2), (type3, arg3) = subset
                if arg1 == "r" and arg2 == "g" and arg3 == "b":
                    if type1 in ["float","int"] and type2 in ["float","int"] and type3 in ["float","int"]:
                        simple_args.append("Color", "c")
            subset = self.args[i:i+2]
            if len(subset) == 3:
                (type1, arg1), (type2, arg2) = subset
                if type1.endswith("*") and type2 == "int":
                    if type1 in ["float","int"] and type2 in ["float","int"] and type3 in ["float","int"]:
                        simple_args.append("Color", "c")          
            
        return args
    def python_type(self, arg: tuple[str,str]):
        c_type,_ = arg
        if c_type == "float":
            return "cv.float_"
        if c_type == "uint16_t":
            return "cv.uint16_t"
        if c_type == "uint8_t":
            return "cv.uint8_t"
        if c_type == "int":
            return "cv.int_"
        if c_type == "bool":
            return "cv.boolean"
        if c_type == "char *" or c_type == "const char *":
            return "cv.string"
        if c_type == "Color":
            return "cv.Any(cv.templatable(ctx_color_validator),cv.use_id(color.ColorStruct))"
        if c_type == "float *" or type == "std::vector<float>":
            return "cv.ensure_list(cv.float_)"
        if c_type.startswith("Ctx"):
            snake_name = camel_to_snake(name).upper()
            return f"cv.enum(ENUM_{to_schema_name(snake_name)})"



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
                start.append((f"TemplatableValue<Color>","c"))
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
                    args[i] = (type1, "c.value().red/255.f")
                    args[i+1] = (type2, "c.value().green/255.f")
                    args[i+2] = (type2, "c.value().blue/255.f")
                elif (type1 == "uint8_t"):
                    args[i] = (type1, "c.value().red")
                    args[i+1] = (type2, "c.value().green")
                    args[i+2] = (type2, "c.value().blue")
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
    moves = ",".join([f"{x} = std::move({x})" for tpe,x in fixup(members) if tpe != "Ctx *"])
    return [
        f"struct {to_camel_case(name)} {{",
        *[f"{cpp_in.curr}{m}" for m in to_members(fixup(members))],
        f"{cpp_in.curr}operator std::function<void(CtxDrawing &dr)>() const {{",
        f"{cpp_in.add()}return [{moves}](CtxDrawing &dr) {{",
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
        if len(members) == 1:
            name = "config"
        else:
            name = f"config[\"{name}\"]"
        if type == "char *" or type == "const char *" or type == "TemplatableValue<std::string>":
            return f"await cg.templatable({name}, [], cg.std_string)"
        if type == "Color" or type == "TemplatableValue<Color>":
            return f"await cg.templatable({name}, [], color.ColorStruct, to_exp=color.ColorStruct)"
        
        return name 
    
    return [(name, f"{config_reader(name, type)}") for type,name in members if type != "Ctx *"]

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
    if type == "char *" or type == "const char *" or type == "TemplatableValue<std::string>":
        return "cv.templatable(cv.string)"
    if type == "Color" or type == "TemplatableValue<Color>":
        return "cv.Any(cv.templatable(ctx_color_validator),cv.use_id(color.ColorStruct))"
    if type == "float *" or type == "std::vector<float>":
        return "cv.ensure_list(cv.float_)"
    if type.startswith("Ctx"):
        snake_name = camel_to_snake(name).upper()
        return f"cv.enum(ENUM_{to_schema_name(snake_name)})"

    raise Exception(f"invaliid type {type}")

def make_schema_types(name,members):
    name = name.removeprefix("ctx_")
    lines = []
    lines.append(f"{to_camel_case(name)} = ctx_graphics_ns.class_(\"{to_camel_case(name)}\")")
    members = fixup(members)
    if len(members) > 1:
        lines.append(f"{to_schema_name(name)}_SCHEMA = cv.Schema({{")
        py_in.add()
        for index, (type, member) in enumerate(members):
            if type != "Ctx *":
                lines.append(f"{py_in.curr}cv.Required(\"{member}\"): {map_validator(type)},")
        lines.append(f"{py_in.sub()}}})")
    elif len(members) != 0:
        for index, (type, member) in enumerate(members):
            if type != "Ctx *":
                lines.append(f"{to_schema_name(name)}_SCHEMA = {map_validator(type)}")
    else:
        lines.append(f"{to_schema_name(name)}_SCHEMA = cv.Schema({{}})")

    lines.append(f"@register_ctx_draw_command(\"{name}\", {to_camel_case(name)}, {to_schema_name(name)}_SCHEMA)")
    lines.append(f"async def make{to_camel_case(name)}(config,typeid):")
    py_in.add()
    if len(members) == 0:
        lines.append(f"{py_in.curr}return [MockObj(\"it\").{to_camel_case_member(name)}()]")
    else:
        lines.extend([f"{py_in.curr}{x} = {y}" for x,y in make_arg_dict(members)])
        args = ", ".join([x for x,y in make_arg_dict(members)])
        lines.append(f"{py_in.curr}return [MockObj(\"it\").{to_camel_case_member(name)}({args})]")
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

py_output_lines =  []
cpp_output_lines =  []

with open("ctx_drawing.h.in", "r") as cpp:
    cpp_output_lines = [ x.removesuffix("\n") for x in cpp.readlines()]
with open("ctx_schema.py.in", "r") as py:
    py_output_lines = [ x.removesuffix("\n") for x in py.readlines()]


for name,values in e.items():
    py_output_lines.extend(make_schema_enums(name,values))
    py_output_lines.append("\n")
for name,args in f.items():
    py_output_lines.extend(make_schema_types(name, args))
    py_output_lines.append("\n")

for name,args in f.items():
    cpp_output_lines.append(make_fluent_member(name, args))
cpp_in.sub()
cpp_output_lines.append("};")
cpp_output_lines.append("\n")
#for name,args in f.items():
    #cpp_output_lines.extend(make_struct(name, args))
#    cpp_output_lines.append("\n")
cpp_output_lines.append("}")

with open("ctx_drawing.h", "w") as cpp:
    cpp.write("\n".join(cpp_output_lines))
with open("ctx_schema.py", "w") as py:
    py.writelines("\n".join(py_output_lines))

