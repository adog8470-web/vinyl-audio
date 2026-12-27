#pragma once
#include <Arduino.h>
const byte dataPin=2, clockPin=3, latchPin=4, soundPin=12;
#if !defined(__AVR_ATmega328P__)
#error This prototype requires a 16 MHz Uno R3 ATmega328P
#endif
#include <util/atomic.h>
volatile uint16_t desired=0;
volatile byte statusLights=0;
const byte rowMasks[]={_BV(PC1),_BV(PC3),_BV(PC4),_BV(PC5)};
const byte rowBits=0x3A;
uint16_t frame=0;
uint32_t linkAt,started,duration,alarmAt,bootAt,lastReport;
bool linked=false,muted=false,running=false,alarmOn=false,demo=false,booting=true;
int knobs[2];
byte blocks=1;
bool initialized=false;
uint32_t previewAt;
bool preview=false;
void sampleKnobs(uint32_t t){
 analogRead(A0);knobs[0]=analogRead(A0);
 analogRead(A2);int raw=analogRead(A2);knobs[1]=raw;
 byte next=1+raw*12UL/1024;
 if(initialized && next!=blocks){
  // Four ADC counts of hysteresis on either side of a boundary.
  if(next>blocks && raw*12L<blocks*1024L+48)return;
  if(next<blocks && raw*12L>=(blocks-1)*1024L-48)return;
  if(!running&&!alarmOn){preview=true;previewAt=t;}
 }
 blocks=next;initialized=true;
}
// Timer1 CTC at 1 kHz. Float all LED returns before changing columns.
ISR(TIMER1_COMPA_vect){
 static byte row=0;
 static uint16_t image;
 DDRC &= ~rowBits;
 if(!row) image=desired;
 byte out=(image&15)|statusLights;
 image>>=4;
 // Bound interrupt latency below a UART character. Leave D0, D1 and key rows alone.
 PORTD &= ~_BV(PD4);
 for(byte m=128;m;m>>=1){
  if(out&m)PORTD|=_BV(PD2);else PORTD&=~_BV(PD2);
  PORTD|=_BV(PD3);
  PORTD&=~_BV(PD3);
 }
 PORTD|=_BV(PD4);
 DDRC |= rowMasks[row];
 row=(row+1)&3;
}
void panelInit(){
 Serial.begin(115200);
 for(byte i=2;i<=4;i++)pinMode(i,OUTPUT);
 DDRC &= ~rowBits;
 PORTC &= ~rowBits;
 digitalWrite(latchPin,LOW);
 shiftOut(dataPin,clockPin,MSBFIRST,0);
 digitalWrite(latchPin,HIGH);
 for(byte i=5;i<=11;i++)pinMode(i,INPUT); // external column pulls
 ATOMIC_BLOCK(ATOMIC_RESTORESTATE){
  TCCR1A=0;TCCR1B=0;TCNT1=0;OCR1A=249;
  TIFR1=_BV(OCF1A);TIMSK1=_BV(OCIE1A);
  TCCR1B=_BV(WGM12)|_BV(CS11)|_BV(CS10);
 }
 pinMode(soundPin,OUTPUT);
 bootAt=millis();
}
int matrix(){
 int key=0;
 for(byte r=0;r<3;r++){
  digitalWrite(5+r,LOW);pinMode(5+r,OUTPUT);
  delayMicroseconds(40);
  for(byte c=0;c<4;c++)if(!digitalRead(8+c))key=key?-1:1+4*r+c;
  pinMode(5+r,INPUT);
 }
 return key>10?-1:key;
}
void timerStart(uint32_t seconds,uint32_t t){
 running=seconds>0;duration=seconds*1000UL;started=t;alarmOn=false;
}
void buttons(uint32_t t){
 static int last=0;static bool armed=false;static uint32_t change=0;
 int k=matrix();
 if(k!=last){change=t;last=k;}
 if(k<0)armed=false;
 if(t-change<35)return;
 if(k==0){armed=true;return;}
 if(!armed)return;
 armed=false;
 if(k==6)timerStart(running||alarmOn?0:blocks*300UL,t);
 if(k==7)timerStart(0,t);
 if(k==9){booting=true;bootAt=t;}
 Serial.print("K ");Serial.println(k);
}
void receiveFrame(uint32_t t){
 static char buf[40];static byte n=0;
 for(int i=0;i<64&&Serial.available();i++){
  char c=Serial.read();
  if(c=='\r')continue;
  if(c!='\n'){if(n<sizeof(buf))buf[n++]=c;continue;}
  if(n<sizeof(buf)){
   buf[n]=0;unsigned long a,b;char tail;
   if(sscanf(buf,"F %lu %lu %c",&a,&b,&tail)==2&&a<=65535&&b<=1){
    frame=a;muted=b;linked=true;linkAt=t;demo=false;
   }else if(sscanf(buf,"T %lu %c",&a,&tail)==1&&a<=3600&&a%300==0)timerStart(a,t);
   else if(!strcmp(buf,"D")){demo=!demo;linked=false;muted=false;}
   else if(!strcmp(buf,"?"))Serial.println("VINYL5");
  } n=0;
 }
}
void panelTick(){
 uint32_t t=millis();
 receiveFrame(t);
 if(linked&&t-linkAt>1500){linked=false;muted=false;frame=0;}
 if(t-lastReport>=50){
  lastReport=t;
  sampleKnobs(t);
  if(Serial){
   Serial.print("P ");
   for(int k:knobs){Serial.print(k);Serial.print(' ');}
   Serial.println(running?(duration-(t-started<duration?t-started:duration)+999)/1000:0);
  }
 }
 buttons(t);
 if(running&&t-started>=duration){running=false;alarmOn=true;alarmAt=t;}
 if(alarmOn&&t-alarmAt>=30000)alarmOn=false;
 bool pulse=alarmOn&&(t-alarmAt)%800<180;
#ifdef WOKWI_PIEZO
 static bool prior=false;
 if(pulse!=prior){if(pulse)tone(soundPin,2200);else noTone(soundPin);prior=pulse;}
#else
 digitalWrite(soundPin,pulse);
#endif
 statusLights=((linked||demo)?16:0)|(running?32:0)|(muted?64:0)|(alarmOn?128:0);
 if(t-bootAt>=1280)booting=false;
 uint16_t v=demo?uint16_t(1UL<<((t/180)%16)):(linked?frame:0);
 if(preview&&(t-previewAt>=1800||running||alarmOn))preview=false;
 if(preview)v=(1UL<<blocks)-1;
 if(booting)v=uint16_t(1UL<<((t-bootAt)/80));
 if(alarmOn)v=pulse?65535:0;
 ATOMIC_BLOCK(ATOMIC_RESTORESTATE){desired=v;}
}

