from simulator import *
from pathlib import Path
import json,xml.etree.ElementTree as ET
from itertools import combinations
root=Path(__file__).parent
for f in (root/'Review').glob('*.svg'):ET.parse(f)
d=json.loads((root/'sketch/diagram.json').read_text())
ids={p['id'] for p in d['parts']}
assert all(end.split(':')[0] in ids for a,b,*_ in d['connections'] for end in (a,b))
b=Bench()
assert [b.tick(i*.08+.01)[0] for i in range(16)]==[1<<i for i in range(16)]
for i in range(6):
    e=Engine(mode=i)
    masks=[e.render(sample(t),t,35,False) for t in np.arange(0,5,.025)]
    assert max(masks)>0 and max(masks)<=65535 and e.bpm==120
    print(MODES[i],len(set(masks)),'patterns, synthetic',e.bpm,'BPM')
b.key(1,2);assert b.engine.mode==1
b.key(2,2);assert b.tick(2.1)[1][2] and b.tick(2.7)[0]==0
b.key(2,3);b.key(3,3);assert not b.play
b.key(4,3);assert b.track==4
b.key(5,3);assert b.track==0
b.key(6,3);assert b.tick(3.5)[1][1] and b.tick(303.1)[2] and not b.tick(303.5)[2]
b.key(7,5);assert b.end is None
b.pots[1]=1023;b.key(6,5);assert b.end==3605
assert b.tick(3636)[1][3]==False
b.key(8,3636);assert b.output
b.key(9,3637);assert b.tick(3637.01)[0]==1
b.key(10,3640);assert b.tick(3641)[0] and not b.tick(3702)[0]
b.link=False;assert not b.tick(3703)[1][0]
p=Pickup()
assert p.step(0,50)==None and p.step(512,50)==None and p.step(534,50)==52
assert p.step(535,12)==None and p.step(545,12)==None and p.step(123,12)==None and p.step(145,12)==14
e=Engine()
e.render(sample(0),0,0,False)
assert e.render(sample(0),.1,50,False)==255
for mode in (0,1,2,3):
    assert Engine(mode=mode).render(sample(0)*.1,0,50,False)==Engine(mode=mode).render(sample(0),0,50,False)
    assert Engine(mode=mode).render(sample(0)*0,0,50,False)==0
for raw in range(1024):
    z=Bench();z.pots[1]=raw;z.key(6,0)
    assert z.end==300*(1+raw*12//1024)
# Closed switches form connected components. A single selected row pulls its entire component low.
for pattern in range(1024):
    closed=[(i//4,3+i%4) for i in range(10) if pattern>>i&1]
    read=[]
    for row in range(3):
        low={row}
        for _ in range(7):
            for a,c in closed:
                if a in low or c in low:low.update([a,c])
        read.extend(row*4+c-3 for c in low if c>=3)
    assert (len(read)==1)==(len(closed)==1)
print('PASS: Python model, startup 16 bits, statuses, keys 1-10, 2 knobs, timer, pulse, sleep, overlays, static matrix x1024, SVG XML and Wokwi component references')
