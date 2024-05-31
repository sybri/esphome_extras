import clang.cindex

def find_functions(node,idx):
    if node.kind == clang.cindex.CursorKind.FUNCTION_DECL:
        if node.spelling.startswith("ctx_") and node.result_type.spelling == 'void':
            #nm = node.get_tokens()
            if "float *" not in [arg.type.spelling for arg in node.get_arguments() ]:
                x = [(arg.type.spelling,arg.spelling) for arg in node.get_arguments() ]
                #print(f"{idx} {node.result_type.spelling} {node.spelling} {x}")
    elif node.kind == clang.cindex.CursorKind.ENUM_DECL:
        #x = [arg.enum_type for arg in node.get_tokens() if arg.kind == clang.cindex.TokenKind.IDENTIFIER  ]
        x = [e.spelling for e in node.get_children()]
        print(f"enum {node.spelling} {x}")
    else:
        for c in node.get_children():
            find_functions(c, idx + 1)

index = clang.cindex.Index.create()
tu = index.parse('ctx.h')
print('Translation unit:', tu.spelling)
find_functions(tu.cursor, 1)

"""
enum CtxFlags ['CtxFlags', 'CTX_FLAG_GRAY8', 'CTX_FLAG_HASH_CACHE', 'CTX_FLAG_LOWFI', 'CTX_FLAG_RGB332', 'CTX_FLAG_GRAY2', 'CTX_FLAG_GRAY4', 'CTX_FLAG_SHOW_FPS', 'CTX_FLAG_KEEP_DATA', 'CTX_FLAG_INTRA_UPDATE', 'CTX_FLAG_STAY_LOW']
enum CtxFillRule ['CTX_FILL_RULE_WINDING', 'CTX_FILL_RULE_EVEN_ODD']
enum CtxCompositingMode ['CTX_COMPOSITE_SOURCE_OVER', 'CTX_COMPOSITE_COPY', 'CTX_COMPOSITE_SOURCE_IN', 'CTX_COMPOSITE_SOURCE_OUT', 'CTX_COMPOSITE_SOURCE_ATOP', 'CTX_COMPOSITE_CLEAR', 'CTX_COMPOSITE_DESTINATION_OVER', 'CTX_COMPOSITE_DESTINATION', 'CTX_COMPOSITE_DESTINATION_IN', 'CTX_COMPOSITE_DESTINATION_OUT', 'CTX_COMPOSITE_DESTINATION_ATOP', 'CTX_COMPOSITE_XOR', 'CTX_COMPOSITE_ALL', 'CTX_COMPOSITE_SOURCE_OVER', 'CTX_COMPOSITE_COPY', 'CTX_COMPOSITE_SOURCE_IN', 'CTX_COMPOSITE_SOURCE_OUT', 'CTX_COMPOSITE_SOURCE_ATOP', 'CTX_COMPOSITE_CLEAR', 'CTX_COMPOSITE_DESTINATION_OVER', 'CTX_COMPOSITE_DESTINATION', 'CTX_COMPOSITE_DESTINATION_IN', 'CTX_COMPOSITE_DESTINATION_OUT', 'CTX_COMPOSITE_DESTINATION_ATOP', 'CTX_COMPOSITE_XOR', 'endif']
enum CtxBlend ['CTX_BLEND_NORMAL', 'CTX_BLEND_MULTIPLY', 'CTX_BLEND_SCREEN', 'CTX_BLEND_OVERLAY', 'CTX_BLEND_DARKEN', 'CTX_BLEND_LIGHTEN', 'CTX_BLEND_COLOR_DODGE', 'CTX_BLEND_COLOR_BURN', 'CTX_BLEND_HARD_LIGHT', 'CTX_BLEND_SOFT_LIGHT', 'CTX_BLEND_DIFFERENCE', 'CTX_BLEND_EXCLUSION', 'CTX_BLEND_HUE', 'CTX_BLEND_SATURATION', 'CTX_BLEND_COLOR', 'CTX_BLEND_LUMINOSITY', 'CTX_BLEND_DIVIDE', 'CTX_BLEND_ADDITION', 'CTX_BLEND_SUBTRACT']
enum CtxLineJoin ['CTX_JOIN_BEVEL', 'CTX_JOIN_ROUND', 'CTX_JOIN_MITER']
enum CtxLineCap ['CTX_CAP_NONE', 'CTX_CAP_ROUND', 'CTX_CAP_SQUARE']
enum CtxExtend ['CTX_EXTEND_NONE', 'CTX_EXTEND_REPEAT', 'CTX_EXTEND_REFLECT', 'CTX_EXTEND_PAD']
enum CtxTextBaseline ['CTX_TEXT_BASELINE_ALPHABETIC', 'CTX_TEXT_BASELINE_TOP', 'CTX_TEXT_BASELINE_HANGING', 'CTX_TEXT_BASELINE_MIDDLE', 'CTX_TEXT_BASELINE_IDEOGRAPHIC', 'CTX_TEXT_BASELINE_BOTTOM']
enum CtxTextAlign ['CTX_TEXT_ALIGN_START', 'CTX_TEXT_ALIGN_END', 'CTX_TEXT_ALIGN_JUSTIFY', 'CTX_TEXT_ALIGN_CENTER', 'CTX_TEXT_ALIGN_LEFT', 'CTX_TEXT_ALIGN_RIGHT']
enum CtxTextDirection ['CTX_TEXT_DIRECTION_INHERIT', 'CTX_TEXT_DIRECTION_LTR', 'CTX_TEXT_DIRECTION_RTL']
enum CtxColorModel ['CTX_GRAY', 'CTX_RGB', 'CTX_DRGB', 'CTX_CMYK', 'CTX_DCMYK', 'CTX_LAB', 'CTX_LCH', 'CTX_GRAYA', 'CTX_RGBA', 'CTX_DRGBA', 'CTX_CMYKA', 'CTX_DCMYKA', 'CTX_LABA', 'CTX_LCHA', 'CTX_GRAYA_A', 'CTX_RGBA_A', 'CTX_RGBA_A_DEVICE', 'CTX_CMYKA_A', 'CTX_DCMYKA_A']
"""
