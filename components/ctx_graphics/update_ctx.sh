#!/bin/bash -x
SCRATCH=$(mktemp -d)
export PKG_CONFIG_PATH=${1}/installed/x64-linux/lib/pkgconfig
curl "https://gitlab.com/geiseri/ctx.graphics/-/archive/dev/ctx.graphics-dev.tar" | tar -xvf - -C ${SCRATCH} || exit 1
pushd ${SCRATCH}/ctx.graphics-dev
./configure.sh --disable-all --enable-stb_image --enable-tinyvg || exit 1
make ctx.h || exit 1
popd
cp ${SCRATCH}/ctx.graphics-dev/ctx.h .

rm -f ctx-fontgen
upx --ultra-brute --preserve-build-id -o ctx-fontgen ${SCRATCH}/ctx.graphics-dev/tools/ctx-fontgen || exit 1

for F in ${SCRATCH}/ctx.graphics-dev/fonts/ttf/*.ttf
do
    OUT=$(basename -s .ttf ${F})
    NAME=$(echo ${OUT}| sed -e 's/-/_/g' -e 's:.*/::' -e 's/\(.*\)/\L\1/')
    ./ctx-fontgen ${F} ${NAME} latin1-extras > ${OUT}.h
done
