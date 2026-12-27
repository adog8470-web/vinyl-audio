const fs=require('fs'),assert=require('assert')
let src=fs.readFileSync('lab/oneboard.js','utf8')
src=src.slice(0,src.indexOf(' for(let i=0;i<4;i++)B.setPin'))+`
s.press=mask=>{for(let i=0;i<4;i++)C.setPin(i+1,!(mask&(1<<i)))}
s.press(0);s.bad=0;s.held=0;s.scans=0
function monitor(){
 let banks=(cpu.data[0x24]>>2&7)|((cpu.data[0x27]&1)<<3)
 let val=((cpu.data[0x2b]>>2)&63)|((cpu.data[0x25]&3)<<6)
 if(((banks&3)&&(banks&12))||(banks&s.held&&val!==s.prev)||(cpu.data[0x25]&28)||(cpu.data[0x28]&1))s.bad++
 s.held=banks;s.prev=val
 if(banks===3||banks===12){s.scans++;s.led=banks===3?(s.led&65280)|val:(s.led&255)|(val<<8)}
}
B.addListener(monitor);D.addListener(monitor);C.addListener(monitor);return s}`
const code=require('esbuild').buildSync({stdin:{contents:src,resolveDir:__dirname},bundle:true,write:false,platform:'node'}).outputFiles[0].text
const mod={exports:{}};Function('module','exports',code)(mod,mod.exports)
let log=[],s=mod.exports.board(fs.readFileSync('build-twin/Twin8.ino.hex','utf8'),x=>log.push(x))
for(let i=0;i<22;i++){s.step(i?450:200);assert.equal(s.led,i<16?1<<i:i<20?65535:0)}
for(let i=1;i<16;i++){s.press(i);s.step(95);s.press(0);s.step(65)}
console.log(log);assert.deepEqual(log,['K 1','K 2','K 3','K 5'])
s.send('?');s.step(50);assert(log.includes('VINYL5'))
for(let i=0;i<200;i++){let v=i*7919&65535;s.send('F '+v+' 0');s.step(21);assert.equal(s.led,v)}
console.log('row samples',s.scans,'errors',s.bad);assert.equal(s.bad,0)
