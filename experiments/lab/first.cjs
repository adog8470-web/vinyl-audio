const fs=require('fs'),assert=require('assert')
let src=fs.readFileSync('lab/oneboard.js','utf8')
src=src.slice(0,src.indexOf(' uart.onLineTransmit'))+' s.read=()=>((cpu.data[0x2b]>>2)&63)|((cpu.data[0x25]&3)<<6); return s }'
const code=require('esbuild').buildSync({stdin:{contents:src,resolveDir:__dirname},bundle:true,write:false,platform:'node'}).outputFiles[0].text
const mod={exports:{}};Function('module','exports',code)(mod,mod.exports)
let s=mod.exports.board(fs.readFileSync('build-first/FirstLED.ino.hex','utf8'),()=>{})
for(let v of [1,0,1,0]){s.step(s.now?1000:500);assert.equal(s.read(),v)}
console.log('AVR GPIO sequence passed')
