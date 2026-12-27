const fs=require('fs'),dir='R3-OneChip/',read=f=>fs.readFileSync(dir+'Review/'+f+'.csv','utf8').trim().split(/\r?\n/).slice(1).map(x=>x.split(','))
const pins=read('Parts'),w=read('Jumpers'),names=[...new Set(pins.map(x=>x[0]))]
let s=''
const ink='#142f40',teal='#026d68',grey='#536d7e',white='#fff'
function box(x,y,width,height,fill,r=8){s+='<rect x="'+x+'" y="'+y+'" width="'+width+'" height="'+height+'" rx="'+r+'" fill="'+fill+'"/>'}
function dot(x,y,r,fill){s+='<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+fill+'"/>'}
function label(x,y,t,size=16,fill=ink,anchor='middle',wt=600){s+='<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+fill+'" stroke="'+(size<=18&&fill===ink?'white':'none')+'" stroke-width="6" paint-order="stroke" text-anchor="'+anchor+'" font-weight="'+wt+'">'+t+'</text>'}
function line(x,y,u,v,c=grey,b=4){s+='<path d="M'+x+' '+y+' L'+u+' '+v+'" stroke="'+c+'" stroke-width="'+b+'" stroke-linecap="round"/>'}
const rows='PGjihgfedcba+-',yy=[224,252,330,358,386,414,442,526,554,582,610,638,710,738],loc={}
box(0,0,2000,1170,'#e9f0f2',0);box(0,0,2000,127,ink,0)
label(60,49,'VINYL AUDIO     /     V5      •      ELEGOO UNO R3',20,'#7be6cd','start')
label(58,99,'Single-board placement map',42,white,'start')
label(1940,52,'DESIGN REVIEW     /     KEEP DISCONNECTED',21,'#ffcc86','end')
label(1940,96,'1 × SN74HC595N     •     20 LEDs     •     10 keys     •     2 knobs',23,white,'end')
box(46,177,1908,608,'#c6d4dc',22);box(46,170,1908,608,white,22)
for(let [i,j,t] of [[1,32,'DISPLAY   /   01–08 above   •   09–16 below'],[33,40,'STATUS'],[41,48,'REGISTER'],[49,53,'2 kΩ'],[54,63,'ALARM   +   KNOBS']]){
 const x=104+(i+j)*14;label(x,157,t,17,teal)
}
box(114,458,1774,52,'#e6eef1',5)
for(let [k,row] of [...rows].entries()){
 let rail=k<2||k>11, col='P+'.includes(row)?'#cd414e':'G-'.includes(row)?'#217abb':grey,y=yy[k]
 if(rail)line(120,y+(k%2?14:-14),1880,y+(k%2?14:-14),col,3)
 for(let xx of [86,1914])label(xx,y+6,row,20,col)
 for(let i=1;i<=(rail?50:63);i++){
 let x=104+28*(rail?i+1+Math.floor((i-1)/5):i)
 loc['A'+row+i]=[x,y];box(x-6,y-6,12,12,'#ced9df',3);box(x-4,y-4,8,8,'#526572',2)
 if(row=='j'||row=='a')label(x,y+(row=='j'?-20:32),i,14,grey)
 if((row=='P'||row=='-')&&(i===1||i%5===0))label(x,y+(row=='P'?-25:34),i,13,col)
 }}
let keys=['Mode','Mute','Play','Prev','Next','Timer','Clear','Output','Startup','Custom']
for(let ref of names){
 const ps=pins.filter(x=>x[0]===ref),coords=ps.map(x=>loc[x[2]]),[[a,b],[c,d]]=coords,[e,f]=coords.at(-1),x=(a+e)/2,y=(b+f)/2
 s+='<g data-ref="'+ref+'"><title>'+ref+' • '+ps.map(p=>p[1]+' '+p[2]).join(' / ')+'</title>'
 if(ref.startsWith('LED')){
 let n=+ref.slice(3),color=['#1ac58a','#ffbf31','#408bfd','#ed4756'][n-17]||'#b9e3ee'
 line(a,b,c,d);dot(x,y,26,'#4e6a79');dot(x,y,23,color);dot(x-9,y-11,6,'#ffffffa0')
 label(x,y+7,n<=16?n:['U','T','M','A'][n-17],18,ink)
 if(n>16)label(x,y+(n<19?44:-34),['USB','Timer','Mute','Alarm'][n-17],14,ink)
 }else if(ref.startsWith('S')){
 let n=+ref.slice(1)
 for(let [u,v] of coords)line(u,v,u,y,'#718391',7)
 box(x-38,y-36,76,72,'#344555');box(x-34,y-32,68,64,'#b8c4cb')
 dot(x,y,26,'#17202c');dot(x-2,y-3,21,'#313c48');label(x,y+6,n,19,white)
 label(x,y+58,keys[n-1],18,teal)
 }else if(ref==='U1'){
 for(let [u,v] of coords)line(u,v,u,484,'#8598a4',10)
 box(a-14,448,224,72,'#1b2831',5);dot(a-14,484,12,'#e6eef1');dot(a,506,4,white)
 label(a+99,490,'SN74HC595N',19,white);label(a+99,570,'U1    •    pin 1 at e41',16,grey)
 }else if(ref.startsWith('R')||ref==='D1'){
 line(a,b,c,d,'#7b909e',4);let ang=Math.atan2(d-b,c-a)*180/Math.PI
 s+='<g transform="translate('+x+' '+y+') rotate('+ang+')">'
 box(-23,-9,46,18,ref==='D1'?'#232c34':'#86c5e2',6);if(ref==='D1')box(-18,-9,6,18,'#e3edef',1)
 else for(let k of [-13,-6,2,13])box(k,-9,3,18,'#274b63',1)
 s+='</g>'
 if(ref==='D1')label(x,290,ref,15)
 else if(ref.startsWith('RP')||ref==='RD 10k')label(x+17,y+5,ref.split(' ')[0],14,ink,'start')
 else if(ref==='RB 1k')label(x,341,'RB',14)
 else label(x+(a===c&&b===442?0:-21),y+(a===c&&b===442?59:5),ref.split(' ')[0],13,ink,Math.abs(b-d)>80?'middle':'start')
 }else if(ref.startsWith('P')){
 const xx=c;for(let [u,v] of coords)line(u,v,u,724,'#667987',6)
 dot(xx,743,77,'#945e28');dot(xx,743,71,'#bbc7c9');dot(xx,743,62,'#142634');dot(xx,743,51,'#263946');line(xx-5,701,xx-8,688,white,6)
 label(xx,750,ref,20,white);label(xx,850,ref==='P1'?'Volume':'Timer',20,teal)
 }else if(ref==='BZ1'){
 dot(x,y+11,52,'#0d1923');dot(x,y+11,46,'#233542');dot(x,y+11,13,'#050909')
 label(x-29,y+16,'+',16,white);label(x,480,'BZ1',16)
 }else if(ref==='Q1'){
 box(c-35,b-28,70,43,'#27313b',12);label(c,b,'Q1',15,white)
 }else{line(a,b,c,d);dot(x,y,22,'#d97628');label(x,y+5,'104',15,white)}
 s+='</g>'
}
box(57,811,1370,46,'#d3e6e6')
label(77,841,'S1–S10   •   black buttons       /       RP1–4 + RD   10 kΩ       /       R1–8   2 kΩ       /       RB   1 kΩ       /       CB   100 nF',19,ink,'start')
label(62,903,'UNO R3   /   header map',25,ink,'start')
label(1936,903,'Board A   •   row letter + column number   •   P / G upper rails, + / − lower rails',18,grey,'end')
const headers=w.filter(t=>t[1].startsWith('UNO'))
headers.forEach(([id,h,end,n,col],i)=>{
 let x=105+i*99.3;box(x-45,924,91,112,white);box(x-45,924,91,36,col)
 label(x,949,h.slice(4),19,white);label(x,990,end,19,ink);label(x,1018,n,14,grey);loc[h]=[x,924]
})
box(58,1060,1884,79,'#fff3db')
label(79,1091,'Fit check pending   /   Symbols show proposed locations. The two knobs are 17.8 mm apart at their centers.',21,'#845219','start')
label(79,1120,'The alarm area is tightly spaced. Body clearance, buzzer rating and transistor pin order still need verification.',19,'#70451c','start',500)
const svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2000 1170" width="2000" height="1170" font-family="Segoe UI,Arial,sans-serif">'+s+'<g id="layer"/></svg>'
fs.writeFileSync(dir+'Placement.svg',svg)
fs.writeFileSync(dir+'Placement.html',`<!doctype html><meta charset=utf-8><title>VinylAudio • R3 placement</title><style>body{margin:0;background:#e9f0f2;font:16px Segoe UI,Arial}nav{position:sticky;top:0;padding:12px;background:#fff;display:flex;gap:12px;align-items:center;flex-wrap:wrap}select,button{font:inherit;padding:7px;border:1px solid #789;border-radius:6px;background:white}svg{display:block;width:100%;height:auto}g[data-ref]{cursor:pointer}g[data-ref]:hover{filter:brightness(.83)}#layer{pointer-events:none}#info{color:#065e5b;font-weight:600}a{color:#065e5b}</style><nav><select id="part"><option value="">Select a part</option></select><select id="wire"><option value="">Highlight a jumper</option></select><button id="reset">Reset</button><button id="zoom">Zoom 2×</button><a href="Simulator.html">Run simulator</a><span id="info">Click any component to see its proposed terminals.</span></nav>${svg}<script>
const pins=${JSON.stringify(pins)},w=${JSON.stringify(w)},loc=${JSON.stringify(loc)},$=i=>document.getElementById(i),p=$('part'),j=$('wire')
for(const el of document.querySelectorAll('[data-ref]')){const name=el.dataset.ref;p.add(new Option(name,name));el.onclick=()=>{p.value=name;p.onchange()}}
w.forEach(([id,a,b,n])=>j.add(new Option('J'+id+' • '+n,id)))
function show(pts,str,col='#e54069'){
 $('info').textContent=str
 document.querySelectorAll('[data-ref]').forEach(el=>el.style.opacity=pts.length?.26:1)
 const xy=pts.map(h=>loc[h])
 $('layer').innerHTML=(j.value?'<polyline points="'+xy.join(' ')+'" stroke="white" stroke-width="14"/><polyline points="'+xy.join(' ')+'" stroke="'+col+'" stroke-width="8"/>':'')+xy.map(([x,y],i)=>'<circle cx="'+x+'" cy="'+y+'" r="12" fill="'+col+'" stroke="white" stroke-width="2"/><text x="'+x+'" y="'+(y+5)+'" text-anchor="middle" font-size="14" fill="white">'+(i+1)+'</text>').join('')
}
p.onchange=()=>{j.value='';const a=pins.filter(t=>t[0]===p.value);show(a.map(t=>t[2]),a.map(([r,t,h,n],i)=>(i+1)+' · '+t+' = '+h+' ('+n+')').join('   |   '))}
j.onchange=()=>{p.value='';if(!j.value)return show([],'Select a part or wire');let [id,a,b,n,col]=w[j.value-1];show([a,b],a+' → '+b+'  /  '+n,col)}
$('reset').onclick=()=>{j.value='';j.onchange()}
$('zoom').onclick=()=>{let el=document.querySelector('svg');el.style.width=el.style.width==='200%'?'100%':'200%'}
</script>`)

