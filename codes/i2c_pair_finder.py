from machine import Pin, SoftI2C
import utime

ADDRS = (0x3C, 0x3D)
FREQ = 10000

# Candidate RP2040 I2C-capable pin pairs seen on Shrike-Lite pinout labels.
# (SCL, SDA)
PAIRS = [
    (21, 20),
    (29, 28),
    (27, 26),
    (17, 16),
    (11, 10),
    (7, 6),
    (3, 2),
]


def test_pair(scl_pin, sda_pin):
    i2c = SoftI2C(scl=Pin(scl_pin), sda=Pin(sda_pin), freq=FREQ)
    addrs = i2c.scan()
    found = [a for a in addrs if a in ADDRS]

    print("SCL=GPIO{} SDA=GPIO{} ->".format(scl_pin, sda_pin), [hex(a) for a in addrs])
    if not found:
        return False

    addr = found[0]
    # Raw write tests to confirm this is truly writable OLED-like target
    payloads = [b"\x00", b"\x80", b"\x00\xAE", b"\x80\xAE", b"\x40\x00"]
    for payload in payloads:
        try:
            i2c.writeto(addr, payload)
        except Exception as exc:
            print("  write fail @", hex(addr), "payload", payload, exc)
            return False

    print("  PASS @", hex(addr), "with writable control/data bytes")
    return True


print("Finding a valid OLED I2C pair...")
passed = False
for scl, sda in PAIRS:
    try:
        ok = test_pair(scl, sda)
        if ok:
            print("\nWORKING PAIR FOUND: SCL=GPIO{}, SDA=GPIO{}".format(scl, sda))
            passed = True
            break
    except Exception as exc:
        print("SCL=GPIO{} SDA=GPIO{} -> error".format(scl, sda), exc)
    utime.sleep_ms(50)

if not passed:
    print("\nNo writable OLED pair found from tested set.")
    print("Check OLED header order, solder joints, and board jumpers/pads.")
