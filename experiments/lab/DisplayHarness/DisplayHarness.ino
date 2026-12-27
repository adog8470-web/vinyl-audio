const byte lamps[]={2,3,4,5,6,7,8,9,10,11,12,A0};
uint16_t frame=0,shown=0;
unsigned int brightness=100;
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
   buf[n]=0;unsigned long m,b;char tail;
   if(!strcmp(buf,"?"))Serial.println("CB6 DISPLAY");
   else if(sscanf(buf,"F %lu %lu %c",&m,&b,&tail)==2 && m<=4095 && b<=100){
    frame=m;brightness=b;lastFrame=now;linked=true;opening=false;
   }
  }
  n=0;
 }
 if(linked && now-lastFrame>1500){linked=false;frame=0;}
 if(opening && now-boot>=960)opening=false;
 uint16_t target=opening?(1UL<<((now-boot)/80)):frame;
 if(brightness<100 && micros()%4000UL>=40UL*brightness)target=0;
 if(shown!=target){
  for(byte i=0;i<12;i++)if((shown^target)&(1<<i))digitalWrite(lamps[i],(target>>i)&1);
  shown=target;
 }
 if(linked && Serial && now-ack>=200){
  ack=now;Serial.print("A ");Serial.println(frame);
 }
}
