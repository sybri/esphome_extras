# coding=utf-8
#
# Copyright (C) 2024 Ian Reinhart Geiser <geiseri@geekcentral.pub>
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.
#

"""
Plugin that will convert an inkscape document to ctx2d c code.  Based off of ink2canvas_lib plugin.
"""
from textwrap import dedent, indent
import re
from inkex import Color


def make_c_string(text):
    return re.sub(r"\W+", "_", text)


class Canvas:
    def __init__(self, context="ctx"):
        self.obj = context
        self.code = []  # stores the code
        self._indent = 4

    def write(self, text):
        self.code.append(indent(text, self._indent * " "))

    @staticmethod
    def get_color(rgb: Color) -> list[float]:
        cols = rgb.to_floats()
        cols[3] = rgb.alpha
        return cols

    def indent(self):
        pass

    def unindent(self):
        pass

    def output(self) -> str:
        raise NotImplementedError()

    def comment(self, text: str) -> None:
        raise NotImplementedError()

    def begin_path(self) -> None:
        raise NotImplementedError()

    def create_linear_gradient(
        self, x1: float, y1: float, x2: float, y2: float
    ) -> None:
        raise NotImplementedError()

    def create_radial_gradient(
        self, cx1: float, cy1: float, rx: float, cx2: float, cy2: float, ry: float
    ) -> None:
        raise NotImplementedError()

    def add_color_stop(self, pos, color: Color) -> None:
        raise NotImplementedError()

    def set_opacity(self, value: float) -> None:
        raise NotImplementedError()

    def set_fill_rule(self, rule: str) -> None:
        raise NotImplementedError()

    def set_miter_limit(self, value: float) -> None:
        raise NotImplementedError()

    def set_fill(self, value: Color) -> None:
        raise NotImplementedError()

    def set_stroke_source(self) -> None:
        raise NotImplementedError()

    def set_stroke(self, value: Color) -> None:
        raise NotImplementedError()

    def set_stroke_width(self, value: float) -> None:
        raise NotImplementedError()

    def set_stroke_linecap(self, value: str) -> None:
        raise NotImplementedError()

    def set_stroke_linejoin(self, value: str) -> None:
        raise NotImplementedError()

    def set_stroke_miterlimit(self, value: float) -> None:
        raise NotImplementedError()

    def set_font_family(self, value: str) -> None:
        raise NotImplementedError()

    def set_font_size(self, value: float) -> None:
        raise NotImplementedError()

    def set_view_box(self, x: float, y: float, w: float, h: float) -> None:
        raise NotImplementedError()

    def move_to(self, x: float, y: float) -> None:
        raise NotImplementedError()

    def line_to(self, x: float, y: float) -> None:
        raise NotImplementedError()

    def close_path(self) -> None:
        raise NotImplementedError()

    def quadratic_curve_to(self, cpx: float, cpy: float, x: float, y: float) -> None:
        raise NotImplementedError()

    def bezier_curve_to(
        self, x1: float, y1: float, x2: float, y2: float, x: float, y: float
    ) -> None:
        raise NotImplementedError()

    def arc(
        self,
        rx: float,
        ry: float,
        rotation: float,
        large: float,
        sweep: float,
        x1: float,
        y1: float,
    ) -> None:
        raise NotImplementedError()

    def fill_text(self, text: str, x: float, y: float) -> None:
        raise NotImplementedError()

    def translate(self, cx: float, cy: float) -> None:
        raise NotImplementedError()

    def rotate(self, angle: float) -> None:
        raise NotImplementedError()

    def scale(self, rx: float, ry: float) -> None:
        raise NotImplementedError()

    def transform(
        self, m11: float, m12: float, m21: float, m22: float, dx: float, dy: float
    ) -> None:
        raise NotImplementedError()

    def save(self) -> None:
        raise NotImplementedError()

    def restore(self) -> None:
        raise NotImplementedError()

    def finish_fill(self) -> None:
        raise NotImplementedError()

    def finish_stroke(self) -> None:
        raise NotImplementedError()

    def set_line_dash(self, dasharray: list[float]) -> None:
        raise NotImplementedError()

    def set_line_dash_offset(self, offset: float) -> None:
        raise NotImplementedError()


class CCanvas(Canvas):

    def indent(self):
        self._indent = self._indent + 2

    def unindent(self):
        self._indent = self._indent - 2

    def output(self):
        c_code = f"""
#ifndef {make_c_string(self.obj.upper())}_H
#define {make_c_string(self.obj.upper())}_H
#include "ctx.h"

void draw_{make_c_string(self.obj.lower())}(Ctx *ctx) {{
{"\n".join(self.code)}
}}
#endif
        """
        return dedent(c_code)

    def comment(self, text: str) -> None:
        self.write(f"/* {text} */")

    def begin_path(self):
        self.write("ctx_begin_path(ctx);")

    def create_linear_gradient(self, x1, y1, x2, y2):
        self.write(f"ctx_linear_gradient(ctx, {x1},{y1},{x2},{y2});")

    def create_radial_gradient(self, cx1, cy1, rx, cx2, cy2, ry):
        self.write(f"ctx_radial_gradient(ctx, {cx1}, {cy1}, {rx}, {cx2}, {cy2}, {ry});")

    def add_color_stop(self, pos, color):
        stop = self.get_color(color)
        self.write(
            f"ctx_gradient_add_stop(ctx, {pos}, {stop[0]:0.2f}, {stop[1]:0.2f}, {stop[2]:0.2f}, {stop[3]:0.2f});"
        )

    def set_opacity(self, value):
        self.write(f"ctx_global_alpha(ctx, {value});")

    def set_fill_rule(self, rule):
        self.write(f"ctx_fill_rule(ctx, {rule});")

    def set_miter_limit(self, value: float):
        self.write(f"ctx_miter_limit(ctx, {value});")

    def set_fill(self, value: Color):
        fill = self.get_color(value)
        self.write(
            f"ctx_rgba(ctx, {fill[0]:0.2f}, {fill[1]:0.2f}, {fill[2]:0.2f}, {fill[3]:0.2f});"
        )

    def set_stroke_source(self):
        self.write("ctx_stroke_source(ctx);")

    def set_stroke(self, value: Color):
        stroke = self.get_color(value)
        self.write(
            f"ctx_rgba_stroke(ctx, {stroke[0]:0.2f}, {stroke[1]:0.2f}, {stroke[2]:0.2f}, {stroke[3]:0.2f});"
        )

    def set_stroke_width(self, value: float):
        self.write(f"ctx_line_width(ctx, {value});")

    def set_stroke_linecap(self, value):
        self.write(f"ctx_line_cap(ctx, {value});")

    def set_stroke_linejoin(self, value):
        self.write(f"ctx_line_join(ctx, {value})';")

    def set_stroke_miterlimit(self, value: float):
        self.write(f"ctx_miter_limit(ctx, {value});")

    def set_font_family(self, value: str):
        self.write(f'ctx_font_famil(ctx, "{value}");')

    def set_font_size(self, value: float):
        self.write(f"ctx_font_size(ctx, {value});")

    def set_view_box(self, x, y, w, h):
        self.write(f"ctx_view_box(ctx, {x}, {y}, {w}, {h});")

    def move_to(self, x, y):
        self.write(f"ctx_move_to(ctx, {x}, {y});")

    def line_to(self, x, y):
        self.write(f"ctx_line_to(ctx, {x}, {y});")

    def close_path(self):
        self.write("ctx_close_path(ctx);")

    def quadratic_curve_to(self, cpx, cpy, x, y):
        self.write(f"ctx_quad_to(ctx, {cpx}, {cpy}, {x}, {y});")

    def bezier_curve_to(self, x1, y1, x2, y2, x, y):
        self.write(f"ctx_curve_to(ctx, {x}, {y}, {x1}, {y1}, {x2}, {y2});")

    def arc(self, rx, ry, rotation, large, sweep, x1, y1):
        self.write(
            f"ctx_svg_arc_to(ctx, {rx}, {ry}, {rotation}, {large}, {sweep}, {x1}, {y1});"
        )

    def fill_text(self, text, x, y):
        self.write(f'ctx_fill_text(ctx, "{text}", {x}, {y});')

    def translate(self, cx, cy):
        self.write(f"ctx_translate(ctx, {cx}, {cy});")

    def rotate(self, angle):
        self.write(f"ctx_rotate(ctx, {angle});")

    def scale(self, rx, ry):
        self.write(f"ctx_scale(ctx, {rx}, {ry});")

    def transform(self, m11, m12, m21, m22, dx, dy):
        self.write(
            f"ctx_set_transform(ctx, {m11}, {m12}, {m21}, {m22}, {dx}, {dy}, 0, 0, 1);"
        )

    def save(self):
        self.write("ctx_save(ctx);")
        self.indent()

    def restore(self):
        self.unindent()
        self.write("ctx_restore(ctx);")

    def finish_fill(self):
        self.write("ctx_fill(ctx);")

    def finish_stroke(self):
        self.write("ctx_stroke(ctx);")

    def set_line_dash(self, dasharray: list[float]):
        dashes = ",".join([f"{x}" for x in dasharray])
        self.write(f"ctx_line_dash(ctx, {{{dashes}}}, {len(dasharray)});")

    def set_line_dash_offset(self, offset):
        self.write(f"ctx_line_dash_offset(ctx, {offset});")


class CtxCanvas(Canvas):
    def __init__(self, context="ctx"):
        super().__init__(context)
        self._indent = 0


    @staticmethod
    def ctxify(text: str):
        return "".join(
            x.capitalize() for x in text.removeprefix("CTX_").lower().split("_")
        )

    def output(self) -> str:
        return " ".join(self.code)

    def comment(self, text: str) -> None:
        self.write(f"\n# {text}\n")

    def begin_path(self) -> None:
        self.write("N")

    def create_linear_gradient(
        self, x1: float, y1: float, x2: float, y2: float
    ) -> None:
        self.write(f"f {x1} {y1} {x2} {y2}")

    def create_radial_gradient(
        self, cx1: float, cy1: float, rx: float, cx2: float, cy2: float, ry: float
    ) -> None:
        self.write(f"o {cx1} {cy1} {rx} {cx2} {cy2} {ry}")

    def add_color_stop(self, pos, color: Color) -> None:
        cols = self.get_color(color)
        self.write(f"p {pos} {cols[0]} {cols[1]} {cols[2]} {cols[3]}")

    def set_opacity(self, value: float) -> None:
        self.write(f"ka {value}")

    def set_fill_rule(self, rule: str) -> None:
        pass

    def set_miter_limit(self, value: float) -> None:
        self.write(f"kl {value}")

    def set_fill(self, value: Color) -> None:
        cols = self.get_color(value)
        self.write(f"rgba {cols[0]} {cols[1]} {cols[2]} {cols[3]}")

    def set_stroke_source(self) -> None:
        self.write("_")

    def set_stroke(self, value: Color) -> None:
        cols = self.get_color(value)
        self.write(f"_ rgba {cols[0]} {cols[1]} {cols[2]} {cols[3]}")

    def set_stroke_width(self, value: float) -> None:
        self.write(f"kw {value}")

    def set_stroke_linecap(self, value: str) -> None:
        self.write(f"kc {self.ctxify(value)}")

    def set_stroke_linejoin(self, value: str) -> None:
        self.write(f"kj {self.ctxify(value)}")

    def set_stroke_miterlimit(self, value: float) -> None:
        self.write(f"kl {value}")

    def set_font_family(self, value: str) -> None:
        self.write(f"n {value}")

    def set_font_size(self, value: float) -> None:
        self.write(f"kf {value}")

    def set_view_box(self, x: float, y: float, w: float, h: float) -> None:
        pass

    def move_to(self, x: float, y: float) -> None:
        self.write(f"M {x} {y}")

    def line_to(self, x: float, y: float) -> None:
        self.write(f"L {x} {y}")

    def close_path(self) -> None:
        self.write("z")

    def quadratic_curve_to(self, cpx: float, cpy: float, x: float, y: float) -> None:
        self.write(f"Q {cpx} {cpy} {x} {y}")

    def bezier_curve_to(
        self, x1: float, y1: float, x2: float, y2: float, x: float, y: float
    ) -> None:
        self.write(f"C {x} {y} {x1} {y1} {x2} {y2}")

    def arc(
        self,
        rx: float,
        ry: float,
        rotation: float,
        large: float,
        sweep: float,
        x1: float,
        y1: float,
    ) -> None:
        self.write(f"A {rx} {ry} {rotation} {large} {sweep} {x1} {y1}")

    def fill_text(self, text: str, x: float, y: float) -> None:
        self.write(f"M {x} {y} {text}")

    def translate(self, cx: float, cy: float) -> None:
        self.write(f"Y {cx} {cy}")

    def rotate(self, angle: float) -> None:
        self.write(f"J {angle}")

    def scale(self, rx: float, ry: float) -> None:
        self.write(f"O {rx} {ry}")

    def transform(
        self, m11: float, m12: float, m21: float, m22: float, dx: float, dy: float
    ) -> None:
        self.write(f"W {m11} {m12} {m21} {m22} {dx} {dy} 0 0 1")

    def save(self) -> None:
        self.write("g")

    def restore(self) -> None:
        self.write("G")

    def finish_fill(self) -> None:
        self.write("F")

    def finish_stroke(self) -> None:
        self.write("u")

    def set_line_dash(self, dasharray: list[float]) -> None:
        dashs = " ".join([str(x) for x in dasharray])
        self.write(f"d {dashs}")

    def set_line_dash_offset(self, offset: float) -> None:
        self.write(f"kD {offset}")
