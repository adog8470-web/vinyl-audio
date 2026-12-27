const {board}=require('./oneboard.cjs'),fs=require('fs'),assert=require('assert')
let log=[],s=board(fs.readFileSync('R3-Build/sketch/sketch.ino.hex','utf8'),x=>log.push(x))
let leds=[]
for(let i=0;i<16;i++){s.step(i?80:40);leds.push(s.led)}
console.log(leds,log.slice(-1));assert(leds.every((x,i)=>x===1<<i))
s.step(100)
s.send('F 32769 1');s.step(50);console.log(s);assert(s.led===32769&&s.usb&&s.mute)
for(let i=1;i<=10;i++){s.key(i);s.step(145);assert(log.includes('K '+i),'key '+i)}
s.key(2,3);s.step(150);assert(log.filter(x=>x.startsWith('K')).length===10)
s.step(1400)
for(let n=1;n<=12;n++){
 const pots=[50,0,(n-.5)*100/12]
 s.step(130,pots)
 if(n>1)assert.equal(s.led,(1<<n)-1)
 s.key(6);s.step(160,pots)
 let report=()=>+log.filter(x=>x.startsWith('P ')).at(-1).split(' ').at(-1)
 assert(s.timer);assert.equal(report(),n*300)
 s.step(150,[50,0,0]);assert.equal(report(),n*300)
 s.key(7);s.step(150,pots);assert(!s.timer)
 console.log('PASS',n*5,'min')
}
s.send('T 1');s.step(100);assert(!s.timer)
s.send('T 300');s.step(100);assert(s.timer)

s.send('T 0');s.step(150)
for(const mask of [0,65535,0x5555,0xaaaa,...Array.from({length:16},(_,i)=>1<<i)]){
 s.send('F '+mask+' 0');s.step(30);assert.equal(s.led,mask)
}
console.log(s.scans,s.overlaps,s.unsafe,s.maxGap)
assert(s.scans>10000&&s.overlaps===0&&s.unsafe===0&&s.maxGap<1.3)


s.send('T 0');s.step(100)
for(let i=0;i<200;i++){
 let mask=i*7919&65535
 s.send('F '+mask+' '+(i%2));s.step(12);if(s.led!==mask)console.log("at 12ms",i,s.led,mask);s.step(9)
 assert.equal(s.led,mask);assert.equal(s.mute,!!(i%2))
}
assert(!s.overlaps&&!s.unsafe);console.log('200 frames OK',s.scans,s.maxGap)

