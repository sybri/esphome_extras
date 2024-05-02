#pragma once
#include "esphome/core/component.h"
#include "esphome/components/image/image.h"
#include "../ctx_graphics/ctx_graphics_component.h"
#include <string>

namespace esphome::ctx_graphics {
class Texture : public Component, public Parented<CtxGraphicsComponent> {
 public:
  Texture();
  void set_id(const char* id) {id_ = id;}
  void set_image(image::Image *image);

 private:
  image::Image *image_ = nullptr;
  const char* id_ = nullptr;
};
}  // namespace ctx_graphics
