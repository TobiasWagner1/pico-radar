# Reaction test: the LED turns on after a random delay, press the button as fast as possible.
# Wiring: LED (with 220 ohm resistor) on GP15, button between GP14 and GND.
# Note: in the final setup GP15 is used by the servo. This script is from the first stage.

from machine import Pin
import time
import random

led = Pin(15, Pin.OUT)
button = Pin(14, Pin.IN, Pin.PULL_UP)  # reads 0 when pressed


def pressed():
    return button.value() == 0


def wait_for_press():
    while not pressed():
        time.sleep_ms(5)


def wait_for_release():
    while pressed():
        time.sleep_ms(5)
    time.sleep_ms(50)  # ignore contact bounce


best = None
print("Reaction test - press the button to start.")

while True:
    wait_for_press()
    wait_for_release()
    led.off()
    print("Get ready...")

    # wait a random time between 1 and 4 seconds
    delay = random.randint(1000, 4000)
    start = time.ticks_ms()
    too_early = False
    while time.ticks_diff(time.ticks_ms(), start) < delay:
        if pressed():
            too_early = True
            break

    if too_early:
        print("Too early! Press to try again.")
        wait_for_release()
        continue

    led.on()
    t0 = time.ticks_us()
    while not pressed():
        pass
    reaction_ms = time.ticks_diff(time.ticks_us(), t0) / 1000
    led.off()

    if best is None or reaction_ms < best:
        best = reaction_ms
    print("Reaction time: {:.1f} ms (best: {:.1f} ms)".format(reaction_ms, best))
    wait_for_release()
    print("Press to play again.")
