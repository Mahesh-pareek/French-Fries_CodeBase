import struct
from machine import I2C, Pin, SPI, PWM, UART
import utime
import shrike
import framebuf

from sh1106 import SH1106_I2C

# French Fries OLED splash logo - 128x64 MONO_HLSB
LOGO = bytearray(
    b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x00\x0c\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x09\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x00\x09\x80\x3c\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x08\xb0\x24\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x00\x18\xbd\xe4\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x03\x70\xaf\xe4\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x03\xd0\xc4\x64\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x09\x90\xc4\x27\x80\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x09\x90\xc4\x26\xc0\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x09\x90\xc4\x24\x60\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x09\x90\xc4\x24\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x09\x90\xc4\x24\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x09\x98\x44\x24\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x08\x9f\x44\x3e\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x08\x99\xcc\x22\x60\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x08\x98\x8f\x22\x78\x00\x07\xe7\xe3\xf1\xc6\x1f\x30\xc0\x00'
    b'\x00\x08\x90\x8c\xf2\x94\x00\x06\x06\x33\x01\xc6\x31\x30\xc0\x00\x00\x30\x90\x88\xd2\x94\x00\x06\x06\x33\x01\xe6\x60\x30\xc0\x00'
    b'\x00\x50\x90\xf8\x52\x74\x00\x06\x06\x33\x01\xa6\x60\x30\xc0\x00\x00\x48\x90\xd0\x52\x64\x00\x07\xe7\xe3\xf1\xb6\x60\x3f\xc0\x00'
    b'\x00\x4c\x90\x90\x52\x64\x00\x06\x06\x63\x01\x96\x60\x30\xc0\x00\x00\x40\x90\x98\x52\x44\x00\x06\x06\x33\x01\x9e\x60\x30\xc0\x00'
    b'\x00\x43\x90\x88\x52\x84\x00\x06\x06\x33\x01\x8e\x31\x30\xc0\x00\x00\x41\x90\x88\x53\x84\x00\x06\x06\x1b\xf1\x8e\x1f\x30\xc0\x00'
    b'\x00\x40\x90\x88\x56\x0c\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x40\xd0\x88\x5c\x08\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x40\x70\x88\xd8\x08\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x40\x30\x89\xf0\x08\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x40\x18\x88\xe0\x08\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x40\x19\x89\x80\x08\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x40\x03\x8f\x00\x08\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x40\x00\xfc\x00\x08\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x40\x00\x00\x00\x18\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x40\x00\x00\x00\x10\x00\x07\xe7\xe3\x1f\x8f\x80\x00\x00\x00'
    b'\x00\x40\x00\x00\x00\x10\x00\x06\x06\x33\x18\x18\x80\x00\x00\x00\x00\x40\x00\x00\x00\x10\x00\x06\x06\x33\x18\x18\x00\x00\x00\x00'
    b'\x00\x40\x00\x00\x00\x10\x00\x06\x06\x33\x18\x1e\x00\x00\x00\x00\x00\x40\x00\x00\x00\x10\x00\x07\xe7\xe3\x1f\x8f\x80\x00\x00\x00'
    b'\x00\x40\x7c\x0f\xc0\x10\x00\x06\x06\x63\x18\x01\xc0\x00\x00\x00\x00\x20\x40\x08\x00\x10\x00\x06\x06\x33\x18\x00\xc0\x00\x00\x00'
    b'\x00\x20\x40\x08\x00\x10\x00\x06\x06\x33\x18\x10\xc0\x00\x00\x00\x00\x20\x78\x0f\x00\x10\x00\x06\x06\x1b\x1f\x9f\x80\x00\x00\x00'
    b'\x00\x20\x40\x08\x00\x10\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x20\x40\x08\x00\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x20\x40\x08\x00\x60\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x20\x40\x08\x00\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x20\x00\x00\x00\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x10\x00\x00\x00\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x10\x00\x00\x00\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x10\x00\x00\x00\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x10\x00\x00\x00\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x10\x00\x00\x00\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x10\x00\x00\x00\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x18\x00\x00\x00\x20\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x1f\xff\xe0\x00\x60\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x3f\xff\xe0\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
)


# ---------- CONFIGURATION ----------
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

SPI_SCK_PIN = 2
SPI_CS_PIN = 1
SPI_MOSI_PIN = 3
SPI_MISO_PIN = 0
SPI_BAUDRATE = 1_000_000
DDS_REF_CLOCK_HZ = 50_000_000
AUTO_FLASH_FPGA = True
BITSTREAM_FILE = "FPGA_bitstream_MCU.bin"
FPGA_RESET_PIN = 14
FREQ_SEND_MODE = "hz_to_word"

DIGIPOT_SCK_PIN = 26
DIGIPOT_MOSI_PIN = 27
DIGIPOT_CS_PIN = 29
OFFSET_PWM_PIN = 24
RELAY_BYPASS_PIN = 25
RELAY_BYPASS_LEVEL = 0
RELAY_AMP_LEVEL = 1
AMP_BYPASS_THRESHOLD = 2.5
DIGIPOT_DIRECT_INPUT_VOLTAGE = 3.3
IMPULSE_DUTY_PERCENT = 1

# ===== UART TO ESP32 =====
UART_TX_PIN = 16
UART_RX_PIN = 17
uart = UART(0, baudrate=115200, tx=Pin(UART_TX_PIN), rx=Pin(UART_RX_PIN))

try:
    shrike.reset()
    shrike.flash(BITSTREAM_FILE)
except Exception as e:
    print("Error during flashing/reset:", e)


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
    if freq_hz >= 1000:
        return "{:.1f}kHz".format(freq_hz / 1000)
    return "{:.1f}Hz".format(freq_hz)


def frequency_hz_to_word(freq_hz):
    freq_hz = max(0.0, float(freq_hz))
    freq_word = int((freq_hz * (1 << 32)) / DDS_REF_CLOCK_HZ)
    return max(0, min(0xFFFFFFFF, freq_word))


def wave_index_to_spi_value(index):
    if index == 0:
        return 0   # SINE
    if index == 1:
        return 2   # SQUARE
    if index == 2:
        return 1   # TRIANGLE
    if index == 4:
        return 2   # IMPULSE (square engine, fixed 1% duty)
    return 3       # RAMP


spi_cs = Pin(SPI_CS_PIN, Pin.OUT, value=1)
spi = SPI(0, baudrate=SPI_BAUDRATE, polarity=0, phase=0, bits=8, firstbit=SPI.MSB,
          sck=Pin(SPI_SCK_PIN), mosi=Pin(SPI_MOSI_PIN), miso=Pin(SPI_MISO_PIN))

digipot_spi = SPI(1, baudrate=1000000, polarity=0, phase=0,
                  sck=Pin(DIGIPOT_SCK_PIN), mosi=Pin(DIGIPOT_MOSI_PIN))
digipot_cs = Pin(DIGIPOT_CS_PIN, Pin.OUT)
digipot_cs.value(1)


def set_resistance(step):
    step = max(0, min(step, 256))
    msb = 0x00 | (step >> 8)
    lsb = step & 0xFF
    digipot_cs.value(0)
    digipot_spi.write(bytearray([msb, lsb]))
    digipot_cs.value(1)


offset_pwm = PWM(Pin(OFFSET_PWM_PIN))
offset_pwm.freq(50000)


def set_offset_pwm(offset_val):
    corrected_offset = inverse_linear_fit(offset_val-0.3, OFFSET_FIT_SLOPE, OFFSET_FIT_INTERCEPT)
    duty_percent = (corrected_offset - 5.16576) / -0.202237
    if duty_percent < 0:
        duty_percent = 0.0
    elif duty_percent > 100:
        duty_percent = 100.0
    duty_value = int((duty_percent / 100) * 65535)
    offset_pwm.duty_u16(duty_value)
    print(f"Offset PWM set: duty_percent={duty_percent:.2f}%, duty_u16={duty_value}, corrected_offset={corrected_offset}")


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
STATE_DUTY_EDIT = 6

ui_state = STATE_MAIN
update_display = True

frequency = 1000.0
amplitude = 5.0
offset = 0.0
duty_cycle = 50
wave_index = 0
waves = ["SINE", "SQUARE", "TRI", "RAMP"]
waves = ["SINE", "SQUARE", "TRI", "RAMP", "IMPULSE"]
input_buffer = ""

# WiFi is always on — PIN display managed by ESP32 commands
auth_pin = "----"

# Amplitude bounds
AMP_MIN = 0.0
AMP_MAX = 20.0

# High-range observation: actual output is approximately 2x corrected_amplitude.
HIGH_AMP_CORRECTION_SCALE = 0.5

# Empirical output compensation (target amplitude -> required drive amplitude).
LOW_RANGE_OVERSHOOT_MIN = 2.6
LOW_RANGE_OVERSHOOT_MAX = 4.9
LOW_RANGE_OVERSHOOT_CORRECTION = 0.3

MID_RANGE_BOOST_MIN = 7.0
MID_RANGE_BOOST_MAX = 9.0
MID_RANGE_BOOST_CORRECTION = 0.4

MATCH_RANGE_MIN = 11.0
MATCH_RANGE_MAX = 12.0

# Measured high-range response: drive amplitude -> observed output.
HIGH_RANGE_RESPONSE_POINTS = [
    (13.4, 14.0),
    (14.3, 15.5),
    (14.7, 16.5),
    (15.0, 17.1),
    (15.5, 18.2),
    (16.0, 18.2),
]
HIGH_RANGE_RESPONSE_MAX_OUTPUT = 18.2
HIGH_RANGE_RESPONSE_MAX_DRIVE = 16.0

# Empirical amplitude calibration points: command -> observed Vpp.
AMP_CAL_POINTS = [
    (2.6, 8.0),
    (3.0, 8.9),
    (4.0, 9.5),
    (5.0, 10.1),
    (6.0, 18.4),
    (7.0, 18.4),
    (8.0, 13.6),
    (9.0, 9.8),
    (10.0, 7.1),
]
AMP_CAL_MIN_OUTPUT = min(value for _, value in AMP_CAL_POINTS)
AMP_CAL_MAX_OUTPUT = max(value for _, value in AMP_CAL_POINTS)
AMP_FIT_SLOPE = -4.23217503217503
AMP_FIT_INTERCEPT = 16.2304761904762

# Low-range bypass calibration: command entered (<2.5) -> observed output.
LOW_AMP_BYPASS_CAL_POINTS = [
    (0.1, 1.1),
    (0.3, 2.6),
    (0.5, 3.6),
    (0.7, 4.6),
    (1.0, 6.16),
    (1.3, 7.7),
    (1.5, 8.8),
    (1.7, 10.0),
]

# Measured MCP4131 bridge response: SPI code -> resistance in ohms.
MCP_PLATEAU_POINTS = [
    (248, 159.4),
    (204, 165.0),
    (238, 160.7),
    (220, 170.2),
    (176, 165.5),
    (202, 159.6),
    (186, 164.4),
    (161, 165.0),
    (140, 165.2),
    (151, 162.4),
    (130, 164.4),
    (127, 240.0),
]

MCP_RESISTANCE_BRANCH = [
    (127, 240.0),
    (125, 387.5),
    (122, 609.0),
    (120, 755.0),
    (117, 979.0),
    (112, 1349.0),
    (104, 1950.0),
    (89, 3060.0),
    (79, 3790.0),
    (69, 4490.0),
    (58, 5270.0),
    (48, 6000.0),
    (40, 6580.0),
    (30, 7270.0),
    (20, 7990.0),
    (10, 8690.0),
    (2, 9240.0),
    (0, 9400.0),
]
OFFSET_FIT_SLOPE = 0.898715170278638
OFFSET_FIT_INTERCEPT = 0.739628482972136


def inverse_linear_fit(desired_value, slope, intercept):
    if slope == 0:
        return desired_value
    return (desired_value - intercept) / slope


def piecewise_inverse(points, target_value, prefer_low=True):
    candidates = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if y0 == y1:
            if abs(target_value - y0) < 1e-9:
                candidates.append(x0)
            continue
        low = min(y0, y1)
        high = max(y0, y1)
        if low <= target_value <= high:
            fraction = (target_value - y0) / (y1 - y0)
            candidates.append(x0 + fraction * (x1 - x0))

    if candidates:
        return min(candidates) if prefer_low else max(candidates)

    if target_value <= min(y for _, y in points):
        x0, y0 = points[0]
        x1, y1 = points[1]
    else:
        x0, y0 = points[-2]
        x1, y1 = points[-1]

    if y1 == y0:
        return x0
    fraction = (target_value - y0) / (y1 - y0)
    return x0 + fraction * (x1 - x0)


def command_for_target_amplitude(target_amplitude):
    if target_amplitude < AMP_CAL_MIN_OUTPUT or target_amplitude > AMP_CAL_MAX_OUTPUT:
        return inverse_linear_fit(target_amplitude, AMP_FIT_SLOPE, AMP_FIT_INTERCEPT)
    return piecewise_inverse(AMP_CAL_POINTS, target_amplitude, prefer_low=True)


def bypass_command_for_target_amplitude(target_amplitude):
    command = piecewise_inverse(LOW_AMP_BYPASS_CAL_POINTS, target_amplitude, prefer_low=True)
    return max(0.0, min(AMP_BYPASS_THRESHOLD, command))


def drive_amplitude_for_target(target_amplitude):
    target_amplitude = max(AMP_MIN, min(AMP_MAX, float(target_amplitude)))

    if LOW_RANGE_OVERSHOOT_MIN <= target_amplitude <= LOW_RANGE_OVERSHOOT_MAX:
        return target_amplitude - LOW_RANGE_OVERSHOOT_CORRECTION

    if MID_RANGE_BOOST_MIN <= target_amplitude <= MID_RANGE_BOOST_MAX:
        return target_amplitude + MID_RANGE_BOOST_CORRECTION

    if MATCH_RANGE_MIN <= target_amplitude <= MATCH_RANGE_MAX:
        return target_amplitude

    if target_amplitude >= 13.0:
        if target_amplitude >= HIGH_RANGE_RESPONSE_MAX_OUTPUT:
            return HIGH_RANGE_RESPONSE_MAX_DRIVE
        drive = piecewise_inverse(HIGH_RANGE_RESPONSE_POINTS, target_amplitude, prefer_low=True)
        return max(13.0, min(HIGH_RANGE_RESPONSE_MAX_DRIVE, drive))

    return target_amplitude


def code_for_resistance(target_resistance):
    target_resistance = max(0.0, min(9400.0, float(target_resistance)))

    if target_resistance <= 240.0:
        code, _ = min(MCP_PLATEAU_POINTS, key=lambda item: abs(item[1] - target_resistance))
        return int(code)

    return int(round(piecewise_inverse(MCP_RESISTANCE_BRANCH, target_resistance, prefer_low=True)))


def resistance_for_bypass_amplitude(target_amplitude):
    target_amplitude = max(0.0, min(AMP_BYPASS_THRESHOLD, float(target_amplitude)))
    high_resistance = 9400.0
    low_resistance = 240.0
    return high_resistance - (target_amplitude / AMP_BYPASS_THRESHOLD) * (high_resistance - low_resistance)


relay_bypass = Pin(RELAY_BYPASS_PIN, Pin.OUT, value=RELAY_AMP_LEVEL)


def set_output_path(use_bypass):
    relay_bypass.value(RELAY_BYPASS_LEVEL if use_bypass else RELAY_AMP_LEVEL)


def direct_digipot_step_from_amplitude(target_amplitude):
    target_resistance = resistance_for_bypass_amplitude(target_amplitude)
    return code_for_resistance(target_resistance)


def apply_frequency_setting():
    if FREQ_SEND_MODE == "hz_to_word":
        freq_word = frequency_hz_to_word(frequency)
    else:
        freq_word = int(max(0, round(frequency)))
    rx = spi_write_command(0x01, freq_word)
    print("SPI frequency:", frequency, "tx", freq_word, "echo", rx.hex())


def apply_waveform_setting():
    wave_val = wave_index_to_spi_value(wave_index)
    rx = spi_write_command(0x02, wave_val)
    print("SPI waveform:", waves[wave_index], "->", wave_val, "echo", rx.hex())

    if wave_index == 4:
        impulse_duty_word = round(IMPULSE_DUTY_PERCENT * 255 / 100)
        rx_duty = spi_write_command(0x03, impulse_duty_word)
        print("SPI impulse duty:", IMPULSE_DUTY_PERCENT, "% ->", impulse_duty_word, "echo", rx_duty.hex())


def apply_duty_setting():
    duty_word = round(duty_cycle * 255 / 100)
    rx = spi_write_command(0x03, duty_word)
    print("SPI duty:", duty_cycle, "% ->", duty_word, "echo", rx.hex())


def apply_amplitude_from_value():
    if amplitude < AMP_BYPASS_THRESHOLD:
        set_output_path(True)
        bypass_command = bypass_command_for_target_amplitude(amplitude)
        x = direct_digipot_step_from_amplitude(bypass_command)
        set_resistance(x)
        print(f'UART amp bypass set to {x}, {amplitude=}, bypass_command={bypass_command}')
        return

    set_output_path(False)
    drive_amplitude = drive_amplitude_for_target(amplitude)
    corrected_amplitude = drive_amplitude * HIGH_AMP_CORRECTION_SCALE
    corrected_amplitude = max(AMP_MIN, min(AMP_MAX, corrected_amplitude))
    vpp = 2 * corrected_amplitude
    desired_resistance = 9500 - (vpp * 12210 / 2.7 / 7.5)
    x = code_for_resistance(desired_resistance)
    set_resistance(x)
    print(f'UART amp set to {x}, {amplitude=}, drive_amplitude={drive_amplitude}, corrected_amplitude={corrected_amplitude}, desired_resistance={desired_resistance}')


def draw_screen():
    oled.fill(0)

    if ui_state == STATE_MAIN:
        oled.text("Controls", 0, 0)
        oled.hline(0, 9, 128, 1)

        oled.text("F:" + format_frequency(frequency), 0, 13)
        if wave_index == 1:
            oled.text("W:{} {}%".format(waves[wave_index], duty_cycle), 0, 22)
        elif wave_index == 4:
            oled.text("W:{} {}%".format(waves[wave_index], IMPULSE_DUTY_PERCENT), 0, 22)
        else:
            oled.text("W:" + waves[wave_index], 0, 22)
        oled.text("Vpp:{:.1f}V".format(amplitude), 0, 31)
        oled.text("O:{:.1f}V".format(offset), 70, 31)

        oled.hline(0, 41, 128, 1)

        if auth_pin != "----":
            oled.text("PIN:" + auth_pin, 0, 45)
            oled.text("A:F  B:W", 64, 45)
            oled.text("C:V  D:O", 64, 55)
        else:
            oled.text("A:FREQ  B:WAVE", 0, 45)
            oled.text("C:VPP   D:OFF", 0, 55)

    elif ui_state == STATE_FREQ_INPUT:
        oled.text("EDIT FREQUENCY", 0, 0)
        oled.text(input_buffer + "_", 0, 25)
        oled.text("D:NEXT  #:BACK", 0, 50)

    elif ui_state == STATE_FREQ_UNIT:
        oled.text("SELECT UNIT", 0, 0)
        oled.text(input_buffer + "...", 0, 16)
        oled.text("1: Hz", 0, 32)
        oled.text("2: kHz", 0, 40)

    elif ui_state == STATE_WAVE_SELECT:
        oled.text("SELECT WAVE", 0, 0)
        oled.text("1: SINE", 0, 14)
        oled.text("2: SQUARE", 0, 24)
        oled.text("3: TRIANGLE", 0, 34)
        oled.text("4: RAMP", 0, 44)
        oled.text("5: IMPULSE", 0, 54)
        arrow_y = 14 + (wave_index * 10)
        oled.text("<--", 90, arrow_y)

    elif ui_state == STATE_AMP_EDIT or ui_state == STATE_OFFSET_EDIT:
        title = "EDIT Vpp" if ui_state == STATE_AMP_EDIT else "EDIT OFFSET"
        val = amplitude if ui_state == STATE_AMP_EDIT else offset
        oled.text(title, 0, 0)
        oled.text("{:.1f} V".format(val), 10, 25)
        oled.text("Rot:Adj  D:OK", 0, 55)

    elif ui_state == STATE_DUTY_EDIT:
        oled.text("EDIT DUTY CYCLE", 0, 0)
        oled.text("{}%".format(duty_cycle), 10, 25)
        oled.text("Rot:Adj  D:OK", 0, 55)

    oled.show()


def handle_encoder_logic():
    global encoder_val, amplitude, offset, duty_cycle, ui_state, update_display

    if encoder_val != 0:
        if ui_state == STATE_AMP_EDIT:
            amplitude += encoder_val * 0.1
            amplitude = max(AMP_MIN, min(AMP_MAX, amplitude))
            apply_amplitude_from_value()
            update_display = True

        elif ui_state == STATE_OFFSET_EDIT:
            offset += encoder_val * 0.1
            offset = max(-5.0, min(5.0, offset))
            set_offset_pwm(offset)
            update_display = True

        elif ui_state == STATE_DUTY_EDIT:
            duty_cycle += encoder_val
            duty_cycle = max(1, min(99, duty_cycle))
            apply_duty_setting()
            update_display = True

        encoder_val = 0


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
        if key in ["1", "2", "3", "4", "5"]:
            wave_index = int(key) - 1
            try:
                apply_waveform_setting()
                if wave_index == 1:
                    apply_duty_setting()
            except Exception as e:
                print("SPI waveform update failed:", e)
            if key == "2":
                ui_state = STATE_DUTY_EDIT
            else:
                ui_state = STATE_MAIN

    elif ui_state in [STATE_AMP_EDIT, STATE_OFFSET_EDIT, STATE_DUTY_EDIT]:
        if key == "D":
            ui_state = STATE_MAIN


# ===== UART HANDLER =====
def process_uart_command(cmd):
    global frequency, amplitude, offset, wave_index, duty_cycle
    global auth_pin, ui_state, update_display

    cmd = cmd.strip()
    if not cmd:
        return

    try:
        if cmd.startswith("PIN:"):
            auth_pin = cmd[4:][:4]
            update_display = True
            uart.write("OK\n")
            return

        if cmd == "VALUES":
            response = (
                '{"freq":%.2f,"amp":%.2f,"offset":%.2f,"wave":%d,"duty":%d}\n'
                % (frequency, amplitude, offset, wave_index, duty_cycle)
            )
            uart.write(response)
            return

        if cmd.startswith("FREQ:"):
            frequency = round_to_lc(float(cmd[5:]))
            apply_frequency_setting()
            update_display = True
            uart.write("OK\n")

        elif cmd.startswith("AMP:"):
            amplitude = max(AMP_MIN, min(AMP_MAX, float(cmd[4:])))
            apply_amplitude_from_value()
            update_display = True
            uart.write("OK\n")

        elif cmd.startswith("OFF:"):
            offset = max(-5.0, min(5.0, float(cmd[4:])))
            set_offset_pwm(offset)
            update_display = True
            uart.write("OK\n")

        elif cmd.startswith("WAVE:"):
            wi = int(cmd[5:])
            if 0 <= wi <= 4:
                wave_index = wi
                apply_waveform_setting()
                if wave_index == 1:
                    apply_duty_setting()
                update_display = True
                uart.write("OK\n")
            else:
                uart.write("ERR\n")

        elif cmd.startswith("DUTY:"):
            duty_cycle = max(1, min(99, int(float(cmd[5:]))))
            apply_duty_setting()
            update_display = True
            uart.write("OK\n")

        else:
            uart.write("ERR\n")

    except Exception as e:
        print("[RP2040] UART err:", e)
        uart.write("ERR\n")


uart_buffer = ""

def poll_uart():
    global uart_buffer
    if uart.any():
        data = uart.read()
        if data:
            for b in data:
                ch = chr(b)
                if ch == "\n":
                    if uart_buffer:
                        process_uart_command(uart_buffer)
                        uart_buffer = ""
                else:
                    uart_buffer += ch
                    if len(uart_buffer) > 100:
                        uart_buffer = ""


# ===== BOOT =====
print("System Started")
print("I2C scan:", [hex(a) for a in detected_addrs], "using", hex(oled_addr))
initialize_fpga()
try:
    apply_waveform_setting()
    apply_frequency_setting()
    set_offset_pwm(offset)
    apply_amplitude_from_value()
    apply_duty_setting()
except Exception as e:
    print("SPI initial sync failed:", e)

# Tell ESP32 to bring WiFi up immediately
uart.write("WIFI:UP\n")
print("[RP2040] Sent WIFI:UP at boot")


# Show splash logo for 2 seconds
splash = framebuf.FrameBuffer(LOGO, 128, 64, framebuf.MONO_HLSB)
oled.fill(0)
oled.blit(splash, 0, 0)
oled.show()
utime.sleep_ms(2000)

draw_screen()

# ===== MAIN LOOP =====
while True:
    handle_encoder_logic()
    key = keypad.get_key()
    if key:
        handle_keypad_logic(key)
    poll_uart()
    if update_display:
        draw_screen()
        update_display = False
    utime.sleep_ms(1)

