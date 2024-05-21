#pragma once
#include "esphome/core/component.h"
#include "esphome/core/color.h"
#include "esphome/components/display/display.h"
#include "ctx.h"

#include <vector>

namespace esphome {

namespace ctx_graphics {

struct Upcaller {
  static void set_pixels(Ctx *ctx, void *user_data, int x, int y, int w, int h, void *buf);
  static int update_fb(Ctx *ctx, void *user_data);
};

class Font;
class Texture;
class CtxDrawing;
class CtxGraphicsComponent : public PollingComponent {
 private:
  Ctx *ctx_ = nullptr;
  display::Display *disp_ = nullptr;
  uint8_t *scratch_;
  std::function<void(CtxDrawing &)> commands_;
  std::vector<Font *> fonts_;
  std::vector<Texture *> textures_;
  bool test_screen_ = false;
  size_t scratch_size_ = 1024;

 public:
  CtxGraphicsComponent(/* args */);
  ~CtxGraphicsComponent();
  Ctx *ctx() { return ctx_; };
  void setup() override;
  void update() override;
  void set_display(display::Display *disp) { disp_ = disp;}
  display::Display *display() { return disp_; }
  void set_draw_commands(std::function<void(CtxDrawing &)> &&commands) { commands_ = std::move(commands); }
  void add_resource(Texture *tx) { textures_.push_back(tx); }
  void add_resource(Font *f) { fonts_.push_back(f); }
  void set_test_screen(bool test_screen) { test_screen_ = test_screen; }
  void set_scratch_size(size_t size) { scratch_size_ = size; }
};



template<typename T> struct CtxUnit {
  enum class type {
    px,
    percent,
    em,
  };
  T val_;
  CtxUnit::type unit_;
  CtxUnit(T val) : val_{val}, unit_{CtxUnit::type::px} {}
  CtxUnit(T val, CtxUnit::type unit) : val_{val}, unit_{unit} {}

  template<typename V, typename R> V to_value(R reference = 0) const {
    if (unit_ == CtxUnit::type::px) {
      return (V) val_;
    }
    if (unit_ == CtxUnit::type::percent) {
      return (V)::esphome::clamp(val_, (T) 0, (T) 100) * (reference / 100.f);
    }
    if (unit_ == CtxUnit::type::em) {
      return (V) val_ * 16;
    }
  }
};
using CtxFloatUnit = CtxUnit<float>;
using CtxUint8Unit = CtxUnit<uint8_t>;

class CtxDrawing {
 private:
  Ctx *ctx_ = nullptr;

 public:
  CtxDrawing(Ctx *ctx);
  ~CtxDrawing();
  CtxDrawing() = delete;
  void operator=(const CtxDrawing&) = delete;

  float x_pct(float x) const;
  float y_pct(float y) const;

  float em(float x) const;
  float vh(float x) const;
  float wh(float x) const;

  /*
     Numbers can be followed by the suffixes
     % indicating that units of percent canvas width/height
     @ global em / cell-size.
     ^ is equivalent to CSS vh
     ~ vw
  */
  CtxDrawing &parse(const std::string &code);
  CtxDrawing &parse_template(const char *code, ...) {
    va_list arg;
    va_start(arg, code);
    auto res = str_sprintf(code,arg);
    va_end(arg);
    return parse(res);
  }

  CtxDrawing &beginPath();
  CtxDrawing &closePath();

  CtxDrawing &save();
  CtxDrawing &restore();

  CtxDrawing &startGroup();
  CtxDrawing &endGroup();

  CtxDrawing &blendMode(CtxBlend mode);
  CtxDrawing &compositingMode(CtxCompositingMode mode);
  CtxDrawing &fillRule(CtxFillRule fill_rule);
  CtxDrawing &lineCap(CtxLineCap cap);
  CtxDrawing &lineJoin(CtxLineJoin join);

  CtxDrawing &clip();
  CtxDrawing &fill();
  CtxDrawing &stroke();
  CtxDrawing &paint();

  CtxDrawing &miterLimit(float limit);
  CtxDrawing &lineWidth(float x);
  CtxDrawing &lineDashOffset(float line_dash);
  CtxDrawing &lineDash(std::vector<float> dashes);
  CtxDrawing &fontSize(float x);
  CtxDrawing &font(const std::string &font);
  CtxDrawing &shadowRgba(const Color &c, float alpha = 1.f);
  CtxDrawing &shadowBlur(float stddev_x_2);
  CtxDrawing &shadowOffsetX(float x);
  CtxDrawing &shadowOffsetY(float y);
  CtxDrawing &globalAlpha(float global_alpha);

  CtxDrawing &lineTo(float x, float y);
  CtxDrawing &moveTo(float x, float y);
  CtxDrawing &curveTo(float cx0, float cy0, float cx1, float cy1, float x, float y);
  CtxDrawing &quadTo(float cx, float cy, float x, float y);
  CtxDrawing &arc(float x, float y, float radius, float angle1, float angle2, int direction);
  CtxDrawing &arcTo(float x1, float y1, float x2, float y2, float radius);
  CtxDrawing &relArcTo(float x1, float y1, float x2, float y2, float radius);
  CtxDrawing &rectangle(float x0, float y0, float w, float h);
  CtxDrawing &roundRectangle(float x0, float y0, float w, float h, float radius);
  CtxDrawing &relLineTo(float x, float y);
  CtxDrawing &relMoveTo(float x, float y);
  CtxDrawing &relCurveTo(float x0, float y0, float x1, float y1, float x2, float y2);
  CtxDrawing &relQuadTo(float cx, float cy, float x, float y);

  CtxDrawing &preserve();
  CtxDrawing &identity();
  CtxDrawing &scale(float x, float y);
  CtxDrawing &translate(float x, float y);
  CtxDrawing &rotate(float x);
  CtxDrawing &applyTransform(float a, float b, float c, float d, float e, float f, float g, float h, float i);
  CtxDrawing &setTransform(float a, float b, float c, float d, float e, float f, float g, float h, float i);
  CtxDrawing &sourceTransform(float a, float b, float c, float d, float e, float f, float g, float h, float i);
  CtxDrawing &setPixel(uint16_t x, uint16_t y, const Color &c, float a = 1.f);

  CtxDrawing &strokeSource();
  CtxDrawing &rgbaStroke(const Color &c, float a = 1.0f);
  CtxDrawing &grayStroke(float gray);
  CtxDrawing &rgba(const Color &c, float a = 1.f);
  CtxDrawing &gray(float gray);
  CtxDrawing &drgba(float r, float g, float b, float a);

  CtxDrawing &linearGradient(float x0, float y0, float x1, float y1);
  CtxDrawing &radialGradient(float x0, float y0, float r0, float x1, float y1, float r1);
  CtxDrawing &conicGradient(float cx, float cy, float start_angle, float cycles);
  CtxDrawing &gradientAddStop(float pos, const Color &c, float a = 1.f);

  CtxDrawing &texture(const std::string &eid, float x, float y);
  CtxDrawing &drawTexture(const std::string &eid, float x, float y, float w, float h);
  CtxDrawing &drawTextureClipped(const std::string &eid, float x, float y, float w, float h, float sx, float sy,
                                 float swidth, float sheight);

  CtxDrawing &textAlign(CtxTextAlign align);
  CtxDrawing &textBaseline(CtxTextBaseline baseline);
  CtxDrawing &textDirection(CtxTextDirection direction);
  CtxDrawing &text(const std::string &text);
  CtxDrawing &textf(const char *txt, ...) { 
    va_list arg;
    va_start(arg, txt);
    auto res = str_sprintf(txt,arg);
    va_end(arg);
    return text(res);
  }

  CtxDrawing &fillText(const std::string &text, float x, float y);
  CtxDrawing &fillTextf(float x, float y, const char *txt, ...) {
    va_list arg;
    va_start(arg, txt);
    auto res = str_sprintf(txt,arg);
    va_end(arg);
    return fillText(res, x,y);
  }
  CtxDrawing &logo(float x, float y, float dim);
};

/*
namespace literals {
CtxFloatUnit operator""_px(long double n) { return CtxFloatUnit{(float) n, CtxFloatUnit::type::px}; }
CtxFloatUnit operator""_px(unsigned long long n) { return CtxFloatUnit{(float) n, CtxFloatUnit::type::px}; }
CtxFloatUnit operator""_pct(long double n) { return CtxFloatUnit{(float) n, CtxFloatUnit::type::percent}; }
CtxFloatUnit operator""_pct(unsigned long long n) { return CtxFloatUnit{(float) n, CtxFloatUnit::type::percent}; }
CtxFloatUnit operator""_em(long double n) { return CtxFloatUnit{(float) n, CtxFloatUnit::type::em}; }
CtxFloatUnit operator""_em(unsigned long long n) { return CtxFloatUnit{(float) n, CtxFloatUnit::type::em}; }

CtxUint8Unit operator""_px8(unsigned long long n) { return CtxUint8Unit{(uint8_t) n, CtxUint8Unit::type::px}; }
CtxUint8Unit operator""_pct8(unsigned long long n) { return CtxUint8Unit{(uint8_t) n, CtxUint8Unit::type::percent}; }
CtxUint8Unit operator""_em8(unsigned long long n) { return CtxUint8Unit{(uint8_t) n, CtxUint8Unit::type::em}; }
}  // namespace literals
*/
}  // namespace ctx_graphics
}  // namespace esphome
