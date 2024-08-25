# coding=utf-8
# SPDX-License-Identifier: GPL-2.0-or-later

"""
Element walking of inkscape svg
"""

from __future__ import unicode_literals
import math

import inkex
import inkex.interfaces
import inkex.interfaces.IElement
import inkex.paths as p
from ctx2d import Canvas


def fixup_floats(args):
    return [float(f"{float(x):.8f}") for x in args]


class Element:
    """Base Element"""

    def __init__(self, node: inkex.IBaseElement, ctx: Canvas):
        self.node = node
        self.ctx = ctx

    def logger(self, msg: str):
        self.ctx.logger(msg)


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

    def __init__(self, node: inkex.IBaseElement, ctx: Canvas):
        super().__init__(node, ctx)
        self.has_stroke = False
        self.has_fill = False

    def get_style(self) -> inkex.Style:
        style = inkex.Style.specified_style(self.node)
        # self.logger(f"specified {self.node.TAG} '{style}'")
        return style

    @property
    def stroke_dasharray(self):
        if "stroke-dasharray" not in self.get_style():
            return None
        stroke = self.get_style()("stroke-dasharray")
        if stroke is None:
            return None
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
            # svg
            #
            # [ a, c, e ]
            # [ b, d, f ]
            #
            ###
            # ctx
            # [a, b, c]
            # [d, e, f]
            return fixup_floats(
                [
                    self.node.transform.a,
                    self.node.transform.c,
                    self.node.transform.e,
                    self.node.transform.b,
                    self.node.transform.d,
                    self.node.transform.f,
                ]
            )
        return None

    @property
    def fill_rule(self):
        if "fill-rule" not in self.get_style():
            return None
        self.has_fill = True
        rule = self.get_style()("fill-rule")
        vals = {
            "winding": "CTX_FILL_RULE_WINDING",
            "evenodd": "CTX_FILL_RULE_EVEN_ODD",
        }
        if (val := vals.get(rule, None)) is not None:  # type: ignore
            self.has_fill = True
            return val
        self.logger(f"fill-rule {rule} not handled")
        return None

    @property
    def stroke_cap(self):
        if "stroke-linecap" not in self.get_style():
            return None
        stroke = self.get_style()("stroke-linecap")
        vals = {
            "butt": "CTX_CAP_NONE",
            "round": "CTX_CAP_ROUND",
            "square": "CTX_CAP_SQUARE",
        }
        if (val := vals.get(stroke, None)) is not None:  # type: ignore
            self.has_stroke = True
            return val
        self.logger(f"stroke-linecap {stroke} not handled")
        return None

    @property
    def stroke_join(self):
        if "stroke-linejoin" not in self.get_style():
            return None
        stroke = self.get_style()("stroke-linejoin")
        vals = {
            "bevel": "CTX_JOIN_BEVEL",
            "round": "CTX_JOIN_ROUND",
            "miter": "CTX_JOIN_MITER",
        }
        if (val := vals.get(stroke, None)) is not None:  # type: ignore
            self.has_stroke = True
            return val
        self.logger(f"stroke-linejoin {stroke} not handled")
        return None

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
        return inkex.Color(stroke).to_rgba(float(op))  # type: ignore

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
                return inkex.Color(fill).to_rgba(op)  # type: ignore
        return None

    def _fu(self, val):
        return self.node.root.to_dimensionless(val)

    def start(self):
        if (txfm := self.transform) != None:
            self.ctx.save()
            self.ctx.transform(*txfm)

        if (fill := self.fill) is not None:
            if isinstance(fill, inkex.LinearGradient):
                LinearGradientDef(fill, self.ctx).draw()
            elif isinstance(fill, inkex.RadialGradient):
                RadialGradientDef(fill, self.ctx).draw()
            else:
                self.ctx.set_fill(fill)  # type: ignore
        if (stroke := self.stroke) is not None:
            if isinstance(stroke, inkex.LinearGradient):
                self.ctx.set_stroke_source()
                LinearGradientDef(stroke, self.ctx).draw()
            elif isinstance(stroke, inkex.RadialGradient):
                self.ctx.set_stroke_source()
                RadialGradientDef(stroke, self.ctx).draw()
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

    def __init__(self, node, ctx: Canvas):
        super().__init__(node, ctx)
        self.children = []
        if len(node) > 0:
            for e in list(node):  # type: ignore
                self.node_dispatch(e)
        elif not isinstance(node, inkex.Group):
            self.node_dispatch(node)

    def node_dispatch(self, e):
        if isinstance(e, inkex.PathElement):
            self.children.append(Path(e, self.ctx))
        elif isinstance(e, inkex.TextElement):
            self.children.append(Text(e, self.ctx))
        elif isinstance(e, inkex.Tspan):
            self.children.append(Text(e, self.ctx))
        elif isinstance(e, inkex.Image):
            self.logger(f"skip element {type(e)}@{e.sourceline}")
        elif isinstance(e, inkex.Use):
            self.children.append(Use(e, self.ctx))
        elif isinstance(e, inkex.Anchor):
            self.children.append(Group(e, self.ctx))
        elif isinstance(e, inkex.Group):
            self.children.append(Group(e, self.ctx))
        elif isinstance(e, inkex.ShapeElement):
            self.children.append(Shape(e, self.ctx))
        else:
            self.logger(f"skip element {type(e)}@{e.sourceline}")

    def start(self):
        self.ctx.comment(f"start {self.node.get_id()}")
        self.ctx.indent()
        if (txfm := self.transform) != None:
            self.ctx.save()
            self.ctx.transform(*txfm)
        alpha = float(self.get_style()("opacity", 1.0) or 1.0)  # type: ignore
        self.ctx.set_opacity(alpha)

    def draw(self):
        for e in self.children:
            e.start()
            e.draw()
            e.end()

    def end(self):
        if self.transform != None:
            self.ctx.restore()
        self.ctx.unindent()
        self.ctx.comment(f"finish {self.node.get_id()}")


class Svg(Group):

    def start(self):
        x, y, w, h = self.node.get_viewbox()

        factor = w / 240
        factorh = h / 240
        if factorh <= factor:
            factor = factorh
        if x != 0 or y != 0:
            self.ctx.translate(-x, -y)
        # self.ctx.scale(factor, factor)
        # self.ctx.set_view_box(x, y, w, h)
        return super().start()

class Path(AbstractShape):
    @property
    def nodes(self):
        path = inkex.Path(self.node.attrib["d"])
        return path.to_superpath().to_path()

    def path_move_to(self, data: p.Move):
        self.ctx.move_to(data.x, data.y)

    def path_line_to(self, data: p.Line):
        self.ctx.line_to(data.x, data.y)

    def path_curve_to(self, data: p.Curve):
        # self.logger(
        #    f"draw C {data.x2}, {data.y2}, {data.x3}, {data.y3}, {data.x4}, {data.y4}"
        # )
        self.ctx.bezier_curve_to(data.x2, data.y2, data.x3, data.y3, data.x4, data.y4)

    def path_close(self, data):  # pylint: disable=unused-argument
        self.ctx.close_path()

    def path_arc(self, data: p.Arc):
        self.ctx.arc(
            data.rx,
            data.ry,
            data.x_axis_rotation,
            data.large_arc,
            data.sweep,
            data.x,
            data.y,
        )

    def start(self):
        self.ctx.begin_path()
        super().start()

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
        self.logger(f"nodes {self.nodes}")
        for comm in self.nodes:
            if comm.letter in path_command:
                path_command[comm.letter](comm)
            else:
                self.logger(f"Missing {comm}")


class Shape(Path):
    @property
    def nodes(self):
        path = inkex.Path(self.node.get_path()).to_superpath().to_path()
        return path.to_absolute()


class Use(Group):

    def __init__(self, node: inkex.IBaseElement, ctx: Canvas):
        target = node.unlink()
        target.style.update(node.specified_style())
        super().__init__(target, ctx)
        # self.logger(f"before: {node.attrib}, now: {self.node.attrib}")

    def start(self):
        self.ctx.comment(f"start {self.node.get_id()}")
        self.ctx.indent()
        # self.logger(f"used {self.node}")
        super().start()

    def end(self):
        super().end()
        self.ctx.unindent()
        self.ctx.comment(f"finish {self.node.get_id()}")

"""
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
            txt = txt.strip()
            if len(txt) != 0:
                self.logger(f"tspan {txt}")
                self.ctx.fill_text(
                    txt, float(self.node.get("x", 0)), float(self.node.get("y", 0))
                )

        def expand_tspan(spans, parent):
            for tspan in spans:
                self.logger(f"tspan {tspan.text}")
                if tspan.text != None:
                    txt = tspan.text.strip()
                    if len(txt) != 0:
                        self.ctx.fill_text(
                            tspan.text,
                            float(tspan.get("x", parent.get("x", 0))),
                            float(tspan.get("y", parent.get("x", 0))),
                        )
                for sub in tspan.iter():
                    expand_tspan(sub, tspan)

        expand_tspan(self.node.tspans(), self.node)
"""


class Text(AbstractShape):

    def __init__(self, node, ctx: Canvas):
        super().__init__(node, ctx)
        self.needs_restore = False
        self.children = []
        if len(node) > 0:
            for e in list(node.iterchildren()):  # type: ignore
                if isinstance(e, inkex.TextElement):
                    self.children.append(Text(e, self.ctx))
                elif isinstance(e, inkex.Tspan):
                    self.children.append(Text(e, self.ctx))

    def set_text_style(self):
        keys = ("font-style", "font-weight", "font-size", "font-family")
        fam = self.node.get("font-family", None)
        if fam is None and "font-family" in self.get_style():
            fam = self.get_style()("font-family")
        if fam is not None:
            self.ctx.set_font_family(fam)
            self.needs_restore = True

        sz = self.node.get("font-size", None)
        if sz is None and "font-size" in self.get_style():
            sz = self.get_style()("font-size")
        if sz is not None:
            self.ctx.set_font_size(sz)
            self.needs_restore = True

        align = self.node.get("text-align", None)
        if align is None and "text-align" in self.get_style():
            align = self.get_style()("text-align")
        if align is not None:
            self.ctx.set_text_alignment(align)
            self.needs_restore = True

    def draw(self):
        if (txt := self.node.text) is not None:
            txt = txt.strip()
            if len(txt) != 0:
                self.logger(f"tspan {txt}")
                self.set_text_style()
                self.ctx.fill_text(
                    txt, float(self.node.get("x", 0)), float(self.node.get("y", 0))
                )
        else:
            for child in self.children:
                if (child.node.get("x", None)) is None:
                    child.node.set("x", self.node.get("x", 0))
                if (child.node.get("y", None)) is None:
                    child.node.set("y", self.node.get("y", 0))
                child.start()
                child.draw()
                child.end()
