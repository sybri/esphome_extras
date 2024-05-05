#!/bin/bash -x
SCRATCH=$(mktemp -d)
export PKG_CONFIG_PATH=${1}/installed/x64-linux/lib/pkgconfig

pushd ${SCRATCH}/
git clone "https://gitlab.com/geiseri/ctx.graphics.git"  || exit 1
cd ${SCRATCH}/ctx.graphics
./configure.sh --disable-all --enable-stb_image --enable-tinyvg || exit 1
make ctx.h || exit 1
make tools/ctx-fontdef
popd
cp ${SCRATCH}/ctx.graphics/ctx.h .

rm -f ../ctx_font/ctx-fontdef
upx --ultra-brute --preserve-build-id -o ../ctx_font/ctx-fontdef ${SCRATCH}/ctx.graphics/tools/ctx-fontdef || exit 1
#cp ${SCRATCH}/ctx.graphics/tools/ctx-fontdef  ctx-fontdef || exit 1
