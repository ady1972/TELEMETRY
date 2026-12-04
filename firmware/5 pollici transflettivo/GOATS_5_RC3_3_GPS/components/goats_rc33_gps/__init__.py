import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import uart
from esphome.const import CONF_ID
DEPENDENCIES = ["uart"]
ns = cg.esphome_ns.namespace("goats_rc33_gps")
Rc33Gps = ns.class_("Rc33Gps", cg.PollingComponent, uart.UARTDevice)
CONFIG_SCHEMA = cv.Schema({cv.GenerateID(): cv.declare_id(Rc33Gps)}).extend(
    cv.polling_component_schema("10ms")
).extend(uart.UART_DEVICE_SCHEMA)
FINAL_VALIDATE_SCHEMA = uart.final_validate_device_schema(
    "goats_rc33_gps", require_rx=True, baud_rate=230400,
    data_bits=8, parity="NONE", stop_bits=1,
)
async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await uart.register_uart_device(var, config)
