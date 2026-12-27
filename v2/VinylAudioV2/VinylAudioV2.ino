const int DATA=2, LATCH=3, CLOCK=4, BUTTON=7;
unsigned long lastFrame=0, changedAt=0;
int rawButton=HIGH, stableButton=HIGH;
void show(byte mask) {
  digitalWrite(LATCH, LOW);
  shiftOut(DATA, CLOCK, MSBFIRST, mask);
  digitalWrite(LATCH, HIGH);
}
void setup() {
  pinMode(DATA, OUTPUT); pinMode(LATCH, OUTPUT); pinMode(CLOCK, OUTPUT);
  pinMode(BUTTON, INPUT_PULLUP);
  pinMode(5, INPUT); pinMode(6, INPUT);
  show(0); Serial.begin(115200);
}
void loop() {
  int reading=digitalRead(BUTTON);
  if(reading!=rawButton){rawButton=reading; changedAt=millis();}
  if(reading!=stableButton && millis()-changedAt>=35){
    stableButton=reading;
    if(stableButton==LOW && Serial) Serial.write('M');
  }
  if(Serial.available()) {
    byte mask=0;
    while(Serial.available()) mask=(byte)Serial.read();
    show(mask); lastFrame=millis();
  }
  if(millis()-lastFrame>500) show(0);
}
