from pathlib import Path
p=Path('lab/buildmap.cjs')
s=p.read_text()
s=s.replace("let s=''","""function address(h){
 if(h.startsWith('UNO'))return h
 const side={P:'Top red +',G:'Top blue −','+':'Bottom red +','-':'Bottom blue −'}[h[1]]
 if(!side)return h.slice(1)
 let i=Number(h.slice(2))
 let where={1:'first hole',25:'before center gap',26:'after center gap',50:'last hole'}[i]
 let x=i+1.5+Math.floor((i-1)/5)
 return side+' · '+(where||'between '+Math.floor(x)+' and '+Math.ceil(x))
}
let s=''""")
s=s.replace('row,20,col)',"rail?('P+'.includes(row)?'+':'−'):row,20,col)")
s=s.replace("if(row=='j'||row=='a')label","if((row=='j'||row=='a')&&(i===1||i%5===0))label")
s='\n'.join(l for l in s.splitlines() if "if((row=='P'||row=='-')" not in l)
s=s.replace("+' '+p[2]).join","+' '+address(p[2])).join").replace("'+a+' → '+b+'","'+address(a)+' → '+address(b)+'").replace("show([a,b],a+' → '+b+","show([a,b],address(a)+' → '+address(b)+").replace("+' = '+h+' ('","+' = '+address(h)+' ('")
s=s.replace('label(x,990,end,19,ink)',"label(x,990,end==='AP1'?'First +':end==='AG1'?'First −':address(end),17,ink)")
s=s.replace('const pins=${JSON.stringify(pins)}','${address.toString()}\nconst pins=${JSON.stringify(pins)}')
p.write_text(s)
p=Path('lab/build-steps.js')
s=p.read_text().replace("'+h+'</b>","'+address(h)+'</b>").replace("A is the board prefix. P and G are upper rails, + and − are lower rails.","Use the letters and numbers printed on the board.")
s=s.replace("if(t.stage===0)h.textContent='USB unplugged. Each rail has 10 groups of five. Use the middle gap between groups 5 and 6 for the short bridges. For the long jumpers, socket 50 is the last hole. Match red to red and blue to blue.'","""if(t.stage===0)h.textContent=t.pts[0].endsWith('50')?'USB unplugged. Use the last hole on each matching stripe, just past the printed 60.':'USB unplugged. Find 30 and 35 on the main grid. The gap near 32 is the center. Both ends stay on the same stripe.'""")
s=s.replace(' if(close){',""" if(t.stage===0&&!t.pts[0].endsWith('50')){
 const yy=xy[0][1]<400?304:664
 layer+='<rect x="982" y="'+(yy-16)+'" width="36" height="22" rx="5" fill="#00695e"/><text x="1000" y="'+yy+'" font-size="15" text-anchor="middle" fill="white">32</text>'
 }
 if(close){""")
p.write_text(s)
p=Path('lab/build-ui.html')
p.write_text(p.read_text().replace('63 columns · 50 per rail','Board view'))
p=Path('R3-Build/README.md')
s=p.read_text()
s=s[:s.index(' Rail counts')]+"""

First checkpoint: phase 1 only, six bridges. Use the middle gap by main grid position 32 between the printed 30 and 35. One short bridge on each stripe. The two long links use the last holes past 60, red to red and blue to blue. Never connect red to blue. The CSV rail numbers are internal identifiers only. Use the visual guide. Stop after phase 1 for a visual check.

"""+s[s.index('The R3 remains'):]
p.write_text(s)
p=Path('lab/railfix.py');s=p.read_text();s=s[s.index("s=['<svg"):];s=s[:s.index('for i in range(10):')]+"""for i in range(1,64):
 y=117+(i-1)*10
 for x in [174,188,202,216,230,262,276,290,304,318]:
  s.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#c8d4dd"/>')
 if i==1 or i%5==0:txt(145,y+4,str(i),12)
 if i==32:txt(235,y+5,'32',16,'#008064')
"""+s[s.index("path('M80 712"):]
s=s.replace('50 sockets per rail','Use the printed numbers').replace('Count groups of five, skipping gaps.','Find 30 and 35 on the main grid.').replace('The central grid has its own numbering.','32 is two holes past 30.').replace('Current position  /  20–21','Photo position  /  near 25').replace('Target position  /  25–26','Center gap  /  near 32').replace('Bottom links  /  socket 50','Last holes  /  just past 60')
exec(s)
