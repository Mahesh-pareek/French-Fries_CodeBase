from machine import Pin
import utime

from pin_config import ENC_CLK_PIN, ENC_DT_PIN, ENC_SW_PIN

# Rotary encoder debug test.
# - Rotate shaft: prints CW/CCW steps and running count.
# - Press button: prints PRESS/RELEASE and press duration.
# - Heartbeat every second prints raw pin levels.

ENC_CLK = Pin(ENC_CLK_PIN, Pin.IN, Pin.PULL_UP)
ENC_DT = Pin(ENC_DT_PIN, Pin.IN, Pin.PULL_UP)
ENC_SW = Pin(ENC_SW_PIN, Pin.IN, Pin.PULL_UP)

step_count = 0
last_clk = ENC_CLK.value()
last_sw = ENC_SW.value()
last_sw_event_ms = utime.ticks_ms()
last_heartbeat_ms = utime.ticks_ms()
press_start_ms = None

print("Rotary encoder test started")
print("Pins: CLK={}, DT={}, SW={}".format(ENC_CLK_PIN, ENC_DT_PIN, ENC_SW_PIN))
print("Idle expectation with PULL_UP: CLK=1 DT=1 SW=1")
print("If SW stays 0 always, button line is shorted/stuck low.")

while True:
    now = utime.ticks_ms()

    clk = ENC_CLK.value()
    dt = ENC_DT.value()
    sw = ENC_SW.value()

    # Detect one step on CLK rising edge.
    if last_clk == 0 and clk == 1:
        if dt != clk:
            step_count += 1
            direction = "CW"
        else:
            step_count -= 1
            direction = "CCW"
        print("ROT {:>3} | steps={} | CLK={} DT={} SW={}".format(direction, step_count, clk, dt, sw))
    last_clk = clk

    # Debounced button transitions.
    if sw != last_sw and utime.ticks_diff(now, last_sw_event_ms) > 35:
        last_sw_event_ms = now
        if sw == 0:
            press_start_ms = now
            print("BTN PRESS")
        else:
            if press_start_ms is None:
                print("BTN RELEASE")
            else:
                dur = utime.ticks_diff(now, press_start_ms)
                print("BTN RELEASE ({} ms)".format(dur))
                press_start_ms = None
        last_sw = sw

    if utime.ticks_diff(now, last_heartbeat_ms) > 1000:
        last_heartbeat_ms = now
        print("RAW CLK={} DT={} SW={}".format(clk, dt, sw))

    utime.sleep_ms(1)
