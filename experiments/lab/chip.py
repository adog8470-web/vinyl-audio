from pathlib import Path
p=Path('R3-Build/Guided.html')
s=p.read_text(encoding='utf8')
a=s.index('const seq=[],cuts=[]')
b=s.index('const ids=new Map',a)
s=s[:a]+"""const cuts=[0], namesToCheck=['U1','J62','J57','J58','J61','J09','J10','J11','J04','J08']
const seq=namesToCheck.map(name=>todo.find(t=>t.name===name))
if(seq.some(x=>!x))throw Error('missing wire')
const checks=['Notch faces left toward buttons. Pin 1 at e41. Two rows of legs straddle the central groove.','Pin 16 supply: j41 to upper red + rail.','Pin 8 ground: a48 to lower blue − rail.','Pin 13 output enable: j44 to upper blue − rail.','Pin 10 reset: j47 to upper red + rail.','Data: R3 D2 to g43.','Clock: R3 D3 to g46.','Latch: R3 D4 to g45.','R3 5V (not VIN or 3.3V) to upper red + rail.','R3 GND to upper blue − rail.']
"""+s[b:]
s=s.replace('vinyl.r3.noBuzzer.1','vinyl.chiptest.v1').replace("location.pathname.endsWith('/Guided.html')","true").replace("i<=pos?'':'none'","i===pos||el.dataset.ref==='U1'?'':'none'").replace('137 / 137','10 / 10').replace('127 / 127','10 / 10').replace('46 components · 81 wires · 8 stages','Chip orientation and nine leads reviewed').replace('Rehearsal complete','Visual check complete').replace('Guided assembly · Board view','LED troubleshooting').replace('Unpowered build · USB unplugged · No buzzer or driver · Stop before R3 leads','USB unplugged • Compare existing wires only').replace(" let vb=base,layer=''"," $('hint').textContent=done?'Keep power off and report any mismatches.':checks[pos];let vb=base,layer=''").replace('</head>','</head>').replace('<div id="guide">','<style>#phase,#pots,#fixpots{display:none}</style><div id="guide">')
Path('R3-Build/CheckLEDs.html').write_text(s,encoding='utf8')
