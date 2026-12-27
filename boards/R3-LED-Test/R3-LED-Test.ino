#if !defined(__AVR_ATmega328P__)
#error Uno R3 only
#endif
const byte rows[]={A1,A3,A4,A5};
void latch(byte data){
  digitalWrite(4,LOW);
  shiftOut(2,3,MSBFIRST,data);
  digitalWrite(4,HIGH);
}
void setup(){
  Serial.begin(115200);
  for(byte r:rows){pinMode(r,INPUT);digitalWrite(r,LOW);}
  for(byte d=2;d<=4;d++)pinMode(d,OUTPUT);
  pinMode(LED_BUILTIN,OUTPUT);
  latch(0);
  Serial.println(F("R3-LED-TEST"));
}
void loop(){
  static int previous=-1;
  unsigned long t=millis()%25000UL;
  byte phase=t/1000;
  bool all=phase>=20&&phase<23;
  if(previous!=phase){
    Serial.print(F("LED "));
    if(phase<20)Serial.println(phase+1);
    else if(all)Serial.println(F("ALL"));
    else Serial.println(F("OFF"));
    previous=phase;
  }
  digitalWrite(LED_BUILTIN,all||(phase<20&&t%1000<120));
  unsigned long mask=all?0xfffffUL:(phase<20?1UL<<phase:0UL);
  byte status=(mask>>12)&0xf0;
  for(byte r:rows){
    byte bits=mask&15;
    latch(status|bits);
    pinMode(r,OUTPUT);
    delayMicroseconds(960);
    pinMode(r,INPUT);
    mask>>=4;
  }
}

