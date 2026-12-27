const {board}=require('./oneboard.cjs'),fs=require('fs'),assert=require('assert')
const mode=process.argv[2],hex=fs.readFileSync('R3-Build/sketch/sketch.ino.hex','utf8')
let last=301,steps=0
let alarms=0;const s=board(hex,line=>{if(line==="ALARM")alarms++;if(line.startsWith('P ')&&s.timer){let x=+line.split(' ').at(-1);if(x&&x!==last){assert.equal(x,last-1);last=x;steps++}}})
s.step(1500);s.key(6);s.step(200);assert(s.timer)
for(let i=0;i<299;i++){s.step(1000);assert(s.timer&&!s.alarm&&!s.edges);if(i%60===59)console.log('elapsed',i+1)}
while(!s.alarm&&s.now<302000)s.step(2)
assert(s.alarm&&!s.timer&&alarms===1&&steps===300)
const start=s.now;assert(Math.abs(start-301536)<10)
s.step(25);assert.equal(s.led,65535)
if(mode==='clear'){s.key(7);s.step(130);assert.equal(s.edges,0)}
else {s.step(200);assert.equal(s.edges,0);assert(!s.led);s.step(29700);assert(s.alarm);while(s.alarm&&s.now<start+30100)s.step(2);assert(Math.abs(s.now-start-30000)<6);assert.equal(s.edges,0)}
assert(!s.alarm&&!s.timer);s.step(1000);assert(!s.alarm&&!s.timer&&!s.led&&!s.unsafe&&!s.overlaps)
assert.equal(alarms,1);let result={alarms,mode,steps,start,end:s.now-1000,edges:s.edges,scans:s.scans,overlaps:s.overlaps,unsafe:s.unsafe}
console.log(result);fs.writeFileSync('R3-Build/Review/Alarm-'+mode+'.json',JSON.stringify(result,null,2))
