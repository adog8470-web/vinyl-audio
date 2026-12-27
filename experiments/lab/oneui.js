import {board} from './oneboard'
const $=id=>document.getElementById(id),names=['Mode','Mute','Play / pause','Previous','Next','Timer','Clear','Output','Startup','Custom'],modes=['Adaptive bass','Spectrum','Center out','Stereo','Beat','Custom']
let mode=0,play=true,track=1,output=0,mute=false,vol=42,knob=15,armed=false,connected=true,sec=0,act=0,kind='',lastKey=-200,tip=0,activity=0
const fmt=n=>[Math.floor(n/60),n%60].map(v=>String(v).padStart(2,'0')).join(':')
const tips=['1. Press Mode to change the pattern. Try Previous and Next to change the synthetic input.','2. Choose 5–60 minutes and press Timer. Each preview light means five minutes. Clear cancels.','3. Move the volume knob slowly to the Windows percentage, then a little farther. Change Windows volume to release the knob.','4. Press Mute and watch the lights close inward. Press it again to resume. Output changes the simulated device.','5. Disconnect USB. After 1.5 simulated seconds the link light goes dark. Reconnect to resume.']
$('idea').textContent=tips[0];$('next').onclick=()=>{$('idea').textContent=tips[++tip%tips.length]}
const lights=Array.from({length:16},(_,i)=>{let el=document.createElement('i');if(i>=13)el.className='hot';return $('leds').appendChild(el)})
const keys=names.map((name,i)=>{let el=document.createElement('button');el.innerHTML='<small>'+String(i+1).padStart(2,'0')+'</small>'+name;el.onclick=()=>{if(s.now-lastKey>135){s.key(i+1);lastKey=s.now}};return $('keys').appendChild(el)})
function change(v){vol=v;$('win').value=v;act=s.now;kind='vol'}
$('win').oninput=e=>{change(+e.target.value);armed=false}
$('link').onclick=()=>{connected=!connected;armed=false;$('link').textContent=connected?'Disconnect USB':'Connect USB'}
const s=board(HEX,line=>{
 const [op,k,d,t]=line.split(' ')
 if(op==='P'){
 sec=+t
 let v=Math.round(k*100/1023)
 if(connected&&v!==knob){
  if(!armed)armed=Math.abs(v-vol)<=1
  else if(Math.abs(v-vol)>5)armed=false
  else if(Math.abs(v-vol)>=2||v===100||v===0)change(v)
 }
 knob=v
 }
 if(op==='K'&&connected){
 activity=s.now
 switch(+k){
 case 1:mode=(mode+1)%6;break
 case 2:mute=!mute;act=s.now;kind='mute';break
 case 3:play=!play;break
 case 4:track=(track+3)%5+1;break
 case 5:track=track%5+1;break
 case 8:output^=1;armed=false;break
 case 10:mode=5
 }
 }
})
const bar=n=>(1<<Math.min(16,Math.max(0,Math.round(n))))-1
function pattern(){
 let t=s.now/1000,age=s.now-act,p=(t*(1.8+.2*track))%1,a=Math.min(16,16*1*Math.exp(-3*p)),m=0
 if(kind==='vol'&&age<1000)return bar(vol*.16)
 if(kind==='mute'&&age<500){let n=Math.round(age*.016);return mute?bar(16-n)&~bar(n):bar(n)|(bar(n)<<(16-n))}
 if(mute||(!play&&(mode!==5||s.now-activity>60000)))return 0
 for(let i=0;i<16;i++)if([i<Math.round(a),Math.sin(i*track+t*6)+Math.cos(t*4+i/2)>.16,Math.abs(i-7.5)<a/2,i<8?i>=8-a/2:i<12+4*Math.cos(t*4),i<16-p*45,Math.floor(Math.abs(i-7.5))===Math.floor(t*9)%8][mode])m|=1<<i
 return m
}
let prev=performance.now(),sent=-100
function run(){
 const t=performance.now(),dt=Math.min(40,t-prev);prev=t
 if(connected&&s.now-sent>25){s.send('F '+pattern()+' '+Number(mute));sent=s.now}
 s.step(dt,[+$('knob').value,0,($('duration').value/5-.5)*100/12])
 lights.forEach((el,i)=>el.classList.toggle('on',!!(s.led&(1<<i))))
 ;[s.usb,s.timer,s.mute,s.alarm].forEach((v,i)=>$('states').children[i].classList.toggle('live',v))
 keys.forEach((el,i)=>el.classList.toggle('active',!![false,mute,!play,false,false,s.timer,false,output,false,mode===5][i]))
 let dur=60*$('duration').value
 $('mode').textContent=s.alarm?'Time is up':s.now<1280?'Startup':modes[mode]
 $('track').textContent=(play?'Track '+track:'Paused')+'  /  '+(output?'Bluetooth':'PC')
 $('clock').textContent=fmt(s.alarm?0:s.timer?sec:dur)
 $('msg').textContent=s.alarm?'PRESS CLEAR':s.usb?'LINK ACTIVE':'OFFLINE'
 $('kv').textContent=knob+'%';$('wv').textContent=vol+'%';$('dv').textContent=fmt(dur)
 $('message').textContent=armed?'Knob linked':connected?'Match the knob to '+vol+'% to take control.':'USB disconnected'
 requestAnimationFrame(run)
}requestAnimationFrame(run)
