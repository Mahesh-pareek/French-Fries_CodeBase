import utime

AUTO_START_MAIN = True
AUTO_START_MAIN = False
STARTUP_DELAY_MS = 800

utime.sleep_ms(STARTUP_DELAY_MS)

if AUTO_START_MAIN:
    import main
