#pragma once
#include "esphome/core/component.h"
#include "esphome/core/color.h"
#include "esphome/components/display/display.h"
#include "ctx.h"
#include "ctx_drawing.h"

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

class FontResource;
class TextureResource;
class CtxDrawing;
class CtxGraphicsComponent : public PollingComponent {
 private:
  Ctx *ctx_ = nullptr;
  display::Display *disp_ = nullptr;
  std::vector<uint8_t> scratch_;
  std::vector<std::function<void(CtxDrawing &)>> commands_;
  std::vector<FontResource *> fonts_;
  std::vector<TextureResource *> textures_;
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
  void set_draw_commands(std::initializer_list<std::function<void(CtxDrawing &)>> commands) {
    commands_ = std::vector<std::function<void(CtxDrawing &)>>(commands.begin(), commands.end());
  }
  void add_resource(TextureResource *tx) { textures_.push_back(tx); }
  void add_resource(FontResource *f) { fonts_.push_back(f); }
  void set_test_screen(bool test_screen) { test_screen_ = test_screen; }
  void set_scratch_size(size_t size) { scratch_.resize(size, 0); }
  void set_trace_times(bool trace_times) { trace_times_ = trace_times; }
  void set_show_fps(bool fps) { show_fps_ = fps; }
  void add_time_sample(detail::timing s) {
    if (trace_times_) {
      timings_.push_back(s);
    }
  }
  void report_times(uint32_t start);
};

#ifdef USE_SENSOR
struct Sensor {
  sensor::Sensor *content;
  size_t precision;
  bool show_units;
  operator std::function<void(CtxDrawing &dr)>() const {
    return [this](CtxDrawing &dr) {
      if (content->has_state()) {
        auto unit = content->get_unit_of_measurement();
        auto format = std::string{"%."} + std::to_string(precision) + std::string{"f"};
        if (!unit.empty() && show_units) {
          format.append(std::string{" "} + unit);
        }
        dr.text(str_sprintf(format.c_str(), content->state));
      }
    };
  }
};
#endif

#ifdef USE_BINARY_SENSOR
struct BinarySensor {
  binary_sensor::BinarySensor *content;
  std::string true_string;
  std::string false_string;
  operator std::function<void(CtxDrawing &dr)>() const {
    return [this](CtxDrawing &dr) {
      if (content->has_state()) {
        dr.text(ctx_, content->state ? true_string.c_str() : false_string.c_str());
      }
    };
  }
};
#endif

#ifdef USE_TEXT_SENSOR
struct TextSensor {
  text_sensor::TextSensor *content;
  operator std::function<void(CtxDrawing &dr)>() const {
    return [this](CtxDrawing &dr) {
      if (content->has_state()) {
        dr.text(ctx_, content->state.c_str());
      }
    };
  }
};
#endif
#ifdef USE_SELECT
struct Select {
  select::Select *content;
  operator std::function<void(CtxDrawing &dr)>() const {
    return [this](CtxDrawing &dr) {
      if (content->has_state()) {
        dr.text(ctx_, content->state.c_str());
      }
    };
  }
};
#endif
#ifdef USE_NUMBER
struct Number {
  number::Number;
  size_t precision;
  bool show_units;
  operator std::function<void(CtxDrawing &dr)>() const {
    return [this](CtxDrawing &dr) {
      if (content->has_state()) {
        auto unit = content->get_unit_of_measurement();
        auto format = std::string{"%."} + std::to_string(precision) + std::string{"f"};
        if (!unit.empty() && show_units) {
          format.append(std::string{" "} + unit);
        }
        dr.text(str_sprintf(format.c_str(), content->state));
      }
    };
  }
};
#endif
#ifdef USE_TEXT
struct TextValue {
  text::Text *content;
  operator std::function<void(CtxDrawing &dr)>() const {
    return [this](CtxDrawing &dr) {
      if (content->has_state()) {
        dr.text(ctx_, content->state.c_str());
      }
    };
  }
};
#endif
}  // namespace ctx_graphics
}  // namespace esphome
