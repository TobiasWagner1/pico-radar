// Radar, C version (Pico SDK).
// Same behaviour and same output format as micropython/radar.py:
// one line per measurement, "angle,distance_cm" (-1 = nothing detected).

#include <stdio.h>
#include "pico/stdlib.h"
#include "hardware/pwm.h"

#define SERVO_PIN 15
#define TRIG_PIN 16
#define ECHO_PIN 17
#define STEP 2                  // degrees per step
#define ECHO_TIMEOUT_US 30000   // give up after 30 ms

static uint servo_slice;
static uint servo_channel;

static void servo_init(void) {
    // Hand pin 15 over to the PWM hardware instead of SIO
    gpio_set_function(SERVO_PIN, GPIO_FUNC_PWM);
    servo_slice = pwm_gpio_to_slice_num(SERVO_PIN);
    servo_channel = pwm_gpio_to_channel(SERVO_PIN);

    // System clock is 150 MHz. Divide by 150 -> 1 MHz,
    // so the PWM counter advances once per microsecond.
    pwm_set_clkdiv(servo_slice, 150.0f);
    // Count 0..19999 -> one period is 20 ms (50 Hz), as servos expect
    pwm_set_wrap(servo_slice, 19999);
    pwm_set_enabled(servo_slice, true);
}

static void servo_set_angle(int angle) {
    // Pulse length in microseconds: 500 = 0 degrees, 2400 = 180 degrees
    uint16_t pulse_us = 500 + angle * 1900 / 180;
    pwm_set_chan_level(servo_slice, servo_channel, pulse_us);
}

static float distance_cm(void) {
    // 10 microsecond trigger pulse starts a measurement
    gpio_put(TRIG_PIN, 0);
    sleep_us(2);
    gpio_put(TRIG_PIN, 1);
    sleep_us(10);
    gpio_put(TRIG_PIN, 0);

    // Wait for the echo pin to go high
    uint64_t wait_start = time_us_64();
    while (!gpio_get(ECHO_PIN)) {
        if (time_us_64() - wait_start > ECHO_TIMEOUT_US) {
            return -1.0f;
        }
    }

    // Measure how long it stays high
    uint64_t echo_start = time_us_64();
    while (gpio_get(ECHO_PIN)) {
        if (time_us_64() - echo_start > ECHO_TIMEOUT_US) {
            return -1.0f;
        }
    }
    uint64_t duration_us = time_us_64() - echo_start;

    // Speed of sound: 0.0343 cm per microsecond, divided by 2 (there and back)
    return duration_us * 0.0343f / 2.0f;
}

static float measure(void) {
    // Take 3 readings and return the median to reduce noise
    float values[3];
    int count = 0;
    for (int i = 0; i < 3; i++) {
        float d = distance_cm();
        if (d > 0) {
            values[count++] = d;
        }
        sleep_ms(10);
    }
    if (count == 0) {
        return -1.0f;
    }

    // Insertion sort, then take the middle value
    for (int i = 1; i < count; i++) {
        float key = values[i];
        int j = i - 1;
        while (j >= 0 && values[j] > key) {
            values[j + 1] = values[j];
            j--;
        }
        values[j + 1] = key;
    }
    return values[count / 2];
}

static void sweep_to(int angle) {
    servo_set_angle(angle);
    sleep_ms(40);  // give the servo time to arrive
    printf("%d,%.1f\n", angle, measure());
}

int main(void) {
    stdio_init_all();

    gpio_init(TRIG_PIN);
    gpio_set_dir(TRIG_PIN, GPIO_OUT);
    gpio_init(ECHO_PIN);
    gpio_set_dir(ECHO_PIN, GPIO_IN);
    gpio_disable_pulls(ECHO_PIN);  // the voltage divider defines the level

    servo_init();
    servo_set_angle(0);
    sleep_ms(1000);

    while (true) {
        for (int angle = 0; angle <= 180; angle += STEP) {
            sweep_to(angle);
        }
        for (int angle = 180; angle >= 0; angle -= STEP) {
            sweep_to(angle);
        }
    }
}
