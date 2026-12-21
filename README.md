# French Fries Function Generator

![The labeled French Fries function generator with its keypad, OLED, encoder, power switch, and BNC output](docs/assets/labeled-function-generator.jpg)

French Fries is a bench function generator built by the Friday project group at IIT Delhi. The Shrike-Lite FPGA generates the waveform, its RP2040 runs the front panel, and an ESP32 provides a browser controller over Wi-Fi. The controls let you adjust frequency, waveform, amplitude, DC offset, and square-wave duty cycle.

[Design report source](docs/Report.tex) · [Bilingual user manual (PDF)](docs/Manual.pdf) · [Build guide](#build-from-start-to-finish)

## Build from start to finish

### 1. Gather the hardware

Start with the hardware specifications and electronics integration sections of the [design report](docs/Report.tex). The build uses a Shrike-Lite board, an ESP32, an SH1106 OLED, a 4×4 matrix keypad, a rotary encoder with a push switch, the analog output and power circuits, and a panel-mount BNC connector. Use the [circuit diagram](docs/assets/circuit.png) and [power-supply schematic](docs/POWER_SUPPLY.pdf) alongside the report.

### 2. Fabricate and assemble the enclosure

Use the [FreeCAD models and KiCad dimension drawings](hardware/cad/) to locate the panel openings and mounting points. The [RDWorks layout](hardware/fabrication/Final_Design.rld) was prepared for 2 mm acrylic, with black paths for cuts and green paths for engraving. Fit the front-panel controls and BNC connector before mounting the boards.

![Original photo of the assembled French Fries function generator](docs/assets/front_side.png)

### 3. Bring up the front panel

Install MicroPython and use the [Shrike-Lite bring-up guide](firmware/bringup/SETUP_SHRIKE_LITE.md). Check the OLED with the I²C scan and display test, then test the keypad and rotary encoder individually. The bring-up scripts have their own pin map. Check the pin assignments in [`Shrike.py`](firmware/Shrike.py) when switching to the integrated firmware.

### 4. Load the integrated firmware

- **Shrike-Lite:** Upload [`Shrike.py`](firmware/Shrike.py) and the [SH1106 driver](firmware/bringup/sh1106.py). Provide the Shrike-Lite `shrike` module and the separately built `FPGA_bitstream_MCU.bin` expected by the firmware.
- **ESP32:** Upload [`ESP.py`](firmware/ESP.py) to the ESP32's MicroPython filesystem. It serves the webpage and relays settings over UART. Check both firmware files for the UART assignments before wiring the boards together.

### 5. Check the signal and try both controls

Follow the safety and quick-start sections of the [operating manual (PDF)](docs/Manual.pdf). With an oscilloscope connected as described there, select a waveform on the front panel and compare its frequency and amplitude with the scope readings. Then join the device's Wi-Fi network, open `http://192.168.4.1`, and enter the PIN shown on the OLED. Change a setting in the browser and verify that both the device display and measured output respond.

## Browser interface

The ESP32 serves a desktop and mobile control interface with live telemetry. The screenshots show waveform selection, frequency, amplitude, offset, and square-wave duty cycle.

<table>
  <tr>
    <th>Desktop controls</th>
    <th>Mobile controls</th>
  </tr>
  <tr>
    <td><img src="docs/assets/control.jpeg" alt="Desktop browser showing waveform controls and live telemetry" width="520"></td>
    <td><img src="docs/assets/session.jpeg" alt="Mobile browser showing square-wave duty-cycle controls" width="230"></td>
  </tr>
</table>

## Contributors

French Fries was built by an 89-member tribe at IIT Delhi.

- [Mahesh Pareek](https://github.com/Mahesh-pareek), tribe coordinator
- [Abdul Haleem Ahmed](https://github.com/dumEinstein), software coordinator

Thanks to everyone in the tribe who contributed to the project.

## Project files

| Directory | Contents |
| --- | --- |
| [`firmware/`](firmware/) | Shrike-Lite and ESP32 MicroPython firmware, display drivers, and tests |
| [`hardware/`](hardware/) | FreeCAD models, KiCad dimension drawings, and RDWorks fabrication layout |
| [`docs/`](docs/) | Design report, operating manual, schematics, screenshots, and the earlier manual |
