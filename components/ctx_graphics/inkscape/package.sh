#!/bin/sh

zip ../ink2ctx-api.zip ctx2d.py svg.py ink2ctx.py __init__.py ink2ctx-api* || exit 1
zip ../ink2ctx-proto.zip ctx2d.py svg.py ink2ctx.py __init__.py ink2ctx-proto* || exit 1
