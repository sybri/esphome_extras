#pragma once
#include "esphome/core/component.h"
#include "esphome/components/display/display.h"
#include "ctx_config.h"
#include "ctx.h"

namespace esphome::ctx_graphics
{
  class CtxGraphicsComponent : public Component
  {
  private:
    Ctx *ctx_ = nullptr;
    display::Display *disp_ = nullptr;
    std::array<uint8_t,1024> scratch_;
  public:
    CtxGraphicsComponent(/* args */);
    ~CtxGraphicsComponent();
    Ctx *ctx() { return ctx_;};
    void setup() override;

    void draw();
  };
} // namespace ctx_graphics
