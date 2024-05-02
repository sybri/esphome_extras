#include "ctx_texture.h"

namespace esphome::ctx_graphics {
Texture::Texture() {}
void Texture::set_image(image::Image * image)
{
  auto format = CTX_FORMAT_NONE;
  switch (image->get_type()) {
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
  
  ctx_define_texture(this->parent_->ctx(), this->component_source_, image->get_width(),image->get_height(), image->get_width()*image::image_type_to_bpp(image->get_type()),format,(void*)image->get_data_start(),nullptr);
}
}  // namespace esphome::ctx_graphics
