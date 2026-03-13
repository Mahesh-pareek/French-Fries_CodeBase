from machine import Pin, I2C, SoftI2C
import utime

ADDR = 0x3C
FREQ = 10000


def quick_write_test(bus, name):
    try:
        addrs = bus.scan()
        print(name, "scan:", [hex(a) for a in addrs])
    except Exception as exc:
        print(name, "scan error:", exc)
        return

    if ADDR not in addrs:
        print(name, "0x3c not detected")
        return

    for payload, label in [
        (b"\x00", "ctrl 0x00"),
        (b"\x80", "ctrl 0x80"),
        (b"\x00\xAE", "cmd OFF"),
        (b"\x80\xAE", "cmd OFF alt"),
    ]:
        try:
            bus.writeto(ADDR, payload)
            print(name, "PASS", label)
        except Exception as exc:
            print(name, "FAIL", label, exc)


def make_hw_i2c(name, i2c_id, scl_pin, sda_pin):
    try:
        return (name, I2C(i2c_id, scl=Pin(scl_pin), sda=Pin(sda_pin), freq=FREQ))
    except Exception as exc:
        print("\n===", name, "===")
        print("Skip:", exc)
        return None


cases = [
    make_hw_i2c("HW I2C0 normal", 0, 21, 20),
    make_hw_i2c("HW I2C0 swapped", 0, 20, 21),
    ("SoftI2C normal", SoftI2C(scl=Pin(21), sda=Pin(20), freq=FREQ)),
    ("SoftI2C swapped", SoftI2C(scl=Pin(20), sda=Pin(21), freq=FREQ)),
]

for case in cases:
    if case is None:
        continue
    name, bus = case
    print("\n===", name, "===")
    quick_write_test(bus, name)
    utime.sleep_ms(50)
