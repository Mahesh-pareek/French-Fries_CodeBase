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
    KEYPAD_ROW_PINS,
    KEYPAD_COL_PINS,
    ENC_CLK_PIN,
    ENC_DT_PIN,
    ENC_SW_PIN,
)

i2c = None
oled = None
active_addr = OLED_ADDR
controller = ""
last_oled_exc = None

for freq in [I2C_FREQ, 10000]:
    try:
        i2c = I2C(I2C_ID, scl=Pin(I2C_SCL_PIN), sda=Pin(I2C_SDA_PIN), freq=freq)
        oled, active_addr, controller = create_display(i2c, SCREEN_WIDTH, SCREEN_HEIGHT, OLED_ADDR)
        print("OLED:", controller, "@", hex(active_addr), "freq", freq)
        break
    except Exception as exc:
        last_oled_exc = exc
        print("OLED init failed at freq {}: {}".format(freq, exc))

if oled is None:
    raise RuntimeError("OLED initialization failed: {}".format(last_oled_exc))


def round_to_lc(val):
    lc = 0.016
    steps = round(val / lc)
    rounded_val = steps * lc
    return round(rounded_val, 3)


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
                        utime.sleep_ms(5)
                    row.value(1)
                    return key
            row.value(1)
        return None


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


def format_frequency(freq):
    if freq >= 1000000:
        return "{:.3f} MHz".format(freq / 1000000)
    if freq >= 1000:
        return "{:.3f} kHz".format(freq / 1000)
    return "{:.3f} Hz".format(freq)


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

    if not key:
        return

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
        elif key == "D" and len(input_buffer) > 0:
            ui_state = STATE_FREQ_UNIT

    elif ui_state == STATE_FREQ_UNIT:
        try:
            base_val = float(input_buffer)
            if key == "1":
                multiplier = 1
            elif key == "2":
                multiplier = 1000
            elif key == "3":
                multiplier = 1000000
            else:
                return
            frequency = round_to_lc(base_val * multiplier)
            input_buffer = ""
            ui_state = STATE_MAIN
        except Exception:
            input_buffer = ""
            ui_state = STATE_MAIN

    elif ui_state == STATE_WAVE_SELECT:
        if key in ["1", "2", "3"]:
            wave_index = int(key) - 1
            ui_state = STATE_MAIN

    elif ui_state in [STATE_AMP_EDIT, STATE_OFFSET_EDIT]:
        if key == "D":
            ui_state = STATE_MAIN


print("System Started")
draw_screen()

while True:
    handle_encoder_logic()
    pressed = keypad.get_key()
    handle_keypad_logic(pressed)
    if update_display:
        draw_screen()
        update_display = False
    utime.sleep_ms(10)
