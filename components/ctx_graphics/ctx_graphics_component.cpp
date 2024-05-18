#include "ctx_graphics_component.h"
#include "esphome/core/log.h"
#include "ctx_font.h"
#include "ctx_texture.h"

static const char *TAG = "ctx_graphics";

void esphome::ctx_graphics::Upcaller::set_pixels(Ctx *ctx, void *user_data, int x, int y, int w, int h, void *buf) {
  ESP_LOGD(TAG, "Starting draw callback with %d,%d %dx%d.", x, y, w, h);
  uint8_t *pixels = (uint8_t *) buf;
  auto graphics = static_cast<CtxGraphicsComponent *>(user_data);
  if (graphics->current() != nullptr) {
    graphics->current()->draw_pixels_at(x, y, w, h, pixels, esphome::display::COLOR_ORDER_RGB,
                                        esphome::display::COLOR_BITNESS_565, false);
  }
  ESP_LOGD(TAG, "Finished draw callback");
}

int esphome::ctx_graphics::Upcaller::update_fb(Ctx *ctx, void *user_data) {
  ESP_LOGD(TAG, "Update FB");
  return 0;
}

namespace esphome::ctx_graphics {
CtxGraphicsComponent::CtxGraphicsComponent(/* args */) {}

CtxGraphicsComponent::~CtxGraphicsComponent() {}

void CtxGraphicsComponent::setup() {
  ESP_LOGCONFIG(TAG, "Setting up ctx_graphics...");
  ESP_LOGCONFIG(TAG, "Set %dx%d screen", width_, height_);
  ESP_LOGCONFIG(TAG, "Scratch area %d bytes", scratch_size_);
  ExternalRAMAllocator<uint8_t> allocator(ExternalRAMAllocator<uint8_t>::ALLOW_FAILURE);
  scratch_ = allocator.allocate(scratch_size_);
  ctx_ = ctx_new_cb(width_, height_, CTX_FORMAT_RGB565, Upcaller::set_pixels, this, Upcaller::update_fb,
                    this, scratch_size_, (void*)scratch_, CTX_FLAG_HASH_CACHE | CTX_FLAG_KEEP_DATA);
  ESP_LOGCONFIG(TAG, "Finished with ctx_graphics...");
  for (auto *tx : textures_) {
    if (!tx->setup_texture(this)) {
      mark_failed();
      return;
    }
  }
  for (auto *ft : fonts_) {
    if (!ft->setup_font(this)) {
      mark_failed();
      return;
    }
  }
}

void CtxGraphicsComponent::draw(display::Display &ref) {
  ESP_LOGD(TAG, "Starting draw on display.");
  disp_ = &ref;
  if (test_screen_) {
    ctx_start_frame(ctx_);
    ctx_rectangle(ctx_, 0, 0, ctx_width(ctx_), ctx_height(ctx_));
    ctx_gray(ctx_, 0);
    ctx_fill(ctx_);
    ctx_logo(ctx_, ctx_width(ctx_) / 2, ctx_height(ctx_) / 2, ctx_height(ctx_) * 0.7);
    ctx_end_frame(ctx_);
  } else {
    ESP_LOGD(TAG, "Render:\n %s", commands_().c_str());
    ctx_start_frame(ctx_);
    ctx_save(ctx_);
    ctx_rectangle(ctx_, 0, 0, ctx_width(ctx_), ctx_height(ctx_));
    ctx_gray(ctx_, 0.0f);
    ctx_fill(ctx_);
    ctx_parse(ctx_, commands_().c_str());
    ctx_restore(ctx_);
    ctx_restore(ctx_);
    ctx_end_frame(ctx_);
  }
  disp_ = nullptr;
  ESP_LOGD(TAG, "Finished draw on display.");
}

}  // namespace esphome::ctx_graphics
