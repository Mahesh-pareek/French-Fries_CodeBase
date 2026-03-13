from machine import Pin, I2C
import utime
from sh1106_legacy import SH1106_I2C

SCREEN_WIDTH = 128
SCREEN_HEIGHT = 64

# Your known-working OLED setup
I2C_ID = 0
I2C_SCL_PIN = 21
I2C_SDA_PIN = 20
I2C_FREQ = 400000
OLED_ADDR = 0x3C

# Your known-working keypad setup
ROW_PINS = [2, 3, 4, 5]
COL_PINS = [6, 7, 8, 9]


class Keypad:
    def __init__(self, row_pins, col_pins):
        self.row_pins = [Pin(pin, Pin.OUT, value=1) for pin in row_pins]
        self.col_pins = [Pin(pin, Pin.IN, Pin.PULL_UP) for pin in col_pins]
        self.keys = [
            ["1", "2", "3", "A"],
            ["4", "5", "6", "B"],
            ["7", "8", "9", "C"],
            ["*", "0", "#", "D"],
        ]

    def get_key(self):
        for r, row in enumerate(self.row_pins):
            row.value(0)
            utime.sleep_us(30)
            for c, col in enumerate(self.col_pins):
                if col.value() == 0:
                    key = self.keys[r][c]
                    while col.value() == 0:
                        utime.sleep_ms(10)
                    row.value(1)
                    return key
            row.value(1)
        return None


def draw(oled, i2c_addrs, last_key):
    oled.fill(0)
    oled.text("LEGACY TEST", 0, 0)
    oled.text("I2C0 SCL21 SDA20", 0, 12)
    oled.text("ADDRS:" + ",".join(i2c_addrs), 0, 24)
    oled.text("KEY:" + last_key, 0, 40)
    oled.text("Press keypad...", 0, 54)
    oled.show()


print("Starting legacy OLED+keypad test")
i2c = I2C(I2C_ID, scl=Pin(I2C_SCL_PIN), sda=Pin(I2C_SDA_PIN), freq=I2C_FREQ)
scan = [hex(a) for a in i2c.scan()]
print("I2C devices:", scan)

oled = SH1106_I2C(SCREEN_WIDTH, SCREEN_HEIGHT, i2c, addr=OLED_ADDR)
keypad = Keypad(ROW_PINS, COL_PINS)

last_key = "-"
draw(oled, scan, last_key)

while True:
    key = keypad.get_key()
    if key:
        last_key = key
        print("Pressed:", key)
        draw(oled, scan, last_key)
    utime.sleep_ms(20)
