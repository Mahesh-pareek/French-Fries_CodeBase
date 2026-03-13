# Exact Run Order (Do Not Skip)

1. Edit only `pin_config.py` to match your actual wiring.
2. Run `i2c_scan.py` and confirm OLED address appears (`0x3c` or `0x3d`).
3. Run `oled_test.py` and verify stable text + counter.
4. If OLED init fails, run `oled_probe.py` to auto-test known bus/pin paths.
5. If `0x3c` scans but init still fails, run `oled_bus_diag.py` to check low-level write ACK behavior.
6. Run `keypad_test.py` and press all 16 keys once.
7. Run `main.py` and verify full UI flow.
8. If stable, keep `boot.py` enabled for auto-start.

## 16-Key Validation Matrix

Press in this order and tick each:

- [ ] 1
- [ ] 2
- [ ] 3
- [ ] A
- [ ] 4
- [ ] 5
- [ ] 6
- [ ] B
- [ ] 7
- [ ] 8
- [ ] 9
- [ ] C
- [ ] *
- [ ] 0
- [ ] #
- [ ] D

## Final Acceptance

- [ ] OLED detected on I2C
- [ ] OLED draws without flicker/hang
- [ ] All 16 keys decode correctly
- [ ] Encoder rotates both directions
- [ ] Encoder switch exits edit screens
- [ ] Main UI survives 10-minute run
