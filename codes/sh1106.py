from micropython import const
import framebuf
import utime

SET_CONTRAST = const(0x81)
SET_NORM_INV = const(0xA6)
SET_DISP = const(0xAE)
SET_SCAN_DIR = const(0xC0)
SET_SEG_REMAP = const(0xA0)
LOW_COL_ADDR = const(0x00)
HIGH_COL_ADDR = const(0x10)
SET_PAGE_ADDR = const(0xB0)


class SH1106(framebuf.FrameBuffer):
    def __init__(self, width, height, external_vcc):
        self.width = width
        self.height = height
        self.external_vcc = external_vcc
        self.pages = self.height // 8
        self.buffer = bytearray(self.pages * self.width)
        super().__init__(self.buffer, self.width, self.height, framebuf.MONO_VLSB)
        self.init_display()

    def init_display(self):
        for cmd in (
            SET_DISP | 0x00,
            0x02,
            0x10,
            0x40,
            SET_CONTRAST,
            0xFF,
            SET_SEG_REMAP | 0x01,
            SET_NORM_INV | 0x00,
            SET_SCAN_DIR | 0x08,
            SET_DISP | 0x01,
        ):
            self.write_cmd(cmd)
        self.fill(0)
        self.show()

    def poweroff(self):
        self.write_cmd(SET_DISP | 0x00)

    def poweron(self):
        self.write_cmd(SET_DISP | 0x01)

    def contrast(self, contrast):
        self.write_cmd(SET_CONTRAST)
        self.write_cmd(contrast)

    def invert(self, invert):
        self.write_cmd(SET_NORM_INV | (invert & 1))

    def show(self):
        for page in range(self.height // 8):
            self.write_cmd(SET_PAGE_ADDR | page)
            self.write_cmd(LOW_COL_ADDR | 2)
            self.write_cmd(HIGH_COL_ADDR | 0)
            start = self.width * page
            end = start + self.width
            self.write_data(self.buffer[start:end])

    def write_cmd(self, cmd):
        raise NotImplementedError

    def write_data(self, buf):
        raise NotImplementedError


class SH1106_I2C(SH1106):
    def __init__(self, width, height, i2c, res=None, addr=0x3C, external_vcc=False):
        self.i2c = i2c
        self.addr = addr
        self.res = res
        self.temp = bytearray(2)
        if res is not None:
            res.init(res.OUT, value=1)
            utime.sleep_ms(1)
            res.value(0)
            utime.sleep_ms(20)
            res.value(1)
            utime.sleep_ms(20)
        utime.sleep_ms(120)
        super().__init__(width, height, external_vcc)

    def write_cmd(self, cmd):
        self.temp[1] = cmd
        last_exc = None

        for ctrl in (0x80, 0x00):
            self.temp[0] = ctrl
            for _ in range(3):
                try:
                    self.i2c.writeto(self.addr, self.temp)
                    return
                except OSError as exc:
                    last_exc = exc
                    utime.sleep_ms(2)

        raise last_exc

    def write_data(self, buf):
        self.write_list[1] = buf
        self.i2c.writevto(self.addr, self.write_list)

    def init_display(self):
        self.write_list = [b"\x40", None]
        utime.sleep_ms(40)
        super().init_display()
