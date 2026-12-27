const int DATA=2, LATCH=3, CLOCK=4;
unsigned long lastFrame=0;
void show(byte mask) {
  digitalWrite(LATCH, LOW);
  shiftOut(DATA, CLOCK, MSBFIRST, mask);
  digitalWrite(LATCH, HIGH);
}
void setup() {
  pinMode(DATA, OUTPUT); pinMode(LATCH, OUTPUT); pinMode(CLOCK, OUTPUT);
  pinMode(5, INPUT); pinMode(6, INPUT);
  show(0);
  Serial.begin(115200);
}
void loop() {
  if (Serial.available()) {
    byte mask=0;
    while (Serial.available()) mask=(byte)Serial.read();
    show(mask); lastFrame=millis();
  }
  if (millis()-lastFrame>500) show(0);
}
