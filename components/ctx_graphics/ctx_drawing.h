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

template<typename F>
  CtxDrawing &lambda(const F f) {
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
   inline Css * cssNew() { return css_new(this->ctx_);}
   inline CtxDrawing &cssStyleColor(const detail::TemplatableValue<std::string> & name) { css_style_color(this->ctx_, name.value().c_str());  return *this;}
   inline int appendDrawlist(std::vector<uint8_t> & data) { return ctx_append_drawlist(this->ctx_, data.data(), data.size());}
   inline CtxDrawing &applyTransform(const detail::TemplatableValue<float> & a, const detail::TemplatableValue<float> & b, const detail::TemplatableValue<float> & c, const detail::TemplatableValue<float> & d, const detail::TemplatableValue<float> & e, const detail::TemplatableValue<float> & f, const detail::TemplatableValue<float> & g, const detail::TemplatableValue<float> & h, const detail::TemplatableValue<float> & i) { ctx_apply_transform(this->ctx_, a.value(), b.value(), c.value(), d.value(), e.value(), f.value(), g.value(), h.value(), i.value());  return *this;}
   inline CtxDrawing &arc(const detail::TemplatableValue<float> & x0, const detail::TemplatableValue<float> & y0, const detail::TemplatableValue<float> & radius, const detail::TemplatableValue<float> & angle1, const detail::TemplatableValue<float> & angle2, const detail::TemplatableValue<int> & direction) { ctx_arc(this->ctx_, x0.value(), y0.value(), radius.value(), angle1.value(), angle2.value(), direction.value());  return *this;}
   inline CtxDrawing &arcTo(const detail::TemplatableValue<float> & x1, const detail::TemplatableValue<float> & y1, const detail::TemplatableValue<float> & x2, const detail::TemplatableValue<float> & y2, const detail::TemplatableValue<float> & radius) { ctx_arc_to(this->ctx_, x1.value(), y1.value(), x2.value(), y2.value(), radius.value());  return *this;}
   inline CtxDrawing &blendMode(CtxBlend mode) { ctx_blend_mode(this->ctx_, mode);  return *this;}
   inline int cbGetFlags() { return ctx_cb_get_flags(this->ctx_);}
   inline CtxDrawing &cbSetFlags(const detail::TemplatableValue<int> & flags) { ctx_cb_set_flags(this->ctx_, flags.value());  return *this;}
   inline CtxDrawing &cbSetMemoryBudget(const detail::TemplatableValue<int> & buffer_size) { ctx_cb_set_memory_budget(this->ctx_, buffer_size.value());  return *this;}
   inline CtxDrawing &clip() { ctx_clip(this->ctx_);  return *this;}
   inline CtxDrawing &closePath() { ctx_close_path(this->ctx_);  return *this;}
   inline CtxDrawing &cmyk(const detail::TemplatableValue<float> & c, const detail::TemplatableValue<float> & m, const detail::TemplatableValue<float> & y, const detail::TemplatableValue<float> & k) { ctx_cmyk(this->ctx_, c.value(), m.value(), y.value(), k.value());  return *this;}
   inline CtxDrawing &cmykStroke(const detail::TemplatableValue<float> & c, const detail::TemplatableValue<float> & m, const detail::TemplatableValue<float> & y, const detail::TemplatableValue<float> & k) { ctx_cmyk_stroke(this->ctx_, c.value(), m.value(), y.value(), k.value());  return *this;}
   inline CtxDrawing &cmyka(const detail::TemplatableValue<float> & c, const detail::TemplatableValue<float> & m, const detail::TemplatableValue<float> & y, const detail::TemplatableValue<float> & k, const detail::TemplatableValue<float> & a) { ctx_cmyka(this->ctx_, c.value(), m.value(), y.value(), k.value(), a.value());  return *this;}
   inline CtxDrawing &cmykaStroke(const detail::TemplatableValue<float> & c, const detail::TemplatableValue<float> & m, const detail::TemplatableValue<float> & y, const detail::TemplatableValue<float> & k, const detail::TemplatableValue<float> & a) { ctx_cmyka_stroke(this->ctx_, c.value(), m.value(), y.value(), k.value(), a.value());  return *this;}
   inline int color(const detail::TemplatableValue<std::string> & string) { return ctx_color(this->ctx_, string.value().c_str());}
   inline CtxDrawing &compositingMode(CtxCompositingMode mode) { ctx_compositing_mode(this->ctx_, mode);  return *this;}
   inline CtxDrawing &conicGradient(const detail::TemplatableValue<float> & cx, const detail::TemplatableValue<float> & cy, const detail::TemplatableValue<float> & start_angle, const detail::TemplatableValue<float> & cycles) { ctx_conic_gradient(this->ctx_, cx.value(), cy.value(), start_angle.value(), cycles.value());  return *this;}
   inline CtxDrawlist * currentPath() { return ctx_current_path(this->ctx_);}
   inline CtxDrawing &curveTo(const detail::TemplatableValue<float> & x0, const detail::TemplatableValue<float> & y0, const detail::TemplatableValue<float> & x1, const detail::TemplatableValue<float> & y1, const detail::TemplatableValue<float> & x2, const detail::TemplatableValue<float> & y2) { ctx_curve_to(this->ctx_, x0.value(), y0.value(), x1.value(), y1.value(), x2.value(), y2.value());  return *this;}
   inline CtxDrawing &dcmyk(const detail::TemplatableValue<float> & c, const detail::TemplatableValue<float> & m, const detail::TemplatableValue<float> & y, const detail::TemplatableValue<float> & k) { ctx_dcmyk(this->ctx_, c.value(), m.value(), y.value(), k.value());  return *this;}
   inline CtxDrawing &dcmykStroke(const detail::TemplatableValue<float> & c, const detail::TemplatableValue<float> & m, const detail::TemplatableValue<float> & y, const detail::TemplatableValue<float> & k) { ctx_dcmyk_stroke(this->ctx_, c.value(), m.value(), y.value(), k.value());  return *this;}
   inline CtxDrawing &dcmyka(const detail::TemplatableValue<float> & c, const detail::TemplatableValue<float> & m, const detail::TemplatableValue<float> & y, const detail::TemplatableValue<float> & k, const detail::TemplatableValue<float> & a) { ctx_dcmyka(this->ctx_, c.value(), m.value(), y.value(), k.value(), a.value());  return *this;}
   inline CtxDrawing &dcmykaStroke(const detail::TemplatableValue<float> & c, const detail::TemplatableValue<float> & m, const detail::TemplatableValue<float> & y, const detail::TemplatableValue<float> & k, const detail::TemplatableValue<float> & a) { ctx_dcmyka_stroke(this->ctx_, c.value(), m.value(), y.value(), k.value(), a.value());  return *this;}
   inline std::string defineTexture(std::string & eid, int width, int height, int stride, int format, std::vector<uint8_t> & data) { std::vector<char> res(eid.size(),0); ctx_define_texture(this->ctx_, eid.c_str(), width, height, stride, format, static_cast<void*>(data.data()), res.data()); return std::string(res.begin(), res.end());}
   inline CtxDrawing &drawImage(const detail::TemplatableValue<std::string> & path, const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y, const detail::TemplatableValue<float> & w, const detail::TemplatableValue<float> & h) { ctx_draw_image(this->ctx_, path.value().c_str(), x.value(), y.value(), w.value(), h.value());  return *this;}
   inline CtxDrawing &drawImageClipped(const detail::TemplatableValue<std::string> & path, const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y, const detail::TemplatableValue<float> & w, const detail::TemplatableValue<float> & h, const detail::TemplatableValue<float> & sx, const detail::TemplatableValue<float> & sy, const detail::TemplatableValue<float> & swidth, const detail::TemplatableValue<float> & sheight) { ctx_draw_image_clipped(this->ctx_, path.value().c_str(), x.value(), y.value(), w.value(), h.value(), sx.value(), sy.value(), swidth.value(), sheight.value());  return *this;}
   inline CtxDrawing &drawTexture(const detail::TemplatableValue<std::string> & eid, const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y, const detail::TemplatableValue<float> & w, const detail::TemplatableValue<float> & h) { ctx_draw_texture(this->ctx_, eid.value().c_str(), x.value(), y.value(), w.value(), h.value());  return *this;}
   inline CtxDrawing &drawTextureClipped(const detail::TemplatableValue<std::string> & eid, const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y, const detail::TemplatableValue<float> & width, const detail::TemplatableValue<float> & height, const detail::TemplatableValue<float> & clip_x, const detail::TemplatableValue<float> & clip_y, const detail::TemplatableValue<float> & clip_width, const detail::TemplatableValue<float> & clip_height) { ctx_draw_texture_clipped(this->ctx_, eid.value().c_str(), x.value(), y.value(), width.value(), height.value(), clip_x.value(), clip_y.value(), clip_width.value(), clip_height.value());  return *this;}
   inline CtxDrawing &drgba(const Color & c, const detail::TemplatableValue<float> & a) { ctx_drgba(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f, a.value());  return *this;}
   inline CtxDrawing &drgbaStroke(const Color & c, const detail::TemplatableValue<float> & a) { ctx_drgba_stroke(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f, a.value());  return *this;}
   inline CtxDrawing &dropEid(const detail::TemplatableValue<std::string> & eid) { ctx_drop_eid(this->ctx_, eid.value().c_str());  return *this;}
   inline CtxDrawing &endFrame() { ctx_end_frame(this->ctx_);  return *this;}
   inline CtxDrawing &endGroup() { ctx_end_group(this->ctx_);  return *this;}
   inline CtxDrawing &extend(CtxExtend extend) { ctx_extend(this->ctx_, extend);  return *this;}
   inline CtxDrawing &fill() { ctx_fill(this->ctx_);  return *this;}
   inline CtxDrawing &fillRule(CtxFillRule fill_rule) { ctx_fill_rule(this->ctx_, fill_rule);  return *this;}
   inline CtxDrawing &font(const detail::TemplatableValue<std::string> & family_name) { ctx_font(this->ctx_, family_name.value().c_str());  return *this;}
   inline CtxDrawing &fontFamily(const detail::TemplatableValue<std::string> & name) { ctx_font_family(this->ctx_, name.value().c_str());  return *this;}
   inline CtxDrawing &fontSize(const detail::TemplatableValue<float> & x) { ctx_font_size(this->ctx_, x.value());  return *this;}
   inline CtxBlend getBlendMode() { return ctx_get_blend_mode(this->ctx_);}
   inline CtxCompositingMode getCompositingMode() { return ctx_get_compositing_mode(this->ctx_);}
   inline CtxExtend getExtend() { return ctx_get_extend(this->ctx_);}
   inline CtxFillRule getFillRule() { return ctx_get_fill_rule(this->ctx_);}
   inline const char * getFont() { return ctx_get_font(this->ctx_);}
   inline const char * getFontName(const detail::TemplatableValue<int> & no) { return ctx_get_font_name(this->ctx_, no.value());}
   inline float getFontSize() { return ctx_get_font_size(this->ctx_);}
   inline int getFullscreen() { return ctx_get_fullscreen(this->ctx_);}
   inline float getGlobalAlpha() { return ctx_get_global_alpha(this->ctx_);}
   inline int getImageSmoothing() { return ctx_get_image_smoothing(this->ctx_);}
   inline CtxLineCap getLineCap() { return ctx_get_line_cap(this->ctx_);}
   inline float getLineDashOffset() { return ctx_get_line_dash_offset(this->ctx_);}
   inline float getLineHeight() { return ctx_get_line_height(this->ctx_);}
   inline CtxLineJoin getLineJoin() { return ctx_get_line_join(this->ctx_);}
   inline float getLineWidth() { return ctx_get_line_width(this->ctx_);}
   inline float getMiterLimit() { return ctx_get_miter_limit(this->ctx_);}
   inline CtxState * getState() { return ctx_get_state(this->ctx_);}
   inline float getStrokePos() { return ctx_get_stroke_pos(this->ctx_);}
   inline CtxTextAlign getTextAlign() { return ctx_get_text_align(this->ctx_);}
   inline CtxTextBaseline getTextBaseline() { return ctx_get_text_baseline(this->ctx_);}
   inline float getWrapLeft() { return ctx_get_wrap_left(this->ctx_);}
   inline float getWrapRight() { return ctx_get_wrap_right(this->ctx_);}
   inline CtxDrawing &globalAlpha(const detail::TemplatableValue<float> & global_alpha) { ctx_global_alpha(this->ctx_, global_alpha.value());  return *this;}
   inline int glyph(const detail::TemplatableValue<unsigned int> & unichar, const detail::TemplatableValue<int> & stroke) { return ctx_glyph(this->ctx_, unichar.value(), stroke.value());}
   inline int glyphId(const detail::TemplatableValue<unsigned int> & unichar, const detail::TemplatableValue<int> & stroke) { return ctx_glyph_id(this->ctx_, unichar.value(), stroke.value());}
   inline int glyphLookup(const detail::TemplatableValue<unsigned int> & unichar) { return ctx_glyph_lookup(this->ctx_, unichar.value());}
   inline int glyphUnichar(const detail::TemplatableValue<unsigned int> & unichar, const detail::TemplatableValue<int> & stroke) { return ctx_glyph_unichar(this->ctx_, unichar.value(), stroke.value());}
   inline float glyphWidth(const detail::TemplatableValue<int> & unichar) { return ctx_glyph_width(this->ctx_, unichar.value());}
   inline CtxDrawing &gradientAddStopRgba(const detail::TemplatableValue<float> & pos, const Color & c, const detail::TemplatableValue<float> & a) { ctx_gradient_add_stop_rgba(this->ctx_, pos.value(), c.red/255.f, c.green/255.f, c.blue/255.f, a.value());  return *this;}
   inline CtxDrawing &gradientAddStopString(const detail::TemplatableValue<float> & pos, const detail::TemplatableValue<std::string> & string) { ctx_gradient_add_stop_string(this->ctx_, pos.value(), string.value().c_str());  return *this;}
   inline CtxDrawing &gradientAddStopU8(const detail::TemplatableValue<float> & pos, const Color & c, const detail::TemplatableValue<unsigned char> & a) { ctx_gradient_add_stop_u8(this->ctx_, pos.value(), c.red, c.green, c.blue, a.value());  return *this;}
   inline CtxDrawing &gray(const detail::TemplatableValue<float> & gray) { ctx_gray(this->ctx_, gray.value());  return *this;}
   inline CtxDrawing &grayStroke(const detail::TemplatableValue<float> & gray) { ctx_gray_stroke(this->ctx_, gray.value());  return *this;}
   inline int hasExited() { return ctx_has_exited(this->ctx_);}
   inline int height() { return ctx_height(this->ctx_);}
   inline CtxDrawing &identity() { ctx_identity(this->ctx_);  return *this;}
   inline CtxDrawing &imageSmoothing(const detail::TemplatableValue<int> & enabled) { ctx_image_smoothing(this->ctx_, enabled.value());  return *this;}
   inline int inFill(const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y) { return ctx_in_fill(this->ctx_, x.value(), y.value());}
   inline int inStroke(const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y) { return ctx_in_stroke(this->ctx_, x.value(), y.value());}
   inline CtxDrawing &lineCap(CtxLineCap cap) { ctx_line_cap(this->ctx_, cap);  return *this;}
   inline CtxDrawing &lineDash(const std::vector<float> & dashes) { ctx_line_dash(this->ctx_, dashes.data(), dashes.size());  return *this;}
   inline CtxDrawing &lineDashOffset(const detail::TemplatableValue<float> & x) { ctx_line_dash_offset(this->ctx_, x.value());  return *this;}
   inline CtxDrawing &lineHeight(const detail::TemplatableValue<float> & x) { ctx_line_height(this->ctx_, x.value());  return *this;}
   inline CtxDrawing &lineJoin(CtxLineJoin join) { ctx_line_join(this->ctx_, join);  return *this;}
   inline CtxDrawing &lineTo(const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y) { ctx_line_to(this->ctx_, x.value(), y.value());  return *this;}
   inline CtxDrawing &lineWidth(const detail::TemplatableValue<float> & x) { ctx_line_width(this->ctx_, x.value());  return *this;}
   inline CtxDrawing &linearGradient(const detail::TemplatableValue<float> & x0, const detail::TemplatableValue<float> & y0, const detail::TemplatableValue<float> & x1, const detail::TemplatableValue<float> & y1) { ctx_linear_gradient(this->ctx_, x0.value(), y0.value(), x1.value(), y1.value());  return *this;}
   inline CtxDrawing &logo(const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y, const detail::TemplatableValue<float> & dim) { ctx_logo(this->ctx_, x.value(), y.value(), dim.value());  return *this;}
   inline CtxDrawing &miterLimit(const detail::TemplatableValue<float> & limit) { ctx_miter_limit(this->ctx_, limit.value());  return *this;}
   inline CtxDrawing &moveTo(const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y) { ctx_move_to(this->ctx_, x.value(), y.value());  return *this;}
   inline CtxDrawing &paint() { ctx_paint(this->ctx_);  return *this;}
   inline CtxDrawing &parse(const detail::TemplatableValue<std::string> & string) { ctx_parse(this->ctx_, string.value().c_str());  return *this;}
   inline CtxDrawing &preserve() { ctx_preserve(this->ctx_);  return *this;}
   inline CtxDrawing &putImageData(const detail::TemplatableValue<int> & w, const detail::TemplatableValue<int> & h, const detail::TemplatableValue<int> & stride, const detail::TemplatableValue<int> & format, std::vector<unsigned char> & data, const detail::TemplatableValue<int> & ox, const detail::TemplatableValue<int> & oy, const detail::TemplatableValue<int> & dirtyX, const detail::TemplatableValue<int> & dirtyY, const detail::TemplatableValue<int> & dirtyWidth, const detail::TemplatableValue<int> & dirtyHeight) { ctx_put_image_data(this->ctx_, w.value(), h.value(), stride.value(), format.value(), data.data(), ox.value(), oy.value(), dirtyX.value(), dirtyY.value(), dirtyWidth.value(), dirtyHeight.value());  return *this;}
   inline CtxDrawing &quadTo(const detail::TemplatableValue<float> & cx, const detail::TemplatableValue<float> & cy, const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y) { ctx_quad_to(this->ctx_, cx.value(), cy.value(), x.value(), y.value());  return *this;}
   inline CtxDrawing &radialGradient(const detail::TemplatableValue<float> & x0, const detail::TemplatableValue<float> & y0, const detail::TemplatableValue<float> & r0, const detail::TemplatableValue<float> & x1, const detail::TemplatableValue<float> & y1, const detail::TemplatableValue<float> & r1) { ctx_radial_gradient(this->ctx_, x0.value(), y0.value(), r0.value(), x1.value(), y1.value(), r1.value());  return *this;}
   inline CtxDrawing &rasterizerReinit(std::vector<uint8_t> & fb, const detail::TemplatableValue<int> & y, const detail::TemplatableValue<int> & width, const detail::TemplatableValue<int> & height, const detail::TemplatableValue<int> & stride, enum _CtxPixelFormat pixel_format) { ctx_rasterizer_reinit(this->ctx_, fb.data(), fb.size(), y.value(), width.value(), height.value(), stride.value(), pixel_format);  return *this;}
   inline CtxDrawing &rectangle(const detail::TemplatableValue<float> & x0, const detail::TemplatableValue<float> & y0, const detail::TemplatableValue<float> & w, const detail::TemplatableValue<float> & h) { ctx_rectangle(this->ctx_, x0.value(), y0.value(), w.value(), h.value());  return *this;}
   inline CtxDrawing &relArcTo(const detail::TemplatableValue<float> & x1, const detail::TemplatableValue<float> & y1, const detail::TemplatableValue<float> & x2, const detail::TemplatableValue<float> & y2, const detail::TemplatableValue<float> & radius) { ctx_rel_arc_to(this->ctx_, x1.value(), y1.value(), x2.value(), y2.value(), radius.value());  return *this;}
   inline CtxDrawing &relCurveTo(const detail::TemplatableValue<float> & x0, const detail::TemplatableValue<float> & y0, const detail::TemplatableValue<float> & x1, const detail::TemplatableValue<float> & y1, const detail::TemplatableValue<float> & x2, const detail::TemplatableValue<float> & y2) { ctx_rel_curve_to(this->ctx_, x0.value(), y0.value(), x1.value(), y1.value(), x2.value(), y2.value());  return *this;}
   inline CtxDrawing &relLineTo(const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y) { ctx_rel_line_to(this->ctx_, x.value(), y.value());  return *this;}
   inline CtxDrawing &relMoveTo(const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y) { ctx_rel_move_to(this->ctx_, x.value(), y.value());  return *this;}
   inline CtxDrawing &relQuadTo(const detail::TemplatableValue<float> & cx, const detail::TemplatableValue<float> & cy, const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y) { ctx_rel_quad_to(this->ctx_, cx.value(), cy.value(), x.value(), y.value());  return *this;}
   inline CtxDrawing &resetPath() { ctx_reset_path(this->ctx_);  return *this;}
   inline CtxDrawing &restore() { ctx_restore(this->ctx_);  return *this;}
   inline CtxDrawing &rgb(const Color & c) { ctx_rgb(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f);  return *this;}
   inline CtxDrawing &rgbStroke(const Color & c) { ctx_rgb_stroke(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f);  return *this;}
   inline CtxDrawing &rgba(const Color & c, const detail::TemplatableValue<float> & a) { ctx_rgba(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f, a.value());  return *this;}
   inline CtxDrawing &rgba8(const Color & c, const detail::TemplatableValue<unsigned char> & a) { ctx_rgba8(this->ctx_, c.red, c.green, c.blue, a.value());  return *this;}
   inline CtxDrawing &rgba8Stroke(const Color & c, const detail::TemplatableValue<unsigned char> & a) { ctx_rgba8_stroke(this->ctx_, c.red, c.green, c.blue, a.value());  return *this;}
   inline CtxDrawing &rgbaStroke(const Color & c, const detail::TemplatableValue<float> & a) { ctx_rgba_stroke(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f, a.value());  return *this;}
   inline CtxDrawing &rotate(const detail::TemplatableValue<float> & x) { ctx_rotate(this->ctx_, x.value());  return *this;}
   inline CtxDrawing &roundRectangle(const detail::TemplatableValue<float> & x0, const detail::TemplatableValue<float> & y0, const detail::TemplatableValue<float> & w, const detail::TemplatableValue<float> & h, const detail::TemplatableValue<float> & radius) { ctx_round_rectangle(this->ctx_, x0.value(), y0.value(), w.value(), h.value(), radius.value());  return *this;}
   inline CtxDrawing &save() { ctx_save(this->ctx_);  return *this;}
   inline CtxDrawing &scale(const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y) { ctx_scale(this->ctx_, x.value(), y.value());  return *this;}
   inline int setDrawlist(std::vector<uint8_t> & data) { return ctx_set_drawlist(this->ctx_, data.data(), data.size());}
   inline CtxDrawing &setPixelU8(const detail::TemplatableValue<unsigned short> & x, const detail::TemplatableValue<unsigned short> & y, const Color & c, const detail::TemplatableValue<unsigned char> & a) { ctx_set_pixel_u8(this->ctx_, x.value(), y.value(), c.red, c.green, c.blue, a.value());  return *this;}
   inline CtxDrawing &setSize(const detail::TemplatableValue<int> & width, const detail::TemplatableValue<int> & height) { ctx_set_size(this->ctx_, width.value(), height.value());  return *this;}
   inline CtxDrawing &setTransform(const detail::TemplatableValue<float> & a, const detail::TemplatableValue<float> & b, const detail::TemplatableValue<float> & c, const detail::TemplatableValue<float> & d, const detail::TemplatableValue<float> & e, const detail::TemplatableValue<float> & f, const detail::TemplatableValue<float> & g, const detail::TemplatableValue<float> & h, const detail::TemplatableValue<float> & i) { ctx_set_transform(this->ctx_, a.value(), b.value(), c.value(), d.value(), e.value(), f.value(), g.value(), h.value(), i.value());  return *this;}
   inline CtxDrawing &shadowBlur(const detail::TemplatableValue<float> & x) { ctx_shadow_blur(this->ctx_, x.value());  return *this;}
   inline CtxDrawing &shadowOffsetX(const detail::TemplatableValue<float> & x) { ctx_shadow_offset_x(this->ctx_, x.value());  return *this;}
   inline CtxDrawing &shadowOffsetY(const detail::TemplatableValue<float> & x) { ctx_shadow_offset_y(this->ctx_, x.value());  return *this;}
   inline CtxDrawing &shadowRgba(const Color & c, const detail::TemplatableValue<float> & a) { ctx_shadow_rgba(this->ctx_, c.red/255.f, c.green/255.f, c.blue/255.f, a.value());  return *this;}
   inline CtxDrawing &sourceTransform(const detail::TemplatableValue<float> & a, const detail::TemplatableValue<float> & b, const detail::TemplatableValue<float> & c, const detail::TemplatableValue<float> & d, const detail::TemplatableValue<float> & e, const detail::TemplatableValue<float> & f, const detail::TemplatableValue<float> & g, const detail::TemplatableValue<float> & h, const detail::TemplatableValue<float> & i) { ctx_source_transform(this->ctx_, a.value(), b.value(), c.value(), d.value(), e.value(), f.value(), g.value(), h.value(), i.value());  return *this;}
   inline float startFrame() { return ctx_start_frame(this->ctx_);}
   inline CtxDrawing &startGroup() { ctx_start_group(this->ctx_);  return *this;}
   inline CtxDrawing &stroke() { ctx_stroke(this->ctx_);  return *this;}
   inline CtxDrawing &strokePos(const detail::TemplatableValue<float> & x) { ctx_stroke_pos(this->ctx_, x.value());  return *this;}
   inline CtxDrawing &strokeSource() { ctx_stroke_source(this->ctx_);  return *this;}
   inline CtxDrawing &text(const detail::TemplatableValue<std::string> & string) { ctx_text(this->ctx_, string.value().c_str());  return *this;}
   inline CtxDrawing &textAlign(CtxTextAlign text_align) { ctx_text_align(this->ctx_, text_align);  return *this;}
   inline CtxDrawing &textBaseline(CtxTextBaseline text_baseline) { ctx_text_baseline(this->ctx_, text_baseline);  return *this;}
   inline CtxDrawing &textDirection(CtxTextDirection text_direction) { ctx_text_direction(this->ctx_, text_direction);  return *this;}
   inline float textWidth(const detail::TemplatableValue<std::string> & string) { return ctx_text_width(this->ctx_, string.value().c_str());}
   inline CtxDrawing &texture(const detail::TemplatableValue<std::string> & eid, const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y) { ctx_texture(this->ctx_, eid.value().c_str(), x.value(), y.value());  return *this;}
   inline int textureclock() { return ctx_textureclock(this->ctx_);}
   inline CtxDrawing &translate(const detail::TemplatableValue<float> & x, const detail::TemplatableValue<float> & y) { ctx_translate(this->ctx_, x.value(), y.value());  return *this;}
   inline CtxDrawing &viewBox(const detail::TemplatableValue<float> & x0, const detail::TemplatableValue<float> & y0, const detail::TemplatableValue<float> & w, const detail::TemplatableValue<float> & h) { ctx_view_box(this->ctx_, x0.value(), y0.value(), w.value(), h.value());  return *this;}
   inline int width() { return ctx_width(this->ctx_);}
   inline CtxDrawing &wrapLeft(const detail::TemplatableValue<float> & x) { ctx_wrap_left(this->ctx_, x.value());  return *this;}
   inline CtxDrawing &wrapRight(const detail::TemplatableValue<float> & x) { ctx_wrap_right(this->ctx_, x.value());  return *this;}
   inline float x() { return ctx_x(this->ctx_);}
   inline float y() { return ctx_y(this->ctx_);}
};


}