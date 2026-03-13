# Legacy OLED + Keypad Test (Known-Working Style)

## Looking for full UI deployment?
- Use `ui_main.py` for the complete keypad + encoder UI flow.
- Follow `SHRIKE_LITE_UI_UPLOAD_GUIDE.md` for upload, run order, and troubleshooting.

## Files used
- `legacy_oled_keypad_test.py`
- `sh1106_legacy.py`

## Wiring expected by this test

### OLED
- SDA -> GPIO20
- SCK/SCL -> GPIO21
- VCC -> 3.3V
- GND -> GND

### Keypad
- R1 -> GPIO2
- R2 -> GPIO3
- R3 -> GPIO4
- R4 -> GPIO5
- C1 -> GPIO6
- C2 -> GPIO7
- C3 -> GPIO8
- C4 -> GPIO9
- VCC -> 3.3V (if present)
- GND -> GND (if present)

## Run
1. Upload `sh1106_legacy.py` and `legacy_oled_keypad_test.py` to RP2040.
2. Temporarily disable auto-run from `boot.py` if needed.
3. Run `legacy_oled_keypad_test.py`.
4. Check terminal for `Pressed: <key>` and OLED screen for key updates.

## Notes
- This test intentionally uses your older known-working configuration:
  - I2C0, SCL=GPIO21, SDA=GPIO20, 400kHz.
- It does not depend on `pin_config.py` or the newer fallback drivers.
