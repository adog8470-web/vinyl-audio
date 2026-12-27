const fs=require('fs'),read=f=>fs.readFileSync(f,'utf8')
const js=require('esbuild').buildSync({entryPoints:['lab/ui.js'],bundle:true,minify:true,write:false,define:{HEX:JSON.stringify(read('V5/sketch/sketch.ino.hex'))}}).outputFiles[0].text
fs.writeFileSync('V5/Simulator.html',read('lab/page.html').replace('/*BUNDLE*/',()=> '/*'+read('lab/node_modules/avr8js/LICENSE')+'*/'+js))
