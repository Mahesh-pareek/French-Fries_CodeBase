from machine import Pin, I2C
from pin_config import I2C_ID, I2C_SCL_PIN, I2C_SDA_PIN, I2C_FREQ

i2c = I2C(I2C_ID, scl=Pin(I2C_SCL_PIN), sda=Pin(I2C_SDA_PIN), freq=I2C_FREQ)
addrs = i2c.scan()

if not addrs:
    print("No I2C devices detected")
else:
    print("Detected I2C devices:")
    for addr in addrs:
        print(hex(addr))
