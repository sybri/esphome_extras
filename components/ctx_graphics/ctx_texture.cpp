#include "ctx_texture.h"
#include "ctx_graphics_component.h"
#include "esphome/core/log.h"

#ifdef CTX_USE_IMAGE

#include "esphome/components/image/image.h"
static const char *TAG = "ctx_texture";

namespace esphome::ctx_graphics {
bool TextureResource::setup_texture(CtxGraphicsComponent *ctx) {
  ESP_LOGCONFIG(TAG, "Setting up textures...");
  if (ctx->ctx() == nullptr) {
    ESP_LOGE(TAG, "Ctx is not configured yet");
    return false;
  }
  auto format = CTX_FORMAT_NONE;
  switch (image_->get_type()) {
    case image::IMAGE_TYPE_BINARY:
      format = CTX_FORMAT_GRAY1;
      break;
    case image::IMAGE_TYPE_GRAYSCALE:
      format = CTX_FORMAT_GRAY8;
      break;
    case image::IMAGE_TYPE_RGB565:
      format = CTX_FORMAT_RGB565;
      break;
    case image::IMAGE_TYPE_RGB24:
      format = CTX_FORMAT_RGB8;
      break;
    case image::IMAGE_TYPE_RGBA:
      format = CTX_FORMAT_RGBA8;
      break;
  }

  ctx_define_texture(ctx->ctx(), this->id_, image_->get_width(), image_->get_height(),
                     image_->get_width() * image::image_type_to_bpp(image_->get_type()), format,
                     (void *) image_->get_data_start(), nullptr);

  return true;
}
}  // namespace esphome::ctx_graphics

#else
namespace esphome::ctx_graphics {
bool TextureResource::setup_texture(CtxGraphicsComponent *ctx) { return false; }
}  // namespace esphome::ctx_graphics

#endif
