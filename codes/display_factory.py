from sh1106 import SH1106_I2C
from ssd1306 import SSD1306_I2C


def _select_addr(scan_result, preferred):
    if preferred in scan_result:
        return preferred
    if 0x3C in scan_result:
        return 0x3C
    if 0x3D in scan_result:
        return 0x3D
    return None


def create_display(i2c, width, height, preferred_addr=0x3C):
    addrs = i2c.scan()
    addr = _select_addr(addrs, preferred_addr)
    if addr is None:
        raise RuntimeError("OLED not found at 0x3C/0x3D")

    errors = []

    try:
        oled = SH1106_I2C(width, height, i2c, addr=addr)
        return oled, addr, "SH1106"
    except OSError as exc:
        errors.append("SH1106 init failed: {}".format(exc))

    try:
        oled = SSD1306_I2C(width, height, i2c, addr=addr)
        return oled, addr, "SSD1306"
    except OSError as exc:
        errors.append("SSD1306 init failed: {}".format(exc))

    raise RuntimeError("; ".join(errors))
