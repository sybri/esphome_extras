import os
import clang.cindex
import re
from typing import List, Tuple
import itertools
import json

# methods = {}
# enums = {}
declared_methods: List[str] = []

blacklist = [
    "ctx_apply_matrix",
    "ctx_add_data",
    "ctx_backend_type",
    "ctx_cb_extent",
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
    "ctx_drawlist_clear",
    "ctx_drawlist_force_count",
    "ctx_exit",
    "ctx_feather",
    "ctx_get_antialias",
    "ctx_get_image_data",
    "ctx_get_int",
    "ctx_get_matrix",
    "ctx_get_string",
    "ctx_get_transform",
    "ctx_glyphs",
    "ctx_gstate_protect",
    "ctx_gstate_unprotect",
    "ctx_hasher_get_hash",
    "ctx_is_set_now",
    "ctx_is_set",
    "ctx_new_page",
    "ctx_parse_animation",
    "ctx_path_extents",
    "ctx_pcm_get_format",
    "ctx_pcm_get_queued_length",
    "ctx_pcm_get_sample_rate",
    "ctx_pcm_queue",
    "ctx_pcm_set_format",
    "ctx_pcm_set_sample_rate",
    "ctx_pop_backend",
    "ctx_queue_draw",
    "ctx_render_ctx_masked",
    "ctx_render_ctx_textures",
    "ctx_render_ctx",
    "ctx_render_fd",
    "ctx_render_stream",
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
    "ctx_texture_load",
    "ctx_user_to_device_distance",
    "ctx_user_to_device",
    "ctx_wait_frame",
    "mrg_hl_text",
    "ctx_get_float",
    "ctx_get_int",
    "ctx_events_clear",
    "ctx_get_backend",
    "ctx_parser_new",
    "ctx_render_string",
    "ctx_font_extents",
    "ctx_set_backend",
    "ctx_get_color",
    "ctx_texture_init",
    "ctx_font_get_vmetrics",
    "ctx_path_extents_path",
    "ctx_get_drawlist",
    "ctx_resolve",
    "ctx_color_set_from_string",
    "ctx_push_backend",
    "ctx_glyph_find",
    "ctx_in_fill_path",
    "ctx_get_drawlist",
    "ctx_color_set_from_string",
    "ctx_in_fill_path",
    "ctx_glyph_find",
    "ctx_glyphs_stroke",
    "ctx_push_backend",
    "ctx_cb_flush",
    "ctx_cb_flush_frame",
    "ctx_get_feather",
    "ctx_svg_arc_to",
]

contex2d = {
    "curveTo": "bezierCurveTo",
}


def camel_to_snake(name: str):
    name = re.sub("(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub("([a-z0-9])([A-Z])", r"\1_\2", name).lower()


def to_camel_case(snake_str: str):
    return "".join(x.capitalize() for x in snake_str.lower().split("_"))


def to_camel_case_member(snake_str: str):
    return (
        snake_str[0] + "".join(x.capitalize() for x in snake_str.lower().split("_"))[1:]
    )


def to_naked_name(snake_str: str):
    return snake_str.removeprefix("ctx_").removeprefix("CTX_")


def to_schema_name(snake_str: str):
    return snake_str.upper()


def resolved_type_info(type: clang.cindex.Type):
    if isinstance(type, clang.cindex.Type):
        real_type = type.get_canonical()
        if real_type.kind == clang.cindex.TypeKind.POINTER:
            return f"*{Argument.qualified_type(real_type.get_pointee()).spelling}"
        return f"{Argument.qualified_type(real_type).spelling}"
    return type


def resolved_type(type: clang.cindex.Type):
    if isinstance(type, clang.cindex.Type):
        real_type = type.get_canonical()
        if real_type.kind == clang.cindex.TypeKind.POINTER:
            return Argument.qualified_type(real_type.get_pointee())
        return Argument.qualified_type(real_type)
    return type


def to_python_enum(name: str):
    return to_schema_name(camel_to_snake(name)).removeprefix("CTX_")


def clang_pod_to_python_schema(kind: clang.cindex.TypeKind):
    return {
        "Bool": "cv.boolean",
        "UChar": "cv.uint8_t",
        "SChar": "cv.uint8_t",
        "UShort": "cv.uint16_t",
        "UInt": "cv.uint32_t",
        "Short": "cv.int16_t",
        "Int": "cv.int_",
        "Float": "cv.float_",
        "Void": "cv.uint8_t",
        "Long": "cv.long_",
    }[kind.spelling]


def clang_pod_to_python_type(kind: clang.cindex.TypeKind):
    return {
        "Bool": "cg.boolean",
        "UChar": "cg.uint8_t",
        "SChar": "cg.uint8_t",
        "UShort": "cg.uint16_t",
        "UInt": "cg.uint32_t",
        "Short": "cg.int16_t",
        "Int": "cg.int_",
        "Float": "cg.float_",
        "Void": "cg.uint8_t",
        "Long": "cg.long_",
    }[kind.spelling]


class Argument(object):
    def __init__(self) -> None:
        self._name: str
        self._is_const: bool
        self._is_pointer: bool
        self._kind: str
        self._c_args: List[str] = []
        self._cpp_signature: List[Tuple[str, str]] = []
        self._schema_validator: str
        self._python_ctype: str
        self._can_template = False
        self._needs_ref = False

    @classmethod
    def is_cursor(cls, node):
        return isinstance(node, clang.cindex.Cursor)

    @classmethod
    def qualified_type(cls, type: clang.cindex.Type):
        real_type = type.get_canonical()
        if real_type.kind == clang.cindex.TypeKind.ELABORATED:
            # print(f"Convert to {type.get_named_type().kind}")
            return real_type.get_named_type()
        return real_type

    @property
    def name(self):
        return self._name

    @property
    def type(self):
        return self._kind

    @property
    def is_pointer(self):
        return self._is_pointer

    @property
    def is_const(self):
        return self._is_const

    @property
    def cpp_signature(self):
        if self._can_template:
            return [
                f"const detail::TemplatableValue<{t}> & {n}"
                for t, n in self._cpp_signature
            ]
        if self._is_const and self._needs_ref:
            return [f"const {t} & {n}" for t, n in self._cpp_signature]
        if self._is_const:
            return [f"const {t} & {n}" for t, n in self._cpp_signature]
        if self._needs_ref:
            return [f"{t} & {n}" for t, n in self._cpp_signature]
        return [f"{t} {n}" for t, n in self._cpp_signature]

    @property
    def c_args(self):
        if self._can_template:
            return [
                arg.replace(f"{self._name}", f"{self._name}.value()")
                for arg in self._c_args
            ]
        return self._c_args

    def schema_validator(self):
        if self._can_template:
            return (
                f'cv.Required("{self._name}"): cv.templatable({self._schema_validator})'
            )
        return f'cv.Required("{self._name}"): {self._schema_validator}'

    def cpp_gen_code(self):
        if self._can_template:
            return f'{self._name} = await cg.templatable(config["{self._name}"], [], {self._python_ctype})'
        return f'{self._name} = await cg.get_variable(config["{self._name}"])'

    def __repr__(self) -> str:
        return f"{self.__class__}[{self.name} ({self.type})]"


class PodArgument(Argument):
    def __init__(self, arg: clang.cindex.Cursor):
        super().__init__()
        # print(f"New pod {arg.spelling}")

        self._name = arg.spelling
        self._is_const = arg.spelling.startswith("const")
        self._is_pointer = False
        self._kind = arg.type.get_canonical().spelling
        self._c_args = [f"{self._name}"]
        self._cpp_signature = [(self._kind, self._name)]
        self._is_enum = (
            Argument.qualified_type(arg.type).kind == clang.cindex.TypeKind.ENUM
        )
        if self._is_enum:
            self._schema_validator = f"cv.enum(ENUM_{to_python_enum(self._kind)})"
            self._python_ctype = f"ENUM_{to_python_enum(self._kind)}"
        else:
            self._schema_validator = clang_pod_to_python_schema(
                resolved_type(arg.type).kind
            )
            self._python_ctype = clang_pod_to_python_type(resolved_type(arg.type).kind)
            self._can_template = True

    @classmethod
    def collect_args(cls, args: List[clang.cindex.Cursor | Argument]):
        for i in range(len(args)):
            subset = args[i]
            if isinstance(subset, clang.cindex.Cursor):

                if (
                    Argument.qualified_type(subset.type).kind
                    != clang.cindex.TypeKind.POINTER
                    and subset.type.is_pod()
                ):
                    start = args[:i]
                    end = args[i + 1 :]
                    start.append(PodArgument(subset))
                    start.extend(end)
                    return PodArgument.collect_args(start)
        return args

    def __repr__(self) -> str:
        return f"{self.__class__}[{self.name} ({self.type}) enum: {self._is_enum}]"


class CharStarArgument(Argument):
    def __init__(self, arg: clang.cindex.Cursor):
        super().__init__()
        # print(f"New charstar {arg.spelling}")

        self._name = arg.spelling
        self._is_const = True
        self._is_pointer = False
        self._kind = "CharString"
        self._c_args = [f"{self._name}.c_str()"]
        self._cpp_signature = [("std::string", self._name)]
        self._schema_validator = "cv.string"
        self._python_ctype = "cg.std_string"
        self._can_template = True
        self._needs_ref = True

    @classmethod
    def collect_args(cls, args: List[clang.cindex.Cursor | Argument]):
        for i in range(len(args)):
            subset = args[i]
            if isinstance(subset, clang.cindex.Cursor):
                if (
                    subset.type.kind == clang.cindex.TypeKind.POINTER
                    and subset.type.get_pointee().kind == clang.cindex.TypeKind.CHAR_S
                    and subset.type.spelling.startswith("const")
                ):

                    start = args[:i]
                    end = args[i + 1 :]
                    start.append(CharStarArgument(subset))
                    start.extend(end)
                    return CharStarArgument.collect_args(start)
        return args


class StringArgument(Argument):
    def __init__(self, args: List[clang.cindex.Cursor]):
        super().__init__()
        # print(f"New string {args[0].spelling}")
        self._name = args[0].spelling
        self._is_const = True
        self._is_pointer = False
        self._kind = "String"
        self._c_args = [f"{self._name}.c_str()", f"{self._name}.size()"]
        self._cpp_signature = [("std::string", self._name)]
        self._schema_validator = "cv.string"
        self._python_ctype = "cg.std_string"
        self._can_template = True
        self._needs_ref = True

    @classmethod
    def collect_args(cls, args: List[clang.cindex.Cursor | Argument]):
        for i in range(len(args) - 1):
            subset = args[i : i + 2]
            if len(subset) == 2:
                if isinstance(subset[0], clang.cindex.Cursor) and isinstance(
                    subset[1], clang.cindex.Cursor
                ):
                    if (
                        subset[0].type.kind == clang.cindex.TypeKind.POINTER
                        and subset[0].type.get_pointee().kind
                        == clang.cindex.TypeKind.CHAR_S
                        and Argument.qualified_type(subset[1].type).kind
                        == clang.cindex.TypeKind.INT
                    ):

                        start = args[:i]
                        end = args[i + 2 :]
                        start.append(StringArgument(subset))
                        start.extend(end)
                        return StringArgument.collect_args(start)

        return args


class ListArgument(Argument):
    def __init__(self, args: List[clang.cindex.Cursor]):
        super().__init__()
        self._name = args[0].spelling
        self._is_const = resolved_type(args[0].type).spelling.startswith("const")
        self._is_pointer = False
        self._needs_ref = True

        if resolved_type(args[0].type).kind == clang.cindex.TypeKind.VOID:
            self._kind = "uint8_t"
        else:
            self._kind = resolved_type(args[0].type).spelling.replace("const ", "")
        self._c_args = [f"{self._name}.data()", f"{self._name}.size()"]
        self._cpp_signature = [(f"std::vector<{self._kind}>", self._name)]
        self._schema_validator = f"cv.ensure_list({clang_pod_to_python_schema(resolved_type(args[0].type).kind)})"
        self._python_ctype = f"cg.std_vector({clang_pod_to_python_type(resolved_type(args[0].type).kind)})"

    @classmethod
    def collect_args(cls, args: List[clang.cindex.Cursor | Argument]):
        for i in range(len(args) - 1):
            subset = args[i : i + 2]
            if len(subset) == 2:
                if isinstance(subset[0], clang.cindex.Cursor) and isinstance(
                    subset[1], clang.cindex.Cursor
                ):
                    if (
                        subset[0].type.kind == clang.cindex.TypeKind.POINTER
                        and resolved_type(subset[0].type).kind
                        != clang.cindex.TypeKind.CHAR_S
                        and resolved_type(subset[0].type).kind
                        != clang.cindex.TypeKind.RECORD
                        and resolved_type(subset[0].type).kind
                        != clang.cindex.TypeKind.POINTER
                        and resolved_type(subset[0].type).kind
                        != clang.cindex.TypeKind.FUNCTIONPROTO
                        and Argument.qualified_type(subset[1].type).kind
                        == clang.cindex.TypeKind.INT
                    ):

                        start = args[:i]
                        end = args[i + 2 :]
                        start.append(ListArgument(subset))
                        start.extend(end)
                        return ListArgument.collect_args(start)

        return args


class RawListArgument(ListArgument):
    def __init__(self, args: List[clang.cindex.Cursor]):
        super().__init__(args)
        if resolved_type(args[0].type).kind == clang.cindex.TypeKind.VOID:
            self._c_args = [f"static_cast<void*>({self._name}.data())"]
        else:
            self._c_args = [f"{self._name}.data()"]


class ColorArgument(Argument):
    def __init__(self, offset: int, args: List[clang.cindex.Cursor]) -> None:
        super().__init__()
        if offset == 0:
            self._name = "c"
        else:
            self._name = f"c{offset}"
        self._is_const = True
        self._is_pointer = False
        self._kind = "Color"
        if Argument.qualified_type(args[0].type).kind == clang.cindex.TypeKind.FLOAT:
            self._c_args = [
                f"{self._name}.red/255.f",
                f"{self._name}.green/255.f",
                f"{self._name}.blue/255.f",
            ]
        else:
            self._c_args = [
                f"{self._name}.red",
                f"{self._name}.green",
                f"{self._name}.blue",
            ]
        self._cpp_signature = [("Color", self._name)]
        self._schema_validator = "cv.use_id(color.ColorStruct)"
        self._can_template = False
        self._needs_ref = True

    @classmethod
    def count_color_args(cls, args: List[clang.cindex.Cursor | Argument]):
        count = 0
        for x in args:
            if isinstance(x, ColorArgument):
                count = count + 1
        return count

    @classmethod
    def collect_args(cls, args: List[clang.cindex.Cursor | Argument]):
        # print(f"Collect colors {args}")
        for i in range(len(args) - 1):
            subset = args[i : i + 3]
            if len(subset) == 3:
                # print(f"subset ok {subset}")
                if (
                    isinstance(subset[0], clang.cindex.Cursor)
                    and isinstance(subset[1], clang.cindex.Cursor)
                    and isinstance(subset[2], clang.cindex.Cursor)
                ):

                    if (
                        subset[0].spelling == "r"
                        and subset[1].spelling == "g"
                        and subset[2].spelling == "b"
                    ):
                        if True in [
                            Argument.qualified_type(x.type).kind
                            == clang.cindex.TypeKind.FLOAT
                            or Argument.qualified_type(x.type).kind
                            == clang.cindex.TypeKind.UCHAR
                            for x in subset
                        ]:
                            start = args[:i]
                            end = args[i + 3 :]
                            start.append(
                                ColorArgument(
                                    ColorArgument.count_color_args(start), subset
                                )
                            )
                            start.extend(end)
                            return ColorArgument.collect_args(start)
        return args


class Command(object):

    def __init__(self, node: clang.cindex.Cursor) -> None:
        self.name = node.spelling
        self.return_type = node.result_type.spelling
        self.args = StringArgument.collect_args(list(node.get_arguments()))
        self.args = ColorArgument.collect_args(self.args)
        self.args = ListArgument.collect_args(self.args)
        self.args = CharStarArgument.collect_args(self.args)
        self.args = PodArgument.collect_args(self.args)

        # remove ctx
        self.args = self.args[1:]
        if True in [Argument.is_cursor(s) for s in self.args]:
            self.is_valid = False
        else:
            self.is_valid = True

        self.comment = node.raw_comment
        self.cpp_name = to_camel_case_member(to_naked_name(node.spelling))

    def __repr__(self) -> str:
        return f"{self.__class__}[{self.return_type} {self.name}({self.args})]"

    @property
    def expose_python_schema(self):
        return self.return_type == "void"

    @property
    def ctx_args(self):
        a = ["this->ctx_"]
        a.extend(list(itertools.chain(*[x.c_args for x in self.args])))
        return ", ".join(a)

    @property
    def python_schema(self):
        validators = [x.schema_validator() for x in self.args]
        schema = f"{to_schema_name(self.name)}_SCHEMA = cv.Schema({{"
        if len(validators) > 0:
            schema = schema + "\n   "
        schema = schema + ",\n   ".join(validators)
        if len(validators) > 0:
            schema = schema + "\n"
        schema = schema + "})"
        return schema

    @property
    def python_to_code(self):
        lines = [
            f'{to_camel_case(self.name)} = ctx_graphics_ns.class_("{to_camel_case(self.name)}")',
            f'@register_ctx_draw_command("{to_naked_name(self.name)}", { to_camel_case(self.name)}, {to_schema_name(self.name)}_SCHEMA)',
            f"async def make{to_camel_case(self.name)}(config,typeid):",
        ]
        lines.extend(["   " + x.cpp_gen_code() for x in self.args])
        arg_names = ",".join([x.name for x in self.args])
        lines.append(f'   return [MockObj("it").{self.cpp_name}({arg_names})]')
        return "\n".join(lines)

    @property
    def cpp_method(self):
        cpp_args = ", ".join(
            list(itertools.chain(*[x.cpp_signature for x in self.args]))
        )
        if self.return_type == "void":
            return f"inline CtxDrawing &{self.cpp_name}({cpp_args}) {{ {self.name}({self.ctx_args});  return *this;}}"
        else:
            return f"inline {self.return_type} {self.cpp_name}({cpp_args}) {{ return {self.name}({self.ctx_args});}}"


class CtxPutImageDataCommand(Command):

    def __init__(self, node: clang.cindex.Cursor) -> None:
        super().__init__(node)
        start = self.args[:4]
        end = self.args[4 + 1 :]
        start.append(RawListArgument(list(node.get_arguments())[5:]))
        start.append(PodArgument(list(node.get_arguments())[6]))
        start.extend(end)
        self.args = start
        self.is_valid = True

    @property
    def expose_python_schema(self):
        return False


class CtxDefineTexture(Command):
    def __init__(self, node: clang.cindex.Cursor) -> None:
        super().__init__(node)
        args = list(node.get_arguments())
        self.args = [
            CharStarArgument(args[1]),
            PodArgument(args[2]),
            PodArgument(args[3]),
            PodArgument(args[4]),
            PodArgument(args[5]),
            RawListArgument(args[6:]),
        ]
        self.args[0]._is_const = False
        for i in range(len(self.args)):
            self.args[i]._can_template = False
        self.return_type = "std::string"
        self.is_valid = True

    @property
    def cpp_method(self):
        # last value is the return eid
        cpp_args = ", ".join(
            list(itertools.chain(*[x.cpp_signature for x in self.args]))
        )

        return f"inline {self.return_type} {self.cpp_name}({cpp_args}) {{ std::vector<char> res(eid.size(),0); {self.name}({self.ctx_args}, res.data()); return std::string(res.begin(), res.end());}}"

    @property
    def ctx_args(self):
        a = ["this->ctx_"]
        a.extend(list(itertools.chain(*[x.c_args for x in self.args])))
        return ", ".join(a)

    @property
    def expose_python_schema(self):
        return True


class CtxRasterizerReinit(Command):
    def __init__(self, node: clang.cindex.Cursor) -> None:
        super().__init__(node)

    @property
    def expose_python_schema(self):
        return False


command_overrides = {
    "ctx_put_image_data": lambda nodes: CtxPutImageDataCommand(nodes),
    "ctx_define_texture": lambda nodes: CtxDefineTexture(nodes),
    "ctx_rasterizer_reinit": lambda nodes: CtxRasterizerReinit(nodes),
}

class Enum(object):

    def __init__(self, node: clang.cindex.Cursor) -> None:
        self.name: str = node.spelling
        self.values: List[str] = [e.spelling for e in node.get_children()]
        self.comment = node.raw_comment

    def __repr__(self) -> str:
        return f"{self.__class__}[{self.name}: {self.values}]"

    @property
    def python_enums(self):
        lines = []
        lines.append(f'{self.name} = ctx_graphics_ns.enum("{self.name}")')
        lines.append(f"ENUM_{to_python_enum(self.name)} = {{")
        prefix = os.path.commonprefix(self.values)
        for value in self.values:
            str_val = value.removeprefix(f"{prefix}")
            lines.append(f'  "{str_val.lower()}": {self.name}.{value},')
        lines.append("}")
        return "\n".join(lines)


class Struct(object):

    def __init__(self, node: clang.cindex.Cursor) -> None:

        self.name: str = node.type.get_typedef_name()
        if len(self.name) == 0:
            self.name = node.spelling
        self.values: dict[str, str] = dict(
            [(e.spelling, e.type.spelling) for e in node.get_children()]
        )
        self.comment = node.raw_comment

    @property
    def python_schema(self):
        return f'{self.name} = ctx_graphics_ns.struct("{self.name}")'

    def __repr__(self) -> str:
        return f"{self.__class__}[{self.name}: {self.values}]"


def find_functions(node: clang.cindex.Cursor, idx: int):
    methods: dict[str, Command] = {}

    # if node.kind == clang.cindex.CursorKind.FUNCTION_DECL:
    if node.kind.is_declaration() and node.linkage == clang.cindex.LinkageKind.EXTERNAL:
        # if node.linkage == clang.cindex.LinkageKind.EXTERNAL:
        if node.canonical.kind == clang.cindex.CursorKind.FUNCTION_DECL:
            if node.spelling.startswith("_") or node.spelling in blacklist:
                return methods
            if len(list(node.get_arguments())) > 0:
                if list(node.get_arguments())[0].type.spelling == "Ctx *":
                    if d := node.get_definition():
                        if node.spelling in command_overrides:
                            met = command_overrides[node.spelling](node)
                        else:
                            met = Command(node)
                        if met.is_valid:
                            methods[node.spelling] = met
                        else:
                            print(
                                f"Values not converted {met.name} {[resolved_type_info(s.type) for s in met.args if Argument.is_cursor(s)]}"
                            )

                # else:
                #   print(f"{node.spelling} is not defined")
    else:
        for c in node.get_children():
            methods = {**methods, **find_functions(c, idx + 1)}
    return methods


def find_enums(node: clang.cindex.Cursor, idx: int):
    enums: dict[str, Enum] = {}
    if node.kind.is_declaration() and node.linkage == clang.cindex.LinkageKind.EXTERNAL:
        if node.kind == clang.cindex.CursorKind.ENUM_DECL and node.spelling.startswith(
            "Ctx"
        ):
            enums[node.spelling] = Enum(node)
    else:
        for c in node.get_children():
            enums = {**enums, **find_enums(c, idx + 1)}
    return enums


def find_structs(node: clang.cindex.Cursor, idx: int):
    structs: dict[str, Struct] = {}
    if node.kind.is_declaration() and node.linkage == clang.cindex.LinkageKind.EXTERNAL:
        if (
            node.kind == clang.cindex.CursorKind.STRUCT_DECL
            and not node.spelling.startswith("_")
            and not node.canonical.location.is_in_system_header
        ):
            structs[node.spelling] = Struct(node)
    else:
        for c in node.get_children():
            structs = {**structs, **find_structs(c, idx + 1)}
    return structs


def get_config():
    with open("local.conf") as conf_file:

        def get_args(lines):

            return (
                [f"-D{x[0]}={x[1]}" for x in lines],
                [(x[0], x[1]) for x in lines],
            )

        conf_lines = [x.removesuffix("\n").split("=") for x in conf_file.readlines()]
        conf_lines.extend(
            [
                ["CTX_ENABLE_RGB332", "0"],
                ["CTX_32BIT_SEGMENTS", "0"],
                ["CTX_AVOID_CLIPPED_SUBDIVISION", "0"],
                ["CTX_BAREMETAL", "1"],
                ["CTX_COMPOSITE_O2", "1"],
                ["CTX_ENABLE_GRAY1", "1"],
                ["CTX_ENABLE_GRAY2", "1"],
                ["CTX_ENABLE_GRAY4", "1"],
                ["CTX_ENABLE_RGB565_BYTESWAPPED", "1"],
                ["CTX_ENABLE_RGB565", "1"],
                ["CTX_GRADIENT_CACHE_ELEMENTS", "128"],
                ["CTX_GSTATE_PROTECT", "1"],
                ["CTX_LIMIT_FORMATS", "1"],
                ["CTX_MAX_CBS", "8"],
                ["CTX_MAX_DASHES", "32"],
                ["CTX_MAX_DEVICES", "1"],
                ["CTX_MAX_EDGES", "127"],
                ["CTX_MAX_GRADIENT_STOPS", "10"],
                ["CTX_MAX_KEYBINDINGS", "24"],
                ["CTX_MAX_KEYDB", "16"],
                ["CTX_MAX_LISTEN_FDS", "1"],
                ["CTX_MAX_PENDING", "64"],
                ["CTX_MAX_STATES", "16"],
                ["CTX_NATIVE_GRAYA8", "0"],
                ["CTX_ONE_FONT_ENGINE", "0"],
                ["CTX_FONT_ENGINE_CTX", "1"],
                ["CTX_PARSER_FIXED_TEMP", "1"],
                ["CTX_TERMINAL_EVENTS", "0"],
                ["CTX_TILED", "0"],
                ["CTX_VT_STYLE_SIZE", "32"],
                ["CTX_1BIT_CLIP", "1"],
                ["CTX_ENABLE_CLIP", "1"],
                ["CTX_BLENDING_AND_COMPOSITING", "1"],
                ["CTX_COMPOSITING_GROUPS", "1"],
                ["CTX_PROTOCOL_U8_COLOR", "1"],
            ]
        )

        return get_args(conf_lines)


def get_compile_commands(cmds: str):
    with open(cmds, "r") as f:
        json_cmds = json.load(f)
        print(len(json_cmds))
        args = json_cmds[0]["command"].split(" ")
        return [
            x
            for x in args
            if (x.startswith("-I") or x.startswith("-D")) and not x.endswith('"')
        ]


build_args, define_args = get_config()
# build_args.extend(get_compile_commands("/home/geiseri/esphome/compile_commands.json"))
build_args.append("-DCTX_ESP=1")
build_args.append("-v")
build_args.append("-I/usr/include/clang/18/include/")
# build_args.append("/home/geiseri/.platformio/packages/framework-arduinoespressif32/")
build_args.append("--no-system-header-prefix=/usr/include/x86_64-linux-gnu")


index = clang.cindex.Index.create()
print("build args", build_args)
tu = index.parse(
    "_ctx.c",
    build_args,
    unsaved_files=[
        (
            "_ctx.c",
            "\n".join([f"#define {name} {value}" for name, value in define_args])
            + '\n#define CTX_IMPLEMENTATION\n#include "ctx.h"\nint main(int argc, char**argv){Ctx *ctx = ctx_new (-1, -1, NULL);}',
        ),
    ],
    options=clang.cindex.TranslationUnit.PARSE_DETAILED_PROCESSING_RECORD,
)


# with open("dump.txt", "w") as dump:
#    for x in tu.diagnostics:
#        dump.write(f"{x.spelling} {x.format()}\n")
for x in tu.diagnostics:
    print(f"{x.spelling} {x.format()}")
print("Translation unit:", tu.spelling)
methods = find_functions(tu.cursor, 1)
enums = find_enums(tu.cursor, 1)
structs = find_structs(tu.cursor, 1)

methods = dict(sorted([(k, v) for k, v in methods.items() if k not in blacklist]))

py_output_lines = []
cpp_output_lines = []

with open("ctx_drawing.h.in", "r") as cpp:
    cpp_output_lines = [x.removesuffix("\n") for x in cpp.readlines()]
with open("ctx_schema.py.in", "r") as py:
    py_output_lines = [x.removesuffix("\n") for x in py.readlines()]

## Define values
py_output_lines.append(f"CTX_DEFINES={{")
for name, value in define_args:
    py_output_lines.append(f'   "{name.lower()}":("{name}",{value}),')
py_output_lines.append("}")

for name, value in define_args:
    py_output_lines.append(f'CONF_{name.removeprefix("CTX_")} = "{name.lower()}"')

for name, values in structs.items():
    py_output_lines.append(values.python_schema)
    py_output_lines.append("\n")
for name, values in enums.items():
    py_output_lines.append(values.python_enums)
    py_output_lines.append("\n")
for name, values in methods.items():
    if values.expose_python_schema:
        py_output_lines.append(values.python_schema)
        py_output_lines.append("\n")
for name, values in methods.items():
    if values.expose_python_schema:
        py_output_lines.append(values.python_to_code)
        py_output_lines.append("\n")
for name, values in methods.items():
    cpp_output_lines.append(f"   {values.cpp_method}")
cpp_output_lines.append("};")
cpp_output_lines.append("\n")
# for name,args in f.items():
# cpp_output_lines.extend(make_struct(name, args))
#    cpp_output_lines.append("\n")
cpp_output_lines.append("}")

with open("ctx_drawing.h", "w") as cpp:
    cpp.write("\n".join(cpp_output_lines))
with open("ctx_schema.py", "w") as py:
    py.writelines("\n".join(py_output_lines))
