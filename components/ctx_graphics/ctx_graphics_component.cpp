#include "ctx_graphics_component.h"
#include "esphome/core/log.h"
#include "ctx_font.h"
#include "ctx_texture.h"

static const char *TAG = "ctx_graphics";

void esphome::ctx_graphics::Upcaller::set_pixels(Ctx *ctx, void *user_data, int x, int y, int w, int h, void *buf) {
  ESP_LOGVV(TAG, "Starting draw callback with %d,%d %dx%d.", x, y, w, h);
  auto start = millis();
  uint8_t *pixels = (uint8_t *) buf;
  auto graphics = static_cast<CtxGraphicsComponent *>(user_data);
  if (graphics->display() != nullptr) {
    graphics->display()->draw_pixels_at(x, y, w, h, pixels, esphome::display::COLOR_ORDER_RGB,
                                        esphome::display::COLOR_BITNESS_565, false);
  }
  graphics->add_time_sample(detail::timing{start, millis(), x, y, w, h});
  ESP_LOGVV(TAG, "Finished draw callback");
}

int esphome::ctx_graphics::Upcaller::update_fb(Ctx *ctx, void *user_data) {
  ESP_LOGV(TAG, "Update FB");
  auto graphics = static_cast<CtxGraphicsComponent *>(user_data);
  if (graphics->display() != nullptr) {
    graphics->display()->update();
  }
  return 0;
}

void esphome::ctx_graphics::Upcaller::consume_events(Ctx *ctx, void *user_data) {}
int esphome::ctx_graphics::Upcaller::renderer_init(Ctx *ctx, void *user_data) { return 0; }
void esphome::ctx_graphics::Upcaller::renderer_idle(Ctx *ctx, void *user_data) {}
void esphome::ctx_graphics::Upcaller::renderer_stop(Ctx *ctx, void *user_data) {}
void esphome::ctx_graphics::Upcaller::set_fullscreen(Ctx *ctx, void *user_data, int fullscreen) {}
int esphome::ctx_graphics::Upcaller::get_fullscreen(Ctx *ctx, void *user_data) { return 0; }
void esphome::ctx_graphics::Upcaller::windowtitle(Ctx *ctx, void *user_data, const char *utf8) {}
void esphome::ctx_graphics::Upcaller::set_clipboard(Ctx *ctx, void *user_data, const char *text) {}
char *esphome::ctx_graphics::Upcaller::get_clipboard(Ctx *ctx, void *user_data) { return nullptr; }

namespace esphome::ctx_graphics {
CtxGraphicsComponent::CtxGraphicsComponent(/* args */) : PollingComponent() {}

CtxGraphicsComponent::~CtxGraphicsComponent() {}

void CtxGraphicsComponent::setup() {
  ESP_LOGCONFIG(TAG, "Setting up ctx_graphics...");
  ESP_LOGCONFIG(TAG, "Set %dx%d screen", disp_->get_width(), disp_->get_height());
  ESP_LOGCONFIG(TAG, "Scratch area %d bytes", scratch_.size());
  ESP_LOGCONFIG(TAG, "%d draw commands", commands_.size());

  cfg_.format = CTX_FORMAT_RGB565;
  // or CTX_FORMAT_RGB565_BYTESWAPPED or CTX_FORMAT_GRAY1 or CTX_FORMAT_GRAY8
  cfg_.buffer = scratch_.data();
  cfg_.buffer_size = scratch_.size();
  cfg_.flags = CTX_FLAG_HASH_CACHE | CTX_FLAG_KEEP_DATA;
  if (show_fps_) {
    cfg_.flags |= CTX_FLAG_SHOW_FPS;
  }
  // TODO: other CtxFlags
  cfg_.user_data = this;
  cfg_.set_pixels = Upcaller::set_pixels;
  cfg_.set_pixels_user_data = this;
  cfg_.update_fb = Upcaller::update_fb;
  cfg_.update_fb_user_data = this;
  cfg_.consume_events = Upcaller::consume_events;
  cfg_.consume_events_user_data = this;
  cfg_.renderer_init = Upcaller::renderer_init;
  cfg_.renderer_init_user_data = this;
  cfg_.renderer_idle = Upcaller::renderer_idle;
  cfg_.renderer_idle_user_data = this;
  cfg_.renderer_stop = Upcaller::renderer_stop;
  cfg_.renderer_stop_user_data = this;
  cfg_.set_fullscreen = Upcaller::set_fullscreen;
  cfg_.set_fullscreen_user_data = this;
  cfg_.get_fullscreen = Upcaller::get_fullscreen;
  cfg_.set_fullscreen_user_data = this;
  cfg_.windowtitle = Upcaller::windowtitle;
  cfg_.windowtitle_user_data = this;
  cfg_.set_clipboard = Upcaller::set_clipboard;
  cfg_.set_clipboard_user_data = this;
  cfg_.get_clipboard = Upcaller::get_clipboard;
  cfg_.get_clipboard_user_data = this;

  ctx_ = ctx_new_cb(disp_->get_width(), disp_->get_height(), &cfg_);
  ESP_LOGD(TAG, "New ctx_graphics...");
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

void CtxGraphicsComponent::update() {
  const uint32_t now = millis();
  ESP_LOGV(TAG, "Starting draw on display.");
  ctx_start_frame(ctx_);
  if (test_screen_) {
    ESP_LOGV(TAG, "Do logo.");
    ctx_rectangle(ctx_, 0, 0, ctx_width(ctx_), ctx_height(ctx_));
    ctx_gray(ctx_, 0);
    ctx_fill(ctx_);
    ctx_logo(ctx_, ctx_width(ctx_) / 2, ctx_height(ctx_) / 2, ctx_height(ctx_) * 0.7);
  } else {
    CtxDrawing dr(ctx_);
    for (auto const &cmd : commands_) {
      cmd(dr);
    }
  }
  add_time_sample(detail::timing{now, millis(), 0, 0, ctx_width(ctx_), ctx_height(ctx_)});
  ctx_end_frame(ctx_);
  ESP_LOGV(TAG, "Finished draw on display in %d ms", millis() - now);

  if (trace_times_) {
    report_times(now);
  }
}

void CtxGraphicsComponent::report_times(uint32_t start) {
  ESP_LOGD(TAG, "frame draw  at %d with %d samples in %d ms", start, timings_.size(), millis() - start);
  auto last = start;
  for (auto &s : timings_) {
    ESP_LOGD(TAG, "start: %d, draw: %d, render: %d (%d,%d - %dx%d)", s.start, s.end - s.start, s.start - last, s.x,
             s.y, s.w, s.h);
    last = s.end;
  }
  timings_.clear();
}
}  // namespace esphome::ctx_graphics
