// Blink an LED on GP13 by writing directly to the SIO registers of the RP2350,
// instead of using gpio_put() from the SDK.

#include <assert.h>
#include <stdint.h>
#include "pico/stdlib.h"
#include "hardware/regs/sio.h"

#define LED_PIN 13

// The SIO block of the RP2350 starts at this address.
// Every register below is a fixed address in the chip's memory map.
#define MY_SIO_BASE 0xd0000000u

// volatile: tells the compiler every read/write really has to happen,
// because this "memory" is actually hardware.
#define REG_GPIO_OE_SET  (*(volatile uint32_t *)(MY_SIO_BASE + 0x038))
#define REG_GPIO_OUT_XOR (*(volatile uint32_t *)(MY_SIO_BASE + 0x028))

// Sanity check against the official SDK definitions
static_assert(SIO_GPIO_OE_SET_OFFSET == 0x038, "wrong OE_SET offset");
static_assert(SIO_GPIO_OUT_XOR_OFFSET == 0x028, "wrong OUT_XOR offset");

int main() {
    // Route pin 13 to the SIO block (pin multiplexer and pad setup).
    gpio_init(LED_PIN);

    // Turn on the output driver of pin 13 by setting bit 13.
    REG_GPIO_OE_SET = 1u << LED_PIN;

    while (true) {
        // Flip bit 13 of the output register: LED on/off
        REG_GPIO_OUT_XOR = 1u << LED_PIN;
        sleep_ms(500);
    }
}
