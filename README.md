# pico-radar

A small ultrasonic radar built with a Raspberry Pi Pico 2 W. A servo turns an HC-SR04 distance sensor from 0 to 180 degrees, the Pico sends angle and distance over USB, and a Python script on the laptop draws the result as a live radar plot.

I built it to understand how code gets from a computer onto a microcontroller. I wrote the Pico side twice, first in MicroPython and then in C with the Pico SDK. I worked through the project with Claude (Anthropic) as a guide.

![Live radar plot](docs/images/radar_screen.jpg)

![Servo with ultrasonic sensor](docs/images/servo_setup.jpg)

## Hardware

- Raspberry Pi Pico 2 WH (with pre-soldered headers)
- Half-size breadboard, jumper wires (male–male and male–female)
- SG90 micro servo
- HC-SR04 ultrasonic sensor
- Resistors: 220 Ω (LED), 1 kΩ and 2 kΩ (voltage divider)
- LED, push button, passive buzzer

Total cost was around 30 €. Wiring: [docs/wiring.md](docs/wiring.md)

## Repository structure

```
micropython/
  reaction_test.py   LED + button reaction game (first stage)
  theremin.py        distance controls the pitch of a buzzer, median filter against sensor noise
  radar.py           servo sweep + distance measurement, prints "angle,distance"
c/
  radar.c            the same radar in C (Pico SDK)
  register_blink.c   LED blink by writing directly to the SIO registers
  CMakeLists.txt
laptop/
  radar_view.py      reads the serial data and draws the live plot
docs/
  wiring.md
  images/
```

## How to run

**MicroPython:** Flash the MicroPython firmware for the Pico 2 W, open the script in Thonny and run it. To start the radar without Thonny, save `radar.py` on the Pico as `main.py`.

**C:** Open the `c` folder with the Raspberry Pi Pico extension for VS Code (or set `PICO_SDK_PATH`), build, then hold BOOTSEL while plugging in the Pico and copy `build/radar.uf2` onto the `RP2350` drive.

**Laptop view:**

```
pip install -r laptop/requirements.txt
python laptop/radar_view.py
```

Close Thonny's connection to the Pico first, otherwise the serial port is busy. The script finds the Pico by its USB vendor ID.

## How the parts fit together

Both Pico versions print one line per measurement, for example `86,34.2` (angle in degrees, distance in cm, `-1` if nothing was detected). The laptop script only depends on this format. That is why I could replace the MicroPython version with the C version without changing anything on the laptop side.

## Notes

- The HC-SR04 runs on 5 V and its echo pin outputs 5 V. A 1 kΩ / 2 kΩ voltage divider brings it down to about 3.3 V for the Pico.
- The servo pulse length sets the angle: about 0.5 ms for 0° and 2.4 ms for 180°, repeated every 20 ms. In MicroPython this is `PWM.freq(50)` and `duty_ns()`. In C I had to set the clock divider and wrap value myself (150 MHz / 150 = 1 MHz, 20,000 ticks = 20 ms).
- `register_blink.c` sets the output enable bit and toggles the output bit of GP13 at address `0xd0000000` (SIO). The `static_assert`s compare my offsets with the SDK definitions.
- For the radar, the C version is not noticeably faster than MicroPython because most of the time is spent waiting for the servo and the echo.
- On Windows, Smart App Control blocked `picotool.exe`, which the SDK build needs to create the `.uf2` file. The build only worked after turning it off.
