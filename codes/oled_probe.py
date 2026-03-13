from machine import Pin, I2C
import utime

from display_factory import create_display
from pin_config import SCREEN_WIDTH, SCREEN_HEIGHT, OLED_ADDR

# Candidate buses/pins for Shrike-Lite RP2040 breakout.
# First entry is your default mapping.
CANDIDATES = [
    (0, 21, 20, 100000),  # I2C0: SCL=GPIO21, SDA=GPIO20
    (1, 27, 26, 100000),  # I2C1: SCL=GPIO27, SDA=GPIO26 (alternate)
]


def try_oled(i2c_id, scl_pin, sda_pin, freq):
    print("\nTrying I2C{} on SCL=GPIO{}, SDA=GPIO{} @ {}Hz".format(i2c_id, scl_pin, sda_pin, freq))
    i2c = I2C(i2c_id, scl=Pin(scl_pin), sda=Pin(sda_pin), freq=freq)
    addrs = i2c.scan()
    print("Detected:", [hex(a) for a in addrs])

    if not addrs:
        return False

    addr = OLED_ADDR
    if addr not in addrs:
        if 0x3C in addrs:
            addr = 0x3C
        elif 0x3D in addrs:
            addr = 0x3D
        else:
            return False

    try:
        oled, addr, controller = create_display(i2c, SCREEN_WIDTH, SCREEN_HEIGHT, addr)
    except Exception as exc:
        print("Init failed:", exc)
        return False

    oled.fill(0)
    oled.text("OLED PROBE OK", 0, 0)
    oled.text("I2C{} {}:{}".format(i2c_id, scl_pin, sda_pin), 0, 16)
    oled.text("{} {}".format(controller, hex(addr)), 0, 32)
    oled.show()
    return True


for params in CANDIDATES:
    if try_oled(*params):
        print("\nSUCCESS on:", params)
        break
    utime.sleep_ms(100)
else:
    raise RuntimeError("No working OLED configuration found")
