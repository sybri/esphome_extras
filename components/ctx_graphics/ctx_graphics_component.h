#pragma once
#include "esphome/core/component.h"
#include "esphome/core/color.h"
#include "esphome/components/display/display.h"
#include "ctx.h"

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

#include <vector>

namespace esphome {

namespace ctx_graphics {

struct Upcaller {
  static void set_pixels(Ctx *ctx, void *user_data, int x, int y, int w, int h, void *buf);
  static int update_fb(Ctx *ctx, void *user_data);
};

namespace detail {
struct timing {
  uint32_t start;
  uint32_t end;
  int x;
  int y;
  int w;
  int h;
};
}  // namespace detail

class Font;
class Texture;
class CtxDrawing;
class CtxGraphicsComponent : public PollingComponent {
 private:
  Ctx *ctx_ = nullptr;
  display::Display *disp_ = nullptr;
  std::vector<uint8_t> scratch_;
  std::function<void(CtxDrawing &)> commands_;
  std::vector<Font *> fonts_;
  std::vector<Texture *> textures_;
  bool test_screen_ = false;
  size_t scratch_size_ = 1024;
  std::vector<detail::timing> timings_;
  bool trace_times_ = false;
  bool show_fps_ = false;

 public:
  CtxGraphicsComponent(/* args */);
  ~CtxGraphicsComponent();
  Ctx *ctx() { return ctx_; };
  void setup() override;
  void update() override;
  void set_display(display::Display *disp) { disp_ = disp; }
  display::Display *display() { return disp_; }
  void set_draw_commands(std::function<void(CtxDrawing &)> &&commands) { commands_ = std::move(commands); }
  void add_resource(Texture *tx) { textures_.push_back(tx); }
  void add_resource(Font *f) { fonts_.push_back(f); }
  void set_test_screen(bool test_screen) { test_screen_ = test_screen; }
  void set_scratch_size(size_t size) { scratch_.resize(size,0); }
  void set_trace_times(bool trace_times) { trace_times_ = trace_times; }
  void set_show_fps(bool fps) { show_fps_ = fps;}
  void add_time_sample(detail::timing s) {
    if (trace_times_) {
      timings_.push_back(s);
    }
  }
  void report_times(uint32_t start);
};

class CtxDrawing {
 private:
  Ctx *ctx_ = nullptr;

 public:
  CtxDrawing(Ctx *ctx);
  ~CtxDrawing();
  CtxDrawing() = delete;
  void operator=(const CtxDrawing &) = delete;

  CtxDrawing &parse(const std::string &code);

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
  /*
    935       case CTX_SMOOTH_TO:
    936         {
    941           float ax = 2 * ctx_x (ctx) - parser->pcx;  // 2 * current x - last.x
    942           float ay = 2 * ctx_y (ctx) - parser->pcy;
    943           ctx_curve_to (ctx, ax, ay, arg(0), arg(1), arg(2), arg(3) );
    945           parser->pcx = arg(0);
    946           parser->pcy = arg(1);
    947         }
    948         break;
    949       case CTX_SMOOTHQ_TO:
    950         parser->pcx = 2 * ctx_x (ctx) - parser->pcx;
    951         parser->pcy = 2 * ctx_y (ctx) - parser->pcy;
    952         ctx_quad_to (ctx, parser->pcx, parser->pcy, arg(0), arg(1) );
    953         break;
  */
  CtxDrawing &curveTo(float cx0, float cy0, float cx1, float cy1, float x, float y);
  CtxDrawing &quadTo(float cx, float cy, float x, float y);

  CtxDrawing &arc(float x, float y, float radius, float angle1, float angle2, int direction);
  CtxDrawing &arcTo(float x1, float y1, float x2, float y2, float radius);
  CtxDrawing &rectangle(float x0, float y0, float w, float h);
  CtxDrawing &roundRectangle(float x0, float y0, float w, float h, float radius);
  CtxDrawing &relLineTo(float x, float y);
  CtxDrawing &relMoveTo(float x, float y);
  CtxDrawing &relArcTo(float x1, float y1, float x2, float y2, float radius);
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
  CtxDrawing &fillText(const std::string &text, float x, float y);
  CtxDrawing &logo(float x, float y, float dim);

#ifdef USE_SENSOR
  CtxDrawing &sensor(sensor::Sensor *content, size_t precision = 2, bool show_units = false);
#endif
#ifdef USE_BINARY_SENSOR
  CtxDrawing &sensor(binary_sensor::BinarySensor *content, std::string true_string = "on",
                     std::string false_string = "off");
#endif
#ifdef USE_TEXT_SENSOR
  CtxDrawing &sensor(text_sensor::TextSensor *content);
#endif
#ifdef USE_SELECT
  CtxDrawing &sensor(select::Select *content);
#endif
#ifdef USE_NUMBER
  CtxDrawing &sensor(number::Number *content, size_t precision = 2, bool show_units = false);
#endif
#ifdef USE_TEXT
  CtxDrawing &sensor(text::Text *content);
#endif
};

}  // namespace ctx_graphics
}  // namespace esphome
