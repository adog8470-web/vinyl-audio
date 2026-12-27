from pathlib import Path
import csv, json
out=Path('V6-Beat')
parts=[];holes=set(); nets={}; paths=[]
def rail(i):return i+1.5+(i-1)//5
def nearest(n):return min(range(2,50),key=lambda i:abs(rail(i)-n))
def loc(h):
 if h.startswith('-'):return (rail(int(h[1:])),13)
 return int(h[1:]),'jihgfedcba'.index(h[0])+(2 if h[0]<='e' else 0)
def add(b,name,kind,labels,wire,tag=''):
 for hole,net in labels:
  assert 1<=loc(hole)[0]<=63 and (b,hole) not in holes,(b,hole)
  holes.add((b,hole))
  key=(b,('GNDR' if int(hole[1:])>25 else 'GNDL') if hole.startswith('-') else ('upper' if hole[0]>='f' else 'lower')+hole[1:])
  assert nets.setdefault(key,net)==net,(key,net,nets[key])
 if kind in ('res','short','lead'):
  start=loc(labels[0][0])
  finish=loc(labels[1][0]) if len(labels)>1 else (start[0],-5 if tag=='top' else 18)
  paths.append((b,name,start,finish))
 parts.append(dict(b=b,name=name,kind=kind,labels=labels,wire=wire,tag=tag))
def led(b,n,x,y,pin,col,title):
 net='LED'+str(n)+'K'
 add(b,title,'led',[(y+str(x-1),pin),(y+str(x+1),net)],col,str(n))
 add(b,'R'+str(n)+' · 2 kΩ','res',[('f'+str(x+1),net),('-'+str(nearest(x+1)),'GND')],'#99602b')
 add(b,title+' signal','lead',[('j'+str(x-1),pin)],'#007e76','top')
for i,x in enumerate([5,10,15,20,25,29,35,39,44,49,54,59]):
 d=min(i,11-i)
 led('A',i+1,x,'iihhgg'[d],'D'+str(i+2) if i<11 else 'A0',['red','red','yellow','yellow','yellow','green'][d],'L'+str(i+1))
for i,(x,col,title) in enumerate([(13,'green','Link'),(25,'yellow','Timer'),(39,'red','Alarm'),(51,'blue','Mute')]):
 led('B',i+1,x,'h','D'+str(6+i),col,title)
for i,(x,title) in enumerate([(7,'Media'),(19,'Timer key'),(45,'Mode'),(57,'Mute key')]):
 l,r=str(x-1),str(x+1);pin='D'+str(2+i)
 add('B',title,'switch',[('f'+l,pin),('e'+l,pin),('f'+r,'GND'),('e'+r,'GND')],'#132438',str(i))
 add('B',title+' signal','lead',[('j'+l,pin)],'#6a55b5','top')
 add('B',title+' return','short',[('b'+r,'GND'),('-'+str(nearest(x+1)),'GND')],'#253643')
add('B','B5K timer','dial',[('j30','5V'),('j32','A0'),('j34','GND')],'#d17a21')
for i,p in enumerate(['5V','A0','GND']):
 add('B','Dial '+p,'lead',[('f'+str(30+2*i),p)],['#db3343','#ba661a','#253643'][i],'bottom')
for b in 'AB':
 for k,n in [(1,'left'),(50,'right')]:
  add(b,n+' ground','lead',[('-'+str(k),'GND')],'#253643','bottom')
# Check paths including bends over the lower unused rail. A margin of 0.42 grid pitches is used for centerlines.
def dist(p,a,b):
 x,y=p;u,v=a;dx=b[0]-u;dy=b[1]-v
 t=max(0,min(1,((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy)))
 return ((x-u-t*dx)**2+(y-v-t*dy)**2)**.5
for b,n,a,z in paths:
 for board,h in holes:
  q=loc(h)
  if b==board and q not in [a,z]:assert dist(q,a,z)>.42,(n,h)
 for board,nn,c,d in paths:
  if b==board and n!=nn and max(a[1],z[1])>=min(c[1],d[1]) and min(a[1],z[1])<=max(c[1],d[1]):
   assert max(a[0],z[0])<min(c[0],d[0]) or min(a[0],z[0])>max(c[0],d[0]),(n,nn)
for b in 'AB':
 pins=[p['labels'][0][1] for p in parts if p['b']==b and p['kind']=='lead']
 assert len(pins)==len(set(pins))+pins.count('GND')-1
 print(b,len(pins),'leads',pins.count('GND'),'ground',len([h for h in holes if h[0]==b]),'holes')
def pretty(h):
 if not h.startswith('-'):return h
 n=rail(int(h[1:]))
 return 'lower blue − near '+str(n)
with open(out/'Map.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['Board','Part','Type','Proposed terminals / nets'])
 for p in parts:w.writerow([p['b'],p['name'],p['kind'],' | '.join(pretty(h)+' = '+n for h,n in p['labels'])])
print(len(parts),len(paths),'routes, no centerline conflicts')
Path('lab/v6.json').write_text(json.dumps(parts))

