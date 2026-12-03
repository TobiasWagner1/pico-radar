# Wiring

Board: Raspberry Pi Pico 2 WH on a half-size breadboard (30 rows).

## Connections

| Part | Part pin | Pico pin | Note |
|---|---|---|---|
| SG90 servo | orange (signal) | GP15 | |
| SG90 servo | red | VBUS (5 V) | the servo needs more current than 3V3 can supply |
| SG90 servo | brown | GND | |
| HC-SR04 | VCC | VBUS (5 V) | |
| HC-SR04 | Trig | GP16 | a 3.3 V trigger pulse is enough |
| HC-SR04 | Echo | GP17 via voltage divider | Echo outputs 5 V, the GPIO pins are designed for 3.3 V |
| HC-SR04 | Gnd | GND | |
| Push button | one leg | GP14 | internal pull-up, reads 0 when pressed |
| Push button | diagonal leg | GND | |
| LED + 220 Ω | anode via resistor | GP13 | used for the register blink |
| LED | cathode | GND | |
| Passive buzzer | + | GP13 | theremin stage only, later replaced by the LED |

## Voltage divider for the echo pin

```
Echo (5 V) ── 1 kΩ ──┬── GP17  (≈ 3.3 V)
                     │
                    2 kΩ
                     │
                    GND
```

5 V × 2 kΩ / (1 kΩ + 2 kΩ) ≈ 3.3 V

## Breadboard positions in my setup

Pico in rows 1–20 across the middle gap (columns c and h), USB connector at the top.

| Connection | From | To |
|---|---|---|
| Servo signal | servo orange | a20 (GP15) |
| Servo power | servo red | j1 (VBUS) |
| Servo ground | servo brown | a18 (GND) |
| Sensor cables (male–female) | Gnd / Echo / Trig / VCC | j22 / j23 / j24 / j25 |
| Sensor power | f25 | i1 (VBUS) |
| Trigger | f24 | i20 (GP16) |
| Sensor ground | f22 | i18 (GND) |
| 1 kΩ resistor | g23 | g26 |
| 2 kΩ resistor | h26 | h22 |
| Divider output | f26 | i19 (GP17) |
| Button | legs in d28, d30, g28, g30 | |
| Button signal | a28 | a19 (GP14) |
| Button ground | i30 | i22 (ground row) |
| 220 Ω resistor | a17 (GP13) | a21 |
| LED | long leg c21, short leg c22 | |
| LED ground | a22 | b18 (GND) |
