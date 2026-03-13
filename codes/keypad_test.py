from machine import Pin
import utime
from pin_config import KEYPAD_ROW_PINS, KEYPAD_COL_PINS

rows = [Pin(pin, Pin.OUT, value=1) for pin in KEYPAD_ROW_PINS]
cols = [Pin(pin, Pin.IN, Pin.PULL_UP) for pin in KEYPAD_COL_PINS]

keys = [
    ["1", "2", "3", "A"],
    ["4", "5", "6", "B"],
    ["7", "8", "9", "C"],
    ["*", "0", "#", "D"],
]


def scan_once():
    for r, row in enumerate(rows):
        row.value(0)
        utime.sleep_us(30)
        for c, col in enumerate(cols):
            if col.value() == 0:
                key = keys[r][c]
                while col.value() == 0:
                    utime.sleep_ms(5)
                row.value(1)
                return key
        row.value(1)
    return None


print("Keypad test started")
while True:
    k = scan_once()
    if k is not None:
        print("Pressed:", k)
    utime.sleep_ms(20)
