// ELEGOO Uno R3, single SN74HC595N prototype.
// Only the four status lights and the built-in L light should blink.
const byte DATA_PIN = 2;
const byte CLOCK_PIN = 3;
const byte LATCH_PIN = 4;

void setLights(bool on) {
  digitalWrite(LATCH_PIN, LOW);
  shiftOut(DATA_PIN, CLOCK_PIN, MSBFIRST, on ? 0xF0 : 0x00);
  digitalWrite(LATCH_PIN, HIGH);
  digitalWrite(LED_BUILTIN, on);
}

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  pinMode(DATA_PIN, OUTPUT);
  pinMode(CLOCK_PIN, OUTPUT);
  pinMode(LATCH_PIN, OUTPUT);
  setLights(false);
}

void loop() {
  setLights(true);
  delay(1000);
  setLights(false);
  delay(1000);
}
