// Standalone Uno R3 test. D2 through D9 each feed one LED with its own 2k resistor.
void setup() {
  for (byte p=2; p<=9; ++p) {
    digitalWrite(p,LOW);
    pinMode(p,OUTPUT);
  }
  pinMode(LED_BUILTIN,OUTPUT);
}
void loop() {
  // Walk left to right, then all on, then dark.
  byte phase=(millis()/1000UL)%11;
  bool all=phase==8 || phase==9;
  for(byte i=0;i<8;i++) digitalWrite(i+2,all || i==phase);
  digitalWrite(LED_BUILTIN,all || (phase<8 && millis()%1000<150));
  delay(5);
}
