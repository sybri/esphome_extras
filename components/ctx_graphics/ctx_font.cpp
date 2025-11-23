#include "ctx_font.h"
#include "esphome/core/log.h"

static const char *TAG = "ctx_font";

namespace esphome::ctx_graphics {
bool FontResource::setup_font(CtxGraphicsComponent *ctx) {
  ESP_LOGCONFIG(TAG, "Setting up fonts...");
  if (ctx->ctx() == nullptr) {
    ESP_LOGE(TAG, "Ctx is not configured yet");
    return false;
  }
  auto index = ctx_load_font_ctx(id_.c_str(), glyphs_, glyph_size);
  if ( index < 1) {
      ESP_LOGE(TAG, "%s failed to load", id_.c_str());
      return false;
  } else {
    ESP_LOGCONFIG(TAG, "%s loaded at %d. ",id_.c_str(),index);
  }
  return true;
}

}  // namespace esphome::ctx_graphics
