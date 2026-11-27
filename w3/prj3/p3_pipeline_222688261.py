# ENG 1112 Project 3 Pipeline
# Felix Le, 222688261
# Write the six "replace" functions and the three loop steps.

import math
import os
import time
from linsolve import solve  # the Project 2 solver, see Part B of the guide

SENSOR_ANGLE = 40.0   # your personal angle, in degrees
ECHO_TIME_1 = 598   # your average echo time at 10 cm, in microseconds
ECHO_TIME_2 = 1669.8  # your average echo time at 30 cm, in microseconds

DISTANCE_1 = 10.0     # the two reference distances, in cm
DISTANCE_2 = 30.0
REST_ANGLE = 90       # servo angle when nothing is near
AWAY_ANGLE = 150      # servo angle that swings the arm away


def calibration(echo_time_1, echo_time_2):
    # In: 2 echo times (microseconds). Out: a (cm/microsecond), b (cm).
    matrix = [[echo_time_1, 1, DISTANCE_1],[echo_time_2, 1, DISTANCE_2]]

    sol = solve(2, matrix)

    if sol is None:
        raise ValueError("Calibration echo times must be distinct")
    a = sol[0]
    b = sol[1]
    return a, b


def distance(echo_time, a, b):
    # In: echo time (microseconds), a (cm/microsecond), b (cm). Out: distance (cm).
    return a * echo_time + b


def rotation(angle_in_degrees):
    # In: angle (degrees). Out: unitless 2-by-2 rotation matrix.
    angle_in_radians = math.radians(angle_in_degrees)
    c = math.cos(angle_in_radians)
    s = math.sin(angle_in_radians)
    return [[c, -s], [s, c]]
# print(rotation(0))

def dot_product(vector_1, vector_2):
    # In: 2 equal-size number lists. Out: one number (same units squared).
    total = 0.0
    for index in range(len(vector_1)):
        total += vector_1[index] * vector_2[index]
    return total

# print(dot_product([1, 2, 3], [4, 5, 6])) -> 32


def apply(matrix, vector):
    # In: unitless matrix and compatible vector. Out: vector (same units as input).
    result = []
    for row in matrix:
        result.append(dot_product(row, vector))
    return result


def sensor_to_bench(echo_time, a, b, rotation_matrix):
    # In: echo time (microseconds), calibration, rotation matrix. Out: [x, y] (cm).
    r = distance(echo_time, a, b)
    sensor_vector = [r, 0.0]
    return apply(rotation_matrix, sensor_vector)


def threshold_from_knob(knob):
    # In: knob reading (0-1023). Out: distance threshold (cm).
    return 5.0 + 45.0 * knob / 1023.0


def read_line(source, replay) -> str:
    # In: input source and replay flag. Out: next line of text, or "".
    if replay:
        line = source.readline()
    else:
        line = source.readline().decode(errors="ignore")
    if isinstance(line, bytes):
        line = line.decode(errors="ignore")
    return line.strip()


def send(source, replay, command):
    # In: source, replay flag, command text. Out: none.
    if replay:
        print("  ->", command)
    else:
        source.write((command + "\n").encode())
#  dot_product([1, 2, 3], [4, 5, 6])
# a,b = calibration(ECHO_TIME_1, ECHO_TIME_2)
# print(sensor_to_bench(953, a, b, rotation(40)))

# here the main code starts
print("Replay file or port: ", end="")
name = input().strip()
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
replay = os.path.isfile(path)

if replay:
    source = open(path)
    source.readline()  # the first line is the header, skip it
else:
    import serial  # the pyserial package, installed once with: pip install pyserial
    source = serial.Serial(name, 9600, timeout=5)  # give up after 5 seconds of silence
    time.sleep(2)  # the Arduino restarts when the port opens
    source.reset_input_buffer()
    source.readline()  # the first line may be cut in half, skip it

a, b = calibration(ECHO_TIME_1, ECHO_TIME_2)
rotation_matrix = rotation(SENSOR_ANGLE)
near = False

line = read_line(source, replay)
while line != "":
    parts = line.split(",")
    if len(parts) == 2:
        echo_time = float(parts[0])
        knob = float(parts[1])
        if echo_time > 0:  # the sensor reports 0 when nothing is in range
            position = sensor_to_bench(echo_time, a, b, rotation_matrix)
            print(position)

            threshold = threshold_from_knob(knob)
            # Move away below threshold; return only after threshold + 3 cm.
            if not near and position[0] < threshold:
                near = True
                send(source, replay, "l1")
                send(source, replay, "s" + str(AWAY_ANGLE))
            elif near and position[0] > threshold + 3.0:
                near = False
                send(source, replay, "l0")
                send(source, replay, "s" + str(REST_ANGLE))
    if replay:
        time.sleep(0.05)
    line = read_line(source, replay)
source.close()
print("No more readings.")
