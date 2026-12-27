from pathlib import Path
import base64
data=base64.b64encode(Path('V5/Inventory.png').read_bytes()).decode()
html='''<!doctype html><meta charset=utf-8><title>V5 • Parts checklist</title><style>*{box-sizing:border-box}body{max-width:960px;margin:auto;padding:24px;font:16px Segoe UI,Arial;color:#17293d}header{background:#122940;color:white;padding:18px 22px;border-radius:14px}h1{font-size:26px;margin:0 0 5px}main{display:grid;grid-template-columns:1fr 1fr;column-gap:24px}label{display:flex;align-items:center;gap:9px;height:83px;border-bottom:1px solid #ccd9db;cursor:pointer}input{width:19px;height:19px;accent-color:teal}input:checked~div{opacity:.45}small{display:block;font-size:13px;color:#486070;margin-top:4px}i{width:114px;height:68px;flex:none;background:no-repeat url(data:image/png;base64,'''+data+''');background-size:438px auto}svg{width:114px;flex:none}footer{margin-top:18px;padding:13px;background:#e7f6f2;border-radius:10px;font-size:14px;line-height:1.5}@media(max-width:750px){main{display:block}}@page{size:letter;margin:6mm}</style><header><h1>VinylAudio V5 &nbsp; / &nbsp; R3 parts checklist</h1>One-board prototype candidate &nbsp; • &nbsp; Check off each item as you find it</header><main>'''
labels=[('1 × ELEGOO UNO R3','Leave the R4 running V4.'),('1 × USB data cable','Square USB-B plug for the R3'),('1 × 830-point breadboard','Keep the second as a backup.'),('2 × B5K metal pots','Volume and timer • three pins'),('1 × 74HC595 chip','16 pins • eight per side'),('10 × push buttons','Small four-leg tactile switches'),('16 × display LEDs','One color of your choice'),('4 × status LEDs','Green, yellow, blue and red'),('2 buzzers to compare','Only one planned for the circuit'),('1 × PN2222 transistor','Check the exact printed code.'),('1 × 1N4007 diode','Black body with a silver band'),('1 × 100 nF capacitor','Ceramic • marked 104'),('8 × 2 kΩ resistors','Red · black · red · gold'),('5 × 10 kΩ resistors','Brown · black · orange · gold'),('1 × 1 kΩ resistor','Brown · black · red · gold'),('Jumper wires','86 links • mixed lengths')]
for i in [k for j in range(8) for k in (j,j+8)]:
 name,desc=labels[i]
 if 12<=i<=14:
  colors=['#ce241e' if i==12 else '#82401f','#17191e','#ef7812' if i==13 else '#ce241e','#b38a32']
  pic='<svg viewBox="0 0 120 60"><path d="M6 30H114" stroke="#92989c" stroke-width="3"/><rect x="23" y="19" width="74" height="22" rx="9" fill="#e5cea3"/>'+''.join(f'<rect x="{x}" y="19" width="6" height="22" fill="{col}"/>' for x,col in zip([34,46,58,82],colors))+'</svg>'
 else:
  y=[206,368,510,659,815,949,1065,1191,206,368,510,659,0,0,0,1191][i]
  height=[65,47,45,50,41,38,37,40,62,48,44,49,0,0,0,39][i]
  pic=f'<i style="height:{height}px;background-position:{-5 if i<8 else -228}px {height/2-y*438/1199:.1f}px"></i>'
 html+=f'<label><input type=checkbox>{pic}<div><strong>{name}</strong><small>{desc}</small></div></label>'
html+='''</main><footer><b>Identification only.</b> Keep the R3 disconnected. Pictures are examples. The resistor bands shown apply to four-band parts with gold tolerance bands. For five-band parts, use the value printed on the kit bag.</footer>'''
Path('R3-OneChip/R3-Checklist.html').write_text(html,encoding='utf8')

