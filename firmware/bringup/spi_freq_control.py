import struct
from machine import Pin, SPI
import time
import shrike

# Flash the new bitstream. 
try:
    shrike.reset()
    shrike.flash("FPGA_bitstream_MCU.bin")
except Exception as e:
    print("Error during flashing/reset:", e)

# Reset sequence
reset_pin = Pin(14, Pin.OUT, value=1)
reset_pin.value(0)
time.sleep(1)
reset_pin.value(1)
time.sleep(1)

# RP2040 SPI Pins
SCK  = 2  
CS   = 1  
MOSI = 3  
MISO = 0  

# Chip Select pin
cs = Pin(CS, Pin.OUT, value=1)

# SPI configuration (MODE 0, MSB first)
spi = SPI(0,
          baudrate=1_000_000,
          polarity=0,
          phase=0,
          bits=8,
          firstbit=SPI.MSB,
          sck=Pin(SCK),
          mosi=Pin(MOSI),
          miso=Pin(MISO))

def set_frequency(freq_word):
    """
    Sends a 5-byte SPI transaction:
    Byte 0: Command (0x01 for setting frequency)
    Bytes 1-4: Frequency Word (32-bit unsigned int)
    """
    command = 0x01
    tx_data = struct.pack(">BI", command, freq_word)
    rx_data = bytearray(5)

    cs.value(0)
    spi.write_readinto(tx_data, rx_data)
    cs.value(1)

    return rx_data

def set_waveform(wave_type):
    """
    Sends a 5-byte SPI transaction:
    Byte 0: Command (0x02 for setting waveform type)
    Bytes 1-4: Waveform Type (0 = Sine, 1 = Triangle, 2 = Square)
    """
    command = 0x02
    
    if wave_type.lower() == "sine":
        wave_val = 0
    elif wave_type.lower() == "triangle":
        wave_val = 1
    elif wave_type.lower() == "square":
        wave_val = 2
    else:
        print("Invalid waveform type. Defaulting to sine.")
        wave_val = 0
        
    tx_data = struct.pack(">BI", command, wave_val)
    rx_data = bytearray(5)

    cs.value(0)
    spi.write_readinto(tx_data, rx_data)
    cs.value(1)

    return rx_data

# Mapping of some test frequencies
test_frequencies = {
    "100 kHz": 8589935,
    "500 kHz": 42949673,
    "1 MHz":   85899346
}

test_waveforms = ["sine", "triangle", "square"]

while True:
    for wave in test_waveforms:
        print(f"\n--- Setting Waveform: {wave.upper()} ---")
        set_waveform(wave)
        time.sleep(0.5) # Give it a moment before changing frequency
        
        for name, freq_word in test_frequencies.items():
            print(f"Setting frequency to {name} (Word: {freq_word})")
            rx = set_frequency(freq_word)
            
            # The FPGA echoes back the previous transaction.
            # print(f"Echo received: {rx.hex()}")
            
            time.sleep(2)  # Wait 2 seconds before changing frequency

