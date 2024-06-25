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
Element walking of inkscape svg
"""

from __future__ import unicode_literals
import math

import inkex
import inkex.interfaces
import inkex.interfaces.IElement
from ctx2d import Canvas


def fixup_floats(args):
    return [float(f"{float(x):.8f}") for x in args]


class Element:
    """Base Element"""

    def __init__(self, node: inkex.IBaseElement, ctx: Canvas, logger):
        self.node = node
        self.ctx = ctx
        self.logger = logger


class GradientDef(Element):
    @property
    def stops(self) -> list[inkex.Stop]:
        return self.node.stops

    def draw(self):
        for s in self.stops:
            col = inkex.Color(s.style("stop-color")).to_rgba(s.style("stop-opacity"))
            self.ctx.add_color_stop(s.offset, col)


class LinearGradientDef(GradientDef):
    @property
    def data(self):
        x1 = self.node.attrib.get("x1", 0)
        y1 = self.node.attrib.get("y1", 0)
        x2 = self.node.attrib.get("x2", 0)
        y2 = self.node.attrib.get("y2", 0)
        return (x1, y1, x2, y2)

    def draw(self):
        self.ctx.create_linear_gradient(*fixup_floats(self.data))
        super().draw()


class RadialGradientDef(GradientDef):
    @property
    def data(self):
        cx = self.node.attrib.get("cx", 0)
        cy = self.node.attrib.get("cy", 0)
        r = self.node.attrib.get("r", 0)
        fx = self.node.attrib.get("fx", 0)
        fy = self.node.attrib.get("fy", 0)
        return (cx, cy, r, fx, fy, r)

    def draw(self):
        self.ctx.create_radial_gradient(*fixup_floats(self.data))
        super().draw()


class AbstractShape(Element):

    def __init__(self, node: inkex.IBaseElement, ctx: Canvas, logger):
        super().__init__(node, ctx, logger)
        self.has_stroke = False
        self.has_fill = False

    def get_style(self) -> inkex.Style:
        return self.node.specified_style()

    @property
    def stroke_dasharray(self):
        if "stroke-dasharray" not in self.get_style():
            return None
        stroke = self.get_style()("stroke-dasharray")
        self.has_stroke = True
        return fixup_floats([float(self._fu(x)) for x in stroke])  # type: ignore

    @property
    def stroke_dashoffset(self):
        if "stroke-dashoffset" not in self.get_style():
            return None
        stroke = self.get_style()("stroke-dashoffset")
        self.has_stroke = True
        return float(stroke)  # type: ignore

    @property
    def transform(self):
        if self.node.transform.__bool__() is True:
            return fixup_floats(self.node.transform.to_hexad())
        return None

    @property
    def fill_rule(self):
        if "fill-rule" not in self.get_style():
            return None
        self.has_fill = True
        rule = self.get_style()("fill-rule")
        return {
            "winding": "CTX_FILL_RULE_WINDING",
            "evenodd": "CTX_FILL_RULE_EVEN_ODD",
        }[rule] # type: ignore

    @property
    def stroke_cap(self):
        if "stroke-linecap" not in self.get_style():
            return None
        stroke = self.get_style()("stroke-linecap")
        vals = {
            "butt": "CTX_CAP_NONE",
            "round": "CTX_CAP_ROUND",
            "square": "CTX_CAP_SQUARE",
            "miter": None,
            "bevel": None,
        }
        if (val := vals[stroke]) is not None: # type: ignore
            self.has_stroke = True
            return val

    @property
    def stroke_join(self):
        if "stroke-miterlimit" not in self.get_style():
            return None
        stroke = self.get_style()("stroke-linejoin")
        vals = {
            "bevel": "CTX_JOIN_BEVEL",
            "round": "CTX_JOIN_ROUND",
            "miter": "CTX_JOIN_MITER",
        }
        if (val := vals[stroke]) is not None: # type: ignore
            self.has_stroke = True
            return val

    @property
    def stroke_miterlimit(self):
        if "stroke-miterlimit" not in self.get_style():
            return None
        stroke = self.get_style()("stroke-miterlimit")
        self.has_stroke = True
        return float(self._fu(stroke))

    @property
    def stroke_width(self):
        if "stroke-width" not in self.get_style():
            return None
        stroke = self.get_style()("stroke-width")
        self.has_stroke = True
        return float(self._fu(stroke))

    @property
    def stroke(self):
        if "stroke" not in self.get_style():
            return None
        stroke = self.get_style()("stroke")
        if isinstance(stroke, inkex.Gradient):
            self.has_stroke = True
            return stroke
        op = self.get_style()("stroke-opacity", 1.0)
        self.has_stroke = True
        return inkex.Color(stroke).to_rgba(float(op)) # type: ignore

    @property
    def fill(self):
        if "fill" not in self.get_style():
            return None
        fill = self.get_style()("fill")
        if fill is not None:
            self.has_fill = True
            if isinstance(fill, inkex.Gradient):
                return fill
            else:
                op = self.get_style()("fill-opacity", 1.0)
                return inkex.Color(fill).to_rgba(op) # type: ignore
        return None

    def _fu(self, val):
        return self.node.root.to_dimensionless(val)

    def start(self):
        if (txfm := self.transform) != None:
            self.ctx.save()
            self.ctx.transform(*txfm)

        if (fill := self.fill) is not None:
            if isinstance(fill, inkex.LinearGradient):
                LinearGradientDef(fill, self.ctx, self.logger).draw()
            elif isinstance(fill, inkex.RadialGradient):
                RadialGradientDef(fill, self.ctx, self.logger).draw()
            else:
                self.ctx.set_fill(fill)  # type: ignore
        if (stroke := self.stroke) is not None:
            if isinstance(fill, inkex.LinearGradient):
                self.ctx.set_stroke_source()
                LinearGradientDef(fill, self.ctx, self.logger).draw()
            elif isinstance(fill, inkex.RadialGradient):
                self.ctx.set_stroke_source()
                RadialGradientDef(fill, self.ctx, self.logger).draw()
            else:
                self.ctx.set_stroke(stroke)  # type: ignore
        if (stroke_width := self.stroke_width) is not None:
            self.ctx.set_stroke_width(stroke_width)
        if (stroke_join := self.stroke_join) is not None:
            self.ctx.set_stroke_linejoin(stroke_join)
        if (stroke_cap := self.stroke_cap) is not None:
            self.ctx.set_stroke_linecap(stroke_cap)
        if (rule := self.fill_rule) is not None:
            self.ctx.set_fill_rule(rule)
        if (lim := self.stroke_miterlimit) is not None:
            self.ctx.set_miter_limit(lim)
        if (dashes := self.stroke_dasharray) is not None:
            self.ctx.set_line_dash(dashes)
        if (dashoff := self.stroke_dashoffset) is not None:
            self.ctx.set_line_dash_offset(dashoff)

    def draw(self):
        pass

    def end(self):
        if self.has_fill:
            self.ctx.finish_fill()
        if self.has_stroke:
            self.ctx.finish_stroke()
        if self.transform != None:
            self.ctx.restore()

class Group(AbstractShape):
    def __init__(self, node, ctx: Canvas, logger):
        super().__init__(node, ctx, logger)
        self.children = []
        for e in list(node):  # type: ignore
            if isinstance(e, inkex.PathElement):
                self.children.append(Path(e, self.ctx, logger))
            elif isinstance(e, inkex.TextElement):
                self.children.append(Text(e, self.ctx, logger))
            elif isinstance(e, inkex.Image):
                logger(f"skip element {type(e)}@{e.sourceline}")
            elif isinstance(e, inkex.Use):
                self.children.append(Use(e, self.ctx, logger))
            elif isinstance(e, inkex.Anchor):
                self.children.append(Group(e, self.ctx, logger))
            elif isinstance(e, inkex.Group):
                self.children.append(Group(e, self.ctx, logger))
            elif isinstance(e, inkex.ShapeElement):
                self.children.append(Shape(e, self.ctx, logger))
            else:
                logger(f"skip element {type(e)}@{e.sourceline}")

    def start(self):
        self.ctx.write(f"// start #{self.node.get_id()}")
        self.ctx.indent = self.ctx.indent + 2
        if (txfm := self.transform) != None:
            self.ctx.save()
            self.ctx.transform(*txfm)

    def draw(self):
        for e in self.children:
            e.start()
            e.draw()
            e.end()

    def end(self):
        if self.transform != None:
            self.ctx.restore()
        self.ctx.indent = self.ctx.indent - 2
        self.ctx.write(f"// finish #{self.node.get_id()}")


class Svg(Group):
    def start(self):
        self.ctx.set_view_box(*self.node.get_viewbox())
        return super().start()


class Path(AbstractShape):
    @property
    def nodes(self):
        path = inkex.Path(self.node.attrib["d"])
        return path.to_absolute().to_arrays()

    def path_move_to(self, data):
        self.ctx.move_to(*data)

    def path_line_to(self, data):
        self.ctx.line_to(*data)

    def path_curve_to(self, data):
        self.ctx.bezier_curve_to(*data)

    def path_close(self, data):  # pylint: disable=unused-argument
        self.ctx.close_path()

    def path_arc(self, data):
        self.ctx.arc(*data)

    def start(self):
        super().start()
        self.ctx.begin_path()

    def draw(self):
        """Gets the node type and calls the given method"""
        # Draws path commands
        path_command = {
            "M": self.path_move_to,
            "L": self.path_line_to,
            "C": self.path_curve_to,
            "Z": self.path_close,
            "A": self.path_arc,
        }
        # Make sure we only have Lines and curves (no arcs etc)
        for comm, data in self.nodes:
            if comm in path_command:
                path_command[comm](fixup_floats(data))


class Shape(Path):
    @property
    def nodes(self):
        path = inkex.Path(self.node.to_path_element().attrib["d"])
        return path.to_absolute().to_arrays()


class Use(Shape):
    def start(self):
        self.ctx.write(f"// start #{self.node.get_id()}")
        self.ctx.indent = self.ctx.indent + 2
        super().start()

    def end(self):
        super().end()
        self.ctx.indent = self.ctx.indent - 2
        self.ctx.write(f"// finish #{self.node.get_id()}")


class Text(AbstractShape):
    def set_text_style(self):
        keys = ("font-style", "font-weight", "font-size", "font-family")
        if (fam := self.node.get("font-family", None)) is not None:
            self.ctx.set_font_family(fam)
        if (sz := self.node.get("font-size", None)) is not None:
            self.ctx.set_font_size(sz)

    def draw(self):
        self.set_text_style()
        if (txt := self.node.text) is not None:
            self.ctx.fill_text(txt, self.node.get("x", 0), self.node.get("y", 0))

        for tspan in self.node.tspans():
            cur_x = float(tspan.get("x"))
            cur_y = float(tspan.get("y"))
            self.ctx.fill_text(tspan.text, cur_x, cur_y)
