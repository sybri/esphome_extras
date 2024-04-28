#!/bin/bash
SCRATCH=$(mktemp -d)
curl "https://gitlab.com/geiseri/ctx.graphics/-/archive/dev/ctx.graphics-dev.tar" | tar -xvf - -C ${SCRATCH} || exit 1
pushd ${SCRATCH}/ctx.graphics-dev
./configure.sh --disable-all --enable-stb_image --enable-tinyvg || exit 1
make ctx.h || exit 1
pushd fonts 
make ctx-font-ascii.h
make ctx-font-mono.h
make Arimo-Regular.h
make Cousine-Regular.h
popd
popd
cp -v ${SCRATCH}/ctx.graphics-dev/ctx.h  . || exit 1
cp -v ${SCRATCH}/ctx.graphics-dev/fonts/ctx-font-mono.h  . || exit 1
cp -v ${SCRATCH}/ctx.graphics-dev/fonts/ctx-font-ascii.h  . || exit 1
cp -v ${SCRATCH}/ctx.graphics-dev/fonts/Arimo-Regular.h  . || exit 1
cp -v ${SCRATCH}/ctx.graphics-dev/fonts/Cousine-Regular.h  . || exit 1

#for F in ttf/*.ttf
#do
#    ${SCRATCH}/ctx.graphics-dev/tools/ctx-fontgen ttf/${F}.ttf `echo ttf/${F}.ttf|sed -e s/-/_/g -e s/\.ttf// -e 's:.*/::'` ascii-latin1-extras > ${F}.h
#done