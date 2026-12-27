const {board}=require('./oneboard.cjs'),fs=require('fs'),assert=require('assert')
const s=board(fs.readFileSync('build-led/R3-LED-Test.ino.hex','utf8'),()=>{})
for(let i=0;i<=25;i++){
 s.step(i?1000:400)
 const actual=s.led+65536*(+s.usb+2*s.timer+4*s.mute+8*s.alarm)
 assert.equal(actual,i===25?1:i<20?2**i:i<23?1048575:0)
}
assert(s.scans>15000&&!s.overlaps&&!s.unsafe)
console.log('20 singles, all, blank, repeat OK',s.scans)
