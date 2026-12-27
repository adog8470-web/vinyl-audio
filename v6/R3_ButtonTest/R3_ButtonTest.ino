// VinylAudio V6 Board B. Active-low buttons D2..5. Active-high LEDs D6..9.
const byte keys[]={2,3,4,5};
const byte lamps[]={6,7,8,9,LED_BUILTIN};
byte stable=255,previous=255;
unsigned long changed=0,report=0;
void setup(){
 Serial.begin(115200);
 for(byte p:keys)pinMode(p,INPUT_PULLUP);
 for(byte p:lamps)pinMode(p,OUTPUT);
}
void loop(){
 unsigned long now=millis();
 byte pressed=0;
 for(byte i=0;i<4;i++)if(digitalRead(keys[i])==LOW)pressed|=1<<i;
 if(previous!=pressed){previous=pressed;changed=now;}
 if(now-changed>=30 && (pressed!=stable || now-report>=1000)){
  stable=pressed;report=now;
  for(byte p:lamps)digitalWrite(p,stable?LOW:HIGH);
  Serial.print(F("V6-R3 keys="));Serial.print(stable);
  Serial.println(stable?F(" command=OFF"):F(" command=ON"));
 }
}
