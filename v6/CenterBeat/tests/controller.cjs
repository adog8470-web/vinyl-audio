// Pass the compiled .hex and the path to avr8js. No USB access.
const fs=require('fs'),assert=require('assert'),A=require(process.argv[3])
const program=new Uint16Array(16384),bytes=new Uint8Array(program.buffer)
for(const line of fs.readFileSync(process.argv[2],'utf8').trim().split(/\r?\n/)){
 if(line.slice(7,9)!=='00')continue
 const address=parseInt(line.slice(3,7),16)
 for(let i=0;i<parseInt(line.slice(1,3),16);i++)bytes[address+i]=parseInt(line.slice(9+2*i,11+2*i),16)
}
const cpu=new A.CPU(program),B=new A.AVRIOPort(cpu,A.portBConfig),C=new A.AVRIOPort(cpu,A.portCConfig),D=new A.AVRIOPort(cpu,A.portDConfig)
for(const cfg of [A.timer0Config,A.timer1Config,A.timer2Config])new A.AVRTimer(cpu,cfg)
const adc=new A.AVRADC(cpu,A.adcConfig),uart=new A.AVRUSART(cpu,A.usart0Config,16000000)
let rx=[],tx=''
uart.onLineTransmit=str=>rx.push(str.trim())
function tick(ms,keys=0){
 for(let k=0;k<4;k++)D.setPin(k+2,!(keys&(1<<k)))
 const until=cpu.cycles+16000*ms
 while(cpu.cycles<until){
  if(tx&&!uart.rxBusy&&uart.writeByte(tx.charCodeAt(0)))tx=tx.slice(1)
  A.avrInstruction(cpu);cpu.tick()
 }
}
const lights=()=>((cpu.data[0x2b]>>6)&3)|((cpu.data[0x25]&3)<<2)
tick(100);tx='?\n';tick(50);assert.deepEqual(rx,['CB6 CONTROL'])
for(let i=0;i<16;i++){tx='S '+i+'\n';tick(25);assert.equal(lights(),i)}
for(let i=1;i<=12;i++){
 adc.channelValues[0]=5*(i-.5)/12;tick(110)
 assert.equal(rx.filter(l=>l.startsWith('B ')).at(-1),'B '+i)
}
function poll(){tx='S 1\n';tick(65)}
function tap(k=1,ms=85){tick(ms,k);tick(90)}
for(let i=1;i<=3;i++){poll();for(let j=0;j<i;j++)tap();tick(410)}
for(let k of [2,4,8]){poll();tap(k)}
for(let k of [2,4]){poll();tap(k,900)}
poll();tap(3);tap(1,12);tick(500)
assert.deepEqual(rx.filter(l=>l.startsWith('K ')),['K PLAY','K NEXT','K PREV','K TIMER','K MODE','K MUTE','K PAUSE_TIMER','K EXTRA'])
tick(1700);assert.equal(lights(),0)
console.log('Compiled R3 emulator: correct gestures, flags, dial, chord and bounce rejection, timeout.')

