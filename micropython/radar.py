# Radar, MicroPython version.
# A servo sweeps the HC-SR04 from 0 to 180 degrees and back.
# Each measurement is sent over USB as one line: "angle,distance_cm" (-1 = nothing detected).
# Save this file as main.py on the Pico to start it automatically.
# Wiring: servo signal on GP15, HC-SR04 trig on GP16, echo on GP17 (through a 1k/2k divider).

from machine import Pin, PWM, time_pulse_us
import time

trig = Pin(16, Pin.OUT)
echo = Pin(17, Pin.IN)
servo = PWM(Pin(15))
servo.freq(50)  # servos expect a pulse every 20 ms

STEP = 2  # degrees per step


def set_angle(angle):
    # pulse length 0.5 ms = 0 degrees, 2.4 ms = 180 degrees
    pulse_us = 500 + angle / 180 * 1900
    servo.duty_ns(int(pulse_us * 1000))


def distance_cm():
    trig.off()
    time.sleep_us(2)
    trig.on()
    time.sleep_us(10)
    trig.off()
    duration = time_pulse_us(echo, 1, 30000)
    if duration < 0:
        return None
    return duration * 0.0343 / 2


def measure():
    # median of 3 readings to reduce noise
    values = []
    for _ in range(3):
        d = distance_cm()
        if d is not None:
            values.append(d)
        time.sleep_ms(10)
    if not values:
        return -1
    values.sort()
    return values[len(values) // 2]


set_angle(0)
time.sleep(1)

while True:
    sweep = list(range(0, 181, STEP)) + list(range(180, -1, -STEP))
    for angle in sweep:
        set_angle(angle)
        time.sleep_ms(40)  # give the servo time to arrive
        print("{},{:.1f}".format(angle, measure()))
