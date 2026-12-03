# Live radar view on the laptop.
# Reads "angle,distance_cm" lines from the Pico over USB and draws them on a half-circle plot.
# Works with both the MicroPython and the C version of the radar.

import math

import matplotlib.pyplot as plt
import serial
import serial.tools.list_ports

MAX_CM = 100
PICO_VID = 0x2E8A  # USB vendor ID of Raspberry Pi


def find_pico_port():
    for port in serial.tools.list_ports.comports():
        if port.vid == PICO_VID:
            return port.device
    raise SystemExit("Pico not found. Is it plugged in and is no other program (e.g. Thonny) connected to it?")


ser = serial.Serial(find_pico_port(), 115200, timeout=1)

angles = list(range(0, 181, 2))
thetas = [math.radians(a) for a in angles]
distances = [float("nan")] * len(angles)

plt.ion()
fig = plt.figure("Radar")
ax = fig.add_subplot(projection="polar")
ax.set_thetamin(0)
ax.set_thetamax(180)
ax.set_ylim(0, MAX_CM)
points, = ax.plot(thetas, distances, "o", markersize=4)
beam, = ax.plot([], [], "-", linewidth=1)

while plt.fignum_exists(fig.number):
    line = ser.readline().decode(errors="ignore").strip()
    try:
        angle_str, dist_str = line.split(",")
        angle, dist = int(angle_str), float(dist_str)
    except ValueError:
        plt.pause(0.001)
        continue

    index = angle // 2
    if 0 <= index < len(distances):
        distances[index] = dist if 0 < dist <= MAX_CM else float("nan")
    points.set_ydata(distances)
    beam.set_data([math.radians(angle)] * 2, [0, MAX_CM])
    plt.pause(0.001)

ser.close()
