
//#define DISPLAY_WIDTH 240
//#define DISPLAY_HEIGHT 240
//#include "ctx_config.h"
//#include <stdint.h>
//#include "Roboto-Regular.h"
//#include "Cousine-Regular.h"

//#define _CTX_INTERNAL_FONT_

//#define CTX_STATIC_FONT(font) ctx_load_font_ctx(ctx_font_##font##_name, ctx_font_##font, sizeof(ctx_font_##font))

//#define CTX_FONT_1 CTX_STATIC_FONT(roboto_regular)
//#define CTX_FONT_2 CTX_STATIC_FONT(cousine_regular)
//#define CTX_FONT_3 CTX_STATIC_FONT(ctx_font_ascii)
//#define CTX_FONT_4 CTX_STATIC_FONT(ctx_font_mono)
#include <esphome/core/defines.h>

#define CTX_IMPLEMENTATION
#include "ctx.h"

/*
Ctx *init_ctx(void *user_data) {

  Ctx *ctx = ctx_new_cb(DISPLAY_WIDTH, DISPLAY_HEIGHT, CTX_FORMAT_RGB565_BYTESWAPPED, ctx_set_pixels, user_data, frame_done_ctx, user_data, sizeof(scratch), scratch, CTX_FLAG_HASH_CACHE | CTX_FLAG_KEEP_DATA);
  // load fonts

  return ctx;
}
*/
