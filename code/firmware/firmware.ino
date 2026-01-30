#include <Arduino.h>
#include <FastLED.h>
#include <Wire.h>

// --- PIN DEFINITIONS ---
#define PIN_LED_STRIP   6 
#define NUM_LEDS        30
#define BRIGHTNESS      64

// Stepper (A4988)
#define PIN_STEP        4  
#define PIN_DIR         5  
#define PIN_ENABLE      12

// MAX7219 Display
#include "LedControl.h" // Need to install LedControl library
#define PIN_DIN         8
#define PIN_CLK         9
#define PIN_CS          10
LedControl lc = LedControl(PIN_DIN, PIN_CLK, PIN_CS, 1);


// Sensors
// VEML6040 uses I2C (SDA=A4, SCL=A5 on Uno)
#define VEML6040_ADDR   0x10
#define PIN_SWITCH      2

// Globals
CRGB leds[NUM_LEDS];

void writeI2C(uint8_t address, uint8_t reg, uint8_t data) {
  Wire.beginTransmission(address);
  Wire.write(reg);
  Wire.write(data);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(115200);
  while (!Serial) { ; }

  // I2C Setup for VEML6040
  Wire.begin();
  delay(100);
  // Init VEML6040: Config Reg (0x00) -> 0x00 (Enable, IT=40ms, No Trig, Auto Mode)
  writeI2C(VEML6040_ADDR, 0x00, 0x00);

  // LED Setup
  FastLED.addLeds<WS2812B, PIN_LED_STRIP, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(BRIGHTNESS);
  FastLED.clear();
  FastLED.show();

  // Motor Setup
  pinMode(PIN_STEP, OUTPUT);
  pinMode(PIN_DIR, OUTPUT);

  // Sensor Setup
  pinMode(PIN_SWITCH, INPUT_PULLUP);

  // Display Setup
  lc.shutdown(0, false);      // Wake up
  lc.setIntensity(0, 8);      // Brightness (0-15)
  lc.clearDisplay(0);

  Serial.println("READY");
}

void moveMotor(int steps, int dir) {
  digitalWrite(PIN_DIR, dir > 0 ? HIGH : LOW);
  for (int i = 0; i < abs(steps); i++) {
    digitalWrite(PIN_STEP, HIGH);
    delayMicroseconds(1000);
    digitalWrite(PIN_STEP, LOW);
    delayMicroseconds(1000);
  }
}

uint16_t readColor(uint8_t cmd_code) {
    Wire.beginTransmission(VEML6040_ADDR);
    Wire.write(cmd_code);
    Wire.endTransmission(false);
    Wire.requestFrom(VEML6040_ADDR, 2);
    if(Wire.available() == 2) {
        uint16_t data = Wire.read(); 
        data |= (Wire.read() << 8);
        return data;
    }
    return 0;
}

void loop() {
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd.length() == 0) return;

    char type = cmd.charAt(0);
    
    if (type == 'M') {
      int steps = cmd.substring(2).toInt();
      moveMotor(steps, steps > 0 ? 1 : 0);
      Serial.println("ACK M");
    }
    else if (type == 'L') {
      int firstSpace = cmd.indexOf(' ', 2);
      int secondSpace = cmd.indexOf(' ', firstSpace + 1);
      int thirdSpace = cmd.indexOf(' ', secondSpace + 1);
      if (firstSpace > 0) {
        int idx = cmd.substring(2, firstSpace).toInt();
        int r = cmd.substring(firstSpace + 1, secondSpace).toInt();
        int g = cmd.substring(secondSpace + 1, thirdSpace).toInt();
        int b = cmd.substring(thirdSpace + 1).toInt();
        if (idx >= 0 && idx < NUM_LEDS) {
          leds[idx] = CRGB(r, g, b);
          FastLED.show();
          Serial.println("ACK L");
        }
      }
    }
    else if (type == 'S') {
      // Read RGBW
      uint16_t r = readColor(0x08);
      uint16_t g = readColor(0x09);
      uint16_t b = readColor(0x0A);
      // uint16_t w = readColor(0x0B);
      int swVal = digitalRead(PIN_SWITCH);
      
      Serial.print("R:"); Serial.print(r);
      Serial.print(",G:"); Serial.print(g);
      Serial.print(",B:"); Serial.print(b);
      Serial.print(",SW:"); Serial.println(swVal);
    }
    else if (type == 'C') {
        FastLED.clear();
        FastLED.show();
        Serial.println("ACK C");
    }
    else if (type == 'D') {
        // Format: D <text> (Max 8 chars)
        String text = cmd.substring(2);
        // Pad with spaces if needed? No, just print what we have left aligned or right?
        // Let's assume left aligned (Digit 7 is left)
        lc.clearDisplay(0);
        int len = text.length();
        for(int i=0; i<8; i++) {
             if(i < len) {
                 lc.setChar(0, 7-i, text.charAt(i), false);
             } else {
                 lc.setChar(0, 7-i, ' ', false);
             }
        }
        Serial.println("ACK D");
    }
  }
}

