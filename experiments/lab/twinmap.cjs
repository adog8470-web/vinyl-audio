const fs=require('fs'),assert=require('assert'),parts=[],spots=new Set(),nets={},x=k=>56+22*k,rows='jihgfedcba',Y=[173,201,229,257,285,383,411,439,467,495]
function xy(h){if(h[0]==='@')return h.slice(1).split(',').map(Number);return [x(+h.slice(1)),Y[rows.indexOf(h[0])]]}
function add(stage,ref,desc,ends,style,netsHere,pin=''){
 const code=ref.split(' ')[0]
 for(let [i,h] of ends.entries()){
 if(h[0]==='@')continue
 assert(!spots.has(h),h);spots.add(h)
 const g=(rows.indexOf(h[0])<5?'T':'B')+h.slice(1)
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
 add('Resistors','R'+(i+1)+' · 2 kΩ','One 2 kΩ resistor from j'+(a-3)+' to j'+a+'. It works either way around.',['j'+(a-3),'j'+a],'res',['D'+(i+2),'L'+i])
 add('Center links','Pair '+(i+1),'Short link across the center groove from f'+a+' to e'+a+'.',['f'+a,'e'+a],'bridge',['L'+i,'L'+i])
}
for(let g=0;g<4;g++){
 let h=g<2?'g':'d',b=g<2?'i':'b',k=g%2?38:6
 for(let i=0;i<3;i++){
 let row=i===1?b:h,col=k+8*i
 add('Four-light groups',r[g]+' group · link '+(i+1),'Join '+row+col+' to '+row+(col+8)+'. This is a switched return. Never join it to ground or a power rail.',[row+col,row+(col+8)],'return',[r[g],r[g]])
 }
}
for(let i=0;i<4;i++){
 let a=i*16+9,k=a+2
 add('Buttons',['Mode','Mute','Play / pause','Next track'][i],'Switch across the groove. The two legs in column '+a+' must be internally common, and so must the two in '+k+'. Check loose switches with the meter first.',['f'+a,'e'+a,'f'+k,'e'+k],'key',['A'+(1+i),'A'+(1+i),'GND','GND'])
 if(i<3){
 const h=i===1?'b':'d'
 add('Button ground','Button link '+(i+1),'Connect '+h+k+' and '+h+(k+16)+'. Only the button ground contacts share this path.',[h+k,h+(k+16)],'common',['GND','GND'])
 }
}
function lead(h,pin,y,offset=0){
 add('Uno leads',pin+' → '+h,'R3 USB disconnected. Match the printed '+pin+' header to '+h+'. The labels show destinations, not header positions.',[h,'@'+(xy(h)[0]+offset)+','+y],'lead',[pin,pin],pin)
}
for(let i=0;i<8;i++)lead('i'+(2+8*i),'D'+(i+2),58)
for(let i=0;i<4;i++)lead('h'+(9+16*i),'A'+(i+1),58,-22)
for(let i=0;i<4;i++)lead((i<2?'i':'b')+(i%2?38:6),i<3?'D'+(10+i):'A0',i<2?58:603,-14)
lead('a11','GND',603)
assert.equal(parts.length,68)
assert.equal(new Set(parts.filter(p=>p.pin).map(p=>p.pin)).size,17)
console.log(parts.length,spots.size)
const groups={}
for(let t of parts)for(let i=0;i<t.ends.length;i++){
 let n=t.nets[i],h=t.ends[i];if(h[0]==='@')continue
 let g=(rows.indexOf(h[0])<5?'T':'B')+h.slice(1)
 ;(groups[n]??=new Set()).add(g)
}
for(let [net,nodes] of Object.entries(groups)){
 let links=[]
 const group=h=>(rows.indexOf(h[0])<5?'T':'B')+h.slice(1)
 for(let t of parts)if(['return','bridge','common'].includes(t.style)&&t.nets[0]===net)links.push(t.ends.map(group))
 else if(t.style==='key')for(let i of [0,2])if(t.nets[i]===net)links.push(t.ends.slice(i,i+2).map(group))
 let seen=new Set([[...nodes][0]])
 for(let j=0;j<20;j++)for(let [a,b] of links)if(seen.has(a)||seen.has(b)){seen.add(a);seen.add(b)}
 assert.equal(nodes.size,seen.size,net)
}
console.log(Object.keys(groups).length,'nets')
fs.writeFileSync('Twin8/Connections.csv','Step,Group,Item,Endpoints\n'+parts.map((t,i)=>[i+1,t.stage,t.ref,t.ends.map(h=>h.startsWith('@')?t.pin:h).join(' / ')].join(',')).join('\n'))
let body=fs.readFileSync('lab/twinpage.html','utf8')
fs.writeFileSync('Twin8/Guide.html',body.replace('PARTDATA',JSON.stringify(parts)))

