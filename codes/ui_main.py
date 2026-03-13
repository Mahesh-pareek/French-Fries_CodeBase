import struct
from machine import I2C, Pin, SPI
import utime

from sh1106 import SH1106_I2C

# ---------- CONFIGURATION ----------
# Shrike-Lite default mapping. Change these if your wiring is different.
SCREEN_WIDTH = 128
SCREEN_HEIGHT = 64

I2C_ID = 1
I2C_SCL_PIN = 19
I2C_SDA_PIN = 18
I2C_FREQ = 400000
OLED_ADDR = 0x3C

KEYPAD_ROW_PINS = [5, 6, 7, 8]
KEYPAD_COL_PINS = [9, 10, 11, 20]

ENC_CLK_PIN = 21
ENC_DT_PIN = 22
ENC_SW_PIN = 23

SPI_SCK_PIN = 2
SPI_CS_PIN = 1
SPI_MOSI_PIN = 3
SPI_MISO_PIN = 0
SPI_BAUDRATE = 1_000_000
DDS_REF_CLOCK_HZ = 50_000_000
AUTO_FLASH_FPGA = True
BITSTREAM_FILE = "shoan.bin"
FPGA_RESET_PIN = 14
FREQ_SEND_MODE = "hz_to_word"  # "raw_word" or "hz_to_word"


def round_to_lc(val):
    lc = 0.016
    steps = round(val / lc)
    rounded_val = steps * lc
    return round(rounded_val, 3)


class Keypad:
    def __init__(self, row_pins, col_pins):
        self.row_pins = [Pin(p, Pin.OUT, value=1) for p in row_pins]
        self.col_pins = [Pin(p, Pin.IN, Pin.PULL_UP) for p in col_pins]
        self.keys = [
            ["1", "2", "3", "A"],
            ["4", "5", "6", "B"],
            ["7", "8", "9", "C"],
            ["*", "0", "#", "D"],
        ]

    def get_key(self):
        key = None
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
        return key


def format_frequency(freq_hz):
    if freq_hz >= 1000000:
        return "{:.3f} MHz".format(freq_hz / 1000000)
    if freq_hz >= 1000:
        return "{:.3f} kHz".format(freq_hz / 1000)
    return "{:.3f} Hz".format(freq_hz)


def frequency_hz_to_word(freq_hz):
    freq_hz = max(0.0, float(freq_hz))
    freq_word = int((freq_hz * (1 << 32)) / DDS_REF_CLOCK_HZ)
    return max(0, min(0xFFFFFFFF, freq_word))


def wave_index_to_spi_value(index):
    if index == 0:  # SINE
        return 0
    if index == 1:  # SQUARE
        return 2
    return 1  # TRIANGLE


spi_cs = Pin(SPI_CS_PIN, Pin.OUT, value=1)
spi = SPI(
    0,
    baudrate=SPI_BAUDRATE,
    polarity=0,
    phase=0,
    bits=8,
    firstbit=SPI.MSB,
    sck=Pin(SPI_SCK_PIN),
    mosi=Pin(SPI_MOSI_PIN),
    miso=Pin(SPI_MISO_PIN),
)


def spi_write_command(command, value):
    tx_data = struct.pack(">BI", command & 0xFF, value & 0xFFFFFFFF)
    rx_data = bytearray(5)
    try:
        spi_cs.value(0)
        spi.write_readinto(tx_data, rx_data)
    finally:
        spi_cs.value(1)
    return rx_data


def initialize_fpga():
    if AUTO_FLASH_FPGA:
        try:
            import shrike

            print("FPGA: flashing", BITSTREAM_FILE)
            shrike.reset()
            shrike.flash(BITSTREAM_FILE)
            print("FPGA: flash done")
        except Exception as e:
            print("FPGA flash/reset failed:", e)

    try:
        reset_pin = Pin(FPGA_RESET_PIN, Pin.OUT, value=1)
        reset_pin.value(0)
        utime.sleep_ms(300)
        reset_pin.value(1)
        utime.sleep_ms(300)
        print("FPGA: reset pulse on GPIO", FPGA_RESET_PIN)
    except Exception as e:
        print("FPGA reset pulse failed:", e)


i2c = I2C(I2C_ID, scl=Pin(I2C_SCL_PIN), sda=Pin(I2C_SDA_PIN), freq=I2C_FREQ)
detected_addrs = i2c.scan()
oled_addr = OLED_ADDR if OLED_ADDR in detected_addrs else (0x3D if 0x3D in detected_addrs else OLED_ADDR)
oled = SH1106_I2C(SCREEN_WIDTH, SCREEN_HEIGHT, i2c, addr=oled_addr)

keypad = Keypad(KEYPAD_ROW_PINS, KEYPAD_COL_PINS)

ENC_CLK = Pin(ENC_CLK_PIN, Pin.IN, Pin.PULL_UP)
ENC_DT = Pin(ENC_DT_PIN, Pin.IN, Pin.PULL_UP)
ENC_SW = Pin(ENC_SW_PIN, Pin.IN, Pin.PULL_UP)

encoder_val = 0
last_interrupt_time = 0


def encoder_handler(pin):
    global encoder_val, last_interrupt_time
    current_time = utime.ticks_ms()
    if utime.ticks_diff(current_time, last_interrupt_time) < 40:
        return
    last_interrupt_time = current_time
    if ENC_CLK.value() == 0:
        encoder_val = 1 if ENC_DT.value() == 1 else -1


ENC_CLK.irq(trigger=Pin.IRQ_FALLING, handler=encoder_handler)

# ---------- GLOBAL STATE ----------
STATE_MAIN = 0
STATE_FREQ_INPUT = 1
STATE_FREQ_UNIT = 2
STATE_WAVE_SELECT = 3
STATE_AMP_EDIT = 4
STATE_OFFSET_EDIT = 5

ui_state = STATE_MAIN
update_display = True

frequency = 1000.0
amplitude = 2.50
offset = 0.50
wave_index = 0
waves = ["SINE", "SQUARE", "TRI"]
input_buffer = ""
last_btn_state = 1


def apply_frequency_setting():
    if FREQ_SEND_MODE == "hz_to_word":
        freq_word = frequency_hz_to_word(frequency)
    else:
        freq_word = int(max(0, round(frequency)))
    rx = spi_write_command(0x01, freq_word)
    print("SPI frequency:", frequency, "mode", FREQ_SEND_MODE, "tx", freq_word, "echo", rx.hex())


def apply_waveform_setting():
    wave_val = wave_index_to_spi_value(wave_index)
    rx = spi_write_command(0x02, wave_val)
    print("SPI waveform:", waves[wave_index], "->", wave_val, "echo", rx.hex())


def draw_screen():
    oled.fill(0)

    if ui_state == STATE_MAIN:
        oled.text("A:Freq  B:Wave", 0, 0)
        oled.text("C:Amp   D:Offs", 0, 10)
        oled.hline(0, 20, 128, 1)

        oled.text("F: " + format_frequency(frequency), 0, 25)
        oled.text("W: " + waves[wave_index], 0, 35)
        oled.text("A: {:.2f} Vpp".format(amplitude), 0, 45)
        oled.text("O: {:.2f} V".format(offset), 0, 55)

    elif ui_state == STATE_FREQ_INPUT:
        oled.text("EDIT FREQUENCY", 0, 0)
        oled.text(input_buffer + "_", 0, 25)
        oled.text("D:NEXT  #:BACK", 0, 50)

    elif ui_state == STATE_FREQ_UNIT:
        oled.text("SELECT UNIT", 0, 0)
        oled.text(input_buffer + "...", 0, 16)
        oled.text("1: Hz", 0, 32)
        oled.text("2: kHz", 0, 40)
        oled.text("3: MHz", 0, 48)

    elif ui_state == STATE_WAVE_SELECT:
        oled.text("SELECT WAVE", 0, 0)
        oled.text("1: SINE", 0, 25)
        oled.text("2: SQUARE", 0, 35)
        oled.text("3: TRIANGLE", 0, 45)
        arrow_y = 25 + (wave_index * 10)
        oled.text("<--", 90, arrow_y)

    elif ui_state == STATE_AMP_EDIT or ui_state == STATE_OFFSET_EDIT:
        title = "EDIT AMPLITUDE" if ui_state == STATE_AMP_EDIT else "EDIT OFFSET"
        val = amplitude if ui_state == STATE_AMP_EDIT else offset
        oled.text(title, 0, 0)
        oled.text("{:.2f} V".format(val), 10, 25)
        oled.text("Rot:Adj  D:OK", 0, 55)

    oled.show()


def handle_encoder_logic():
    global encoder_val, amplitude, offset, ui_state, update_display, last_btn_state

    if encoder_val != 0:
        if ui_state == STATE_AMP_EDIT:
            amplitude += encoder_val * 0.1
            amplitude = max(0.0, min(10.0, amplitude))
            update_display = True
        elif ui_state == STATE_OFFSET_EDIT:
            offset += encoder_val * 0.1
            offset = max(-5.0, min(5.0, offset))
            update_display = True
        encoder_val = 0

    current_btn_state = ENC_SW.value()
    if last_btn_state == 1 and current_btn_state == 0:
        if ui_state in [STATE_AMP_EDIT, STATE_OFFSET_EDIT]:
            ui_state = STATE_MAIN
            update_display = True
            utime.sleep_ms(200)
    last_btn_state = current_btn_state


def handle_keypad_logic(key):
    global ui_state, frequency, wave_index, input_buffer, update_display
    update_display = True

    if ui_state == STATE_MAIN:
        if key == "A":
            ui_state = STATE_FREQ_INPUT
        elif key == "B":
            ui_state = STATE_WAVE_SELECT
        elif key == "C":
            ui_state = STATE_AMP_EDIT
        elif key == "D":
            ui_state = STATE_OFFSET_EDIT

    elif ui_state == STATE_FREQ_INPUT:
        if "0" <= key <= "9":
            if len(input_buffer) < 10:
                input_buffer += key
        elif key == "*":
            if "." not in input_buffer:
                input_buffer += "."
        elif key == "#":
            input_buffer = input_buffer[:-1]
        elif key == "D":
            if len(input_buffer) > 0 and input_buffer != ".":
                ui_state = STATE_FREQ_UNIT

    elif ui_state == STATE_FREQ_UNIT:
        try:
            base_val = float(input_buffer)
            mult = 1
            if key == "1":
                mult = 1
            elif key == "2":
                mult = 1000
            elif key == "3":
                mult = 1000000
            else:
                return

            frequency = round_to_lc(base_val * mult)
            try:
                apply_frequency_setting()
            except Exception as e:
                print("SPI frequency update failed:", e)
            input_buffer = ""
            ui_state = STATE_MAIN
        except Exception:
            input_buffer = ""
            ui_state = STATE_MAIN

    elif ui_state == STATE_WAVE_SELECT:
        if key in ["1", "2", "3"]:
            wave_index = int(key) - 1
            try:
                apply_waveform_setting()
            except Exception as e:
                print("SPI waveform update failed:", e)
            ui_state = STATE_MAIN

    elif ui_state in [STATE_AMP_EDIT, STATE_OFFSET_EDIT]:
        if key == "D":
            ui_state = STATE_MAIN


print("System Started")
print("I2C scan:", [hex(a) for a in detected_addrs], "using", hex(oled_addr))
initialize_fpga()
try:
    apply_waveform_setting()
    apply_frequency_setting()
except Exception as e:
    print("SPI initial sync failed:", e)
draw_screen()

while True:
    handle_encoder_logic()
    key = keypad.get_key()
    if key:
        handle_keypad_logic(key)
    if update_display:
        draw_screen()
        update_display = False
    utime.sleep_ms(10)
