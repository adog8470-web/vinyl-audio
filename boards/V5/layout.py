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
    for b in 'AB':
        for k in (r,('+' if r=='P' else '-')):wire(rail(b,k,25),rail(b,k,26),n)
        wire(rail(b,r,50),rail(b,('+' if r=='P' else '-'),50),n)
    wire('A'+('+' if r=='P' else '-')+'1','B'+r+'1',n)
    wire('UNO.'+n,'A'+r+'1',n)
ios=['DS','CLK','LAT','R1','R2','R3','C1','C2','C3','C4','DRIVE','USB','VOL',None,'TIME','TIMER','MUTE','ALARM']
for i,n in enumerate(ios):
    if n:nets[n].append('UNO.'+('D'+str(i+2) if i<12 else 'A'+str(i-12)))
for j,x in enumerate((1,56)):
    ns=['L'+str(j*8+i) for i in range(2,8)]+['L'+str(j*8+8),'GND','CHAIN' if not j else 'NC','5V','CLK','LAT','GND','CHAIN' if j else 'DS','L'+str(j*8+1),'5V']
    part('U'+str(j+1),holes('A','e',*range(x,x+8))+holes('A','f',*range(x+7,x-1,-1)), ' '.join(map(str,range(1,17))),ns)
    part('C'+str(j+1)+' 100n',[f'Ah{x}',f'AG{2 if not j else 46}'],'1 2',['5V','GND'])
for i in range(20):
    b,x=('A',9+3*i) if i<16 else ('B',42+3*(i-16))
    n='L'+str(i+1) if i<16 else ios[[11,15,16,17][i-16]]
    part('LED'+str(i+1),holes(b,'g',x,x+1),'A K',[n,'K'+str(i)])
    q=round((x-1)/1.2)
    while b+'G'+str(q) in used:q+=1
    part('R'+str(i+1)+' 2k',[f'{b}j{x+1}',f'{b}G{q}'],'1 2',['K'+str(i),'GND'])
for i in range(10):
    x=2+i*4
    part('S'+str(i+1),[f'B{r}{k}' for k in (x,x+2) for r in 'ef'],'1a 1b 2a 2b',['R'+str(i//4+1)]*2+['C'+str(i%4+1)]*2)
for i in range(4):
    part('RP'+str(i+1)+' 10k',[f'Bj{4+4*i}',f'BP{3+3*i}'],'1 2',['C'+str(i+1),'5V'])
for i,n in enumerate(['VOL','TIME']):
    x=17+28*i
    part('P'+str(i+1),holes('A','b',x,x+1,x+2),'CCW W CW',['GND',n,'5V'])
part('Q1',holes('B','d',58,59,60),'E B C',['GND','BASE','SW'])
part('RB 1k',holes('B','a',55,59),'1 2',['DRIVE','BASE'])
part('RD 10k',[ 'Bb59','B-48'],'1 2',['BASE','GND'])
part('BZ1',holes('B','h',58,60),'+ -',['5V','SW'])
part('D1',holes('B','j',57,61),'K A',['5V','SW'])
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
            if h in ['Af1','Af56','Ah1','Ah56']:pass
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
for name,ids in [('00 Overview',range(1,83)),('01 Power',[*range(1,17),*range(56,63),*range(64,72)]),('02 Logic',[17,18,19,20,21,63]),('03 Display',[*range(49,56),*range(72,81)]),('04 Matrix',range(22,42)),('05 Controls',range(43,49)),('06 Sound',[42,81,82])]:
    svg=[];rect(0,0,1880,2350,'#f2f6f9')
    label(40,39,'V5  /  '+name+'    •    DESIGN REVIEW ONLY    /    USB 5 V',23,align='start')
    for b,y in [('A',0),('B',620)]:
        rect(24,y+60,1820,509,'white');label(65,y+335,b,35)
        for r in 'PGjihgfedcba+-':
            railrow=r in 'PG+-'
            c=color('5V' if r in 'P+' else 'GND') if railrow else '#93a6b4'
            for i in range(1,51 if railrow else 64):
                h=b+r+str(i);x,Y=point(h)
                if i==1:label(100,Y+5,r,17,c)
                if r in 'jPa-':label(x,Y+(-15 if r in 'jP' else 22),i,11)
                dot(x,Y,c)
    for ref,hs in bodies:
        x,y=point(hs[0]);X,Y=point(hs[-1])
        if ref.startswith('U'):
            rect(x-10,Y-13,202,104,'#243948');label(x+87,Y+44,ref+'  74HC595',16,'white');dot(x,y,'#ffdc73',6)
        elif ref.startswith('S'):
            rect(x-8,Y-8,68,94,'#dce5ed');dot(x+26,Y+39,'#31495e',22);label(x+26,Y+44,ref,15,'white')
        elif ref.startswith('LED'):
            line(x,y,X,Y,'#ba3545',11);label(x+13,y+24,ref[3:],13);label(x,y+4,'+',12,'white')
        else:
            line(x,y,X,Y,'#a37a38',8)
            label((x+X)/2,(y+Y)/2-7,ref.split()[0],11)
    selected=[]
    for i,(a,b,n) in enumerate(wires,1):
        if i not in ids:continue
        selected.append((i,a,b,n))
        X,Y=point(b);c=color(n)
        if a.startswith('UNO'):
            x,y=X,Y+(105 if b[1]<='e' else -96)
            if b[1] in 'PG':y=Y+50
            if a=='UNO.D3':x+=40
            if a=='UNO.D4':y-=30
            rect(x-18,y-11,36,21,c);label(x,y+4,a[4:],12,'white')
        else:
            x,y=point(a);dot(x,y,c,6)
        mid=(y+Y)/2+(i%7-3)*7
        if abs(X-x)>90 and y==Y:mid=y-40-i%7*9
        svg.append(f'<path d="M{x} {y} L{x} {mid} H{X} V{Y}" stroke="{c}" stroke-width="2.6" fill="none" opacity=".8"><title>{i} {a} {b} {n}</title></path>')
        dot(X,Y,c,6)
    label(42,1242,'Jumper index   /   Arduino pins shown as flags   /   dots mark ends   /   crossings are insulated',20,align='start')
    for j,(i,a,b,n) in enumerate(selected):
        label(45+j//22*455,1280+j%22*27,f'{i:02}  {a:9} →  {b:7}  {n}',17,color(n),'start')
    export(name,1305+min(22,len(selected))*27)
svg=[];rect(0,0,1880,2600,'white')
label(50,55,'V5   /   Electrical schematic • identical net names connect across symbols',26,align='start')
allparts=[('UNO R4',[(h[4:],n) for a,h,n in [(0,a,n) for a,b,n in wires if a.startswith('UNO')]])]
for ref,hs in bodies:allparts.append((ref,[(l,n) for r,l,h,n in pins if r==ref]))
ys=[95]*4
for ref,terms in allparts:
    k=ys.index(min(ys));x=45+460*k;y=ys[k];h=40+23*len(terms)
    rect(x,y,190,h,'#e6edf4');label(x+12,y+22,ref,16,align='start')
    for i,(l,n) in enumerate(terms):
        t=y+44+23*i;label(x+172,t,l,15,align='end');line(x+190,t-5,x+233,t-5,color(n),2);label(x+243,t,n,16,color(n),'start')
    ys[k]+=h+14
export('07 Schematic',max(ys)+20)

