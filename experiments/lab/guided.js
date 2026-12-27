;(()=>{
const stages=['Rail bridges','Register and small parts','Button matrix','Display columns and returns','Indicators and alarm circuit','Panel controls','R3 signal leads','Power leads']
const todo=[],svg=document.querySelector('svg'),base=svg.getAttribute('viewBox'),key='vinyl.r3.single.guided.v1'
const pinEls=[...document.querySelectorAll('[data-ref]')],wireEls=[...document.querySelectorAll('[data-wire]')]
const keys=['Mode','Mute','Play / pause','Previous','Next track','Timer','Clear','Output','Startup','Custom']
function item(ref){
 let name=ref.split(' ')[0],num=Number(name.replace(/\D/g,'')),desc='',stage=1
 if(name==='U1')desc='SN74HC595N • shift register'
 else if(name==='CB')desc='100 nF • ceramic capacitor'
 else if(name.startsWith('RP'))desc='10 kΩ • button pull-up'
 else if(name==='RD'||name==='RB')desc=ref.split(' ')[1]+'Ω • alarm driver'
 else if(name.startsWith('R'))desc='2 kΩ • '+(num<=4?'display column':'status light')
 else if(name==='D1')desc='1N4007 • protection diode'
 else if(name.startsWith('S')){stage=2;desc=keys[num-1]+' button'}
 else if(name.startsWith('LED')){stage=5;desc=num<=16?'Display light '+num:['USB • green','Timer • yellow','Mute • blue','Alarm • red'][num-17]}
 else if(name==='Q1'){stage=4;desc='PN2222 • transistor'}
 else if(name==='BZ1'){stage=5;desc='Buzzer • rating unverified'}
 else {stage=5;desc='B5K • '+(name==='P1'?'volume':'timer')}
 const terms=pins.filter(t=>t[0]===ref)
 return {stage,ref,name,desc,terms,pts:terms.map(t=>t[2])}
}
for(const el of pinEls)todo.push(item(el.dataset.ref))
for(const [id,a,b,n] of w){
 let stage=a.startsWith('UNO')?(['5V','GND'].includes(n)?7:6):+id<=8?0:/^[RC]\d$/.test(n)?2:/^(BANK|COL|Q[0-3])/.test(n)?3:4
 todo.push({id,stage,pts:[a,b],name:'J'+id.padStart(2,'0'),desc:n+' jumper',net:n})
}
const distance=(a,b)=>Math.hypot(loc[a][0]-loc[b][0],loc[a][1]-loc[b][1])
const seq=[],cuts=[]
let cursor='AP1'
for(let i=0;i<stages.length;i++){
 cuts.push(seq.length)
 const pending=todo.filter(t=>t.stage===i)
 const score=t=>{
 let [a,b]=t.pts
 return Math.min(distance(cursor,a),distance(cursor,b))+.25*distance(a,b)+(t.id&&i===2?10000:0)+(t.ref==='U1'?-10000:0)+(t.ref==='BZ1'||/^P\d/.test(t.name)?10000:0)+(t.net==='5V'&&i===7?20000:0)
 }
 while(pending.length){
 pending.sort((a,b)=>score(a)-score(b))
 const t=pending.shift()
 seq.push(t);cursor=t.pts.at(-1)
 }
 $('phase').add(new Option((i+1)+' / '+stages[i],i))
}
const ids=new Map(seq.map((t,i)=>[t.id?'j'+t.id:t.ref,i]))
let pos=0,close=true
try{pos=Math.max(0,Math.min(seq.length,parseInt(localStorage.getItem(key))||0))}catch{}
function paint(){
 let t=seq[pos],done=!t
 $('counter').textContent=done?'137 / 137 reviewed':'Step '+(pos+1)+' of '+seq.length
 $('fill').style.width=100*pos/seq.length+'%'
 $('phase').value=done?7:t.stage
 $('back').disabled=pos===0;$('forward').disabled=done
 $('forward').textContent=pos===seq.length-1?'Finish ✓':'Next →'
 $('focus').textContent=close?'Whole board':'Zoom to step'
 $('focus').disabled=done
 $('headline').textContent=done?'Rehearsal complete':t.name+'   ·   '+t.desc
 $('detail').innerHTML=done?'<span>51 components · 86 wires · 8 stages</span>':t.pts.map((h,i)=>'<span>'+(i+1)+' · <b>'+h+'</b> '+(t.id?'':t.terms[i][1]+' / '+t.terms[i][3])+'</span>').join('')
 $('hint').textContent=done?'This completes the digital walkthrough. Electrical and mechanical checks remain open.':t.id?'Trace the highlighted wire between dots 1 and 2. Crossings do not connect. Faded items are earlier steps.':t.ref==='U1'?'The notch is on the left. The numbered dots match the chip pins.':t.ref==='Q1'?'E, B and C are proposed electrical roles. The physical pin order is unconfirmed.':t.ref==='BZ1'?'The + mark alone does not identify the buzzer type or current rating.':'Match each numbered dot to the terminal above. A is the board prefix. P and G are upper rails, + and − are lower rails.'
 for(const el of [...wireEls,...pinEls]){
 const i=ids.get(el.dataset.ref||'j'+el.dataset.wire)
 el.style.display=i<=pos?'':'none'
 el.style.opacity=done||i===pos?'1':el.dataset.ref?'.42':'.24'
 }
 let vb=base,layer=''
 if(t){
 const xy=t.pts.map(h=>loc[h]),xs=xy.map(q=>q[0]),ys=xy.map(q=>q[1])
 if(t.id){
 let [d,c]=paths[t.id]
 layer='<path d="'+d+'" fill="none" stroke="white" stroke-width="16"/><path d="'+d+'" fill="none" stroke="'+c+'" stroke-width="8" stroke-linejoin="round"/>'
 const r=document.querySelector('#wires [data-wire="'+t.id+'"] path').getBBox()
 xs.push(r.x,r.x+r.width);ys.push(r.y,r.y+r.height)
 }
 layer+=xy.map(([x,y],i)=>'<circle cx="'+x+'" cy="'+y+'" r="12" fill="#a51d55" stroke="white" stroke-width="2"/><text x="'+x+'" y="'+(y+5)+'" fill="white" text-anchor="middle" font-weight="bold" font-size="14">'+(i+1)+'</text>').join('')
 if(close){
 let x=Math.min(...xs),u=Math.max(...xs),y=Math.min(...ys),v=Math.max(...ys)
 let width=Math.min(2000,Math.max(560,u-x+160,(v-y+160)*1.55)),height=Math.max(340,v-y+180,.47*width)
 vb=[Math.max(0,Math.min(2000-width,(x+u-width)/2)),Math.max(0,Math.min(1250-height,(y+v-height)/2)),width,height].join(' ')
 }
 }
 $('layer').innerHTML=layer;svg.setAttribute('viewBox',vb)
 try{localStorage.setItem(key,String(pos));$('saved').textContent='Saved here · ← / → to navigate'}catch{$('saved').textContent='Session only'}
}
function advance(n){pos=Math.max(0,Math.min(seq.length,pos+n));paint()}
$('forward').onclick=()=>advance(1);$('back').onclick=()=>advance(-1)
$('phase').onchange=()=>{pos=cuts[+$('phase').value];paint()}
$('focus').onclick=()=>{close=!close;paint()}
$('startover').onclick=()=>{if(pos===0||confirm('Return to the first step and reset saved progress?')){pos=0;paint()}}
$('begin').onclick=()=>{document.body.classList.add('guiding');svg.style.width='100%';window.scrollTo(0,0);paint()}
$('leave').onclick=()=>{document.body.classList.remove('guiding');svg.setAttribute('viewBox',base);for(const el of [...wireEls,...pinEls]){el.style.display='';el.style.opacity=''}$('reset').click()}
document.addEventListener('keydown',e=>{if(!document.body.classList.contains('guiding')||e.target.tagName==='SELECT'||e.altKey||e.ctrlKey||e.metaKey)return;if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();advance(e.key==='ArrowRight'?1:-1)}})
if(location.pathname.endsWith('/Guided.html')||location.hash==='#guide')$('begin').click()
})()
