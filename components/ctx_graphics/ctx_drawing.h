#pragma once
#include <functional>
#include <vector>
#include <string>
#include "ctx.h"
#include "esphome/core/helpers.h"
// #include "esphome/core/automation.h"
#include "esphome/core/color.h"

#ifdef USE_TEXT_SENSOR
#include "esphome/components/text_sensor/text_sensor.h"
#endif
#ifdef USE_SENSOR
#include "esphome/components/sensor/sensor.h"
#endif
#ifdef USE_BINARY_SENSOR
#include "esphome/components/binary_sensor/binary_sensor.h"
#endif
#ifdef USE_SELECT
#include "esphome/components/select/select.h"
#endif
#ifdef USE_NUMBER
#include "esphome/components/number/number.h"
#endif
#ifdef USE_TEXT
#include "esphome/components/text/text.h"
#endif

namespace esphome::ctx_graphics {
namespace detail {

template<typename T, typename... X> class TemplatableValue {
 public:
  TemplatableValue() : type_(NONE) {}

  template<typename F, enable_if_t<!is_invocable<F, X...>::value, int> = 0>
  TemplatableValue(F value) : type_(VALUE), value_(value) {}

  template<typename F, enable_if_t<is_invocable<F, X...>::value, int> = 0>
  TemplatableValue(F f) : type_(LAMBDA), f_(f) {}

  bool has_value() const { return this->type_ != NONE; }

  T value(X... x) const {
    if (this->type_ == LAMBDA) {
      return this->f_(x...);
    }
    // return value also when none
    return this->value_;
  }

  optional<T> optional_value(X... x) const {
    if (!this->has_value()) {
      return {};
    }
    return this->value(x...);
  }

  T value_or(X... x, T default_value) const {
    if (!this->has_value()) {
      return default_value;
    }
    return this->value(x...);
  }

 protected:
  enum {
    NONE,
    VALUE,
    LAMBDA,
  } type_;

  T value_{};
  std::function<T(X...)> f_{};
};

}  // namespace detail

class CtxDrawing {
 private:
  Ctx *ctx_ = nullptr;

 public:
  CtxDrawing(Ctx *ctx) : ctx_(ctx){};
  ~CtxDrawing(){};
  CtxDrawing() = delete;
  void operator=(const CtxDrawing &) = delete;

  CtxDrawing &lambda(std::function<void(CtxDrawing &)> f) {
    f(*this);
    return *this;
  }

  int width() const { return ctx_width(ctx_); }
  int height() const { return ctx_height(ctx_); }
  int xPercent(float ratio) { return width() * ratio; }
  int yPercent(float ratio) { return height() * ratio; }
#ifdef USE_SENSOR
  CtxDrawing &sensor(sensor::Sensor *content, size_t precision, bool show_units) {
    if (content->has_state()) {
      auto unit = content->get_unit_of_measurement();
      auto format = std::string{"%."} + std::to_string(precision) + std::string{"f"};
      if (!unit.empty() && show_units) {
        format.append(std::string{" "} + unit);
      }
      text(str_sprintf(format.c_str(), content->state));
    }
    return *this;
  }

#endif

#ifdef USE_BINARY_SENSOR
  CtxDrawing &sensor(binary_sensor::BinarySensor *content, std::string true_string, std::string false_string) {
    if (content->has_state()) {
      text(content->state ? true_string : false_string);
    }
    return *this;
  }

#endif

#ifdef USE_TEXT_SENSOR
  CtxDrawing &sensor(text_sensor::TextSensor *content) {
    if (content->has_state()) {
      text(content->state);
    }
    return *this;
  }
#endif
#ifdef USE_SELECT
  CtxDrawing &sensor(select::Select *content) {
    if (content->has_state()) {
      text(content->state);
    }
    return *this;
  }
#endif
#ifdef USE_NUMBER
  CtxDrawing &sensor(number::Number *content, size_t precision) {
    if (content->has_state()) {
      auto format = std::string{"%."} + std::to_string(precision) + std::string{"f"};
      text(str_sprintf(format.c_str(), content->state));
    }
    return *this;
  }
#endif
#ifdef USE_TEXT
  CtxDrawing &sensor(text::Text *content) {
    if (content->has_state()) {
      text(content->state);
    }
    return *this;
  }
#endif
   inline CtxDrawing &applyTransform(float a, float b, float c, float d, float e, float f, float g, float h, float i) { ctx_apply_transform(this->ctx_, a, b, c, d, e, f, g, h, i);  return *this;}
   inline CtxDrawing &arc(float x0, float y0, float radius, float angle1, float angle2, int direction) { ctx_arc(this->ctx_, x0, y0, radius, angle1, angle2, direction);  return *this;}
   inline CtxDrawing &arcTo(float x1, float y1, float x2, float y2, float radius) { ctx_arc_to(this->ctx_, x1, y1, x2, y2, radius);  return *this;}
   inline CtxDrawing &beginPath() { ctx_begin_path(this->ctx_);  return *this;}
   inline CtxDrawing &blendMode(CtxBlend mode) { ctx_blend_mode(this->ctx_, mode);  return *this;}
   inline CtxDrawing &cbSetMemoryBudget(int memory_budget) { ctx_cb_set_memory_budget(this->ctx_, memory_budget);  return *this;}
   inline CtxDrawing &clip() { ctx_clip(this->ctx_);  return *this;}
   inline CtxDrawing &closePath() { ctx_close_path(this->ctx_);  return *this;}
   inline CtxDrawing &cmyk(float c, float m, float y, float k) { ctx_cmyk(this->ctx_, c, m, y, k);  return *this;}
   inline CtxDrawing &cmykStroke(float c, float m, float y, float k) { ctx_cmyk_stroke(this->ctx_, c, m, y, k);  return *this;}
   inline CtxDrawing &cmyka(float c, float m, float y, float k, float a) { ctx_cmyka(this->ctx_, c, m, y, k, a);  return *this;}
   inline CtxDrawing &cmykaStroke(float c, float m, float y, float k, float a) { ctx_cmyka_stroke(this->ctx_, c, m, y, k, a);  return *this;}
   inline CtxDrawing &compositingMode(CtxCompositingMode mode) { ctx_compositing_mode(this->ctx_, mode);  return *this;}
   inline CtxDrawing &conicGradient(float cx, float cy, float start_angle, float cycles) { ctx_conic_gradient(this->ctx_, cx, cy, start_angle, cycles);  return *this;}
   inline CtxDrawing &curveTo(float x0, float y0, float x1, float y1, float x2, float y2) { ctx_curve_to(this->ctx_, x0, y0, x1, y1, x2, y2);  return *this;}
   inline CtxDrawing &dcmyk(float c, float m, float y, float k) { ctx_dcmyk(this->ctx_, c, m, y, k);  return *this;}
   inline CtxDrawing &dcmykStroke(float c, float m, float y, float k) { ctx_dcmyk_stroke(this->ctx_, c, m, y, k);  return *this;}
   inline CtxDrawing &dcmyka(float c, float m, float y, float k, float a) { ctx_dcmyka(this->ctx_, c, m, y, k, a);  return *this;}
   inline CtxDrawing &dcmykaStroke(float c, float m, float y, float k, float a) { ctx_dcmyka_stroke(this->ctx_, c, m, y, k, a);  return *this;}
   inline CtxDrawing &drawTexture(const detail::TemplatableValue<std::string> & eid, float x, float y, float w, float h) { ctx_draw_texture(this->ctx_, eid.value().c_str(), x, y, w, h);  return *this;}
   inline CtxDrawing &drawTextureClipped(const detail::TemplatableValue<std::string> & eid, float x, float y, float width, float height, float clip_x, float clip_y, float clip_width, float clip_height) { ctx_draw_texture_clipped(this->ctx_, eid.value().c_str(), x, y, width, height, clip_x, clip_y, clip_width, clip_height);  return *this;}
   inline CtxDrawing &drgba(const Color & c, float a) { ctx_drgba(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f, a);  return *this;}
   inline CtxDrawing &drgbaStroke(const Color & c, float a) { ctx_drgba_stroke(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f, a);  return *this;}
   inline CtxDrawing &endGroup() { ctx_end_group(this->ctx_);  return *this;}
   inline CtxDrawing &extend(CtxExtend extend) { ctx_extend(this->ctx_, extend);  return *this;}
   inline CtxDrawing &fill() { ctx_fill(this->ctx_);  return *this;}
   inline CtxDrawing &fillRule(CtxFillRule fill_rule) { ctx_fill_rule(this->ctx_, fill_rule);  return *this;}
   inline CtxDrawing &fillText(const detail::TemplatableValue<std::string> & string, float x, float y) { ctx_fill_text(this->ctx_, string.value().c_str(), x, y);  return *this;}
   inline CtxDrawing &font(const detail::TemplatableValue<std::string> & family_name) { ctx_font(this->ctx_, family_name.value().c_str());  return *this;}
   inline CtxDrawing &fontFamily(const detail::TemplatableValue<std::string> & name) { ctx_font_family(this->ctx_, name.value().c_str());  return *this;}
   inline CtxDrawing &fontSize(float x) { ctx_font_size(this->ctx_, x);  return *this;}
   inline CtxDrawing &globalAlpha(float global_alpha) { ctx_global_alpha(this->ctx_, global_alpha);  return *this;}
   inline CtxDrawing &gradientAddStop(float pos, const Color & c, float a) { ctx_gradient_add_stop(this->ctx_, pos, c.red/255.f, c.green/255.f, c.blue/255.f, a);  return *this;}
   inline CtxDrawing &gradientAddStopString(float pos, const detail::TemplatableValue<std::string> & string) { ctx_gradient_add_stop_string(this->ctx_, pos, string.value().c_str());  return *this;}
   inline CtxDrawing &gradientAddStopU8(float pos, const Color & c, uint8_t a) { ctx_gradient_add_stop_u8(this->ctx_, pos, c.red, c.green, c.blue, a);  return *this;}
   inline CtxDrawing &gray(float gray) { ctx_gray(this->ctx_, gray);  return *this;}
   inline CtxDrawing &grayStroke(float gray) { ctx_gray_stroke(this->ctx_, gray);  return *this;}
   inline CtxDrawing &identity() { ctx_identity(this->ctx_);  return *this;}
   inline CtxDrawing &imageSmoothing(int enabled) { ctx_image_smoothing(this->ctx_, enabled);  return *this;}
   inline CtxDrawing &lineCap(CtxLineCap cap) { ctx_line_cap(this->ctx_, cap);  return *this;}
   inline CtxDrawing &lineDash(const std::vector<float> & dashes) { ctx_line_dash(this->ctx_, dashes.data(), dashes.size());  return *this;}
   inline CtxDrawing &lineDashOffset(float x) { ctx_line_dash_offset(this->ctx_, x);  return *this;}
   inline CtxDrawing &lineHeight(float x) { ctx_line_height(this->ctx_, x);  return *this;}
   inline CtxDrawing &lineJoin(CtxLineJoin join) { ctx_line_join(this->ctx_, join);  return *this;}
   inline CtxDrawing &lineTo(float x, float y) { ctx_line_to(this->ctx_, x, y);  return *this;}
   inline CtxDrawing &lineWidth(float x) { ctx_line_width(this->ctx_, x);  return *this;}
   inline CtxDrawing &linearGradient(float x0, float y0, float x1, float y1) { ctx_linear_gradient(this->ctx_, x0, y0, x1, y1);  return *this;}
   inline CtxDrawing &logger(const detail::TemplatableValue<std::string> & format) { ctx_logger(this->ctx_, format.value().c_str());  return *this;}
   inline CtxDrawing &logo(float x, float y, float dim) { ctx_logo(this->ctx_, x, y, dim);  return *this;}
   inline CtxDrawing &miterLimit(float limit) { ctx_miter_limit(this->ctx_, limit);  return *this;}
   inline CtxDrawing &moveTo(float x, float y) { ctx_move_to(this->ctx_, x, y);  return *this;}
   inline CtxDrawing &paint() { ctx_paint(this->ctx_);  return *this;}
   inline CtxDrawing &parse(const detail::TemplatableValue<std::string> & string) { ctx_parse(this->ctx_, string.value().c_str());  return *this;}
   inline CtxDrawing &preserve() { ctx_preserve(this->ctx_);  return *this;}
   inline CtxDrawing &quadTo(float cx, float cy, float x, float y) { ctx_quad_to(this->ctx_, cx, cy, x, y);  return *this;}
   inline CtxDrawing &radialGradient(float x0, float y0, float r0, float x1, float y1, float r1) { ctx_radial_gradient(this->ctx_, x0, y0, r0, x1, y1, r1);  return *this;}
   inline CtxDrawing &rectangle(float x0, float y0, float w, float h) { ctx_rectangle(this->ctx_, x0, y0, w, h);  return *this;}
   inline CtxDrawing &relArcTo(float x1, float y1, float x2, float y2, float radius) { ctx_rel_arc_to(this->ctx_, x1, y1, x2, y2, radius);  return *this;}
   inline CtxDrawing &relCurveTo(float x0, float y0, float x1, float y1, float x2, float y2) { ctx_rel_curve_to(this->ctx_, x0, y0, x1, y1, x2, y2);  return *this;}
   inline CtxDrawing &relLineTo(float x, float y) { ctx_rel_line_to(this->ctx_, x, y);  return *this;}
   inline CtxDrawing &relMoveTo(float x, float y) { ctx_rel_move_to(this->ctx_, x, y);  return *this;}
   inline CtxDrawing &relQuadTo(float cx, float cy, float x, float y) { ctx_rel_quad_to(this->ctx_, cx, cy, x, y);  return *this;}
   inline CtxDrawing &restore() { ctx_restore(this->ctx_);  return *this;}
   inline CtxDrawing &rgb(const Color & c) { ctx_rgb(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f);  return *this;}
   inline CtxDrawing &rgbStroke(const Color & c) { ctx_rgb_stroke(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f);  return *this;}
   inline CtxDrawing &rgba(const Color & c, float a) { ctx_rgba(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f, a);  return *this;}
   inline CtxDrawing &rgba8(const Color & c, uint8_t a) { ctx_rgba8(this->ctx_, c.red, c.green, c.blue, a);  return *this;}
   inline CtxDrawing &rgba8Stroke(const Color & c, uint8_t a) { ctx_rgba8_stroke(this->ctx_, c.red, c.green, c.blue, a);  return *this;}
   inline CtxDrawing &rgbaStroke(const Color & c, float a) { ctx_rgba_stroke(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f, a);  return *this;}
   inline CtxDrawing &rotate(float x) { ctx_rotate(this->ctx_, x);  return *this;}
   inline CtxDrawing &roundRectangle(float x0, float y0, float w, float h, float radius) { ctx_round_rectangle(this->ctx_, x0, y0, w, h, radius);  return *this;}
   inline CtxDrawing &save() { ctx_save(this->ctx_);  return *this;}
   inline CtxDrawing &scale(float x, float y) { ctx_scale(this->ctx_, x, y);  return *this;}
   inline CtxDrawing &setPixelU8(uint16_t x, uint16_t y, const Color & c, uint8_t a) { ctx_set_pixel_u8(this->ctx_, x, y, c.red, c.green, c.blue, a);  return *this;}
   inline CtxDrawing &setSize(int width, int height) { ctx_set_size(this->ctx_, width, height);  return *this;}
   inline CtxDrawing &shadowBlur(float x) { ctx_shadow_blur(this->ctx_, x);  return *this;}
   inline CtxDrawing &shadowOffsetX(float x) { ctx_shadow_offset_x(this->ctx_, x);  return *this;}
   inline CtxDrawing &shadowOffsetY(float x) { ctx_shadow_offset_y(this->ctx_, x);  return *this;}
   inline CtxDrawing &shadowRgba(const Color & c, float a) { ctx_shadow_rgba(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f, a);  return *this;}
   inline CtxDrawing &sourceTransform(float a, float b, float c, float d, float e, float f, float g, float h, float i) { ctx_source_transform(this->ctx_, a, b, c, d, e, f, g, h, i);  return *this;}
   inline CtxDrawing &startGroup() { ctx_start_group(this->ctx_);  return *this;}
   inline CtxDrawing &stroke() { ctx_stroke(this->ctx_);  return *this;}
   inline CtxDrawing &strokePos(float x) { ctx_stroke_pos(this->ctx_, x);  return *this;}
   inline CtxDrawing &strokeSource() { ctx_stroke_source(this->ctx_);  return *this;}
   inline CtxDrawing &text(const detail::TemplatableValue<std::string> & string) { ctx_text(this->ctx_, string.value().c_str());  return *this;}
   inline CtxDrawing &textAlign(CtxTextAlign text_align) { ctx_text_align(this->ctx_, text_align);  return *this;}
   inline CtxDrawing &textBaseline(CtxTextBaseline text_baseline) { ctx_text_baseline(this->ctx_, text_baseline);  return *this;}
   inline CtxDrawing &textDirection(CtxTextDirection text_direction) { ctx_text_direction(this->ctx_, text_direction);  return *this;}
   inline CtxDrawing &texture(const detail::TemplatableValue<std::string> & eid, float x, float y) { ctx_texture(this->ctx_, eid.value().c_str(), x, y);  return *this;}
   inline CtxDrawing &translate(float x, float y) { ctx_translate(this->ctx_, x, y);  return *this;}
   inline CtxDrawing &viewBox(float x0, float y0, float w, float h) { ctx_view_box(this->ctx_, x0, y0, w, h);  return *this;}
   inline CtxDrawing &wrapLeft(float x) { ctx_wrap_left(this->ctx_, x);  return *this;}
   inline CtxDrawing &wrapRight(float x) { ctx_wrap_right(this->ctx_, x);  return *this;}
};


}