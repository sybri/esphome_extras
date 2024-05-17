#include "ctx_font.h"
#include "esphome/core/log.h"

  static const char *TAG = "ctx_font";

namespace esphome::ctx_graphics {
void Font::setup() {
  ESP_LOGCONFIG(TAG, "Setting up fonts...");
  if (parent_->ctx() == nullptr) {
    ESP_LOGE(TAG, "Ctx is not configured yet");
    mark_failed();
  }
  ctx_load_font_ctx(id_, glyphs_, glyph_size);
}

}  // namespace esphome::ctx_graphics
