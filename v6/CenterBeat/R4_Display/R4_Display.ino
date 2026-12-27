// Center Beat V6 / Board A. Bit zero is the left red LED.
#if !defined(ARDUINO_UNOR4_MINIMA) && !defined(ARDUINO_MINIMA)
#error Select Arduino UNO R4 Minima
#endif
const byte lamps[]={2,3,4,5,6,7,8,9,10,11,12,A0};
uint16_t frame=0,shown=0;
unsigned int brightness=100;
uint16_t duty[12];
uint32_t lastFrame=0,ack=0,boot=0;
bool linked=false,opening=true;
void setup(){
 for(byte p:lamps){digitalWrite(p,LOW);pinMode(p,OUTPUT);}
 Serial.begin(115200);boot=millis();
}
void loop(){
 uint32_t now=millis();
 static char buf[28];static byte n=0;
 for(byte i=0;i<48 && Serial.available();i++){
  char c=Serial.read();
  if(c=='\r')continue;
  if(c!='\n'){if(n<sizeof(buf))buf[n++]=c;continue;}
  if(n<sizeof(buf)){
   buf[n]=0;unsigned long m,b;char tail,levels[13]={0};
   if(!strcmp(buf,"?"))Serial.println("CB6 DISPLAY");
   else {
    int fields=sscanf(buf,"F %lu %lu %12[0-9a-f] %c",&m,&b,levels,&tail);
    if((fields==2 || (fields==3 && strlen(levels)==12)) && m<=4095 && b<=100){
     for(byte j=0;j<12;j++){
      char h=levels[j];
      byte dim=fields==2?0:(h<='9'?h-'0':h-'a'+10);
      duty[j]=40UL*b*(15-dim)/15;
     }
    frame=m;brightness=b;lastFrame=now;linked=true;opening=false;
    }
   }
  }
  n=0;
 }
 if(linked && now-lastFrame>1500){linked=false;frame=0;}
 if(opening && now-boot>=960)opening=false;
 uint16_t target=opening?(1UL<<((now-boot)/80)):frame;
 uint32_t phase=micros()%4000UL;
 if(phase>=40UL*brightness)target=0;
 else if(phase>=8UL*brightness)target&=~0x060U; // D7 and D8 at one fifth duty
 if(linked && target){
  for(byte j=0;j<12;j++)if(phase>=duty[j])target&=~(1U<<j);
 }
 if(shown!=target){
  for(byte i=0;i<12;i++)if((shown^target)&(1<<i))digitalWrite(lamps[i],(target>>i)&1);
  shown=target;
 }
 if(linked && Serial && now-ack>=200){
  ack=now;Serial.print("A ");Serial.println(frame);
 }
}
