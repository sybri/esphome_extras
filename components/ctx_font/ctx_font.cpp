#include "ctx_font.h"


namespace esphome::ctx_graphics {
void Font::setup() { ctx_load_font_ctx(id_, glyphs_, glyph_size); }

}  // namespace esphome::ctx_graphics
