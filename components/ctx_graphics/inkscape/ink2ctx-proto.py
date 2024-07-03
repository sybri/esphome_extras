#!/usr/bin/env python3
# coding=utf-8
# SPDX-License-Identifier: GPL-2.0-or-later

"""
Save an SVG file into ctx2d code.
"""

import inkex
from ctx2d import CtxCanvas
from ink2ctx import save


class DrawFunction(inkex.OutputExtension):
    """Creates a canvas output"""

    def save(self, stream):
        stream.write(save(self, CtxCanvas(self.msg, self.name)))


if __name__ == "__main__":
    DrawFunction().run()
