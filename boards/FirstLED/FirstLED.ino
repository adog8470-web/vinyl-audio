// R3 standalone diagnostic: D2 and onboard L blink together.
void setup(){
  pinMode(2, OUTPUT);
  pinMode(LED_BUILTIN, OUTPUT);
}
void loop(){
  digitalWrite(2,HIGH);
  digitalWrite(LED_BUILTIN,HIGH);
  delay(1000);
  digitalWrite(2,LOW);
  digitalWrite(LED_BUILTIN,LOW);
  delay(1000);
}
