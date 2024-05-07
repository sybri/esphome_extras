#include "ctx_graphics_component.h"
/*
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
*/

void esphome::ctx_graphics::Upcaller::set_pixels(Ctx *ctx, void *user_data, int x, int y, int w, int h, void *buf) {
  uint8_t *pixels = (uint8_t *) buf;
  auto graphics = static_cast<CtxGraphicsComponent *>(user_data);
  if (graphics->current() != nullptr) {
    graphics->current()->draw_pixels_at(x, y, w, h, pixels, esphome::display::COLOR_ORDER_RGB,
                                        esphome::display::COLOR_BITNESS_565, false);
  }
}

int esphome::ctx_graphics::Upcaller::update_fb(Ctx *ctx, void *user_data) { return 0; }

namespace esphome::ctx_graphics {
CtxGraphicsComponent::CtxGraphicsComponent(/* args */) {}

CtxGraphicsComponent::~CtxGraphicsComponent() {}

void CtxGraphicsComponent::setup() {
  ctx_ = ctx_new_cb(
        disp_->get_width(), 
        disp_->get_height(), 
        CTX_FORMAT_RGB565_BYTESWAPPED, 
        Upcaller::set_pixels, this,
        Upcaller::update_fb, this, 
        scratch_.size(), scratch_.data(), 
        CTX_FLAG_HASH_CACHE | CTX_FLAG_KEEP_DATA);
}

void CtxGraphicsComponent::draw(display::Display &ref) {
  disp_ = &ref;
  ctx_start_frame(ctx_);
  ctx_end_frame(ctx_);
  disp_ = nullptr;
}

}  // namespace esphome::ctx_graphics
