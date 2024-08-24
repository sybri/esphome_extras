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

void esphome::ctx_graphics::Upcaller::log_message(void *user_data, const char* format, va_list args)
{
  auto graphics = static_cast<CtxGraphicsComponent *>(user_data);
  std::string buffer;
  size_t length = std::vsnprintf(nullptr, 0, format, args);
  buffer.resize(length);
  std::vsnprintf(&buffer[0], length + 1, format, args);
  ESP_LOGD("CTX_INTERNAL", buffer.c_str());
}

namespace esphome::ctx_graphics {
CtxGraphicsComponent::CtxGraphicsComponent(/* args */) : PollingComponent() {}

CtxGraphicsComponent::~CtxGraphicsComponent() {}

void CtxGraphicsComponent::setup() {
  ESP_LOGCONFIG(TAG, "Setting up ctx_graphics...");
  ESP_LOGCONFIG(TAG, "Set %dx%d screen", disp_->get_width(), disp_->get_height());
  ESP_LOGCONFIG(TAG, "Scratch area %d bytes", scratch_.size());
  ESP_LOGCONFIG(TAG, "%d draw commands", commands_.size());

  int flags = CTX_FLAG_HASH_CACHE | CTX_FLAG_KEEP_DATA;
  if (show_fps_) {
    flags |= CTX_FLAG_SHOW_FPS;
  }

  ctx_ = ctx_new_cb(disp_->get_width(), disp_->get_height(), CTX_FORMAT_RGB565, Upcaller::set_pixels, this,
                    Upcaller::update_fb, this, scratch_.size(), (void *) scratch_.data(), flags);
  ctx_set_logger_cb(ctx_, this, Upcaller::log_message);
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
  ctx_end_frame(ctx_);

  if (trace_times_) {
    report_times(now);
  }
  ESP_LOGV(TAG, "Finished draw on display in %d ms", millis() - now);
}

void CtxGraphicsComponent::report_times(uint32_t start) {
  ESP_LOGD(TAG, "frame draw  at %d with %d samples in %d ms", start, timings_.size(), millis() - start);
  auto last = start;
  for (auto &s : timings_) {
    ESP_LOGD(TAG, "start: %d, duration: %d, elapsed: %d (%d,%d - %dx%d)", s.start, s.end - s.start, s.start - last, s.x,
             s.y, s.w, s.h);
    last = s.end;
  }
  timings_.clear();
}
}
