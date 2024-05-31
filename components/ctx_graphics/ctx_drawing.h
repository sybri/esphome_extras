#pragma once
#include <functional>
#include <vector>
#include <string>
#include "ctx.h"
#include "esphome/core/helpers.h"
#include "esphome/core/automation.h"
#include "esphome/core/color.h"
namespace esphome::ctx_graphics {
class CtxDrawing {
  private:
    Ctx *ctx_ = nullptr;
  public:
    CtxDrawing(Ctx *ctx)  : ctx_(ctx) {}
    ~CtxDrawing() {}
    CtxDrawing() = delete;
    void operator=(const CtxDrawing &) = delete;
    CtxDrawing &wrapLeft(float x) { ctx_wrap_left(this->ctx_,x);  return *this;}
    CtxDrawing &wrapRight(float x) { ctx_wrap_right(this->ctx_,x);  return *this;}
    CtxDrawing &lineHeight(float x) { ctx_line_height(this->ctx_,x);  return *this;}
    CtxDrawing &beginPath() { ctx_begin_path(this->ctx_);  return *this;}
    CtxDrawing &save() { ctx_save(this->ctx_);  return *this;}
    CtxDrawing &restore() { ctx_restore(this->ctx_);  return *this;}
    CtxDrawing &startGroup() { ctx_start_group(this->ctx_);  return *this;}
    CtxDrawing &endGroup() { ctx_end_group(this->ctx_);  return *this;}
    CtxDrawing &clip() { ctx_clip(this->ctx_);  return *this;}
    CtxDrawing &imageSmoothing(int enabled) { ctx_image_smoothing(this->ctx_,enabled);  return *this;}
    CtxDrawing &lineTo(float x,float y) { ctx_line_to(this->ctx_,x,y);  return *this;}
    CtxDrawing &moveTo(float x,float y) { ctx_move_to(this->ctx_,x,y);  return *this;}
    CtxDrawing &curveTo(float cx0,float cy0,float cx1,float cy1,float x,float y) { ctx_curve_to(this->ctx_,cx0,cy0,cx1,cy1,x,y);  return *this;}
    CtxDrawing &quadTo(float cx,float cy,float x,float y) { ctx_quad_to(this->ctx_,cx,cy,x,y);  return *this;}
    CtxDrawing &arc(float x,float y,float radius,float angle1,float angle2,int direction) { ctx_arc(this->ctx_,x,y,radius,angle1,angle2,direction);  return *this;}
    CtxDrawing &arcTo(float x1,float y1,float x2,float y2,float radius) { ctx_arc_to(this->ctx_,x1,y1,x2,y2,radius);  return *this;}
    CtxDrawing &relArcTo(float x1,float y1,float x2,float y2,float radius) { ctx_rel_arc_to(this->ctx_,x1,y1,x2,y2,radius);  return *this;}
    CtxDrawing &rectangle(float x0,float y0,float w,float h) { ctx_rectangle(this->ctx_,x0,y0,w,h);  return *this;}
    CtxDrawing &roundRectangle(float x0,float y0,float w,float h,float radius) { ctx_round_rectangle(this->ctx_,x0,y0,w,h,radius);  return *this;}
    CtxDrawing &relLineTo(float x,float y) { ctx_rel_line_to(this->ctx_,x,y);  return *this;}
    CtxDrawing &relMoveTo(float x,float y) { ctx_rel_move_to(this->ctx_,x,y);  return *this;}
    CtxDrawing &relCurveTo(float x0,float y0,float x1,float y1,float x2,float y2) { ctx_rel_curve_to(this->ctx_,x0,y0,x1,y1,x2,y2);  return *this;}
    CtxDrawing &relQuadTo(float cx,float cy,float x,float y) { ctx_rel_quad_to(this->ctx_,cx,cy,x,y);  return *this;}
    CtxDrawing &closePath() { ctx_close_path(this->ctx_);  return *this;}
    CtxDrawing &fill() { ctx_fill(this->ctx_);  return *this;}
    CtxDrawing &stroke() { ctx_stroke(this->ctx_);  return *this;}
    CtxDrawing &paint() { ctx_paint(this->ctx_);  return *this;}
    CtxDrawing &preserve() { ctx_preserve(this->ctx_);  return *this;}
    CtxDrawing &identity() { ctx_identity(this->ctx_);  return *this;}
    CtxDrawing &scale(float x,float y) { ctx_scale(this->ctx_,x,y);  return *this;}
    CtxDrawing &translate(float x,float y) { ctx_translate(this->ctx_,x,y);  return *this;}
    CtxDrawing &rotate(float x) { ctx_rotate(this->ctx_,x);  return *this;}
    CtxDrawing &applyTransform(float a,float b,float c,float d,float e,float f,float g,float h,float i) { ctx_apply_transform(this->ctx_,a,b,c,d,e,f,g,h,i);  return *this;}
    CtxDrawing &setTransform(float a,float b,float c,float d,float e,float f,float g,float h,float i) { ctx_set_transform(this->ctx_,a,b,c,d,e,f,g,h,i);  return *this;}
    CtxDrawing &miterLimit(float limit) { ctx_miter_limit(this->ctx_,limit);  return *this;}
    CtxDrawing &lineWidth(float x) { ctx_line_width(this->ctx_,x);  return *this;}
    CtxDrawing &lineDashOffset(float line_dash) { ctx_line_dash_offset(this->ctx_,line_dash);  return *this;}
    CtxDrawing &lineDash(std::vector<float> dashes) { ctx_line_dash(this->ctx_,dashes.data(),dashes.size());  return *this;}
    CtxDrawing &fontSize(float x) { ctx_font_size(this->ctx_,x);  return *this;}
    CtxDrawing &font(TemplatableValue<std::string> font) { ctx_font(this->ctx_,font.value().c_str());  return *this;}
    CtxDrawing &fontFamily(TemplatableValue<std::string> font_family) { ctx_font_family(this->ctx_,font_family.value().c_str());  return *this;}
    CtxDrawing &parse(TemplatableValue<std::string> string) { ctx_parse(this->ctx_,string.value().c_str());  return *this;}
    CtxDrawing &shadowRgba(Color c,float a) { ctx_shadow_rgba(this->ctx_,c.red/255.f,c.green/255.f,c.blue/255.f,a);  return *this;}
    CtxDrawing &shadowBlur(float stddev_x_2) { ctx_shadow_blur(this->ctx_,stddev_x_2);  return *this;}
    CtxDrawing &shadowOffsetX(float x) { ctx_shadow_offset_x(this->ctx_,x);  return *this;}
    CtxDrawing &shadowOffsetY(float y) { ctx_shadow_offset_y(this->ctx_,y);  return *this;}
    CtxDrawing &setPixelU8(uint16_t x,uint16_t y,Color c,uint8_t a) { ctx_set_pixel_u8(this->ctx_,x,y,c.red,c.green,c.blue,a);  return *this;}
    CtxDrawing &globalAlpha(float global_alpha) { ctx_global_alpha(this->ctx_,global_alpha);  return *this;}
    CtxDrawing &strokeSource() { ctx_stroke_source(this->ctx_);  return *this;}
    CtxDrawing &rgbaStroke(Color c,float a) { ctx_rgba_stroke(this->ctx_,c.red/255.f,c.green/255.f,c.blue/255.f,a);  return *this;}
    CtxDrawing &rgbStroke(Color c) { ctx_rgb_stroke(this->ctx_,c.red/255.f,c.green/255.f,c.blue/255.f);  return *this;}
    CtxDrawing &rgba8Stroke(Color c,uint8_t a) { ctx_rgba8_stroke(this->ctx_,c.red,c.green,c.blue,a);  return *this;}
    CtxDrawing &grayStroke(float gray) { ctx_gray_stroke(this->ctx_,gray);  return *this;}
    CtxDrawing &rgba(Color c,float a) { ctx_rgba(this->ctx_,c.red/255.f,c.green/255.f,c.blue/255.f,a);  return *this;}
    CtxDrawing &rgb(Color c) { ctx_rgb(this->ctx_,c.red/255.f,c.green/255.f,c.blue/255.f);  return *this;}
    CtxDrawing &rgba8(Color c,uint8_t a) { ctx_rgba8(this->ctx_,c.red,c.green,c.blue,a);  return *this;}
    CtxDrawing &gray(float gray) { ctx_gray(this->ctx_,gray);  return *this;}
    CtxDrawing &linearGradient(float x0,float y0,float x1,float y1) { ctx_linear_gradient(this->ctx_,x0,y0,x1,y1);  return *this;}
    CtxDrawing &radialGradient(float x0,float y0,float r0,float x1,float y1,float r1) { ctx_radial_gradient(this->ctx_,x0,y0,r0,x1,y1,r1);  return *this;}
    CtxDrawing &conicGradient(float cx,float cy,float start_angle,float cycles) { ctx_conic_gradient(this->ctx_,cx,cy,start_angle,cycles);  return *this;}
    CtxDrawing &gradientAddStop(float pos,Color c,float a) { ctx_gradient_add_stop(this->ctx_,pos,c.red/255.f,c.green/255.f,c.blue/255.f,a);  return *this;}
    CtxDrawing &gradientAddStopU8(float pos,Color c,uint8_t a) { ctx_gradient_add_stop_u8(this->ctx_,pos,c.red,c.green,c.blue,a);  return *this;}
    CtxDrawing &sourceTransform(float a,float b,float c,float d,float e,float f,float g,float h,float i) { ctx_source_transform(this->ctx_,a,b,c,d,e,f,g,h,i);  return *this;}
    CtxDrawing &texture(TemplatableValue<std::string> eid,float x,float y) { ctx_texture(this->ctx_,eid.value().c_str(),x,y);  return *this;}
    CtxDrawing &drawTexture(TemplatableValue<std::string> eid,float x,float y,float w,float h) { ctx_draw_texture(this->ctx_,eid.value().c_str(),x,y,w,h);  return *this;}
    CtxDrawing &drawTextureClipped(TemplatableValue<std::string> eid,float x,float y,float w,float h,float sx,float sy,float swidth,float sheight) { ctx_draw_texture_clipped(this->ctx_,eid.value().c_str(),x,y,w,h,sx,sy,swidth,sheight);  return *this;}
    CtxDrawing &textAlign(CtxTextAlign align) { ctx_text_align(this->ctx_,align);  return *this;}
    CtxDrawing &textBaseline(CtxTextBaseline baseline) { ctx_text_baseline(this->ctx_,baseline);  return *this;}
    CtxDrawing &textDirection(CtxTextDirection direction) { ctx_text_direction(this->ctx_,direction);  return *this;}
    CtxDrawing &fillRule(CtxFillRule fill_rule) { ctx_fill_rule(this->ctx_,fill_rule);  return *this;}
    CtxDrawing &lineCap(CtxLineCap cap) { ctx_line_cap(this->ctx_,cap);  return *this;}
    CtxDrawing &lineJoin(CtxLineJoin join) { ctx_line_join(this->ctx_,join);  return *this;}
    CtxDrawing &compositingMode(CtxCompositingMode mode) { ctx_compositing_mode(this->ctx_,mode);  return *this;}
    CtxDrawing &text(TemplatableValue<std::string> string) { ctx_text(this->ctx_,string.value().c_str());  return *this;}
    CtxDrawing &fillText(TemplatableValue<std::string> string,float x,float y) { ctx_fill_text(this->ctx_,string.value().c_str(),x,y);  return *this;}
    CtxDrawing &logo(float x,float y,float dim) { ctx_logo(this->ctx_,x,y,dim);  return *this;}
};


struct WrapLeft {
    float x;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.wrapLeft(x);
       };
     }
  };


struct WrapRight {
    float x;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.wrapRight(x);
       };
     }
  };


struct LineHeight {
    float x;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.lineHeight(x);
       };
     }
  };


struct BeginPath {
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.beginPath();
       };
     }
  };


struct Save {
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.save();
       };
     }
  };


struct Restore {
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.restore();
       };
     }
  };


struct StartGroup {
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.startGroup();
       };
     }
  };


struct EndGroup {
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.endGroup();
       };
     }
  };


struct Clip {
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.clip();
       };
     }
  };


struct ImageSmoothing {
    int enabled;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.imageSmoothing(enabled);
       };
     }
  };


struct LineTo {
    float x;
    float y;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.lineTo(x,y);
       };
     }
  };


struct MoveTo {
    float x;
    float y;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.moveTo(x,y);
       };
     }
  };


struct CurveTo {
    float cx0;
    float cy0;
    float cx1;
    float cy1;
    float x;
    float y;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.curveTo(cx0,cy0,cx1,cy1,x,y);
       };
     }
  };


struct QuadTo {
    float cx;
    float cy;
    float x;
    float y;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.quadTo(cx,cy,x,y);
       };
     }
  };


struct Arc {
    float x;
    float y;
    float radius;
    float angle1;
    float angle2;
    int direction;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.arc(x,y,radius,angle1,angle2,direction);
       };
     }
  };


struct ArcTo {
    float x1;
    float y1;
    float x2;
    float y2;
    float radius;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.arcTo(x1,y1,x2,y2,radius);
       };
     }
  };


struct RelArcTo {
    float x1;
    float y1;
    float x2;
    float y2;
    float radius;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.relArcTo(x1,y1,x2,y2,radius);
       };
     }
  };


struct Rectangle {
    float x0;
    float y0;
    float w;
    float h;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.rectangle(x0,y0,w,h);
       };
     }
  };


struct RoundRectangle {
    float x0;
    float y0;
    float w;
    float h;
    float radius;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.roundRectangle(x0,y0,w,h,radius);
       };
     }
  };


struct RelLineTo {
    float x;
    float y;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.relLineTo(x,y);
       };
     }
  };


struct RelMoveTo {
    float x;
    float y;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.relMoveTo(x,y);
       };
     }
  };


struct RelCurveTo {
    float x0;
    float y0;
    float x1;
    float y1;
    float x2;
    float y2;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.relCurveTo(x0,y0,x1,y1,x2,y2);
       };
     }
  };


struct RelQuadTo {
    float cx;
    float cy;
    float x;
    float y;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.relQuadTo(cx,cy,x,y);
       };
     }
  };


struct ClosePath {
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.closePath();
       };
     }
  };


struct Fill {
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.fill();
       };
     }
  };


struct Stroke {
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.stroke();
       };
     }
  };


struct Paint {
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.paint();
       };
     }
  };


struct Preserve {
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.preserve();
       };
     }
  };


struct Identity {
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.identity();
       };
     }
  };


struct Scale {
    float x;
    float y;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.scale(x,y);
       };
     }
  };


struct Translate {
    float x;
    float y;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.translate(x,y);
       };
     }
  };


struct Rotate {
    float x;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.rotate(x);
       };
     }
  };


struct ApplyTransform {
    float a;
    float b;
    float c;
    float d;
    float e;
    float f;
    float g;
    float h;
    float i;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.applyTransform(a,b,c,d,e,f,g,h,i);
       };
     }
  };


struct SetTransform {
    float a;
    float b;
    float c;
    float d;
    float e;
    float f;
    float g;
    float h;
    float i;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.setTransform(a,b,c,d,e,f,g,h,i);
       };
     }
  };


struct MiterLimit {
    float limit;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.miterLimit(limit);
       };
     }
  };


struct LineWidth {
    float x;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.lineWidth(x);
       };
     }
  };


struct LineDashOffset {
    float line_dash;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.lineDashOffset(line_dash);
       };
     }
  };


struct LineDash {
    std::vector<float> dashes;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.lineDash(dashes);
       };
     }
  };


struct FontSize {
    float x;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.fontSize(x);
       };
     }
  };


struct Font {
    TemplatableValue<std::string> font;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.font(font);
       };
     }
  };


struct FontFamily {
    TemplatableValue<std::string> font_family;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.fontFamily(font_family);
       };
     }
  };


struct Parse {
    TemplatableValue<std::string> string;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.parse(string);
       };
     }
  };


struct ShadowRgba {
    Color c;
    float a;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.shadowRgba(c,a);
       };
     }
  };


struct ShadowBlur {
    float stddev_x_2;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.shadowBlur(stddev_x_2);
       };
     }
  };


struct ShadowOffsetX {
    float x;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.shadowOffsetX(x);
       };
     }
  };


struct ShadowOffsetY {
    float y;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.shadowOffsetY(y);
       };
     }
  };


struct SetPixelU8 {
    uint16_t x;
    uint16_t y;
    Color c;
    uint8_t a;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.setPixelU8(x,y,c,a);
       };
     }
  };


struct GlobalAlpha {
    float global_alpha;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.globalAlpha(global_alpha);
       };
     }
  };


struct StrokeSource {
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.strokeSource();
       };
     }
  };


struct RgbaStroke {
    Color c;
    float a;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.rgbaStroke(c,a);
       };
     }
  };


struct RgbStroke {
    Color c;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.rgbStroke(c);
       };
     }
  };


struct Rgba8Stroke {
    Color c;
    uint8_t a;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.rgba8Stroke(c,a);
       };
     }
  };


struct GrayStroke {
    float gray;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.grayStroke(gray);
       };
     }
  };


struct Rgba {
    Color c;
    float a;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.rgba(c,a);
       };
     }
  };


struct Rgb {
    Color c;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.rgb(c);
       };
     }
  };


struct Rgba8 {
    Color c;
    uint8_t a;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.rgba8(c,a);
       };
     }
  };


struct Gray {
    float gray;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.gray(gray);
       };
     }
  };


struct LinearGradient {
    float x0;
    float y0;
    float x1;
    float y1;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.linearGradient(x0,y0,x1,y1);
       };
     }
  };


struct RadialGradient {
    float x0;
    float y0;
    float r0;
    float x1;
    float y1;
    float r1;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.radialGradient(x0,y0,r0,x1,y1,r1);
       };
     }
  };


struct ConicGradient {
    float cx;
    float cy;
    float start_angle;
    float cycles;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.conicGradient(cx,cy,start_angle,cycles);
       };
     }
  };


struct GradientAddStop {
    float pos;
    Color c;
    float a;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.gradientAddStop(pos,c,a);
       };
     }
  };


struct GradientAddStopU8 {
    float pos;
    Color c;
    uint8_t a;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.gradientAddStopU8(pos,c,a);
       };
     }
  };


struct SourceTransform {
    float a;
    float b;
    float c;
    float d;
    float e;
    float f;
    float g;
    float h;
    float i;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.sourceTransform(a,b,c,d,e,f,g,h,i);
       };
     }
  };


struct Texture {
    TemplatableValue<std::string> eid;
    float x;
    float y;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.texture(eid,x,y);
       };
     }
  };


struct DrawTexture {
    TemplatableValue<std::string> eid;
    float x;
    float y;
    float w;
    float h;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.drawTexture(eid,x,y,w,h);
       };
     }
  };


struct DrawTextureClipped {
    TemplatableValue<std::string> eid;
    float x;
    float y;
    float w;
    float h;
    float sx;
    float sy;
    float swidth;
    float sheight;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.drawTextureClipped(eid,x,y,w,h,sx,sy,swidth,sheight);
       };
     }
  };


struct TextAlign {
    CtxTextAlign align;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.textAlign(align);
       };
     }
  };


struct TextBaseline {
    CtxTextBaseline baseline;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.textBaseline(baseline);
       };
     }
  };


struct TextDirection {
    CtxTextDirection direction;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.textDirection(direction);
       };
     }
  };


struct FillRule {
    CtxFillRule fill_rule;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.fillRule(fill_rule);
       };
     }
  };


struct LineCap {
    CtxLineCap cap;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.lineCap(cap);
       };
     }
  };


struct LineJoin {
    CtxLineJoin join;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.lineJoin(join);
       };
     }
  };


struct CompositingMode {
    CtxCompositingMode mode;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.compositingMode(mode);
       };
     }
  };


struct Text {
    TemplatableValue<std::string> string;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.text(string);
       };
     }
  };


struct FillText {
    TemplatableValue<std::string> string;
    float x;
    float y;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.fillText(string,x,y);
       };
     }
  };


struct Logo {
    float x;
    float y;
    float dim;
    operator std::function<void(CtxDrawing &dr)>() const {
      return [this](CtxDrawing &dr) {
        dr.logo(x,y,dim);
       };
     }
  };


}