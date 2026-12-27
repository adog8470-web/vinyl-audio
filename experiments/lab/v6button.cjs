const fs=require('fs'),assert=require('assert')
let src=fs.readFileSync('lab/oneboard.js','utf8')
src=src.slice(0,src.indexOf(' for(let i=0;i<4;i++)B.setPin'))+`
s.keys=m=>{for(let i=0;i<4;i++)D.setPin(2+i,!(m&(1<<i)))}
s.lamps=()=>((cpu.data[0x2b]>>6)&3)|((cpu.data[0x25]&3)<<2)
return s}`
const code=require('esbuild').buildSync({stdin:{contents:src,resolveDir:__dirname},bundle:true,write:false,platform:'node'}).outputFiles[0].text
const mod={exports:{}};Function('module','exports',code)(mod,mod.exports)
let s=mod.exports.board(fs.readFileSync('build-v6-test/R3_ButtonTest.ino.hex','utf8'),()=>{})
s.keys(0);s.step(100);assert.equal(s.lamps(),15)
for(let i=1;i<=15;i++){s.keys(i);s.step(10);assert.equal(s.lamps(),15);s.step(40);assert.equal(s.lamps(),0);s.keys(0);s.step(50);assert.equal(s.lamps(),15)}
console.log('All 15 masks, debounce and release passed')
