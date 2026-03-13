# Shrike-Lite + MicroPython Host Guide (Architecture A Only)

This guide is only for **Architecture A**: keypad and SH1106 OLED are controlled by a **MicroPython host controller** using the firmware files in this folder.

You can follow this guide without implementing FPGA HDL logic.

---

## 1) Required Files in This Project

Under `vacation_stuff/spi_stuff/firmware`:

- `pin_config.py` - single source for all pin and bus settings.
- `sh1106.py` - SH1106 I2C display driver.
- `i2c_scan.py` - verifies I2C bus and detects OLED address.
- `oled_probe.py` - tries known I2C pin/bus combinations and initializes OLED.
- `oled_test.py` - standalone OLED validation.
- `keypad_test.py` - standalone keypad matrix validation.
- `main.py` - full UI integration.
- `boot.py` - optional auto-run entrypoint after power-up.
- `RUN_ORDER.md` - strict bring-up/acceptance checklist.

---

## 2) Hardware Bill of Materials

- Shrike-Lite board (SLG47910V-based development board).
- 1.3" SH1106 OLED module (I2C, 128x64, 3.3V compatible).
- 4x4 matrix keypad.
- Rotary encoder with push switch (optional, used by `main.py`).
- USB cable for board power/programming.
- Jumper wires.
- Breadboard (recommended for early bring-up).

---

## 3) Electrical Constraints (Must Not Skip)

- Use **3.3V logic** for OLED, keypad, and encoder.
- Ensure **common GND** between every connected module.
- Do not connect 5V-only peripherals directly to GPIO.
- Keep I2C lines short for bring-up (avoid long loose jumpers).
- Ensure no two active drivers fight on one line.

Default I2C speed in this project is `100000` (100 kHz) for robust bring-up.

For this Architecture A flow, ensure these pins are not simultaneously driven by FPGA logic.

---

## 4) Pin Mapping (Default Mapping Used by Firmware)

### OLED (I2C)
- `SDA -> RP_JO20 (GPIO20)`
- `SCL/SCK -> RP_JO21 (GPIO21)`
- `VCC -> 3V3`
- `GND -> GND`

Note: many 4-pin OLED boards label the I2C clock pin as `SCK` instead of `SCL`.
In this guide, `SCK` on the OLED is connected to the controller `SCL` line.

### Keypad (4x4)
- `R1 -> RP_JO22 (GPIO22)`
- `R2 -> RP_JO23 (GPIO23)`
- `R3 -> RP_JO24 (GPIO24)`
- `R4 -> RP_JO25 (GPIO25)`
- `C1 -> RP_JO26 (GPIO26)`
- `C2 -> RP_JO27 (GPIO27)`
- `C3 -> RP_JO28 (GPIO28)`
- `C4 -> RP_JO29 (GPIO29)`
- `VCC -> 3V3` (if your keypad module exposes power pins)
- `GND -> GND` (if your keypad module exposes power pins)

### Encoder (optional)
- `CLK -> RP_JO16 (GPIO16)`
- `DT  -> RP_JO17 (GPIO17)`
- `SW  -> RP_JO18 (GPIO18)`
- `VCC -> 3V3`
- `GND -> GND`

### Physical placement notes (from Shrike-Lite pinout image)
- `RP_JO20` to `RP_JO29` are on the right-side RP2040 header bank, making keypad+OLED wiring straightforward.
- `RP_JO16` to `RP_JO18` are also on the right side near lower header region (good for encoder).
- Use any nearby `3.3V` and `GND` pins on the same side to reduce wire length.

If your wiring differs, update constants at the top of `main.py`, `oled_test.py`, and `keypad_test.py`.

All pin values are centralized in `pin_config.py`; edit there first.

---

## 5) Do You Need Go Configure in Architecture A?

For this guide: **No**, not for keypad/OLED operation.

You can run fully from MicroPython firmware without Go Configure steps, as long as:
- your host controller owns these pins,
- wiring matches `pin_config.py`, and
- no FPGA block is trying to drive the same lines.

Use Go Configure only if you intentionally add FPGA-side logic or shared-pin behavior later.

---

---

## 6) Firmware Deployment (Architecture A)

Use Thonny or any MicroPython uploader.

1. Connect board/controller over USB.
2. Confirm MicroPython REPL is accessible.
3. Upload to device filesystem:
  - `pin_config.py`
  - `sh1106.py`
  - `i2c_scan.py`
  - `oled_test.py`
  - `keypad_test.py`
  - `main.py`
  - `boot.py` (optional, only after successful testing)
4. Run tests in strict order:
  1. `i2c_scan.py`
  2. `oled_test.py`
  3. `keypad_test.py`
  4. `main.py`

Do not skip this order; it isolates failures quickly.

---

## 6A) Zero-to-Working Sequence (Complete Intermediate Steps)

1. Wire OLED, keypad, encoder exactly per Section 4.
2. Open `pin_config.py` and match pins to your real wiring.
3. Connect target board/controller over USB.
4. Verify MicroPython REPL opens.
5. Upload all firmware files listed in Section 6.
6. Run `i2c_scan.py` and confirm OLED address appears.
7. Run `oled_test.py`; verify display text and counter are stable.
8. Run `keypad_test.py`; press all 16 keys and verify correct symbol mapping.
9. Run `main.py`; verify A/B/C/D navigation, numeric input, and encoder behavior.
10. Enable `boot.py` auto-start only after all tests pass.
11. Power-cycle and confirm app auto-boots and remains stable for 10+ minutes.

---

## 7) Validation Procedure (Exact Expected Results)

### Stage 1: OLED-only (`oled_test.py`)
Expected:
- Serial prints I2C device list containing `0x3c` (or your configured address).
- Display shows test text and a counter updating.

If fail:
- Swap SDA/SCL check.
- Check power and GND.
- Try address `0x3D` if module uses alternate address.
- If you get `OSError: [Errno 5] EIO`, verify that OLED `SCK` is wired to controller `SCL`, and confirm the module is SH1106-compatible.
- Run `oled_probe.py` to auto-test alternate bus/pin combinations.

### Stage 2: Keypad-only (`keypad_test.py`)
Expected:
- Each key press prints exactly one line (e.g., `Pressed: 8`).
- Press/release behavior is stable.

If fail:
- No output: wrong row/column wiring or missing common ground.
- Wrong symbol: row/column order mismatch; remap pin arrays.
- Repeated lines: increase debounce/release delay.

### Stage 3: Integrated app (`main.py`)
Expected:
- OLED menu visible.
- `A/B/C/D` navigate states.
- Numeric + `*` + `#` frequency input behavior works.
- Encoder adjusts amplitude/offset in edit states.

---

## 8) Keypad Bring-up Deep Checklist

Use this when keypad is unreliable:

1. Verify keypad connector pin order from datasheet (many modules are not sequential R1..C4 physically).
2. Continuity-check each wire (multimeter) from keypad pad to GPIO pin.
3. Confirm rows are driven one-at-a-time low, columns read with pull-ups.
4. Verify no stuck-low column when no key is pressed.
5. Confirm one-key press creates exactly one row-column closure.
6. Add/adjust debounce delay only after wiring is verified.
7. Re-test every key in a full matrix sweep (`1..D`).

---

## 9) Optional: When to Re-introduce Go Configure

Only reintroduce Go Configure if you decide to move keypad/OLED handling into FPGA HDL.

For the current Architecture A target, skip this section entirely.

---

## 10) Scope Reminder

This guide targets **MicroPython host execution only**.

If later you switch to FPGA-only execution, create a separate HDL-focused guide and flow.

---

## 11) Definition of Done (Complete Requirements)

Mark implementation complete only when all pass:

- [ ] Correct 3.3V wiring with common GND.
- [ ] Pin map verified against actual harness.
- [ ] OLED detected and stable in `oled_test.py`.
- [ ] All 16 keypad keys decode correctly in `keypad_test.py`.
- [ ] Integrated `main.py` UI navigates and updates correctly.
- [ ] No random resets/hangs for 10+ minute run.
- [ ] Pin ownership is not conflicted by any FPGA driver.

---

## 12) Quick Recovery Actions

- If OLED fails first: stop and fix I2C before touching keypad.
- If keypad fails: run keypad test alone, fix row/col mapping, then reintegrate.
- If integrated app is unstable: disable encoder first, validate keypad + OLED baseline.
- Keep one known-good wiring photo and pin table for reproducibility.
