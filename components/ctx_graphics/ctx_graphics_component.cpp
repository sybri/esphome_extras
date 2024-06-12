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
  return 0;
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

  if (first_update_) {
    first_update_ = false;
    disp_->fill(Color(0,0,0));
  }
  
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
/*
CtxDrawing::CtxDrawing(Ctx *ctx) : ctx_(ctx) {}
CtxDrawing::~CtxDrawing() {}

CtxDrawing &CtxDrawing::parse(const std::string &code) {
  ctx_parse(ctx_, code.c_str());
  return *this;
}

CtxDrawing &CtxDrawing::beginPath() {
  ctx_begin_path(ctx_);
  return *this;
}
CtxDrawing &CtxDrawing::save() {
  ctx_save(ctx_);
  return *this;
}
CtxDrawing &CtxDrawing::restore() {
  ctx_restore(ctx_);
  return *this;
}

CtxDrawing &CtxDrawing::startGroup() {
  ctx_start_group(ctx_);
  return *this;
}
CtxDrawing &CtxDrawing::endGroup() {
  ctx_end_group(ctx_);
  return *this;
}
CtxDrawing &CtxDrawing::clip() {
  ctx_clip(ctx_);
  return *this;
}
CtxDrawing &CtxDrawing::lineTo(float x, float y) {
  ctx_line_to(ctx_, x, y);
  prev_x_ = x;
  prev_y_ = y;
  return *this;
}
CtxDrawing &CtxDrawing::moveTo(float x, float y) {
  ctx_move_to(ctx_, x, y);
  prev_x_ = x;
  prev_y_ = y;
  return *this;
}
CtxDrawing &CtxDrawing::curveTo(float cx0, float cy0, float cx1, float cy1, float x, float y, bool smooth) {
  if (smooth) {
    float cx = prev_x_;
    float cy = prev_y_;
    float ox = ctx_x(ctx_);
    float oy = ctx_y(ctx_);
    float ax = 2 * ox - cx;
    float ay = 2 * oy - cy;
    ctx_curve_to(ctx_, ax, ay, cx0, cy0, x, y);
    prev_x_ = cx0;
    prev_y_ = cy0;
  } else {
    ctx_curve_to(ctx_, cx0, cy0, cx1, cy1, x, y);
    prev_x_ = cx1;
    prev_y_ = cy1;
  }
  return *this;
}
CtxDrawing &CtxDrawing::quadTo(float cx, float cy, float x, float y, bool smooth) {
  if (smooth) {
    prev_x_ = 2 * ctx_x(ctx_) - prev_x_;
    prev_y_ = 2 * ctx_y(ctx_) - prev_y_;
    ctx_quad_to(ctx_, prev_x_, prev_y_, cx, cy);
  } else {
    prev_x_ = cx;
    prev_y_ = cy;
    ctx_quad_to(ctx_, cx, cy, x, y);
  }
  return *this;
}
CtxDrawing &CtxDrawing::arc(float x, float y, float radius, float angle1, float angle2, int direction) {
  ctx_arc(ctx_, x, y, radius, angle1, angle2, direction);
  return *this;
}
CtxDrawing &CtxDrawing::arcTo(float x1, float y1, float x2, float y2, float radius) {
  ctx_arc_to(ctx_, x1, y1, x2, y2, radius);
  return *this;
}
CtxDrawing &CtxDrawing::relArcTo(float x1, float y1, float x2, float y2, float radius) {
  ctx_rel_arc_to(ctx_, x1, y1, x2, y2, radius);
  return *this;
}
CtxDrawing &CtxDrawing::rectangle(float x0, float y0, float w, float h) {
  ctx_rectangle(ctx_, x0, y0, w, h);
  return *this;
}
CtxDrawing &CtxDrawing::roundRectangle(float x0, float y0, float w, float h, float radius) {
  ctx_round_rectangle(ctx_, x0, y0, w, h, radius);
  return *this;
}
CtxDrawing &CtxDrawing::relLineTo(float x, float y) {
  ctx_rel_line_to(ctx_, x, y);
  prev_x_ = ctx_x(ctx_);
  prev_y_ = ctx_y(ctx_);
  return *this;
}
CtxDrawing &CtxDrawing::relMoveTo(float x, float y) {
  ctx_rel_move_to(ctx_, x, y);
  prev_x_ = ctx_x(ctx_);
  prev_y_ = ctx_y(ctx_);
  return *this;
}
CtxDrawing &CtxDrawing::relCurveTo(float x0, float y0, float x1, float y1, float x2, float y2, bool smooth) {
  prev_x_ = x1 + ctx_x(ctx_);
  prev_y_ = y1 + ctx_y(ctx_);
  ctx_rel_curve_to(ctx_, x0, y0, x1, y1, x2, y2);
  return *this;
}
CtxDrawing &CtxDrawing::relQuadTo(float cx, float cy, float x, float y, bool smooth) {
  prev_x_ = cx + ctx_x(ctx_);
  prev_y_ = cy + ctx_y(ctx_);
  ctx_rel_quad_to(ctx_, cx, cy, x, y);
  return *this;
}
CtxDrawing &CtxDrawing::closePath() {
  ctx_close_path(ctx_);
  return *this;
}
CtxDrawing &CtxDrawing::fill() {
  ctx_fill(ctx_);
  return *this;
}
CtxDrawing &CtxDrawing::stroke() {
  ctx_stroke(ctx_);
  return *this;
}
CtxDrawing &CtxDrawing::paint() {
  ctx_paint(ctx_);
  return *this;
}
CtxDrawing &CtxDrawing::preserve() {
  ctx_preserve(ctx_);
  return *this;
}
CtxDrawing &CtxDrawing::identity() {
  ctx_identity(ctx_);
  return *this;
}
CtxDrawing &CtxDrawing::scale(float x, float y) {
  ctx_scale(ctx_, x, y);
  return *this;
}
CtxDrawing &CtxDrawing::translate(float x, float y) {
  ctx_translate(ctx_, x, y);
  return *this;
}
CtxDrawing &CtxDrawing::rotate(float x) {
  ctx_rotate(ctx_, x);
  return *this;
}
CtxDrawing &CtxDrawing::applyTransform(float a, float b, float c, float d, float e, float f, float g, float h,
                                       float i) {
  ctx_apply_transform(ctx_, a, b, c, d, e, f, g, h, i);
  return *this;
}
CtxDrawing &CtxDrawing::setTransform(float a, float b, float c, float d, float e, float f, float g, float h, float i) {
  ctx_set_transform(ctx_, a, b, c, d, e, f, g, h, i);
  return *this;
}
CtxDrawing &CtxDrawing::miterLimit(float limit) {
  ctx_miter_limit(ctx_, limit);
  return *this;
}
CtxDrawing &CtxDrawing::lineWidth(float x) {
  ctx_line_width(ctx_, x);
  return *this;
}
CtxDrawing &CtxDrawing::lineDashOffset(float line_dash) {
  ctx_line_dash_offset(ctx_, line_dash);
  return *this;
}
CtxDrawing &CtxDrawing::lineDash(std::vector<float> dashes) {
  ctx_line_dash(ctx_, dashes.data(), dashes.size());
  return *this;
}
CtxDrawing &CtxDrawing::fontSize(float x) {
  ctx_font_size(ctx_, x);
  return *this;
}
CtxDrawing &CtxDrawing::font(const std::string &font) {
  ctx_font(ctx_, font.c_str());
  return *this;
}

CtxDrawing &CtxDrawing::shadowRgba(const Color &c, float alpha) {
  ctx_shadow_rgba(ctx_, c.r / 255.f, c.g / 255.f, c.b / 255.f, alpha);
  return *this;
}

CtxDrawing &CtxDrawing::shadowBlur(float stddev_x_2) {
  ctx_shadow_blur(ctx_, stddev_x_2);
  return *this;
}
CtxDrawing &CtxDrawing::shadowOffsetX(float x) {
  ctx_shadow_offset_x(ctx_, x);
  return *this;
}
CtxDrawing &CtxDrawing::shadowOffsetY(float y) {
  ctx_shadow_offset_y(ctx_, y);
  return *this;
}

CtxDrawing &CtxDrawing::setPixel(uint16_t x, uint16_t y, const Color &c, float a) {
  ctx_set_pixel_u8(ctx_, x, y, c.r, c.g, c.b, 255 * a);
  ;
  return *this;
}

CtxDrawing &CtxDrawing::globalAlpha(float global_alpha) {
  ctx_global_alpha(ctx_, global_alpha);
  return *this;
}
CtxDrawing &CtxDrawing::strokeSource() {
  ctx_stroke_source(ctx_);
  return *this;
}

CtxDrawing &CtxDrawing::rgbaStroke(const Color &c, float a) {
  if (a == 1.0f) {
    ctx_rgb_stroke(ctx_, c.r / 255.f, c.g / 255.f, c.b / 255.f);
  } else {
    ctx_rgba8_stroke(ctx_, c.r, c.g, c.b, a * 255);
  }
  return *this;
}

CtxDrawing &CtxDrawing::grayStroke(float gray) {
  ctx_gray_stroke(ctx_, gray);
  return *this;
}

CtxDrawing &CtxDrawing::rgba(const Color &c, float a) {
  if (a == 1.0f) {
    ctx_rgb(ctx_, c.r / 255.f, c.g / 255.f, c.b / 255.f);
  } else {
    ctx_rgba8(ctx_, c.r, c.g, c.b, a * 255);
  }
  return *this;
}
CtxDrawing &CtxDrawing::gray(float gray) {
  ctx_gray(ctx_, gray);
  return *this;
}
CtxDrawing &CtxDrawing::drgba(float r, float g, float b, float a) {
  ctx_drgba(ctx_, r, g, b, a);
  return *this;
}
CtxDrawing &CtxDrawing::linearGradient(float x0, float y0, float x1, float y1) {
  ctx_linear_gradient(ctx_, x0, y0, x1, y1);
  return *this;
}
CtxDrawing &CtxDrawing::radialGradient(float x0, float y0, float r0, float x1, float y1, float r1) {
  ctx_radial_gradient(ctx_, x0, y0, r0, x1, y1, r1);
  return *this;
}
CtxDrawing &CtxDrawing::conicGradient(float cx, float cy, float start_angle, float cycles) {
  ctx_conic_gradient(ctx_, cx, cy, start_angle, cycles);
  return *this;
}

CtxDrawing &CtxDrawing::gradientAddStop(float pos, const Color &c, float a) {
  ctx_gradient_add_stop_u8(ctx_, pos, c.r, c.g, c.b, a * 255);

  return *this;
}

CtxDrawing &CtxDrawing::sourceTransform(float a, float b, float c, float d, float e, float f, float g, float h,
                                        float i) {
  ctx_source_transform(ctx_, a, b, c, d, e, f, g, h, i);
  return *this;
}
CtxDrawing &CtxDrawing::texture(const std::string &eid, float x, float y) {
  ctx_texture(ctx_, eid.c_str(), x, y);
  return *this;
}
CtxDrawing &CtxDrawing::drawTexture(const std::string &eid, float x, float y, float w, float h) {
  ctx_draw_texture(ctx_, eid.c_str(), x, y, w, h);
  return *this;
}
CtxDrawing &CtxDrawing::drawTextureClipped(const std::string &eid, float x, float y, float w, float h, float sx,
                                           float sy, float swidth, float sheight) {
  ctx_draw_texture_clipped(ctx_, eid.c_str(), x, y, w, h, sx, sy, swidth, sheight);
  return *this;
}
CtxDrawing &CtxDrawing::blendMode(CtxBlend mode) {
  ctx_blend_mode(ctx_, mode);
  return *this;
}
CtxDrawing &CtxDrawing::fillRule(CtxFillRule fill_rule) {
  ctx_fill_rule(ctx_, fill_rule);
  return *this;
}
CtxDrawing &CtxDrawing::lineCap(CtxLineCap cap) {
  ctx_line_cap(ctx_, cap);
  return *this;
}
CtxDrawing &CtxDrawing::lineJoin(CtxLineJoin join) {
  ctx_line_join(ctx_, join);
  return *this;
}
CtxDrawing &CtxDrawing::compositingMode(CtxCompositingMode mode) {
  ctx_compositing_mode(ctx_, mode);
  return *this;
}
CtxDrawing &CtxDrawing::textAlign(CtxTextAlign align) {
  ctx_text_align(ctx_, align);
  return *this;
}
CtxDrawing &CtxDrawing::textBaseline(CtxTextBaseline baseline) {
  ctx_text_baseline(ctx_, baseline);
  return *this;
}
CtxDrawing &CtxDrawing::textDirection(CtxTextDirection direction) {
  ctx_text_direction(ctx_, direction);
  return *this;
}
CtxDrawing &CtxDrawing::text(const std::string &string) {
  ctx_text(ctx_, string.c_str());
  return *this;
}

CtxDrawing &CtxDrawing::fillText(const std::string &string, float x, float y) {
  ctx_fill_text(ctx_, string.c_str(), x, y);
  return *this;
}

CtxDrawing &CtxDrawing::logo(float x, float y, float dim) {
  ctx_logo(ctx_, x, y, dim);
  return *this;
}

#ifdef USE_SENSOR
CtxDrawing &CtxDrawing::sensor(sensor::Sensor *content, size_t precision, bool show_units) {
  if (content->has_state()) {
    auto unit = content->get_unit_of_measurement();
    auto format = std::string{"%."} + std::to_string(precision) + std::string{"f"};
    if (!unit.empty() && show_units) {
      format.append(std::string{" "} + unit);
    }
    auto text = str_sprintf(format.c_str(), content->state);
    ctx_text(ctx_, text.c_str());
  }
  return *this;
}
#endif
#ifdef USE_BINARY_SENSOR
CtxDrawing &CtxDrawing::sensor(binary_sensor::BinarySensor *content, std::string true_string,
                               std::string false_string) {
  if (content->has_state()) {
    ctx_text(ctx_, content->state ? true_string.c_str() : false_string.c_str());
  }
  return *this;
}
#endif
#ifdef USE_TEXT_SENSOR
CtxDrawing &CtxDrawing::sensor(text_sensor::TextSensor *content) {
  if (content->has_state()) {
    ctx_text(ctx_, content->state.c_str());
  }
  return *this;
}
#endif
#ifdef USE_SELECT
CtxDrawing &CtxDrawing::sensor(select::Select *content) {
  if (content->has_state()) {
    ctx_text(ctx_, content->state.c_str());
  }
  return *this;
}
#endif
#ifdef USE_NUMBER
CtxDrawing &CtxDrawing::sensor(number::Number *content, size_t precision, bool show_units) {
  if (content->has_state()) {
    auto unit = content->traits.get_unit_of_measurement();
    auto format = std::string{"%."} + std::to_string(precision) + std::string{"f"};
    if (!unit.empty() && show_units) {
      format.append(std::string{" "} + unit);
    }
    auto text = str_sprintf(format.c_str(), content->state);
    ctx_text(ctx_, text.c_str());
  }
  return *this;
}
#endif
#ifdef USE_TEXT
CtxDrawing &CtxDrawing::sensor(text::Text *content) {
  if (content->has_state()) {
    ctx_text(ctx_, content->state.c_str());
  }
  return *this;
}
#endif
*/
}  // namespace esphome::ctx_graphics
