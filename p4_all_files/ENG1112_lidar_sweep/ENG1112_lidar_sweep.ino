// ENG 1112 - Project 4 scanner sketch (instructor supplied, students do not edit)
// TF-Luna in I2C mode on the servo horn. Send 'g' over serial to run one sweep:
// the servo steps from 0 to 180 degrees in 2 degree steps and one line is printed per step:
//   angle_deg,distance_cm,strength
//
// Wiring
//   TF-Luna pin 1 (+5V) -> 5V, pin 2 (RXD/SDA) -> A4, pin 3 (TXD/SCL) -> A5,
//   pin 4 (GND) -> GND, pin 5 (config) -> GND to select I2C mode
//   SG90: brown -> GND, red -> 5V, orange -> pin 6
// Serial 115200 baud.

#include <Wire.h>
#include <Servo.h>

const int LIDAR_ADDR = 0x10;
const int SERVO_PIN = 6;
Servo horn;

bool readLidar(int &dist, int &strength) {
  Wire.beginTransmission(LIDAR_ADDR);
  Wire.write(0x00);
  if (Wire.endTransmission(false) != 0) return false;
  Wire.requestFrom(LIDAR_ADDR, 4);
  if (Wire.available() < 4) return false;
  int dl = Wire.read(), dh = Wire.read(), sl = Wire.read(), sh = Wire.read();
  dist = dl | (dh << 8);
  strength = sl | (sh << 8);
  return true;
}

void setup() {
  Wire.begin();
  horn.attach(SERVO_PIN);
  horn.write(0);
  Serial.begin(115200);
  Serial.println("ENG1112 scanner ready. Send g to sweep.");
}

void loop() {
  if (Serial.available() && Serial.read() == 'g') {
    horn.write(0);
    delay(600);
    for (int a = 0; a <= 180; a += 2) {
      horn.write(a);
      delay(120);
      int d = -1, s = -1;
      if (readLidar(d, s)) {
        Serial.print(a); Serial.print(","); Serial.print(d); Serial.print(","); Serial.println(s);
      } else {
        Serial.print(a); Serial.println(",-1,-1");
      }
    }
    Serial.println("END");
    horn.write(90);
  }
}
