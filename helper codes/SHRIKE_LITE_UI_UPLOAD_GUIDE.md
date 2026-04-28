# Shrike-Lite RP2040 UI Upload Guide (SH1106 + Keypad + Encoder)

This guide is for running your UI on an RP2040 host with MicroPython.

## 1) Files to Use

Upload these files from this folder:

- `sh1106.py`
- `ui_main.py`

Optional helper/test files (recommended):

- `i2c_scan.py`
- `oled_test.py`
- `keypad_test.py`
- `rotary_encoder_test.py`

  ## 2) Wiring Used by `ui_main.py` (Default)

### OLED (SH1106, I2C)
- `SDA -> GPIO18`
- `SCL -> GPIO19`
- `VCC -> 3V3`
- `GND -> GND`

### Keypad (4x4)
- `R1 -> GPIO5`
- `R2 -> GPIO6`
- `R3 -> GPIO7`
- `R4 -> GPIO8`
- `C1 -> GPIO9`
- `C2 -> GPIO10`
- `C3 -> GPIO11`
- `C4 -> GPIO20`

### Encoder
- `CLK -> GPIO21`
- `DT  -> GPIO22`
- `SW  -> GPIO23`
- `VCC -> 3V3`
- `GND -> GND`

If your wiring is different, edit the constants at the top of `ui_main.py`.
This mapping uses `I2C_ID = 1` (for GPIO18/19 on RP2040).

## 3) Flash MicroPython on Shrike-Lite (RP2040)

1. Disconnect USB.
2. Hold the board BOOT/BOOTSEL button.
3. Plug USB while holding the button.
4. A mass-storage drive appears (commonly `RPI-RP2`).
5. Copy an RP2040 MicroPython `.uf2` firmware file to that drive.
6. Board reboots into MicroPython.

## 4) Upload Files to the Board

Use Thonny (recommended) or `mpremote`.

### Thonny
1. Select interpreter: `MicroPython (Raspberry Pi Pico/RP2040)`.
2. Connect to the board COM port.
3. Open and save `sh1106.py` to device root.
4. Open and save `ui_main.py` to device root.
5. Save optional test files (`i2c_scan.py`, `oled_test.py`, `keypad_test.py`).

### mpremote (alternative)
Run from `vacation_stuff/spi_stuff/firmware`:

```powershell
mpremote connect auto fs cp sh1106.py :sh1106.py
mpremote connect auto fs cp ui_main.py :ui_main.py
```

## 5) What to Run (Recommended Order)

1. `i2c_scan.py`  
   Expect OLED at `0x3c` or `0x3d`.
2. `oled_test.py`  
   Confirm text renders and refreshes.
3. `keypad_test.py`  
   Confirm all 16 keys map correctly.
4. `rotary_encoder_test.py`  
   Confirm CW/CCW steps and clean press/release events.
5. `ui_main.py`  
   Start full UI.

In Thonny, press Run on `ui_main.py`, or from REPL:

```python
import ui_main
```

## 6) Auto-Run on Boot (Optional)

If you want automatic startup, create/modify `boot.py` on device:

```python
import utime
utime.sleep_ms(800)
import ui_main
```

Do this only after manual run is stable.

## 7) UI Controls

- Main menu:
  - `A` -> Frequency edit
  - `B` -> Wave select
  - `C` -> Amplitude edit
  - `D` -> Offset edit
- Frequency entry:
  - digits `0..9`
  - `*` -> decimal point
  - `#` -> backspace
  - `D` -> continue to unit select
- Unit select:
  - `1` -> Hz
  - `2` -> kHz
  - `3` -> MHz
- Encoder:
  - rotate to change amplitude/offset
  - press switch or `D` to confirm/exit edit screen

## 8) Troubleshooting

### OLED not detected in scan
- Confirm OLED power is `3.3V` (not `5V`).
- Confirm common GND with RP2040.
- Swap/check SDA and SCL wiring.
- Try address `0x3D` if `0x3C` not found.

### `OSError: [Errno 5] EIO` while initializing OLED
- Lower I2C speed in `ui_main.py` (for example `I2C_FREQ = 100000`).
- Keep wires short and solid.
- Verify module is SH1106 I2C (not SPI-only variant).

### OLED is on but graphics are shifted/cut
- Use this `sh1106.py` from the folder (it applies the needed SH1106 column offset).
- Avoid mixing SSD1306 drivers with SH1106 hardware.

### Keypad wrong key mapping
- Row/column order is likely swapped.
- Keep row pins in `KEYPAD_ROW_PINS`, column pins in `KEYPAD_COL_PINS`.
- Verify by pressing one key at a time after rewiring.

### Multiple key repeats
- Increase debounce in `Keypad.get_key()` (`sleep_ms(10)` -> `20`).
- Check for loose wires or floating lines.

### Encoder direction reversed
- Swap `ENC_CLK_PIN` and `ENC_DT_PIN`, or invert logic in handler.

### Board stuck in auto-run loop
- Enter BOOTSEL mode and reflash if needed.
- Or upload a safe `boot.py` that does not import `ui_main`.

## 9) Minimal Deployment Checklist

- [ ] MicroPython UF2 flashed on RP2040
- [ ] `sh1106.py` uploaded
- [ ] `ui_main.py` uploaded
- [ ] OLED found by `i2c_scan.py`
- [ ] Keypad verified with `keypad_test.py`
- [ ] `ui_main.py` stable for 5 to 10 minutes
