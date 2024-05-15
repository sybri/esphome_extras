import esphome.config_validation as cv
import esphome.codegen as cg
from esphome.components.font import CONF_GLYPHS, CONF_ITALIC, DEFAULT_GLYPHS, GFONTS_SCHEMA, LOCAL_SCHEMA, TYPE_GFONTS, TYPE_LOCAL, TYPE_WEB, WEB_FONT_SCHEMA, get_font_path, validate_file_shorthand, validate_weight_name, validate_glyphs
from esphome.const import CONF_FILE, CONF_ID, CONF_PATH, CONF_TYPE, CONF_WEIGHT
from esphome.core import CORE
import shlex
import logging
import os 

from esphome.util import run_external_process

_LOGGER = logging.getLogger(__name__)

MULTI_CONF = True

ctx_graphics_ns = cg.esphome_ns.namespace("ctx_graphics")
CtxGraphicsComponent = ctx_graphics_ns.class_("CtxGraphicsComponent", cg.Component)
Font = ctx_graphics_ns.class_("Font", cg.Component, cg.Parented.template(CtxGraphicsComponent))

TYPED_FILE_SCHEMA = cv.typed_schema({
        TYPE_LOCAL: LOCAL_SCHEMA,
        TYPE_GFONTS: GFONTS_SCHEMA,
        TYPE_WEB: WEB_FONT_SCHEMA,
})

def _file_schema(value):
    if isinstance(value, str):
        return validate_file_shorthand(value)
    return TYPED_FILE_SCHEMA(value)

FILE_SCHEMA = cv.All(_file_schema)

CONFIG_SCHEMA = cv.Schema({
    cv.Required(CONF_ID): cv.declare_id(Font),
    cv.Optional(CONF_WEIGHT, default="regular"): cv.Any(cv.int_, validate_weight_name),
    cv.Optional(CONF_ITALIC, default=False): cv.boolean,
    cv.Optional(CONF_GLYPHS, default=DEFAULT_GLYPHS): validate_glyphs,
    cv.Required(CONF_FILE): FILE_SCHEMA,
}).extend(cv.COMPONENT_SCHEMA)

def get_font_local_path(file):
        ftype = file[CONF_TYPE]
        if ftype == TYPE_LOCAL:
            return CORE.relative_config_path(file[CONF_PATH])
        elif ftype in (TYPE_GFONTS, TYPE_WEB):
            return get_font_path(file, ftype)
        else:
            raise cv.Invalid(f"Could not load font: unknown type: {ftype}")
        
async def to_code(config):
    
    var = cg.new_Pvariable(config[CONF_ID])
    path = get_font_local_path(config[CONF_FILE])
    
    escaped_glyphs = shlex.quote("".join(config[CONF_GLYPHS]))

    def list_files(startpath):
        for root, dirs, files in os.walk(startpath):
            level = root.replace(startpath, '').count(os.sep)
            indent = ' ' * 4 * (level)
            _LOGGER.info('{}{}/'.format(indent, os.path.basename(root)))
            subindent = ' ' * 4 * (level + 1)
            for f in files:
                _LOGGER.info('{}{}'.format(subindent, f))

    _LOGGER.info(f"look in internal {CORE.relative_internal_path('./components/ctx_font/')}")
    list_files(CORE.relative_internal_path('./components/ctx_font/'))    
    _LOGGER.info(f"look in config {CORE.relative_config_path('./components/ctx_font/')}")
    list_files(CORE.relative_config_path('./components/ctx_font/'))
    _LOGGER.info(f"look in src {CORE.relative_src_path('./components/ctx_font/')}")
    list_files(CORE.relative_src_path('./components/ctx_font/'))
    _LOGGER.info(f"look in build {CORE.relative_build_path('./components/ctx_font/')}")
    list_files(CORE.relative_build_path('./components/ctx_font/'))
    _LOGGER.info(f"look in pwd {os.getcwd()}")
    list_files(os.getcwd())    

    _LOGGER.debug(f"Found {path} {config[CONF_ID]} {escaped_glyphs}")
    code = run_external_process(CORE.relative_config_path("./components/ctx_font/ctx-fontdef"), str(path.absolute()), f"ctx_font_{config[CONF_ID]}",  f"\'{escaped_glyphs}\'", capture_stdout=True)
    cg.add(cg.RawExpression(code))
    cg.add(var.set_id(cg.RawExpression(f"\"{config[CONF_ID]}\"")))
    cg.add(var.set_glyphs(cg.RawExpression(f"&ctx_font_{config[CONF_ID]}, sizeof(ctx_font_{config[CONF_ID]})")))
    await cg.register_component(var, config)
