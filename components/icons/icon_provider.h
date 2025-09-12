#pragma once

#include "esphome/core/component.h"
#include "esphome/components/image/image.h"

#include <string>
#include <map>

namespace esphome {
namespace icon_provider {

struct Icon {
  const std::string name;
  const image::Image  *image;
};

class IconProvider : public Component {
 public:
  IconProvider(std::initializer_list<Icon> lut);
  const image::Image *get_icon(const std::string &name);

  void dump_config() override;
  float get_setup_priority() const override;

 private:
  std::map<std::string, Icon> lut_;
  const uint8_t empty_data_[10] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};
  image::Image empty_{empty_data_, 1, 1, esphome::image::ImageType::IMAGE_TYPE_BINARY, esphome::image::Transparency::TRANSPARENCY_OPAQUE};
};

}  // namespace icon_provider
}  // namespace esphome
