// Center Beat V6 / Board B. Host sends S flags. No HID commands.
#if !defined(__AVR_ATmega328P__)
#error Select Arduino Uno R3
#endif
const byte buttons[] = {2,3,4,5}, indicators[] = {6,7,8,9};
byte flags=0, raw=0, stable=0, taps=0, selection=0;
bool active=false, armed=false, blocked=false;
uint32_t lastHost=0, lastReport=0, changed=0, pressed=0, released=0;
int dial=0;

void sendEvent(const char *name){
 if(active){ Serial.print(F("K ")); Serial.println(name); }
}
void pollHost(uint32_t now){
 static char buf[16]; static byte n=0;
 for(byte i=0;i<32 && Serial.available();i++){
  char c=Serial.read();
  if(c=='\r')continue;
  if(c!='\n'){if(n<sizeof(buf))buf[n++]=c;continue;}
  if(n<sizeof(buf)){
   buf[n]=0; unsigned int a; char tail;
   if(!strcmp(buf,"?")) Serial.println(F("CB6 CONTROL"));
   else if(sscanf(buf,"S %u %c",&a,&tail)==1 && a<=15){
    flags=a;active=true;lastHost=now;
   }
  }
  n=0;
 }
 if(active && now-lastHost>1600){flags=0;active=false;taps=0;armed=false;blocked=true;}
}
void flushTaps(){
 if(taps==1)sendEvent("PLAY");
 if(taps==2)sendEvent("NEXT");
 if(taps==3)sendEvent("PREV");
 taps=0;
}
void scanKeys(uint32_t now){
 byte sample=0;
 for(byte i=0;i<4;i++) if(!digitalRead(buttons[i]))sample|=1<<i;
 if(sample!=raw){raw=sample;changed=now;}
 if(sample&(sample-1)){blocked=true;taps=0;}
 if(!active){armed=false;blocked=true;taps=0;}
 if(taps && stable==0 && now-released>=350 && (raw!=1 || changed-released>=350))flushTaps();
 if(now-changed<30)return;
 if(!raw && !stable && active){armed=true;blocked=false;}
 if(raw==stable)return;
 byte old=stable;stable=raw;
 if(stable){
  if(old || !armed)blocked=true;
  if(stable!=1 && taps)flushTaps();
  pressed=now;armed=false;return;
 }
 if(!blocked && active){
  bool held=now-pressed>=800;
  switch(old){
   case 1: released=now;if(++taps==3)flushTaps();break;
   case 2: sendEvent(held?"PAUSE_TIMER":"TIMER");break;
   case 4: sendEvent(held?"EXTRA":"MODE");break;
   case 8: sendEvent("MUTE");break;
  }
 }
 blocked=false;armed=active;
}
void setup(){
 Serial.begin(115200);
 for(byte p:buttons)pinMode(p,INPUT_PULLUP);
 for(byte p:indicators){digitalWrite(p,LOW);pinMode(p,OUTPUT);}
 dial=analogRead(A0);
}
void loop(){
 uint32_t now=millis();
 pollHost(now);
 if(now-lastReport>=50){
  lastReport=now;
  dial=(analogRead(A0)+analogRead(A0)+analogRead(A0)+analogRead(A0))/4;
  byte v=1+12L*dial/1024;
  // Four ADC counts of hysteresis on each side of a five-minute boundary.
  if(!selection || (v>selection && 12L*dial>=1024L*selection+48)
    || (v<selection && 12L*dial<1024L*(selection-1)-48))selection=v;
  if(active){Serial.print(F("B "));Serial.println(selection);Serial.print(F("P "));Serial.println(dial);}
 }
 scanKeys(now);
 analogWrite(indicators[0],(flags&1)?2:0);
 for(byte i=1;i<4;i++)digitalWrite(indicators[i],(flags>>i)&1);
}

