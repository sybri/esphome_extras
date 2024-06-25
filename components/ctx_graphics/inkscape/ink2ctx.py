#!/usr/bin/env python3
# coding=utf-8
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
Save an SVG file into ctx2d code.
"""

import inkex
from svg import Svg
from ctx2d import Canvas


class DrawFunction(inkex.OutputExtension):
    """Creates a canvas output"""

    def save(self, stream):
        self.canvas = Canvas(self.name)
        self.commands = Svg(self.svg, self.canvas, self.debug)
        self.commands.start()
        self.commands.draw()
        self.commands.end()
        stream.write(self.canvas.output().encode("utf-8"))


if __name__ == "__main__":
    DrawFunction().run()
