#pragma once
#include "esphome/core/component.h"

#include <string>

namespace esphome::ctx_graphics {
class Font : public Component {
 public:
  Font();

 private:
  std::string name;
};
}  // namespace ctx_graphics
