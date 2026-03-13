# Keypad-Only Workflow (No OLED)

## Goal
Run keypad validation entirely through serial terminal output on RP2040.

## 1) Files to upload (minimum)

- `pin_config.py`
- `keypad_test.py`

Optional:
- `boot.py` (if you want auto-start behavior)
- `boot_keypad.py` (provided template that auto-runs keypad test)

## 2) Wiring used by current pin config

- R1 -> RP_JO22 (GPIO22)
- R2 -> RP_JO23 (GPIO23)
- R3 -> RP_JO24 (GPIO24)
- R4 -> RP_JO25 (GPIO25)
- C1 -> RP_JO26 (GPIO26)
- C2 -> RP_JO27 (GPIO27)
- C3 -> RP_JO28 (GPIO28)
- C4 -> RP_JO29 (GPIO29)
- VCC -> 3.3V (if keypad module has VCC)
- GND -> GND (if keypad module has GND)

## 3) Run from terminal (manual)

1. Open Thonny (or REPL serial terminal).
2. Ensure `boot.py` is disabled from auto-running `main.py` (see section 5 below).
3. Run `keypad_test.py`.
4. Press keys one by one.
5. Verify terminal prints:
   - `Pressed: 1`
   - `Pressed: 2`
   - ...
   - `Pressed: D`

## 4) Expected behavior

- Exactly one print per press/release cycle.
- No random key events when untouched.
- All 16 keys map correctly.

## 5) Prevent OLED code from running at boot

If your current `boot.py` imports `main`, it can crash due to OLED init.

### Option A (quick):
- Delete or rename `boot.py` on RP2040.

### Option B (safe):
- Edit `boot.py` and set auto-start false.

## 6) Garbage files you can delete on RP2040 for keypad-only testing

Keep:
- `pin_config.py`
- `keypad_test.py`
- optional `boot.py` or `boot_keypad.py`

Delete (OLED/UI related):
- `main.py`
- `sh1106.py`
- `ssd1306.py`
- `display_factory.py`
- `oled_test.py`
- `oled_probe.py`
- `oled_bus_diag.py`
- `oled_wire_check.py`
- `i2c_scan.py`
- `i2c_pair_finder.py`

Docs can be kept or removed (no runtime effect):
- `RUN_ORDER.md`
- `SETUP_SHRIKE_LITE.md`
- `KEYPAD_ONLY_WORKFLOW.md`

## 7) Quick diagnostic if mapping is wrong

If key output is wrong, only edit:
- `KEYPAD_ROW_PINS` and `KEYPAD_COL_PINS` in `pin_config.py`

Do not change scan logic first; fix wiring/mapping first.
