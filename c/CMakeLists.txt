cmake_minimum_required(VERSION 3.13)

set(PICO_BOARD pico2_w CACHE STRING "Board type")

# Locates the Pico SDK (set PICO_SDK_PATH or use the VS Code Pico extension)
include(pico_sdk_import.cmake)

project(pico_radar C CXX ASM)
set(CMAKE_C_STANDARD 11)

pico_sdk_init()

# Radar: servo + ultrasonic sensor, output over USB
add_executable(radar radar.c)
target_link_libraries(radar pico_stdlib hardware_pwm)
pico_enable_stdio_usb(radar 1)
pico_enable_stdio_uart(radar 0)
pico_add_extra_outputs(radar)

# LED blink via direct register access
add_executable(register_blink register_blink.c)
target_link_libraries(register_blink pico_stdlib)
pico_add_extra_outputs(register_blink)
