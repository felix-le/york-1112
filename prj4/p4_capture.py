# ENG 1112 - Project 4 - capture one sweep from the Arduino into a CSV file
# Close the Serial Monitor first: only one program can use the port at a time.
# Run this file. It asks for the port (for example COM3) and for the name of the file to save.

import os
import sys
import time
import serial  # the pyserial package, installed once with: pip install pyserial

if len(sys.argv) == 3:  # the port and the file name may also follow the command: python p4_capture.py COM3 team_scan_A.csv
    port = sys.argv[1]
    file_name = sys.argv[2]
else:
    print("Port: ", end="")
    port = input()
    print("Save the sweep as: ", end="")
    file_name = input()

if os.path.exists(file_name):  # a second sweep saved under the first one's name would wipe it out
    print(file_name, "exists already. Type y to replace it: ", end="")
    if input() != "y":
        print("Nothing captured. Run the script again with another file name.")
        sys.exit()

arduino = serial.Serial(port, 115200, timeout=2)
time.sleep(2)  # the Arduino restarts when the port opens
arduino.reset_input_buffer()
arduino.write(b"g")  # the sketch starts one sweep when it receives the letter g
rows = ["angle_deg,distance_cm,strength"]
deadline = time.monotonic() + 60  # a sweep takes about 15 seconds. If END never comes, stop and say so.
while True:
    line = arduino.readline().decode(errors="ignore").strip()
    if line == "END":
        break
    if line.count(",") == 2 and not line.startswith("ENG"):
        rows += [line]
    if time.monotonic() > deadline:
        print("No END from the Arduino after 60 seconds. Check the port, the wiring and that the Serial Monitor is closed.")
        break
arduino.close()
target = open(file_name, "w")
target.write("\n".join(rows) + "\n")
target.close()
print("Saved", len(rows) - 1, "readings to", file_name)
if len(rows) - 1 != 91:
    print("A full sweep has 91 readings. Capture this one again.")
