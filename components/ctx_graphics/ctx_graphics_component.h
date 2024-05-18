#pragma once
#include "esphome/core/component.h"
#include "esphome/components/display/display.h"
#include "ctx.h"

namespace esphome {

namespace ctx_graphics {

struct Upcaller {
  static void set_pixels(Ctx *ctx, void *user_data, int x, int y, int w, int h, void *buf);
  static int update_fb(Ctx *ctx, void *user_data);
};

class Font;
class Texture;

class CtxGraphicsComponent : public Component {
 private:
  Ctx *ctx_ = nullptr;
  display::Display *disp_ = nullptr;
  uint8_t *scratch_;
  std::function<std::string()> commands_;
  int width_ = 0;
  int height_ = 0;
  std::vector<Font *> fonts_;
  std::vector<Texture *> textures_;
  bool test_screen_ = false;
  size_t scratch_size_ = 1024;

 public:
  CtxGraphicsComponent(/* args */);
  ~CtxGraphicsComponent();
  Ctx *ctx() { return ctx_; };
  void setup() override;
  void set_height(int height) { height_ = height; }
  void set_width(int width) { width_ = width; }
  void draw(display::Display &ref);
  display::Display *current() { return disp_; }
  void set_draw_commands(const std::function<std::string()> &&commands) { commands_ = std::move(commands); }
  void add_resource(Texture *tx) { textures_.push_back(tx); }
  void add_resource(Font *f) { fonts_.push_back(f); }
  void set_test_screen(bool test_screen) { test_screen_ = test_screen; }
  void set_scratch_size(size_t size) { scratch_size_ = size; }
};
}  // namespace ctx_graphics
}  // namespace esphome
