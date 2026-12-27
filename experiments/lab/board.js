import * as A from 'avr8js'
export function board(hex,emit){
 const program=new Uint16Array(16384),bytes=new Uint8Array(program.buffer)
 for(const line of hex.trim().split(/\r?\n/)){
  if(line.slice(7,9)!=='00')continue
  const addr=parseInt(line.slice(3,7),16)
  for(let i=0;i<parseInt(line.slice(1,3),16);i++)bytes[addr+i]=parseInt(line.slice(9+2*i,11+2*i),16)
 }
 const cpu=new A.CPU(program),B=new A.AVRIOPort(cpu,A.portBConfig),C=new A.AVRIOPort(cpu,A.portCConfig),D=new A.AVRIOPort(cpu,A.portDConfig)
 for(const cfg of [A.timer0Config,A.timer1Config,A.timer2Config])new A.AVRTimer(cpu,cfg)
 const adc=new A.AVRADC(cpu,A.adcConfig),uart=new A.AVRUSART(cpu,A.usart0Config,16000000)
 let shift=0,q='',pending=[],until=0
 const s={led:0,usb:false,timer:false,mute:false,alarm:false,edges:0,now:0,
  send(msg){q+=msg+'\n'},
  key(...keys){pending=keys;until=cpu.cycles+1200000},
  step(ms,pots=[50,50,0]){
   pots.forEach((x,i)=>adc.channelValues[i]=x*.05)
   const stop=cpu.cycles+ms*16000
   while(cpu.cycles<stop){
    if(q&&!uart.rxBusy&&uart.writeByte(q.charCodeAt(0)))q=q.slice(1)
    A.avrInstruction(cpu);cpu.tick()
   }
   s.now=cpu.cycles/16000
  }}
 uart.onLineTransmit=str=>emit(str.trim())
 for(let i=0;i<4;i++)B.setPin(i,true)
 D.addListener((v,prev)=>{
  if((v&8)&&!(prev&8))shift=((shift<<1)|((v>>2)&1))&65535
  if((v&16)&&!(prev&16))s.led=shift
  if(pending.length){
   const row=cpu.data[0x2a]>>5
   for(let i=0;i<4;i++)B.setPin(i,cpu.cycles>=until||!pending.some(k=>(k-1)%4===i&&(row&(1<<Math.floor((k-1)/4)))))
   if(cpu.cycles>=until)pending=[]
  }
 })
 B.addListener((v,p)=>{s.usb=!!(v&32);if((v^p)&16)s.edges++})
 C.addListener(v=>{s.timer=!!(v&8);s.mute=!!(v&16);s.alarm=!!(v&32)})
 return s
}
