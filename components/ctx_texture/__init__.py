import esphome.config_validation as cv
import esphome.codegen as cg
from esphome.const import CONF_ID
from esphome.components.image import Image_
MULTI_CONF = True

CONF_IMAGE = "image"
ctx_graphics_ns = cg.esphome_ns.namespace("ctx_graphics")
CtxGraphicsComponent = ctx_graphics_ns.class_("CtxGraphicsComponent", cg.Component)
Texture = ctx_graphics_ns.class_("Texture", cg.Component,cg.Parented.template(CtxGraphicsComponent))


CONFIG_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.declare_id(Texture),
    cv.Required(CONF_IMAGE): cv.use_id(Image_)
}).extend(cv.COMPONENT_SCHEMA)

async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
