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
    return re.sub(r'\W+', '_', text)

class Canvas:
    """Canvas API helper class"""

    def __init__(self, context="ctx"):
        self.obj = context
        self.code = []  # stores the code
        self.indent = 4

    def write(self, text):
        self.code.append(indent(text, self.indent * " "))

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

    @staticmethod
    def get_color(rgb: Color) -> list[float]:
        cols = rgb.to_floats()
        cols[3] = rgb.alpha
        return cols

    def set_opacity(self, value):
        self.write(f"ctx_global_alpha(ctx, {value});")

    def set_fill_rule(self, rule):
        self.write(f"ctx_fill_rule(ctx, {rule});")

    def set_miter_limit(self, value):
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

    def set_stroke_miterlimit(self, value):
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
        self.indent = self.indent + 2

    def restore(self):
        self.indent = self.indent - 2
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
