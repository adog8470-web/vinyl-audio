// Adapted display logic on AVR only, not a native R4 test.
const fs=require('fs'),assert=require('assert'),A=require(process.argv[3])
const prog=new Uint16Array(16384),bytes=new Uint8Array(prog.buffer)
for(const line of fs.readFileSync(process.argv[2],'utf8').trim().split(/\r?\n/)){
 if(line.slice(7,9)!=='00')continue
 let off=parseInt(line.slice(3,7),16)
 for(let i=0;i<parseInt(line.slice(1,3),16);i++)bytes[off+i]=parseInt(line.slice(9+2*i,11+2*i),16)
}
const cpu=new A.CPU(prog)
for(let port of [A.portBConfig,A.portCConfig,A.portDConfig])new A.AVRIOPort(cpu,port)
for(let cfg of [A.timer0Config,A.timer1Config,A.timer2Config])new A.AVRTimer(cpu,cfg)
const uart=new A.AVRUSART(cpu,A.usart0Config,16000000),lines=[]
uart.onLineTransmit=s=>lines.push(s.trim())
function step(ms,str=''){
 const end=cpu.cycles+16000*ms
 while(cpu.cycles<end){
  if(str&&!uart.rxBusy&&uart.writeByte(str.charCodeAt(0)))str=str.slice(1)
  A.avrInstruction(cpu);cpu.tick()
 }
 return ((cpu.data[0x2b]>>2)&63)|((cpu.data[0x25]&31)<<6)|((cpu.data[0x28]&1)<<11)
}
for(let i=0;i<12;i++)assert.equal(step(i?80:40),1<<i)
step(100,'?\n')
assert(lines.includes('CB6 DISPLAY'))
for(let m of [31,96,4095,2049,0,144,...Array.from({length:12},(_,i)=>1<<i)]){
 assert.equal(step(30,'F '+m+' 100\n'),m)
}
assert.equal(step(250,'F 4096 99\n'),2048)
assert(lines.includes('A 2048'))
assert.equal(step(1600),0)
assert.equal(step(100,'F 4095 0\n'),0)
console.log('Display logic on AVR surrogate: startup, bit order, ACK, invalid mask, stale timeout and zero brightness OK')

