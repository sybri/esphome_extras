import os
import clang.cindex
import re 
methods = {}
enums = {}
declared_methods = []

blacklist = [
    "ctx_apply_matrix",
    "ctx_cb_extent",
    "ctx_cb_set_flags",
    #"ctx_cb_set_memory_budget",
    "ctx_clip_extents",
    "ctx_colorspace",
    "ctx_current_point",
    "ctx_deferred_move_to",
    "ctx_deferred_rectangle",
    "ctx_deferred_rel_line_to",
    "ctx_deferred_rel_move_to",
    "ctx_deferred_scale",
    "ctx_deferred_translate",
    "ctx_destroy",
    "ctx_device_to_user_distance",
    "ctx_device_to_user",
    "ctx_dirty_rect",
    "ctx_done_frame",
    "ctx_draw_image_clipped",
    "ctx_draw_image",    
    "ctx_drawlist_clear",
    "ctx_drawlist_force_count",
    "ctx_drop_eid",
    "ctx_end_frame",
    "ctx_exit",
    "ctx_feather",
    "ctx_get_image_data",    
    "ctx_get_matrix",    
    "ctx_get_transform",
    "ctx_glyphs_stroke",
    "ctx_glyphs",
    "ctx_gstate_protect",
    "ctx_gstate_unprotect",
    "ctx_new_page",
    "ctx_parse_animation",
    "ctx_path_extents",
    "ctx_pcm_set_format",
    "ctx_pcm_set_sample_rate",
    "ctx_pop_backend",
    "ctx_put_image_data",
    "ctx_queue_draw",
    "ctx_render_ctx_masked",
    "ctx_render_ctx_textures",
    "ctx_render_ctx",
    "ctx_reset_has_exited",
    "ctx_screenshot",
    "ctx_set_antialias",
    "ctx_set_color",
    "ctx_set_float",
    "ctx_set_fullscreen",
    "ctx_set_matrix",
    "ctx_set_string",
    "ctx_set_texture_cache",
    "ctx_set_texture_source",
    "ctx_set_textureclock",
    "ctx_source_transform_matrix",
    "ctx_start_frame",
    "ctx_texture_load",
    "ctx_user_to_device_distance",
    "ctx_user_to_device",
]

contex2d = {
    "curveTo":"bezierCurveTo",
    
}
def camel_to_snake(name):
    name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()
      
def to_camel_case(snake_str):
    return "".join(x.capitalize() for x in snake_str.lower().split("_"))

def to_camel_case_member(snake_str):
    return snake_str[0] + "".join(x.capitalize() for x in snake_str.lower().split("_"))[1:]

def to_schema_name(snake_str: str):
    return snake_str.upper()


class Command(object):
    def __init__(self) -> None:
        self.return_type = "" 
        self.name = "" 
        self.args = []

    @property
    def python_schema(self):

        validators = []
        for arg in self.cppargs:
            type,name = arg
            val = ""
            if type == "float":
                val = "cv.float_"
            if type == "uint16_t":
                val = "cv.uint16_t"
            if type == "uint8_t":
                val = "cv.uint8_t"
            if type == "int":
                val = "cv.int_"
            if type == "bool":
                val = "cv.boolean"
            if "TemplatableValue<float>" in type:
                val = "cv.templatable(cv.float_)"
            if "TemplatableValue<uint16_t>" in type:
                val = "cv.templatable(cv.uint16_t)"
            if "TemplatableValue<uint8_t>" in type:
                val = "cv.templatable(cv.uint8_t)"
            if "TemplatableValue<int>" in type:
                val = "cv.templatable(cv.int_)"
            if "TemplatableValue<std::string>" in type:
                val = "cv.templatable(cv.string)"
            if "Color" in type:
                val = "cv.use_id(color.ColorStruct)"
            if "std::vector<float" in type:
                val = "cv.ensure_list(cv.float_)"
            if type in enums:
                snake_name = camel_to_snake(type).upper().removeprefix("CTX_")
                val = f"cv.enum(ENUM_{to_schema_name(snake_name)})"
            #validators.append( f"cv.Required(\"{name}\"): {val},")
            validators.append((name,val))
        if len(validators) == 0:
            return f"{to_schema_name(self.name)}_SCHEMA = cv.Schema({{}})"
        if len(validators) == 1: 
            name,schema = validators[0]
            return f"{to_schema_name(self.name)}_SCHEMA = {schema}"
        validator_lines = "{\n   " + "\n   ".join([ f"cv.Required(\"{name}\"): {val}," for name,val in validators ]) + "\n}"
        return f"{to_schema_name(self.name)}_SCHEMA = cv.Schema({validator_lines})"
     
    @property 
    def python_codegen(self):
        def arg_reader(name, type):
            if len(self.cppargs) == 1:
                name = "config"
            else:
                name = f"config[\"{name}\"]"
            if "TemplatableValue<std::string>" in type:
                return f"await cg.templatable({name}, [], cg.std_string)"   
            if "Color" in type:
                return f"await cg.get_variable({name})"   
            if "TemplatableValue<int>" in type:
                return f"await cg.templatable({name}, [], cg.int_)"      
            if "TemplatableValue<float>" in type:
                return f"await cg.templatable({name}, [], cg.float_)"            
            if "TemplatableValue<uint8_t>" in type:
                return f"await cg.templatable({name}, [], cg.uint8_t)"            
            if "TemplatableValue<uint16_t>" in type:
                return f"await cg.templatable({name}, [], cg.uint16_t)"            
            
            return name
            
        lines = []
        lines.append(f"{to_camel_case(name)} = ctx_graphics_ns.class_(\"{to_camel_case(name)}\")")
        lines.append(f"@register_ctx_draw_command(\"{self.name.removeprefix("ctx_")}\", {to_camel_case(self.name)}, {to_schema_name(self.name)}_SCHEMA)")
        lines.append(f"async def make{to_camel_case(self.name)}(config,typeid):")
        if len(self.cppargs) == 0:
            lines.append(f"   return [MockObj(\"it\").{to_camel_case_member(self.name.removeprefix("ctx_"))}()]")
        else:
            arg_list = []
            for (type,arg) in self.cppargs:
                lines.append(f"   {arg} = {arg_reader(arg,type)}")
                arg_list.append(arg)
            lines.append(f"   return [MockObj(\"it\").{to_camel_case_member(self.name.removeprefix("ctx_"))}({','.join(arg_list)})]")
        return "\n".join(lines)

    @property
    def cpp_method(self):
        name = self.name.removeprefix("ctx_")
        args = ", ".join([f"{t} {a}" for t,a in self.cppargs])
        return f"inline CtxDrawing &{to_camel_case_member(name)}({args}) {{ {self.name}({self.cpp_params});  return *this;}}"


    @property 
    def cpp_params(self):
        params = ["this->ctx_"]
        for type, arg in self.cppargs:
            if "Color" in type:
                is_float = "float" in [type for type,arg in self.args if arg == "r" or arg == "g" or arg == "b"]
                if is_float:
                    params.extend([f"{arg}.red/255.f",f"{arg}.green/255.f",f"{arg}.blue/255.f" ])
                else:
                    params.extend([f"{arg}.red",f"{arg}.green",f"{arg}.blue" ])
            elif "TemplatableValue<std::string>" in type:
                for i in range(len(self.args)):
                    subset = self.args[i:i+2]
                    if len(subset) == 2:
                        (type1, arg1), (type2, arg2) = subset
                        if "char" in type1 and "int" == type2:
                            params.extend([f"{arg}.value().c_str()", f"{arg}.value().size()"])
                            break
                        if "char" in type1:
                            params.append(f"{arg}.value().c_str()")
                            break
                    else:
                        (type1,arg1) = subset[0]
                        if "char" in type1:
                            params.append(f"{arg}.value().c_str()")
                            break
            elif "std::vector" in type:
                params.extend([f"{arg}.data()", f"{arg}.size()"])
            elif "TemplatableValue<" in type:
                params.append(f"{arg}.value()")
            else:
                params.append(arg)   
        return ", ".join(params)
 
    @property
    def cppargs(self) -> list[tuple[str,str]]:
        def merge_color(args):
            args = list(args)
            for i in range(len(args)-1):
                subset = args[i:i+3]
                if len(subset) == 3:
                    (type1, arg1), (type2, arg2), (type3, arg3) = subset
                    if arg1 == "r" and arg2 == "g" and arg3 == "b":
                        start = args[:i]
                        end = args[i+3:]
                        start.append((f"const Color &","c"))
                        start.extend(end)
                        return (True, start)
            return (False, args) 
                
        def merge_string(args):
            args = list(args)
            for i in range(len(args)-1):
                subset = args[i:i+2]
                if len(subset) == 2:
                    (type1, arg1), (type2, arg2) = subset
                    if (type1 == "char *" or type1 == "const char *") and type2 == "int":
                        start = args[:i]
                        end = args[i+2:]
                        if type1.startswith("const "):
                            start.append((f"const detail::TemplatableValue<std::string> &", arg1))
                        else:
                            start.append((f"detail::TemplatableValue<std::string> &", arg1))
                        start.extend(end)
                        return (True, start)

            for i in range(len(args)):
                (type1, arg1) = args[i]
                if (type1 == "char *" or type1 == "const char *"):
                    if type1.startswith("const "):
                        args[i] = (f"const detail::TemplatableValue<std::string> &", arg1)
                    else:
                        args[i] = (f"detail::TemplatableValue<std::string>&", arg1)
                    return (True, args)
            return (False, args)
        
        def merge_lists(args):
            args = list(args)
            for i in range(len(args)-1):
                subset = args[i:i+2]
                if len(subset) == 2:
                    (type1, arg1), (type2, arg2) = subset
                    if type1.endswith("*") and type2 == "int":
                        inner_type = str(type1[:-1])
                        if inner_type.startswith("const"):
                            inner_type= inner_type[5:]
                        start = args[:i]
                        end = args[i+2:]
                        start.append((f"const std::vector<{inner_type.strip()}> &",arg1))
                        start.extend(end)
                        return (True, start)
            return (False, args) 
        
        def template_numbers(args):
            args = list(args)
            for i in range(len(args)):
                (type1, arg1) = args[i]
                print(f"got '{type1}' for '{arg1}'")
                if type1 == "float" or type1 == "uint8_t" or type1 == "uint16_t" or type1 == "int":
                    args[i] = (f"const detail::TemplatableValue<{type1}> &", arg1)
                    return (True, args)
            return (False, args)


        
        if len(self.args) == 0:
            return self.args
        simple_args = list(self.args)
        fixed = True
        while fixed:
            fixed, simple_args = merge_color(simple_args)
        fixed = True
        while fixed:
            fixed, simple_args = merge_string(simple_args)
        fixed = True
        while fixed:
            fixed, simple_args = merge_lists(simple_args)
        fixed = True
        while fixed:
            fixed, simple_args = template_numbers(simple_args)
        return simple_args

class Enum(object):
    def __init__(self) -> None:
        self.name = "" 
        self.values = []

    @property
    def python_enums(self):
        snake_name = camel_to_snake(self.name).upper().removeprefix("CTX_")
        lines = []
        lines.append(f"{self.name} = ctx_graphics_ns.enum(\"{self.name}\")")
        lines.append(f"ENUM_{snake_name} = {{")
        prefix = os.path.commonprefix(self.values)
        for value in self.values:
            str_val = value.removeprefix(f"{prefix}")
            lines.append(f"  \"{str_val.lower()}\": {self.name}.{value},")
        lines.append("}")
        return "\n".join(lines) 



def find_functions(node,idx):
    if node.kind == clang.cindex.CursorKind.FUNCTION_DECL:
        if node.linkage == clang.cindex.LinkageKind.EXTERNAL:
            if node.spelling.startswith("_") or node.result_type.spelling != "void" or node.spelling in blacklist:
                return
            if len(list(node.get_arguments())) > 0:
                if list(node.get_arguments())[0].type.spelling == "Ctx *":
                    if node.is_definition():
                        met = Command()
                        met.name = node.spelling
                        met.return_type = node.result_type.spelling
                        met.args = [(arg.type.spelling,arg.spelling) for arg in node.get_arguments() if arg.type.spelling != "Ctx *"]
                        if "void *" not in [x.type.spelling for x in node.get_arguments()]:
                                methods[node.spelling] = met
                    else:
                        if d := node.get_definition():
                            print(f"{node.spelling} is decared at {node.location} and defined at {d.location}")
                            declared_methods.append(node.spelling)
                        else:
                            print(f"{node.spelling} is not defined")


    elif node.kind == clang.cindex.CursorKind.ENUM_DECL and node.spelling.startswith("Ctx"):
        #x = [arg.enum_type for arg in node.get_tokens() if arg.kind == clang.cindex.TokenKind.IDENTIFIER  ]
        en = Enum()
        en.name = node.spelling
        en.values = [e.spelling for e in node.get_children()]
        enums[node.spelling] = en
    else:
        for c in node.get_children():
            find_functions(c, idx + 1)

#'#define (CTX_.+) (\d+)' -> '"-D$1=$2",'
args=[
"-DCTX_32BIT_SEGMENTS=0",
"-DCTX_ALWAYS_USE_NEAREST_FOR_SCALE1=1",
"-DCTX_AVOID_CLIPPED_SUBDIVISION=0",
"-DCTX_BAREMETAL=1",
"-DCTX_BLENDING_AND_COMPOSITING=0",
"-DCTX_COMPOSITE_O2=1",
"-DCTX_COMPOSITING_GROUPS=0",
"-DCTX_DITHER=1",
"-DCTX_ENABLE_GRAY1=1",
"-DCTX_ENABLE_GRAY2=1",
"-DCTX_ENABLE_GRAY4=1",
"-DCTX_ENABLE_RGB565=1",
"-DCTX_ENABLE_RGB565_BYTESWAPPED=1",
"-DCTX_ESP=1",
"-DCTX_EVENTS=0",
"-DCTX_FONT_ENGINE_CTX=1",
"-DCTX_FORCE_INLINES=0",
"-DCTX_FORMATTER=0",
"-DCTX_FRAGMENT_SPECIALIZE=1",
"-DCTX_GRADIENT_CACHE_ELEMENTS=128",
"-DCTX_GSTATE_PROTECT=1",
"-DCTX_HASH_COLS=5",
"-DCTX_HASH_ROWS=5",
"-DCTX_LIMIT_FORMATS=1",
"-DCTX_MAX_CBS=8",
"-DCTX_MAX_DASHES=32",
"-DCTX_MAX_DEVICES=1",
"-DCTX_MAX_EDGES=127",
"-DCTX_MAX_FONTS=3",
"-DCTX_MAX_FRAMEBUFFER_WIDTH=480",
"-DCTX_MAX_GRADIENT_STOPS=10",
"-DCTX_MAX_JOURNAL_SIZE=32768",
"-DCTX_MAX_KEYBINDINGS=24",
"-DCTX_MAX_KEYDB=16",
"-DCTX_MAX_LISTEN_FDS=1",
"-DCTX_MAX_PENDING=64",
"-DCTX_MAX_SCANLINE_LENGTH=480",
"-DCTX_MAX_STATES=16",
"-DCTX_MAX_TEXTURES=2",
"-DCTX_MIN_EDGE_LIST_SIZE=512",
"-DCTX_NATIVE_GRAYA8=0",
"-DCTX_ONE_FONT_ENGINE=0",
"-DCTX_PARSER=1",
"-DCTX_PARSER_FIXED_TEMP=1",
"-DCTX_PARSER_MAXLEN=512",
"-DCTX_PICO=0",
"-DCTX_PROTOCOL_U8_COLOR=1",
"-DCTX_PTY=0",
"-DCTX_RASTERIZER=1",
"-DCTX_RASTERIZER_AA=3",
"-DCTX_RASTERIZER_MAX_CIRCLE_SEGMENTS=64",
"-DCTX_STRINGPOOL_SIZE=256",
"-DCTX_TERMINAL_EVENTS=0",
"-DCTX_THREAD=1",
"-DCTX_THREADS=0",
"-DCTX_TILED=0",
"-DCTX_CSS=1",
"-DCTX_VT=0",
"-DCTX_VT_STYLE_SIZE=32",
"-DCTX_IMPLEMENTATION=1",   
"-DCTX_1BIT_CLIP"
]

index = clang.cindex.Index.create()
tu = index.parse('ctx.c',args,options=clang.cindex.TranslationUnit.PARSE_DETAILED_PROCESSING_RECORD)
print('Translation unit:', tu.spelling)
find_functions(tu.cursor, 1)
print(f"defined {declared_methods}")
print(f"declared {methods.keys()}")

methods = dict(sorted([(k,v) for k,v in methods.items() if k in declared_methods]))

py_output_lines =  []
cpp_output_lines =  []

with open("ctx_drawing.h.in", "r") as cpp:
    cpp_output_lines = [ x.removesuffix("\n") for x in cpp.readlines()]
with open("ctx_schema.py.in", "r") as py:
    py_output_lines = [ x.removesuffix("\n") for x in py.readlines()]


for name,values in enums.items():
    py_output_lines.append(values.python_enums)
    py_output_lines.append("\n")
for name,values in methods.items():
    py_output_lines.append(values.python_schema)
    py_output_lines.append("\n")
for name,values in methods.items():
    py_output_lines.append(values.python_codegen)
    py_output_lines.append("\n")
for name,values in methods.items():
    cpp_output_lines.append(f"   {values.cpp_method}")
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


