// Twin8: ATmega328P Uno R3, 16 MHz. Frame low byte = upper row.
const byte returns[]={10,11,12,A0};
const byte keys[]={A1,A2,A3,A4},events[]={1,2,3,5};
unsigned long received=0,lastChange=0,flash=0;
bool linked=false,armed=false,showKey=false;
byte previous=0,keyNumber=0;
uint16_t frame=0;
void setup(){
 Serial.begin(115200);
 for(byte p:returns){digitalWrite(p,LOW);pinMode(p,INPUT);}
 for(byte p:keys)pinMode(p,INPUT_PULLUP);
 for(byte p=2;p<=9;p++){digitalWrite(p,LOW);pinMode(p,OUTPUT);}
}
void serialInput(unsigned long t){
 static char buf[24];static byte n=0;
 for(byte count=0;count<32&&Serial.available();count++){
  char c=Serial.read();
  if(c=='\r')continue;
  if(c!='\n'){if(n<sizeof(buf))buf[n++]=c;continue;}
  if(n<sizeof(buf)){
   buf[n]=0;unsigned long a,b;char tail;
   if(!strcmp(buf,"?"))Serial.println("VINYL5");
   else if(sscanf(buf,"F %lu %lu %c",&a,&b,&tail)==2&&a<=65535&&b<=1){
    linked=true;received=t;frame=a;showKey=false;
   }
  }n=0;
 }
}
void buttons(unsigned long t){
 byte mask=0;
 for(byte i=0;i<4;i++)if(!digitalRead(keys[i]))mask|=1<<i;
 if(mask!=previous){previous=mask;lastChange=t;}
 if(mask&(mask-1))armed=false;
 if(t-lastChange<35)return;
 if(!mask){armed=true;return;}
 if(!armed)return;
 armed=false;
 for(byte i=0;i<4;i++)if(mask==(1<<i)){
  Serial.print("K ");Serial.println(events[i]);keyNumber=i;flash=t;showKey=true;
 }
}
void loop(){
 unsigned long t=millis();
 serialInput(t);buttons(t);
 if(t-received>1500)linked=false;
 if(t-flash>650)showKey=false;
 byte phase=(t/450)%22;
 uint16_t image=linked?frame:showKey?uint16_t(15UL<<(4*keyNumber)):phase<16?uint16_t(1UL<<phase):phase<20?65535:0;
 for(byte r=0;r<2;r++){
  for(byte k=0;k<8;k++)digitalWrite(2+k,(image>>k)&1);
  pinMode(returns[2*r],OUTPUT);pinMode(returns[2*r+1],OUTPUT);
  delayMicroseconds(1000);
  pinMode(returns[2*r],INPUT);pinMode(returns[2*r+1],INPUT);
  image>>=8;
 }
}
