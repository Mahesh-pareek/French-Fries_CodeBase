# French Fries Function Generator

French Fries is a bench function generator built by the Friday project group at IIT Delhi. It combines an FPGA-based waveform generator, a Shrike-Lite front-panel controller, and an ESP32 Wi-Fi interface. You can set waveform, frequency, amplitude, and DC offset from the keypad and rotary encoder or from the browser interface.

![French Fries function generator front panel](docs/assets/front_side.png)

## How it works

- **Signal generation** uses the Shrike-Lite FPGA and the project's analog output circuitry. The firmware supports sine, square, triangle, ramp, and impulse waveforms, with adjustable duty cycle for square waves.
- **Front-panel control** runs on the Shrike-Lite's RP2040. It handles the keypad, rotary encoder, and OLED display and sends settings to the FPGA.
- **Browser control** runs on the ESP32. It serves the control interface over Wi-Fi and exchanges settings with the front-panel controller over UART.

## Repository contents

| Path | Contents |
| --- | --- |
| [`firmware/Shrike.py`](firmware/Shrike.py) | MicroPython firmware for the local controls and FPGA interface |
| [`firmware/ESP.py`](firmware/ESP.py) | ESP32 MicroPython firmware and browser interface |
| [`firmware/bringup/`](firmware/bringup/) | Board setup notes, display drivers, and hardware bring-up tests |
| [`hardware/cad/`](hardware/cad/) | FreeCAD models and KiCad dimension drawings |
| [`hardware/fabrication/`](hardware/fabrication/) | RDWorks layout for the acrylic enclosure |
| [`docs/Manual.tex`](docs/Manual.tex) | English and Hindi operating manual, including the controls and Wi-Fi workflow |
| [`docs/Report.tex`](docs/Report.tex) | Design report and implementation details |
| [`docs/archive/`](docs/archive/) | Earlier bilingual manual and its original product photo |

## Getting started

1. Read the [operating manual](docs/Manual.tex) for the hardware layout, controls, and operating procedure.
2. Use the [Shrike-Lite setup notes](firmware/bringup/SETUP_SHRIKE_LITE.md) to bring up the RP2040, OLED, and keypad with the bench test scripts.
3. Use [`Shrike.py`](firmware/Shrike.py) and [`ESP.py`](firmware/ESP.py) for the integrated firmware. Have the [`sh1106.py` display driver](firmware/bringup/sh1106.py), the board's `shrike` module, and the FPGA bitstream `FPGA_bitstream_MCU.bin` available for the Shrike-Lite firmware. Check the UART and peripheral pin assignments against your hardware before deployment.
4. Use the [FreeCAD and KiCad files](hardware/cad/) and the [RDWorks layout](hardware/fabrication/Final_Design.rld) for enclosure fabrication.

## Enclosure fabrication

The original RDWorks layout was prepared for 2 mm acrylic. Its black layer marks cuts and its green layer marks engraving.

| RDWorks layer | Original speed | Original power |
| --- | --- | --- |
| Black · cut | 15 mm/s | 75% minimum, 77% maximum |
| Green · engrave | 75 mm/s | 30% minimum, 35% maximum |
