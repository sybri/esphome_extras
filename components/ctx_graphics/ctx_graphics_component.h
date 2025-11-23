#pragma once
#include <esphome/core/defines.h>
#include "esphome/core/component.h"
#include "esphome/core/color.h"
#include "esphome/components/display/display.h"
#include "ctx_drawing.h"

#include <vector>
#include <stdarg.h>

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

namespace esphome {

namespace ctx_graphics {

struct Upcaller {
  static void set_pixels(Ctx *ctx, void *user_data, int x, int y, int w, int h, void *buf);
  static int update_fb(Ctx *ctx, void *user_data);        // runs after all subregion updates in renderer thread
  static void consume_events(Ctx *ctx, void *user_data);  // runs in the main (not renderer thread)
  static int renderer_init(Ctx *ctx, void *user_data);    // return non 0 on failure to init
  static void renderer_idle(Ctx *ctx, void *user_data);
  static void renderer_stop(Ctx *ctx, void *user_data);
  static void set_fullscreen(Ctx *ctx, void *user_data, int fullscreen);
  static int get_fullscreen(Ctx *ctx, void *user_data);
  static void windowtitle(Ctx *ctx, void *user_data, const char *utf8);
  static void set_clipboard(Ctx *ctx, void *user_data, const char *text);
  static char *get_clipboard(Ctx *ctx, void *user_data);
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
  CtxCbConfig cfg_{};
  display::Display *disp_ = nullptr;
  std::vector<uint8_t> scratch_;
  std::vector<std::function<void(CtxDrawing &)>> commands_;
  std::vector<FontResource *> fonts_;
  std::vector<TextureResource *> textures_;
  bool test_screen_ = false;
  std::vector<detail::timing> timings_;
  bool trace_times_ = false;
  bool show_fps_ = false;
  bool first_update_ = true;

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

}  // namespace ctx_graphics
}  // namespace esphome
