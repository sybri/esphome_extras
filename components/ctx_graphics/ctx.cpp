#pragma GCC optimize("jump-tables,tree-switch-conversion")

#define TAG "ctx"

#define CTX_ESP 1
#define CTX_TINYVG 1

#define SCRATCH_BUF_BYTES (32 * 1024)
#define CTX_VT 1
#define CTX_PTY 0
#define CTX_THREAD 1
#define CTX_HASH_COLS 5
#define CTX_HASH_ROWS 5
#define CTX_DITHER 1
#define CTX_PARSER 1
#define CTX_FORMATTER 1
#define CTX_PROTOCOL_U8_COLOR 1
#define CTX_LIMIT_FORMATS 1
#define CTX_32BIT_SEGMENTS 0
#define CTX_RASTERIZER 1
#define CTX_RASTERIZER_AA 3
#define CTX_ENABLE_GRAY1 1
#define CTX_ENABLE_GRAY2 1
#define CTX_ENABLE_GRAY4 1
#define CTX_ENABLE_GRAY8 0
#define CTX_ENABLE_RGB332 0
#define CTX_ENABLE_RGB565 1
#define CTX_ENABLE_RGB565_BYTESWAPPED 1
#define CTX_COMPOSITING_GROUPS 0
#define CTX_ALWAYS_USE_NEAREST_FOR_SCALE1 1
#define CTX_EVENTS 1
#define CTX_FORCE_INLINES 0
#define CTX_THREADS 0
#define CTX_TILED 0
#define CTX_BAREMETAL 1
#define CTX_ONE_FONT_ENGINE 1
#define CTX_MAX_FONTS 3

#define CTX_MAX_SCANLINE_LENGTH 480
#define CTX_MAX_FRAMEBUFFER_WIDTH CTX_MAX_SCANLINE_LENGTH
#define CTX_MAX_JOURNAL_SIZE (1024 * 32)
// is also max and limits complexity
// of paths that can be filled
#define CTX_MIN_EDGE_LIST_SIZE 512

#define CTX_MAX_DASHES 32
#define CTX_MAX_GRADIENT_STOPS 10
#define CTX_MAX_STATES 16
#define CTX_MAX_EDGES 127
#define CTX_MAX_PENDING 64
#define CTX_VT_STYLE_SIZE 32

#define CTX_GRADIENT_CACHE_ELEMENTS 128
#define CTX_RASTERIZER_MAX_CIRCLE_SEGMENTS 64
#define CTX_MAX_KEYDB 16
#define CTX_MAX_TEXTURES 16
#define CTX_PARSER_MAXLEN 512
#define CTX_PARSER_FIXED_TEMP 1
#define CTX_STRINGPOOL_SIZE 256
#define CTX_MAX_DEVICES 1
#define CTX_MAX_KEYBINDINGS 24
#define CTX_MAX_CBS 32  // max defined interaction listeners
#define CTX_MAX_LISTEN_FDS 1
#define CTX_TERMINAL_EVENTS 0
#define CTX_FRAGMENT_SPECIALIZE 1       // more optimize texture|gradients
#define CTX_BLENDING_AND_COMPOSITING 0  // only support normal/over/copy
#define CTX_GSTATE_PROTECT 1
#define CTX_COMPOSITE_O2 1
// #define CTX_RASTERIZER_O2                  1
#define CTX_NATIVE_GRAYA8 0
#define CTX_AVOID_CLIPPED_SUBDIVISION 0

#define DISPLAY_WIDTH 240
#define DISPLAY_HEIGHT 240

#include <stdint.h>

#define _CTX_INTERNAL_FONT_

#include "Arimo-Regular.h"
#include "Cousine-Regular.h"
#include "ctx-font-ascii.h"
#include "ctx-font-mono.h"
#define CTX_STATIC_FONT(font) ctx_load_font_ctx(ctx_font_##font##_name, ctx_font_##font, sizeof(ctx_font_##font))

#define CTX_FONT_1 CTX_STATIC_FONT(Arimo_Regular)
#define CTX_FONT_2 CTX_STATIC_FONT(Cousine_Regular)
#define CTX_FONT_3 CTX_STATIC_FONT(ctx_font_ascii)
#define CTX_FONT_4 CTX_STATIC_FONT(ctx_font_mono)

#define CTX_IMPLEMENTATION
#include "ctx.h"
static uint8_t scratch[SCRATCH_BUF_BYTES];

void ctx_set_pixels(Ctx *ctx, void *user_data, int x, int y, int w, int h, void *buf) {
  uint8_t *pixels = (uint8_t *) buf;
}

static int frame_done_ctx(Ctx *ctx, void *user_data) {
  // flush

  return 0;
}

Ctx *ctx_host(void *user_data) {
  static Ctx *ctx = NULL;
  if (ctx)
    return ctx;

  ctx = ctx_new_cb(DISPLAY_WIDTH, DISPLAY_HEIGHT, CTX_FORMAT_RGB565_BYTESWAPPED, ctx_set_pixels, user_data,
                   frame_done_ctx, user_data, sizeof(scratch), scratch,
                   // CTX_FLAG_HASH_CACHE|CTX_FLAG_LOWFI
                   CTX_FLAG_HASH_CACHE | CTX_FLAG_KEEP_DATA);

  return ctx;
}
