import utime

AUTO_START_KEYPAD_TEST = True
STARTUP_DELAY_MS = 500

utime.sleep_ms(STARTUP_DELAY_MS)

if AUTO_START_KEYPAD_TEST:
    import keypad_test
