const fs=require('fs'),dir='R3-Build/',read=f=>fs.readFileSync(dir+'Review/'+f+'.csv','utf8').trim().split(/\r?\n/).slice(1).map(x=>x.split(','))
const pins=read('Parts'),w=read('Jumpers'),names=[...new Set(pins.map(x=>x[0]))]
function address(h){
 if(h.startsWith('UNO'))return h
 const side={P:'Top red +',G:'Top blue −','+':'Bottom red +','-':'Bottom blue −'}[h[1]]
 if(!side)return h.slice(1)
 let i=Number(h.slice(2))
 let where={1:'first hole',25:'before center gap',26:'after center gap',50:'last hole'}[i]
 let x=i+1.5+Math.floor((i-1)/5)
 return side+' · '+(where||'between '+Math.floor(x)+' and '+Math.ceil(x))
}
let s=''
const ink='#142f40',teal='#026d68',grey='#536d7e',white='#fff'
function box(x,y,width,height,fill,r=8){s+='<rect x="'+x+'" y="'+y+'" width="'+width+'" height="'+height+'" rx="'+r+'" fill="'+fill+'"/>'}
function dot(x,y,r,fill){s+='<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+fill+'"/>'}
function label(x,y,t,size=16,fill=ink,anchor='middle',wt=600){s+='<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+fill+'" stroke="'+(size<=18&&fill===ink?'white':'none')+'" stroke-width="6" paint-order="stroke" text-anchor="'+anchor+'" font-weight="'+wt+'">'+t+'</text>'}
function line(x,y,u,v,c=grey,b=4){s+='<path d="M'+x+' '+y+' L'+u+' '+v+'" stroke="'+c+'" stroke-width="'+b+'" stroke-linecap="round"/>'}
const rows='PGjihgfedcba+-',yy=[224,252,330,358,386,414,442,526,554,582,610,638,710,738],loc={}
box(0,0,2000,1250,'#e9f0f2',0);box(0,0,2000,127,ink,0)
label(60,49,'VINYL AUDIO     /     V5      •      ELEGOO UNO R3',20,'#7be6cd','start')
label(58,99,'63 columns   /   81 jumpers',42,white,'start')
label(1940,52,'UNPOWERED BUILD     /     KEEP DISCONNECTED',21,'#ffcc86','end')
label(1940,96,'1 × SN74HC595N     •     20 LEDs     •     10 keys     •     2 knobs',23,white,'end')
box(46,177,1908,608,'#c6d4dc',22);box(46,170,1908,608,white,22)
for(let [i,j,t] of [[1,32,'DISPLAY   /   01–08 above   •   09–16 below'],[33,40,'STATUS'],[41,48,'REGISTER'],[49,53,'2 kΩ'],[54,63,'B5K KNOBS']]){
 const x=104+(i+j)*14;label(x,157,t,17,teal)
}
box(114,458,1774,52,'#e6eef1',5)
for(let [k,row] of [...rows].entries()){
 let rail=k<2||k>11, col='P+'.includes(row)?'#cd414e':'G-'.includes(row)?'#217abb':grey,y=yy[k]
 if(rail)line(120,y+(k%2?14:-14),1880,y+(k%2?14:-14),col,3)
 for(let xx of [86,1914])label(xx,y+6,rail?('P+'.includes(row)?'+':'−'):row,20,col)
 for(let i=1;i<=(rail?50:63);i++){
 let x=104+28*(rail?i+1.5+Math.floor((i-1)/5):i)
 loc['A'+row+i]=[x,y];box(x-6,y-6,12,12,'#ced9df',3);box(x-4,y-4,8,8,'#526572',2)
 if((row=='j'||row=='a')&&(i===1||i%5===0))label(x,y+(row=='j'?-20:32),i,14,grey)
 }}
s+='<!--wireplane-->'
let keys=['Mode','Mute','Play','Prev','Next','Timer','Clear','Output','Startup','Custom']
for(let ref of names){
 const ps=pins.filter(x=>x[0]===ref),coords=ps.map(x=>loc[x[2]]),[[a,b],[c,d]]=coords,[e,f]=coords.at(-1),x=(a+e)/2,y=(b+f)/2
 s+='<g data-ref="'+ref+'"><title>'+ref+' • '+ps.map(p=>p[1]+' '+address(p[2])).join(' / ')+'</title>'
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
 if(ref==='P2')s+='<g transform="translate(0 -521)">'
 const xx=c;for(let [u,v] of coords)line(u,ref==='P2'?v+521:v,u,724,'#667987',6)
 dot(xx,743,77,'#945e28');dot(xx,743,71,'#bbc7c9');dot(xx,743,62,'#142634');dot(xx,743,51,'#263946');line(xx-5,701,xx-8,688,white,6)
 label(xx,750,ref,20,white);label(xx,777,ref==='P1'?'Volume':'Timer',14,white)
 if(ref==='P2')s+='</g>'
 }else if(ref==='BZ1'){
 dot(x,y+11,52,'#0d1923');dot(x,y+11,46,'#233542');dot(x,y+11,13,'#050909')
 label(x-29,y+16,'+',16,white);label(x,480,'BZ1',16)
 }else if(ref==='Q1'){
 box(c-35,b-28,70,43,'#27313b',12);label(c,b,'Q1',15,white)
 }else{line(a,b,c,d);dot(x,y,22,'#d97628');label(x,y+5,'104',15,white)}
 s+='</g>'
}
const headers=w.filter(t=>t[1].startsWith('UNO')).sort((a,b)=>loc[a[2]][0]-loc[b[2]][0])
headers.forEach(([id,h,end,n,col],i)=>{
 let x=105+i*99.3;box(x-45,924,91,112,white);box(x-45,924,91,36,col)
 label(x,949,h.slice(4),19,white);label(x,990,end==='AP1'?'First +':end==='AG1'?'First −':address(end),17,ink);label(x,1018,n,14,grey);loc[h]=[x,924]
})
box(58,1060,1884,79,'#fff3db')
label(79,1091,'Knobs on opposite edges • P1 volume at a54 / a56 / a58 and P2 timer at j57 / j59 / j61. Keep USB disconnected.',21,'#845219','start')
label(79,1120,'Dots mark endpoints. Crossings are insulated. No buzzer, transistor, diode or D12 lead in this build.',19,'#70451c','start',500)
const routes={},groups=['All 81 wires','R3 leads','Power rails','Button matrix','LED display','Chip signals','Knobs','Parts only']
function group(n){return ['5V','GND'].includes(n)?2:/^[RC]\d/.test(n)?3:['DS','LAT','CLK'].includes(n)?5:['TIME','VOL','SW','DRIVE'].includes(n)?6:4}
function shade(n,col){return n.startsWith('COL')?'#7845c5':n.startsWith('BANK')?'#0878be':n==='VOL'||n==='TIME'?'#ae3387':col}
let strokes='',ends=''
for(let [id,a,b,n,col] of w){
 const [x,y]=loc[a],[u,v]=loc[b],k=group(n),uno=a.startsWith('UNO')
 col=shade(n,col)
 let path='M'+x+' '+y
 if(uno){
 let vx=u+(v<500?-12:11)
 if(k===2)vx=n==='5V'?34:47
 path+=' C '+x+' 835 '+vx+' 861 '+vx+' 774 L '+vx+' '+(v+21)+' L '+u+' '+v
 }else if(+id===3||+id===7){
 const side=+id===3?1968:1953
 path+=' H '+side+' V '+v+' H '+u
 }else if(k===2||Math.abs(u-x)<70){
 path+=' L '+u+' '+v
 }else {
 let lane=(y+v)/2
 if(n.startsWith('COL'))lane=(y===386&&v===554)?472+Number(n.at(-1))*11:(v<500?320-Number(n.at(-1))*10:653+Number(n.at(-1))*10)
 else if(n.startsWith('C'))lane=330+Number(n[1])*12
 else if(n.startsWith('R'))lane=603
 else if(n.startsWith('BANK'))lane=v<500?403:571
 else if(n.startsWith('Q'))lane=v<500?428:593
 path+=' L '+(x+9)+' '+lane+' H '+(u-9)+' L '+u+' '+v
 }
 routes[id]=[path,col]
 const attrs=' data-wire="'+id+'" data-category="'+k+'" data-uno="'+(+uno)+'"'
 strokes+='<g'+attrs+'><path d="'+path+'" stroke="white" stroke-width="9" fill="none"/><path d="'+path+'" stroke="'+col+'" stroke-width="5.5" fill="none" stroke-linejoin="round"><title>J'+id+' • '+address(a)+' → '+address(b)+' • '+n+'</title></path></g>'
 ends+='<g'+attrs+'>'+[[x,y],[u,v]].map(([xx,yy])=>'<circle cx="'+xx+'" cy="'+yy+'" r="7" fill="'+col+'" stroke="white" stroke-width="2"/>').join('')+'</g>'
}
s=s.replace('<!--wireplane-->','<g id="wires">'+strokes+'</g>')+'<g id="ends">'+ends+'</g>'
for(const [i,[c,t]] of [['#d32439','5 V'],['#182739','Ground'],['#037a6a','Key rows'],['#b74609','Key columns'],['#7845c5','LED columns'],['#0878be','LED banks'],['#ae3387','Knobs'],['#ad6700','Clock']].entries()){
 const x=69+232*i;line(x,1202,x+36,1202,c,8);label(x+51,1209,t,20,ink,'start')
}

const svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2000 1250" width="2000" height="1250" font-family="Segoe UI,Arial,sans-serif">'+s+'<g id="layer"/></svg>'
fs.writeFileSync(dir+'Placement.svg',svg)
fs.writeFileSync(dir+'Placement.html',`<!doctype html><meta charset=utf-8><title>VinylAudio • R3 placement</title><style>body{margin:0;background:#e9f0f2;font:16px Segoe UI,Arial}nav{position:sticky;top:0;padding:12px;background:#fff;display:flex;gap:12px;align-items:center;flex-wrap:wrap}select,button{font:inherit;padding:7px;border:1px solid #789;border-radius:6px;background:white}svg{display:block;width:100%;height:auto}g[data-ref]{cursor:pointer}g[data-ref]:hover{filter:brightness(.83)}#layer{pointer-events:none}#info{color:#065e5b;font-weight:600}a{color:#065e5b}</style><nav><select id="view"></select><select id="part"><option value="">Select a part</option></select><select id="wire"><option value="">Highlight a jumper</option></select><button id="reset">Reset</button><button id="zoom">Zoom 2×</button><a href="Simulator.html">Run simulator</a><span id="info">All wires visible. Choose a group or click a wire to isolate it.</span></nav>${svg}<script>
${address.toString()}
const pins=${JSON.stringify(pins)},w=${JSON.stringify(w)},loc=${JSON.stringify(loc)},$=i=>document.getElementById(i),p=$('part'),j=$('wire')
const paths=${JSON.stringify(routes)},view=$('view');
${JSON.stringify(groups)}.forEach((name,i)=>view.add(new Option(name,i)))
function filter(active){
 for(const el of document.querySelectorAll('[data-wire]')){
 let k=+view.value
 el.style.display=active||!(k===0||k===1&&el.dataset.uno==='1'||+el.dataset.category===k)?'none':''
 }
}
view.onchange=()=>{j.value=p.value='';show([],view.selectedOptions[0].text)}
for(const el of document.querySelectorAll('[data-wire]')){el.style.cursor='pointer';el.onclick=()=>{j.value=el.dataset.wire;j.onchange()}}
for(const el of document.querySelectorAll('[data-ref]')){const name=el.dataset.ref;p.add(new Option(name,name));el.onclick=()=>{p.value=name;p.onchange()}}
w.forEach(([id,a,b,n])=>j.add(new Option('J'+id+' • '+n,id)))
function show(pts,str,col='#e54069'){
 filter(pts.length);$('info').textContent=str
 document.querySelectorAll('[data-ref]').forEach(el=>el.style.opacity=pts.length?.26:1)
 const xy=pts.map(h=>loc[h])
 $('layer').innerHTML=(j.value?'<path d="'+paths[j.value][0]+'" fill="none" stroke="white" stroke-width="14"/><path d="'+paths[j.value][0]+'" fill="none" stroke="'+col+'" stroke-width="8"/>':'')+xy.map(([x,y],i)=>'<circle cx="'+x+'" cy="'+y+'" r="12" fill="'+col+'" stroke="white" stroke-width="2"/><text x="'+x+'" y="'+(y+5)+'" text-anchor="middle" font-size="14" fill="white">'+(i+1)+'</text>').join('')
}
p.onchange=()=>{j.value='';const a=pins.filter(t=>t[0]===p.value);show(a.map(t=>t[2]),a.map(([r,t,h,n],i)=>(i+1)+' · '+t+' = '+address(h)+' ('+n+')').join('   |   '))}
j.onchange=()=>{p.value='';if(!j.value)return show([],'Select a part or wire');let [id,a,b,n,col]=w[j.value-1];show([a,b],address(a)+' → '+address(b)+'  /  '+n,col)}
$('reset').onclick=()=>{view.value='0';view.onchange()}
$('zoom').onclick=()=>{let el=document.querySelector('svg');el.style.width=el.style.width==='200%'?'100%':'200%'}
</script>`)

