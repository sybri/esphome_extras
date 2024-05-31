#pragma once
#include "esphome.h"
#include <string>

namespace esphome {
namespace image {
class Image;
}
namespace ctx_graphics {
class CtxGraphicsComponent;

class TextureResource {
 public:
  bool setup_texture(CtxGraphicsComponent *ctx);
  void set_id(const char *id) { id_ = id; }
  void set_image(image::Image *image) { image_ = image; }

 private:
  const char *id_ = nullptr;
  image::Image *image_ = nullptr;
};

}  // namespace ctx_graphics
}  // namespace esphome
