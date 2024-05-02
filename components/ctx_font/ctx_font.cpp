#include "ctx_font.h"

int ctx_load_font_ctx (const char *name, const void *data, int length);

namespace esphome::ctx_graphics {
void Font::setup() { ctx_load_font_ctx(id_, glyphs_, glyph_size); }

}  // namespace esphome::ctx_graphics
