#!/usr/bin/env python3
# coding=utf-8
# SPDX-License-Identifier: GPL-2.0-or-later

"""
Save an SVG file into ctx2d code.
"""

import inkex
from svg import Svg
from ctx2d import Canvas


def save(plugin: inkex.OutputExtension, canvas: Canvas):
    commands = Svg(plugin.svg, canvas, plugin.debug)
    commands.start()
    commands.draw()
    commands.end()
    return canvas.output().encode("utf-8")
