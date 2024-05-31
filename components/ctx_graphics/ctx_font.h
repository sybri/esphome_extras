#pragma once
#include "esphome.h"
#include "ctx_graphics_component.h"
#include <string>

namespace esphome::ctx_graphics {
class CtxGraphicsComponent;

class FontResource {
 public:
  bool setup_font(CtxGraphicsComponent *ctx);
  void set_id(const std::string &id) {id_ = id;}
  void set_glyphs(const void* glyphs, size_t size) {glyphs_ = glyphs; glyph_size = size;}

 private:
  std::string id_;
  const void *glyphs_ = nullptr;
  size_t glyph_size = 0;
};

}  // namespace ctx_graphics
