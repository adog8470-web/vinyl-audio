const fs=require('fs'),read=f=>fs.readFileSync(f,'utf8')
const js=require('esbuild').buildSync({entryPoints:['lab/oneui.js'],bundle:true,minify:true,write:false,define:{HEX:JSON.stringify(read('R3-OneChip/sketch/sketch.ino.hex'))}}).outputFiles[0].text
fs.writeFileSync('R3-OneChip/Simulator.html',read('lab/page.html').replace('UNO R3','R3 • ONE CHIP').replace('/*BUNDLE*/',()=> '/*'+read('lab/node_modules/avr8js/LICENSE')+'*/'+js))
