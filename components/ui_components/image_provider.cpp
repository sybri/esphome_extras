#include "image_provider.h"

namespace esphome {

ui_components::ImageProvider::ImageProvider(display::BaseImage *content) {
  dynamic_content_ = [this, content]() { return content; };
}
const display::BaseImage *ui_components::ImageProvider::get_image() { return dynamic_content_(); }
#if defined(USE_ICON_PROVIDER)
#if defined(USE_TEXT_SENSOR)
ui_components::ImageProvider::ImageProvider(text_sensor::TextSensor *sensor_name, icon_provider::IconProvider *icon) {
  dynamic_content_ = [this, sensor_name, icon]() { return icon->get_icon(sensor_name->state); };

}
#endif
ui_components::ImageProvider::ImageProvider(const std::string &name, icon_provider::IconProvider *icon) {
  dynamic_content_ = [this, name, icon]() { return icon->get_icon(name); };
}
ui_components::ImageProvider::ImageProvider(const std::function<std::string()> &dynamic_name,
                                            icon_provider::IconProvider *icon) {
  dynamic_content_ = [this, dynamic_name, icon]() { return icon->get_icon(dynamic_name()); };
}
#endif

}  // namespace esphome
