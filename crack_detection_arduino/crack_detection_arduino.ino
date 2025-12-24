/*
 * Crack Detection using FFT - 16x16 Image
 * EM5013 - Requires arduinoFFT library
 * Optimized for Arduino Uno (2KB RAM)
 */

#include <arduinoFFT.h>
#include <avr/pgmspace.h>

#define SIZE 16
#define R_CUTOFF 3
#define THRESHOLD 2000.0

// FFT buffers (use float to save RAM)
float vReal[SIZE], vImag[SIZE];
ArduinoFFT<float> FFT = ArduinoFFT<float>(vReal, vImag, SIZE, 1000);

// 16x16 smooth image stored in PROGMEM (flash memory)
const uint8_t smoothImage[SIZE][SIZE] PROGMEM = {
  {120,121,122,123,124,125,126,127,128,129,130,131,132,133,134,135},
  {121,122,123,124,125,126,127,128,129,130,131,132,133,134,135,136},
  {122,123,124,125,126,127,128,129,130,131,132,133,134,135,136,137},
  {123,124,125,126,127,128,129,130,131,132,133,134,135,136,137,138},
  {124,125,126,127,128,129,130,131,132,133,134,135,136,137,138,139},
  {125,126,127,128,129,130,131,132,133,134,135,136,137,138,139,140},
  {126,127,128,129,130,131,132,133,134,135,136,137,138,139,140,141},
  {127,128,129,130,131,132,133,134,135,136,137,138,139,140,141,142},
  {128,129,130,131,132,133,134,135,136,137,138,139,140,141,142,143},
  {129,130,131,132,133,134,135,136,137,138,139,140,141,142,143,144},
  {130,131,132,133,134,135,136,137,138,139,140,141,142,143,144,145},
  {131,132,133,134,135,136,137,138,139,140,141,142,143,144,145,146},
  {132,133,134,135,136,137,138,139,140,141,142,143,144,145,146,147},
  {133,134,135,136,137,138,139,140,141,142,143,144,145,146,147,148},
  {134,135,136,137,138,139,140,141,142,143,144,145,146,147,148,149},
  {135,136,137,138,139,140,141,142,143,144,145,146,147,148,149,150}
};

// 16x16 cracked image stored in PROGMEM (vertical crack in middle)
const uint8_t crackedImage[SIZE][SIZE] PROGMEM = {
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128},
  {128,128,128,128,128,128,220, 30, 30,220,128,128,128,128,128,128}
};

// Calculate high-frequency energy for one row from PROGMEM
float getRowEnergy(const uint8_t* rowPtr) {
  for (int i = 0; i < SIZE; i++) {
    vReal[i] = pgm_read_byte(&rowPtr[i]);
    vImag[i] = 0;
  }
  
  FFT.windowing(FFTWindow::Hamming, FFTDirection::Forward);
  FFT.compute(FFTDirection::Forward);
  
  float energy = 0;
  for (int i = R_CUTOFF; i < SIZE / 2; i++) {
    energy += vReal[i] * vReal[i] + vImag[i] * vImag[i];
  }
  return energy / SIZE;
}

// Calculate total energy for image in PROGMEM
float getImageEnergy(const uint8_t img[SIZE][SIZE]) {
  float total = 0;
  for (int r = 0; r < SIZE; r++) {
    total += getRowEnergy(img[r]);
  }
  return total / SIZE;
}

void setup() {
  Serial.begin(115200);
  delay(2000);  // Wait for Serial Monitor to connect
  
  // Calculate energies
  float e1 = getImageEnergy(smoothImage);
  float e2 = getImageEnergy(crackedImage);
  
  // Print results
  Serial.println(F("=== Crack Detection FFT ==="));
  Serial.print(F("Smooth energy: ")); Serial.println(e1);
  Serial.print(F("Cracked energy: ")); Serial.println(e2);
  Serial.print(F("Threshold: ")); Serial.println(THRESHOLD);
  Serial.println();
  Serial.print(F("Smooth: ")); Serial.println(e1 > THRESHOLD ? "CRACK" : "NO CRACK");
  Serial.print(F("Cracked: ")); Serial.println(e2 > THRESHOLD ? "CRACK" : "NO CRACK");
}

void loop() {
  delay(5000);
  Serial.println(F("\n--- Press RESET to run again ---"));
}
