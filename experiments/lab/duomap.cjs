const fs=require('fs'),assert=require('assert'),parts=[],spots=new Set(),nets={},x=k=>56+22*k,rows='jihgfedcba',Y=[173,201,229,257,285,383,411,439,467,495]
function xy(h){if(h[0]==='@')return h.slice(1).split(',').map(Number);return [x(+h.slice(2)),Y[rows.indexOf(h[1])]+(h[0]==='B'?570:0)]}
function add(stage,ref,desc,ends,style,netsHere,pin=''){
 const display=['led','return','bridge'].includes(style)
 if(style!=='lead'&&style!=='bus'){
 ends=ends.map(h=>(display?'A':'B')+h)
 stage=(display?'A · Display':'B · Controls')+' / '+stage
 }
 for(let [i,h] of ends.entries()){
 if(h[0]==='@')continue
 assert(!spots.has(h),h);spots.add(h)
 const g=h[0]+(rows.indexOf(h[1])<5?'T':'B')+h.slice(2)
 assert(!nets[g]||nets[g]===netsHere[i],g);nets[g]=netsHere[i]
 }
 parts.push({stage,ref,desc,ends,style,pin,nets:netsHere})
}
const r=['D10','D11','D12','A0']
for(let side=0;side<2;side++)for(let i=0;i<8;i++){
 const a=5+i*8,k=a+1,g=side*2+(i>>2),row=side?'c':'h',stage=side?'Lower lights':'Upper lights'
 add(stage,'LED '+(1+i+8*side),'Long leg (+) at '+row+a+' and short leg (−) at '+row+k+'. The flat edge faces right.',[row+a,row+k],'led',['L'+i,r[g]])
}
for(let i=0;i<8;i++){
 let a=5+i*8
 add('Resistors','R'+(i+1)+' · 2 kΩ','Board B only. One 2 kΩ resistor across the center from e'+a+' to f'+a+'. Either direction works.',['e'+a,'f'+a],'res',['D'+(i+2),'L'+i])
 add('Center links','Pair '+(i+1),'Short link across the center groove from f'+a+' to e'+a+'.',['f'+a,'e'+a],'bridge',['L'+i,'L'+i])
}
for(let g=0;g<4;g++){
 let h=g<2?'i':'b',b=g<2?'j':'a',k=g%2?38:6
 for(let i=0;i<3;i++){
 let row=i===1?b:h,col=k+8*i
 add('Four-light groups',r[g]+' group · link '+(i+1),'Join '+row+col+' to '+row+(col+8)+'. This is a switched return. Never join it to ground or a power rail.',[row+col,row+(col+8)],'return',[r[g],r[g]])
 }
}
for(let i=0;i<4;i++){
 let a=i*16+9,k=a+2
 add('Buttons',['Mode','Mute','Play / pause','Next track'][i],'Switch across the groove. The two legs in column '+a+' must be internally common, and so must the two in '+k+'. Check loose switches with the meter first.',['f'+a,'e'+a,'f'+k,'e'+k],'key',['A'+(1+i),'A'+(1+i),'GND','GND'])
 if(i<3){
 const h=i===1?'i':'g'
 add('Button ground','Button link '+(i+1),'Connect '+h+k+' and '+h+(k+16)+'. Only the button ground contacts share this path.',[h+k,h+(k+16)],'common',['GND','GND'])
 }
}
for(let i=0;i<8;i++){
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
lead('Ba11','GND',1180,0)
const rank={led:0,bridge:1,return:2,res:3,key:4,common:5,bus:6,lead:7}
parts.sort((a,b)=>rank[a.style]-rank[b.style])
assert.equal(parts.length,76)
assert.equal(new Set(parts.filter(p=>p.pin).map(p=>p.pin)).size,17)
console.log(parts.length,spots.size)
const groups={}
for(let t of parts)for(let i=0;i<t.ends.length;i++){
 let n=t.nets[i],h=t.ends[i];if(h[0]==='@')continue
 let g=h[0]+(rows.indexOf(h[1])<5?'T':'B')+h.slice(2)
 ;(groups[n]??=new Set()).add(g)
}
for(let [net,nodes] of Object.entries(groups)){
 let links=[]
 const group=h=>h[0]+(rows.indexOf(h[1])<5?'T':'B')+h.slice(2)
 for(let t of parts)if(['return','bridge','common','bus'].includes(t.style)&&t.nets[0]===net)links.push(t.ends.map(group))
 else if(t.style==='key')for(let i of [0,2])if(t.nets[i]===net)links.push(t.ends.slice(i,i+2).map(group))
 let seen=new Set([[...nodes][0]])
 for(let j=0;j<20;j++)for(let [a,b] of links)if(seen.has(a)||seen.has(b)){seen.add(a);seen.add(b)}
 assert.equal(nodes.size,seen.size,net)
}
console.log(Object.keys(groups).length,'nets')
fs.writeFileSync('Twin8-Duo/Connections.csv','Step,Group,Item,Endpoints\n'+parts.map((t,i)=>[i+1,t.stage,t.ref,t.ends.map(h=>h.startsWith('@')?t.pin:(h[0]==='A'?'Display A ':'Controls B ')+h.slice(1)).join(' / ')].join(',')).join('\n'))
let body=fs.readFileSync('lab/duopage.html','utf8')
fs.writeFileSync('Twin8-Duo/Guide.html',body.replace('PARTDATA',JSON.stringify(parts)))


