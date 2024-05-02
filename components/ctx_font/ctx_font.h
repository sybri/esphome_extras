#pragma once
#include "esphome/core/component.h"
#include "../ctx_graphics/ctx_graphics_component.h"
#include <string>

namespace esphome::ctx_graphics {

class Font : public Component, public Parented<CtxGraphicsComponent>  {
 public:
  void setup() override;
  void set_id(const char* id) {id_ = id;}
  void set_glyphs(const void* glyphs, size_t size) {glyphs_ = glyphs; glyph_size = size;}

 private:
  const char* id_ = nullptr;
  const void *glyphs_ = nullptr;
  size_t glyph_size = 0;
};

}  // namespace ctx_graphics
