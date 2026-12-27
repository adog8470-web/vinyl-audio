from pathlib import Path
def patch(f,*pairs):
 p=Path(f);s=p.read_text(encoding='utf8')
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 p.write_text(s,encoding='utf8')
patch('lab/buildmap.cjs',('64 columns','63 columns'),('rail?50:64','rail?50:63'),('rail?i+1+Math','rail?i+1.5+Math'),('114,458,1802','114,458,1774'))
patch('lab/build-ui.html',('64 columns','63 columns · 50 per rail'))
patch('lab/buildcheck.cjs',('i<=64','i<=63'))
patch('lab/build-steps.js',('USB unplugged. Confirm 50 sockets per rail before proceeding. Count rail holes from the left, skipping gaps. The 1–64 labels belong to the main grid only. Pause if the rail count differs.',"USB unplugged. Each rail has 10 groups of five. Use the middle gap between groups 5 and 6 for the short bridges. For the long jumpers, socket 50 is the last hole. Match red to red and blue to blue."))
patch('R3-Build/README.md',('64 columns numbered from the left. Column 64 stays empty.','63 columns numbered from the left with the photo rotated 90 degrees counterclockwise.'))
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="800" style="font-family:Segoe UI,Arial" viewBox="0 0 1000 800"><rect width="1000" height="800" fill="#f2f6fa"/>']
def txt(x,y,v,size=19,c='#142d43'):
 s.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="600">{v}</text>')
def path(d,c,w=5):
 s.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-linecap="round" stroke-width="{w}"/>')
txt(33,43,'R3    /    Power rails in your photo',31)
txt(34,74,'Row 1 at the top   •   All power disconnected',18)
for x,c in [(80,'#166699'),(126,'#be2741'),(370,'#166699'),(416,'#be2741')]:
 txt(x-7,111,'−' if c=='#166699' else '+',24,c)
 path(f'M{x-14} 124 V717',c,3)
 for i in range(50):
  y=132+10*(i+i//5)
  s.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#465c70"/>')
 path(f'M{x} 352 Q{x+12} 362 {x} 372','#c28325',6)
 path(f'M{x} 412 Q{x+12} 422 {x} 432','#008064',7)
for i in range(10):
 txt(20,158+60*i,str(i+1),16)
 for j in range(5):
  for x in [174,188,202,216,230,262,276,290,304,318]:
   s.append(f'<circle cx="{x}" cy="{132+60*i+10*j}" r="3" fill="#c8d4dd"/>')
for y,n in [(352,20),(372,21),(412,25),(432,26),(712,50)]:txt(440,y+5,str(n),15)
path('M80 712 V750 H370 V712','#166699',6)
path('M126 712 V777 H416 V712','#be2741',5)
txt(509,146,'50 sockets per rail',27)
txt(510,181,'Count groups of five, skipping gaps.')
txt(510,211,'The central grid has its own numbering.')
txt(510,313,'Current position  /  20–21',23,'#986018')
txt(510,345,'The four green loops appear here.')
path('M472 361 H975','#c28325',2)
txt(510,420,'Target position  /  25–26',23,'#006f56')
txt(510,451,'Move each loop down one group.')
txt(510,480,'Keep both ends on the same stripe.')
txt(510,597,'Bottom links  /  socket 50',23)
txt(510,631,'Blue to blue appears present.')
txt(510,667,'Red to red appears missing.')
txt(510,733,'Colors represent the rails, not wire colors.',16)
txt(510,760,'Diagram only • internal continuity untested',16)
Path('R3-Build/Rails.svg').write_text(''.join(s)+'</svg>',encoding='utf8')

