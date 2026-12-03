# Ultrasonic theremin: the closer your hand, the higher the tone.
# The button switches between a continuous tone and a C major scale.
# Wiring: passive buzzer on GP13, button on GP14, HC-SR04 trig on GP16,
# echo on GP17 through a 1k/2k voltage divider.

from machine import Pin, PWM, time_pulse_us
import time

trig = Pin(16, Pin.OUT)
echo = Pin(17, Pin.IN)
button = Pin(14, Pin.IN, Pin.PULL_UP)
buzzer = PWM(Pin(13))

MIN_CM = 5
MAX_CM = 50
FILTER_SIZE = 5  # set to 1 to hear the raw, noisy signal
# C major scale from C4 to C6 (frequencies in Hz)
SCALE = [262, 294, 330, 349, 392, 440, 494, 523, 587, 659, 698, 784, 880, 988, 1047]


def distance_cm():
    trig.off()
    time.sleep_us(2)
    trig.on()
    time.sleep_us(10)
    trig.off()
    duration = time_pulse_us(echo, 1, 30000)
    if duration < 0:
        return None
    # speed of sound: 0.0343 cm per microsecond, divided by 2 (there and back)
    return duration * 0.0343 / 2


def median(values):
    s = sorted(values)
    return s[len(s) // 2]


use_scale = False
last_button = 1
readings = []

try:
    while True:
        # toggle between continuous and scale mode
        b = button.value()
        if b == 0 and last_button == 1:
            use_scale = not use_scale
            print("Mode:", "scale" if use_scale else "continuous")
        last_button = b

        d = distance_cm()
        if d is not None:
            readings.append(d)
            readings = readings[-FILTER_SIZE:]

        if not readings or median(readings) > MAX_CM:
            buzzer.duty_u16(0)  # silence when nothing is in range
        else:
            d = max(median(readings), MIN_CM)
            pos = (d - MIN_CM) / (MAX_CM - MIN_CM)  # 0 = close, 1 = far
            if use_scale:
                freq = SCALE[int((1 - pos) * (len(SCALE) - 1))]
            else:
                freq = int(1200 - pos * 1000)  # 200 to 1200 Hz
            buzzer.freq(freq)
            buzzer.duty_u16(32768)  # 50 % duty cycle

        time.sleep_ms(40)
finally:
    buzzer.duty_u16(0)  # stop the tone when the program is stopped
