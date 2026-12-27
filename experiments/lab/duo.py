from pathlib import Path
import shutil
d=Path('Twin8-Duo');d.mkdir(exist_ok=True)
for f in ['Twin8.ino','engine.py','vinyl_v5.py']:
 shutil.copy2(Path('Twin8')/f,d/('Twin8-Duo.ino' if f.endswith('.ino') else f))
a=Path('lab/twinmap.cjs').read_text(encoding='utf8')
xy="""function xy(h){if(h[0]==='@')return h.slice(1).split(',').map(Number);return [x(+h.slice(2)),Y[rows.indexOf(h[1])]+(h[0]==='B'?570:0)]}"""
a=a.replace(a.splitlines()[1],xy).replace("(rows.indexOf(h[0])<5?'T':'B')+h.slice(1)","h[0]+(rows.indexOf(h[1])<5?'T':'B')+h.slice(2)")
a=a.replace(" const code=ref.split(' ')[0]",""" const display=['led','return','bridge'].includes(style)
 if(style!=='lead'&&style!=='bus'){
 ends=ends.map(h=>(display?'A':'B')+h)
 stage=(display?'A · Display':'B · Controls')+' / '+stage
 }""")
a=a.replace(" add('Resistors','R'+(i+1)+' · 2 kΩ','One 2 kΩ resistor from j'+(a-3)+' to j'+a+'. It works either way around.',['j'+(a-3),'j'+a]"," add('Resistors','R'+(i+1)+' · 2 kΩ','Board B only. One 2 kΩ resistor across the center from e'+a+' to f'+a+'. Either direction works.',['e'+a,'f'+a]")
a=a.replace("let h=g<2?'g':'d',b=g<2?'i':'b'","let h=g<2?'i':'b',b=g<2?'j':'a'").replace("const h=i===1?'b':'d'","const h=i===1?'i':'g'")
a=a[:a.index('function lead')]+"""for(let i=0;i<8;i++){
 const c=5+8*i
 add('A ↔ B · Interboard links','Link '+(i+1),'Display A, a'+c+' to Controls B, j'+c+'. Same column number on both boards.',['Aa'+c,'Bj'+c],'bus',['L'+i,'L'+i])
}
function lead(h,pin,y,offset=0){
 const name=h[0]==='A'?'Display A':'Controls B'
 add(name+' / R3 leads',pin+' → '+h.slice(1),'R3 unplugged. '+pin+' header to '+name+' hole '+h.slice(1)+'. Pin labels are destinations, not a header diagram.',[h,'@'+(xy(h)[0]+offset)+','+y],'lead',[pin,pin],pin)
}
for(let i=0;i<8;i++)lead('Ba'+(5+8*i),'D'+(i+2),1180)
for(let i=0;i<4;i++)lead('Bd'+(9+16*i),'A'+(i+1),1180)
for(let i=0;i<4;i++)lead((i<2?'Aj':'Aa')+(i%2?38:6),i<3?'D'+(10+i):'A0',i<2?46:616,34)
lead('Ba11','GND',1180,22)
const rank={led:0,bridge:1,return:2,res:3,key:4,common:5,bus:6,lead:7}
parts.sort((a,b)=>rank[a.style]-rank[b.style])
assert.equal(parts.length,76)
"""+a[a.index('assert.equal(new Set'):]
a=a.replace("'bridge','common'","'bridge','common','bus'").replace("Twin8/","Twin8-Duo/").replace('lab/twinpage','lab/duopage')
a=a.replace("t.pin:h).join","t.pin:(h[0]==='A'?'Display A ':'Controls B ')+h.slice(1)).join")
Path('lab/duomap.cjs').write_text(a,encoding='utf8')
b=Path('lab/twinpage.html').read_text(encoding='utf8')
b=b.replace(b[b.index('function xy'):b.index('const navy')],xy+'\n')
b=b.replace('Twin 8','Twin 8 Duo').replace('One spare breadboard','A · Display &nbsp; / &nbsp; B · Controls').replace('1520 665','1520 1230').replace('665-height','1230-height').replace('twin8pos','twin8duopos').replace('68','76').replace('Leave the previous board isolated.','Use two completely cleared boards. No 5V, VIN or rail bridges.').replace('Use a fresh empty board with 1 on the left and j above a.','Display A goes above Controls B. Both have 1 on the left and j above a.')
b=b.replace('function art(t,lit){',"""base=base+'<g transform="translate(0 570)">'+base+'</g>'+rect(28,9,146,48,navy,12)+text(101,41,'A   DISPLAY',20,light)+rect(28,586,118,49,navy,10)+text(87,617,'B   KEYS',18,light)+text(1010,42,'Eight pairs   /   20.3 mm between centers',20)
function art(t,lit){""")
b=b[:b.index(" if(t.style==='res')")]+""" if(t.style==='res')return path('M'+a+' '+b+' V'+v,'#576c79',5)+rect(a-13,v+20,26,58,'#dbb772',9)+text(a,v+54,'2k',15)
 if(t.style==='key')return '<g transform="translate(0 570)">'+rect(mid-33,290,66,87,'#597383')+rect(mid-30,299,60,66,'#b2c1c8')+dot(mid,329,22,'#1d2d39')+text(mid,335,'S'+(1+parts.filter(q=>q.style==='key').indexOf(t)),15,light)+text(mid,403,t.ref,17,navy)+'</g>'
 if(t.style==='bus')color='#ac3b73'
"""+b[b.index(' let bend='):]
b=b.replace("t.style==='lead'||t.style==='bridge'","['lead','bridge','bus'].includes(t.style)").replace("t.pin?rect(u-20,v-17,40,34","t.pin?rect(u-24,v-17,48,34")
b=b.replace("let scene=base,frame","let scene=base,frame").replace('Math.max(285,','Math.max(365,')
b=b.replace("t.desc+(step===76?", "t.desc+(step===16?' Pause for a visual check of both LED rows.':'')+(step===76?")
b=b.replace("let [i,h]", "let [i,h]")
b=b.replace("function show(){","function show(){").replace("+'   /   '+t.ref","+'   /   '+t.ref")
b=b.replace("scene+=dot(a,b,9,'#062f45')+dot(a,b,5,'#ffe66d')","scene+=dot(a,b,9,'#062f45')+dot(a,b,5,'#ffe66d');if(t.style==='bus')scene+=rect(a+15,b-18,81,36,navy)+text(a+55,b+6,(i?'B · j':'A · a')+t.ends[i].slice(2),17,light)")
Path('lab/duopage.html').write_text(b,encoding='utf8')
t=Path('lab/testtwin.cjs').read_text().replace('Twin8/','Twin8-Duo/').replace('i<=68','i<=76').replace('1520,height:1100','1520,height:1960').replace('880,height:760','880,height:1120').replace('lab/twinview','lab/duoview')
Path('lab/testduo.cjs').write_text(t,encoding='utf8')
