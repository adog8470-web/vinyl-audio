from pathlib import Path
p=Path('lab/routes.cjs')
s=Path('lab/placement.cjs').read_text()
s=s.replace('2000,1170','2000,1250').replace('2000 1170','2000 1250').replace('height="1170"','height="1250"').replace('let keys=',"s+='<!--wireplane-->'\nlet keys=")
s=s[:s.index('box(57,811')]+s[s.index('const headers='):]
s=s.replace("t[1].startsWith('UNO'))","t[1].startsWith('UNO')).sort((a,b)=>loc[a[2]][0]-loc[b[2]][0])")
s=s.replace("label(xx,850,ref==='P1'?'Volume':'Timer',20,teal)","label(xx,777,ref==='P1'?'Volume':'Timer',14,white)")
s=s.replace('Single-board placement map','Wiring map   /   86 jumpers').replace('The alarm area is tightly spaced. Body clearance, buzzer rating and transistor pin order still need verification.','Dots mark endpoints. Crossings are insulated. Physical fit, buzzer rating and transistor lead order remain unverified.')
s=s.replace('const svg=',Path('lab/routes.txt').read_text()+'\nconst svg=')
s=s.replace('<nav><select id="part">','<nav><select id="view"></select><select id="part">').replace('Click any component to see its proposed terminals.','All wires visible. Choose a group or click a wire to isolate it.')
s=s.replace('for(const el of document.querySelectorAll',"""const paths=${JSON.stringify(routes)},view=$('view')
${JSON.stringify(groups)}.forEach((name,i)=>view.add(new Option(name,i)))
function filter(active){
 for(const el of document.querySelectorAll('[data-wire]')){
 let k=+view.value
 el.style.display=active||!(k===0||k===1&&el.dataset.uno==='1'||+el.dataset.category===k)?'none':''
 }
}
view.onchange=()=>{j.value=p.value='';show([],view.selectedOptions[0].text)}
for(const el of document.querySelectorAll('[data-wire]')){el.style.cursor='pointer';el.onclick=()=>{j.value=el.dataset.wire;j.onchange()}}
for(const el of document.querySelectorAll""")
s=s.replace("$('info').textContent=str","filter(pts.length);$('info').textContent=str")
s=s[:s.index("(j.value?'<polyline")]+"""(j.value?'<path d="'+paths[j.value][0]+'" fill="none" stroke="white" stroke-width="14"/><path d="'+paths[j.value][0]+'" fill="none" stroke="'+col+'" stroke-width="8"/>':'')+"""+s[s.index('xy.map(([x,y],i)'):]
s=s.replace("a+' → '+b+'  /  '+n,col","a+' → '+b+'  /  '+n,paths[id][1]").replace("j.value='';j.onchange()","view.value='0';view.onchange()")
p.write_text(s)
