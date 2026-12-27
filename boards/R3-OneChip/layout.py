from pathlib import Path
import csv,json,itertools
from collections import defaultdict
from math import hypot
from html import escape
out=Path(__file__).parent/'Review'
out.mkdir(exist_ok=True)
pins=[]; wires=[]; used=set(); bodies=[]
nets=defaultdict(list)
def point(h):
    b,r,n=h[0],h[1],int(h[2:])
    y=0 if b=='A' else 620
    if r in 'PG+-':
        return 110+26*(n+1+(n-1)//5),y+{'P':90,'G':116,'+':506,'-':532}[r]
    return 110+n*26,y+185+26*'jihgfedcba'.index(r)+(52 if r<='e' else 0)
def occupy(h):
    assert h not in used,h
    used.add(h)
def pin(name,label,h,net):
    occupy(h);pins.append((name,label,h,net))
    nets[net].append(h)
def part(name,holes,labels,ns):
    for l,h,n in zip(labels.split(),holes,ns,strict=True):pin(name,l,h,n)
    bodies.append((name,holes))
def holes(b,r,*cols):return [b+r+str(c) for c in cols]
def group(h):
    if h.startswith('UNO'):return h
    if h[1] in 'PG+-':return h[:2]+str((int(h[2:])-1)//25)
    return h[0]+('T' if h[1]>='f' else 'B')+h[2:]
def free(h):
    if h.startswith('UNO'):return [h]
    if h[1] in 'PG+-':
        start=1+25*((int(h[2:])-1)//25)
        return holes(h[0],h[1],*range(start,start+25))
    return [h[0]+r+h[2:] for r in ('ghij' if h[1]>='f' else 'dcba')]
def wire(a,b,n):
    for h in (a,b):
        if not h.startswith('UNO'):occupy(h)
    wires.append((a,b,n))
def rail(b,r,i):return b+r+str(i)
for r,n in [('P','5V'),('G','GND')]:
    for b in 'A':
        for k in (r,('+' if r=='P' else '-')):wire(rail(b,k,25),rail(b,k,26),n)
        wire(rail(b,r,50),rail(b,('+' if r=='P' else '-'),50),n)

    wire('UNO.'+n,'A'+r+'1',n)
ios=['DS','CLK','LAT','R1','R2','R3','C1','C2','C3','C4','DRIVE',None,'VOL','BANK1','TIME','BANK2','BANK3','BANK4']
for i,n in enumerate(ios):
    if n:nets[n].append('UNO.'+('D'+str(i+2) if i<12 else 'A'+str(i-12)))
x=41
part('U1',holes('A','e',*range(41,49))+holes('A','f',*range(48,40,-1)), ' '.join(map(str,range(1,17))),['Q1','Q2','Q3','Q4','Q5','Q6','Q7','GND','NC','5V','CLK','LAT','GND','DS','Q0','5V'])
part('CB 100n',['Ah41','AG34'],'1 2',['5V','GND'])
for k in range(4):
    part('R'+str(k+1)+' 2k',[f'Ae{50+k}',f'Af{50+k}'],'1 2',['Q'+str(k),'COL'+str(k+1)])
for i in range(10):
    x=1+4*i
    part('S'+str(i+1),[f'A{r}{k}' for k in (x,x+2) for r in 'ef'],'1a 1b 2a 2b',['R'+str(i//4+1)]*2+['C'+str(i%4+1)]*2)
    if i<4:part('RP'+str(i+1)+' 10k',[f'Aj{x+2}',f'AP{3+3*i}'],'1 2',['C'+str(i+1),'5V'])
for i in range(20):
    # Eight display lamps and two indicators on each edge.
    top=i<8 or i in (16,17)
    pos=i%8 if i<16 else 8+i%2
    x=2+4*pos
    ns=['COL'+str(1+i%4),'BANK'+str(1+i//4)] if i<16 else ['Q'+str(i-12),'K'+str(i+1)]
    part('LED'+str(i+1),holes('A','i' if top else 'b',x,x+2),'A K',ns)
    if i>=16:
        part('R'+str(i-11)+' 2k',['A'+('j' if top else 'a')+str(x+2),'A'+('G' if top else '-')+str(30+3*(i%2))],'1 2',[ns[1],'GND'])
for i,x in enumerate([54,61]):
    part('P'+str(i+1),holes('A','a',x,x+1,x+2),'CCW W CW',['GND',['VOL','TIME'][i],'5V'])
part('Q1',holes('A','g',55,56,57),'E B C',['GND','BASE','SW'])
part('RB 1k',holes('A','i',59,56),'1 2',['DRIVE','BASE'])
part('RD 10k',['Aj56','AG45'],'1 2',['BASE','GND'])
part('BZ1',holes('A','h',60,62),'+ -',['5V','SW'])
part('D1',holes('A','j',60,63),'K A',['5V','SW'])
owners={}
for n,points in nets.items():
    for h in points:
        assert owners.setdefault(group(h),n)==n,(n,h)
    units=list({group(h):h for h in points}.values())
    # Switch pairs bridge the trench internally. Row wiring below, columns above.
    units=[h for h in units if not ((n in ['R1','R2','R3'] and h[1]=='f') or (n in ['C1','C2','C3','C4'] and h[1]=='e'))]
    if n in ['5V','GND']:
        for h in units:
            if h[1] in 'PG+-':continue
            r=('P' if n=='5V' else 'G')
            if h[1]<='e':r=('+' if r=='P' else '-')
            target=holes(h[0],r,*range(1,51))
            if any((a in target or b in target) and v==n and (group(a)==group(h) or group(b)==group(h)) for a,b,v in wires):continue
            _,a,b=min((hypot(point(a)[0]-point(b)[0],point(a)[1]-point(b)[1]),a,b) for a in free(h) if a not in used for b in target if b not in used)
            wire(a,b,n)
    else:
        for u,v in zip(units,units[1:]):
            wire(next(a for a in free(u) if a not in used),next(a for a in free(v) if a not in used),n)
def color(n):
    return {'5V':'#d32439','GND':'#182739','CLK':'#ad6700','LAT':'#904ac5','DS':'#2663cc','CHAIN':'#2663cc','DRIVE':'#d14298'}.get(n,'#037a6a' if n.startswith('R') else '#b74609' if n.startswith('C') else '#1561c0')
with (out/'Parts.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['Ref','Terminal','Hole','Net']);w.writerows(pins)
with (out/'Jumpers.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['ID','From','To','Net','Color'])
    for i,(a,b,n) in enumerate(wires):w.writerow([i+1,a,b,n,color(n)])
print(len(wires),len(pins))

# Reconstruct electrical continuity including normally common switch pairs.
graph=defaultdict(set)
def join(a,b):
    graph[group(a)].add(group(b));graph[group(b)].add(group(a))
for a,b,n in wires:join(a,b)
for ref,hs in bodies:
    if ref.startswith('S'):join(*hs[:2]);join(*hs[2:])
for n,ps in nets.items():
    seen=set();stack=[group(ps[0])]
    while stack:
        h=stack.pop()
        if h not in seen:seen.add(h);stack.extend(graph[h])
    assert all(group(h) in seen for h in ps),n
    assert all(owners.get(h,n)==n for h in seen),n
print('Connected and isolated',len(nets),'nets')
def rect(x,y,w,h,c):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{c}"/>')
def label(x,y,s,size=13,c='#142839',align='middle'):
    svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-family="Consolas,monospace" font-size="{size}" fill="{c}">{escape(str(s))}</text>')
def line(x,y,X,Y,c,w=3):
    svg.append(f'<path d="M{x} {y} L{X} {Y}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>')
def dot(x,y,c,r=4):svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
def export(name,height):
    (out/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1880 {height}" width="5640" height="{3*height}">'+''.join(svg)+'</svg>',encoding='utf8')
svg=[];rect(0,0,1880,2600,'white')
label(50,55,'V5   /   Electrical schematic • identical net names connect across symbols',26,align='start')
allparts=[('UNO R3',[(h[4:],n) for a,h,n in [(0,a,n) for a,b,n in wires if a.startswith('UNO')]])]
for ref,hs in bodies:allparts.append((ref,[(l,n) for r,l,h,n in pins if r==ref]))
ys=[95]*4
for ref,terms in allparts:
    k=ys.index(min(ys));x=45+460*k;y=ys[k];h=40+23*len(terms)
    rect(x,y,190,h,'#e6edf4');label(x+12,y+22,ref,16,align='start')
    for i,(l,n) in enumerate(terms):
        t=y+44+23*i;label(x+172,t,l,15,align='end');line(x+190,t-5,x+233,t-5,color(n),2);label(x+243,t,n,16,color(n),'start')
    ys[k]+=h+14
export('Schematic',max(ys)+20)

