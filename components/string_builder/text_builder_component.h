#pragma once

#include "esphome/core/component.h"
#include "esphome/components/text_sensor/text_sensor.h"
#include "text_builder.h"

namespace esphome {
namespace text_builder {

template<typename... Parts> class TextBuilderComponent : public text_sensor::TextSensor, public PollingComponent {
 public:
 TextBuilderComponent(const Parts& ...parts) : builder_{make_text_builder(parts...)}
 {
 }
  void update() override
  {
    this->publish_state(builder_->build());
  }

 protected:
  TextBuilder<Parts...> *builder_ = nullptr;
};

}  // namespace string_builder
}  // namespace esphome
