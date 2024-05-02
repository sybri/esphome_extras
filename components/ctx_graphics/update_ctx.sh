#!/bin/bash -x
SCRATCH=$(mktemp -d)
export PKG_CONFIG_PATH=${1}/installed/x64-linux/lib/pkgconfig

pushd ${SCRATCH}/
git clone "https://gitlab.com/geiseri/ctx.graphics.git"  || exit 1
cd ${SCRATCH}/ctx.graphics
./configure.sh --disable-all --enable-stb_image --enable-tinyvg || exit 1
make ctx.h || exit 1
make tools/ctx-fontheaders
popd
cp ${SCRATCH}/ctx.graphics/ctx.h .

rm -f ../ctx_font/ctx-fontheaders
upx --ultra-brute --preserve-build-id -o ../ctx_font/ctx-fontheaders ${SCRATCH}/ctx.graphics/tools/ctx-fontheaders || exit 1
#cp ${SCRATCH}/ctx.graphics/tools/ctx-fontheaders  ctx-fontheaders || exit 1
