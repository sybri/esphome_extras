#include "ctx_graphics_component.h"

void ctx_set_pixels(Ctx *ctx, void *user_data, int x, int y, int w, int h, void *buf) {
  uint8_t *pixels = (uint8_t *) buf;
  auto disp = static_cast<esphome::display::Display *>(user_data);
  disp->draw_pixels_at(x, y, w, h, pixels, esphome::display::COLOR_ORDER_RGB, esphome::display::COLOR_BITNESS_565,
                       false);
}

static int frame_done_ctx(Ctx *ctx, void *user_data) {
  // flush
  auto disp = static_cast<esphome::ctx_graphics::CtxGraphicsComponent *>(user_data);

  return 0;
}

namespace esphome::ctx_graphics {
CtxGraphicsComponent::CtxGraphicsComponent(/* args */) {}

CtxGraphicsComponent::~CtxGraphicsComponent() {}

void CtxGraphicsComponent::setup() {
  ctx_ = ctx_new_cb(disp_->get_width(), disp_->get_height(), CTX_FORMAT_RGB565_BYTESWAPPED, ctx_set_pixels, disp_,
                    frame_done_ctx, this, scratch_.size(), scratch_.data(), CTX_FLAG_HASH_CACHE | CTX_FLAG_KEEP_DATA);
}

void CtxGraphicsComponent::draw() {
  ctx_start_frame(ctx_);

  ctx_end_frame(ctx_);
}

}  // namespace esphome::ctx_graphics
