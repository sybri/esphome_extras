#!/bin/bash -x
SCRATCH=$(mktemp -d)
export PKG_CONFIG_PATH=${1}/installed/x64-linux/lib/pkgconfig

pushd ${SCRATCH}/
git clone "https://gitlab.com/geiseri/ctx.graphics.git"  || exit 1
cd ${SCRATCH}/ctx.graphics
./configure.sh --disable-all --enable-stb_image --enable-css --disable-events || exit 1
make ctx.h || exit 1
make tools/ctx-fontdef
make clean || exit 1
./configure.sh --disable-all --static --enable-css --enable-cmyk --enable-fast_fill_rect --enable-dither --enable-inlined_normal --enable-fragment_specialize --enable-switch_dispatch --enable-formatter  --disable-fonts_from_file --disable-font-ctx-fs --disable-events || exit 1
make ctx.h || exit 1
popd
cp ${SCRATCH}/ctx.graphics/ctx.h .
cat ${SCRATCH}/ctx.graphics/local.conf | grep -v "#endif" | grep -v "CTX_LOCAL" | cut -d ' ' -f 2- | sed 's/\(CTX_[A-Z\_]*\).\(.*\)/\1=\2/' | tee local.conf
 
rm -f ./ctx-fontdef
upx --ultra-brute --preserve-build-id -o ./ctx-fontdef ${SCRATCH}/ctx.graphics/tools/ctx-fontdef || exit 1
#cp ${SCRATCH}/ctx.graphics/tools/ctx-fontdef  ctx-fontdef || exit 1
