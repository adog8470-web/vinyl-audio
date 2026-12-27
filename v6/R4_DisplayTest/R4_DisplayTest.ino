// V6 Center Beat board A. The R3 is independent.
const byte lamps[]={2,3,4,5,6,7,8,9,10,11,12,A0};
const byte pulse[]={0,3,6,5,4,3,2,1,0,2,4,3,2,1,0,0};
uint16_t center(byte n){
  return ((1u<<(2*n))-1u)<<(6-n);
}
void setup(){
  for(byte pin:lamps){ digitalWrite(pin,LOW);pinMode(pin,OUTPUT); }
  pinMode(LED_BUILTIN,OUTPUT);
  Serial.begin(115200);
}
void loop(){
  static int previous=-1;
  unsigned long t=millis()%20000UL;
  uint16_t mask=0;
  if(t<9000) mask=1u<<(t/750);
  else if(t<12000) mask=center(1+(t-9000)/500);
  else if(t<14000) mask=4095;
  else if(t<19000) mask=center(pulse[((t-14000)/125)%16]);
  if(mask!=previous){
    for(byte i=0;i<12;i++) digitalWrite(lamps[i],(mask>>i)&1);
    digitalWrite(LED_BUILTIN,mask==4095);
    previous=mask;
  }
  static unsigned long report=0;
  if(Serial && millis()-report>=100){
    report=millis();
    Serial.print("V6R4 ");Serial.print(t);Serial.print(' ');Serial.println(mask);
  }
  delay(2);
}
