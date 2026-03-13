from machine import Pin, I2C
import utime

# Diagnostic candidates for Shrike-Lite RP2040
CANDIDATES = [
    (0, 21, 20),
    (1, 27, 26),
]
FREQS = [10000, 50000, 100000]
ADDR = 0x3C


def try_write(i2c, payload):
    try:
        i2c.writeto(ADDR, payload)
        return True, None
    except OSError as exc:
        return False, exc


for i2c_id, scl_pin, sda_pin in CANDIDATES:
    print("\n=== I2C{} SCL=GPIO{} SDA=GPIO{} ===".format(i2c_id, scl_pin, sda_pin))

    for freq in FREQS:
        print("\n  @ {} Hz".format(freq))
        i2c = I2C(i2c_id, scl=Pin(scl_pin), sda=Pin(sda_pin), freq=freq)
        utime.sleep_ms(10)

        addrs = i2c.scan()
        print("   scan:", [hex(a) for a in addrs])

        if ADDR not in addrs:
            print("   0x3c not present")
            continue

        tests = [
            (b"\x00", "single control-byte 0x00"),
            (b"\x80", "single control-byte 0x80"),
            (b"\x00\xAE", "cmd write (display off)"),
            (b"\x80\xAE", "cmd write alt ctrl"),
            (b"\x40\x00", "data write 1 byte"),
        ]

        for payload, label in tests:
            ok, err = try_write(i2c, payload)
            if ok:
                print("   PASS:", label)
            else:
                print("   FAIL:", label, err)
