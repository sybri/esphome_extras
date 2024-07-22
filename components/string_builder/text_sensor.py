import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.core import ID, Lambda
from esphome.components import text_sensor
import re
from esphome.const import (
    ENTITY_CATEGORY_DIAGNOSTIC,
    ICON_NEW_BOX,
    CONF_HIDE_TIMESTAMP,
)

from esphome.yaml_util import ESPHomeDataBase, make_data_base
import logging

_LOGGER = logging.getLogger(__name__)


text_builder_ns = cg.esphome_ns.namespace("text_builder")
TextBuilderComponentBase = text_builder_ns.class_(
    "TextBuilderComponentBase", text_sensor.TextSensor, cg.PollingComponent
)

CONFIG_TEXT_TEMPLATE = "template"


class TextContent(Lambda):
    def __init__(self, value):
        # pylint: disable=protected-access
        if isinstance(value, TextContent):
            self._value = value._value
        else:
            self._value = value.strip()
        self._parts = None
        self._requires_ids = None
        self.make_parts_()

    def __repr__(self):
        return f"TextContent<{self.parts}>"

    def make_parts_(self):
        if self._parts is None:
            id_extractor = re.compile(r"id\(\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\)")
            self._parts = re.split(id_extractor, self._value)
            self._requires_ids = [ID(x) for x in re.findall(id_extractor, self._value)]

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, value):
        self._value = value
        self._parts = None
        self._requires_ids = None
        self.make_parts_()

    def __str__(self):
        return self.value

    async def expand_parts(self):
        from esphome.components.globals import (
            GlobalsComponent,
            RestoringGlobalsComponent,
            RestoringGlobalStringComponent,
        )

        if self.value is None:
            return None
        if self._parts is None:
            return None

        parts = self._parts[:]

        if self._requires_ids is None:
            return None

        for i, id in enumerate(self._requires_ids):
            full_id, var = await cg.get_variable_with_full_id(id)
            if (
                full_id is not None
                and isinstance(full_id.type, cg.MockObjClass)
                and (
                    full_id.type.inherits_from(GlobalsComponent)
                    or full_id.type.inherits_from(RestoringGlobalsComponent)
                    or full_id.type.inherits_from(RestoringGlobalStringComponent)
                )
            ):
                parts[i * 2 + 1] = var.value()
                continue
            parts[i * 2 + 1] = var

        parts = [x for x in parts if x != ""]
        if isinstance(self, ESPHomeDataBase) and self.esp_range is not None:
            location = self.esp_range.start_mark
            location.line += self.content_offset
        else:
            location = None

        async def get_type(x):
            if isinstance(x, cg.MockObj):
                full_id, var = await cg.get_variable_with_full_id(ID(str(x.base)))
                return str(full_id.type) + "*"
            return "std::string"

        arg_types = [await get_type(x) for x in parts]

        return (parts, arg_types)


def validate_contents(value):
    value = make_data_base(TextContent(cv.string_strict(value)), value)
    entity_id_parts = re.split(cv.LAMBDA_ENTITY_ID_PROG, value.value)
    if len(entity_id_parts) != 1:
        entity_ids = " ".join(
            f"'{entity_id_parts[i]}'" for i in range(1, len(entity_id_parts), 2)
        )
        raise cv.Invalid(
            f"TextBuilder contains reference to entity-id-style ID {entity_ids}. The id() wrapper only works for ESPHome-internal types. For importing states from Home Assistant use the 'homeassistant' sensor platforms."
        )
    return value


CONFIG_SCHEMA = (
    text_sensor.text_sensor_schema()
    .extend(cv.polling_component_schema("30s"))
    .extend(
        {
            cv.GenerateID(cv.CONF_ID): cv.declare_id(TextBuilderComponentBase),
            cv.Required(CONFIG_TEXT_TEMPLATE): validate_contents,
        }
    )
)


async def to_code(config):
    args, arg_types = await config[CONFIG_TEXT_TEMPLATE].expand_parts()
    TextBuilderType = text_builder_ns.class_(
        "TextBuilderComponent", TextBuilderComponentBase
    ).template(*[cg.RawExpression(x) for x in arg_types])
    var = cg.Pvariable(config[cv.CONF_ID], TextBuilderType.new(*args), TextBuilderType)
    await cg.register_component(var, config)
    await text_sensor.register_text_sensor(var, config)
