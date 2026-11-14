"""
Standalone test: read the battery voltage through a 1:1 (100k/100k)
voltage divider on A3, and show it on the matrix + print it to the
serial console. NOT part of the game itself -- copy this onto CIRCUITPY
as code.py (temporarily, in place of the real one) to try it, or run it
over the serial console/REPL. Once the reading looks right, this is the
starting point for a real battery-level indicator in the actual game.

Wiring (confirm this matches what you actually built):

    battery+ --[100k]--+--[100k]-- battery-/GND
                        |
                        A3

Two equal resistors split the battery voltage exactly in half, so
whatever A3 reads is always half the real battery voltage -- read it
back and double it to recover the actual battery voltage. If your
resistor values are anything other than 100k/100k, update DIVIDER_RATIO
below (see its own comment for the formula).
"""

import time
import board
import displayio
import analogio
import terminalio
from adafruit_display_text import label
from adafruit_matrixportal.matrix import Matrix

displayio.release_displays()
matrix = Matrix(width=64, height=32, bit_depth=4)
display = matrix.display
display.auto_refresh = False

battery_pin = analogio.AnalogIn(board.A3)

# The reference voltage CircuitPython's analogio.AnalogIn.value (a 16-bit
# 0-65535 reading) is scaled against -- 3.3V on this board, the same
# assumption code.py's read_tilt() already makes for the potentiometer on
# A4. If the readings below look consistently off by a fixed proportion
# once checked against a multimeter, this is the first thing to suspect
# and recalibrate.
ADC_REFERENCE = 3.3

# The divider halves the battery voltage (two equal 100k resistors), so
# multiplying the pin's own voltage by this recovers the real battery
# voltage. If your divider's resistor values differ, the correct
# multiplier is (R1 + R2) / R2, where R1 is the resistor nearest the
# battery and R2 is the one nearest GND.
DIVIDER_RATIO = 2.0


def read_battery_voltage():
    pin_voltage = (battery_pin.value / 65535) * ADC_REFERENCE
    return pin_voltage * DIVIDER_RATIO


group = displayio.Group()
display.root_group = group

text_label = label.Label(terminalio.FONT, text="--.-V", color=0xFFFFFF, scale=1)
text_label.anchor_point = (0.5, 0.5)
text_label.anchored_position = (32, 16)
group.append(text_label)

while True:
    raw = battery_pin.value
    pin_voltage = (raw / 65535) * ADC_REFERENCE
    battery_voltage = pin_voltage * DIVIDER_RATIO
    print(f"A3 raw={raw}  pin={pin_voltage:.3f}V  battery={battery_voltage:.2f}V")
    text_label.text = f"{battery_voltage:.2f}V"
    display.refresh(minimum_frames_per_second=0)
    time.sleep(0.5)
