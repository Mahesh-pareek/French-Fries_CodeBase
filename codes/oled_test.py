from machine import Pin, I2C
import utime
from display_factory import create_display
from pin_config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    I2C_ID,
    I2C_SCL_PIN,
    I2C_SDA_PIN,
    I2C_FREQ,
    OLED_ADDR,
)

i2c = I2C(I2C_ID, scl=Pin(I2C_SCL_PIN), sda=Pin(I2C_SDA_PIN), freq=I2C_FREQ)
addrs = i2c.scan()
print("I2C devices:", [hex(x) for x in addrs])

selected_addr = OLED_ADDR
if selected_addr not in addrs:
    if 0x3C in addrs:
        selected_addr = 0x3C
    elif 0x3D in addrs:
        selected_addr = 0x3D
    else:
        raise RuntimeError("OLED not found at 0x3C/0x3D")

if selected_addr != OLED_ADDR:
    print("Using detected OLED address:", hex(selected_addr))

oled = None
controller = None
last_exc = None
candidate_freqs = [I2C_FREQ, 10000]

for freq in candidate_freqs:
    if freq <= 0:
        continue
    try:
        i2c = I2C(I2C_ID, scl=Pin(I2C_SCL_PIN), sda=Pin(I2C_SDA_PIN), freq=freq)
        oled, selected_addr, controller = create_display(i2c, SCREEN_WIDTH, SCREEN_HEIGHT, selected_addr)
        print("OLED controller:", controller, "@", hex(selected_addr), "freq", freq)
        break
    except Exception as exc:
        last_exc = exc
        print("Init failed at freq {}: {}".format(freq, exc))

if oled is None:
    print("OLED init failed:", last_exc)
    print("Check: 3.3V power, common GND, SDA/SCK wiring, and OLED controller type (SH1106 vs SSD1306).")
    raise last_exc

counter = 0
while True:
    oled.fill(0)
    oled.text("SH1106 TEST", 0, 0)
    oled.text("I2C: OK", 0, 16)
    oled.text("Cnt: {}".format(counter), 0, 32)
    oled.show()
    counter += 1
    utime.sleep_ms(500)
