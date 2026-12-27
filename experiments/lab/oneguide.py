from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from pathlib import Path
import csv
c=Canvas('R3-OneChip/Guide.pdf',pagesize=(792,612))
c.setTitle('VinylAudio V5 | Simulator and circuit review')
ink='#152e36';teal='#066858';pale='#e9f5f0';gray='#48616c'
def box(x,y,w,h,col,r=8):
 c.setFillColor(HexColor(col));c.roundRect(x,612-y-h,w,h,r,fill=1,stroke=0)
def txt(x,y,t,size=12,col=ink,font='Helvetica'):
 c.setFillColor(HexColor(col));c.setFont(font,size);c.drawString(x,612-y,t)
def wrap(x,y,t,w,size=11.5,col=gray):
 for l in simpleSplit(t,'Helvetica',size,w):
  txt(x,y,l,size,col);y+=size*1.36
 return y
def head(tag,title,sub):
 box(0,0,792,39,ink,0);txt(30,25,'VINYL AUDIO     /     V5',12,'#92f3cd','Helvetica-Bold');txt(595,25,tag,11,'#ffffff','Helvetica-Bold')
 txt(30,78,title,27,ink,'Helvetica-Bold');txt(31,101,sub,12,gray)
def foot():
 box(30,568,732,1,'#c7d7da',0);txt(30,590,'DESIGN REVIEW ONLY     /     Physical assembly remains on hold.',10,gray,'Helvetica-Bold')
 txt(690,590,'V5   /   %02d'%c.getPageNumber(),11,teal,'Helvetica-Bold');c.showPage()
def step(x,y,num,title,body,w=272):
 box(x,y,25,25,pale);txt(x+9,y+17,str(num),12,teal,'Helvetica-Bold')
 txt(x+35,y+17,title,13,ink,'Helvetica-Bold');end=wrap(x+35,y+37,body,w-35)
 return end
def pic(f,x,y,w):
 h=w*920/1240;c.drawImage('R3-OneChip/'+f+'.png',x,612-y-h,w,h)
def note(y,a,b):
 box(30,y,732,66,pale);txt(44,y+21,a,12,teal,'Helvetica-Bold');wrap(44,y+40,b,690,11)
head('01   /   START HERE','Open your first simulation','You only need the Simulator.html file and a browser. Leave the Arduino disconnected.')
pic('Preview',30,129,439)
step(490,125,1,'Open the V5 folder','If you downloaded the ZIP, right-click it and choose Extract All. Open the extracted V5 folder.')
step(490,212,2,'Open Simulator.html','Double-click it. If Windows asks for an app, choose Microsoft Edge. No Python or VS Code is needed.')
step(490,303,3,'Watch the light sweep','Each light turns on in order. Look for Adaptive bass and the green USB dot. This is a virtual USB link.')
step(490,398,4,'Try Mode','Click Mode once. The title changes to Spectrum. Wait a moment between presses.')
note(485,'If the window does not open','Open Edge, press Ctrl+O and select Simulator.html. If you see source code, check the filename ends in .html. Keep the simulator tab in front while testing. Refresh to reset the virtual board.')
foot()
head('02   /   TRY IT','Four quick checks','These exercises affect the virtual panel only. Windows volume, playback and Bluetooth settings stay unchanged.')
for ix,(title,steps) in enumerate([
('Five-minute steps',['Choose 5 to 60 minutes. Each preview light means five minutes.','Press Timer. Turning the knob now leaves the current countdown unchanged.','Press Clear. The animation resumes.']),
('Volume without jumps',['Set Windows volume to 42%. Move the volume knob near 42% with the arrow keys.','When Knob linked appears, move two more points. The Windows slider should follow.','Move Windows volume separately. The knob releases. Move slowly to match it again.']),
('Display and media keys',['Press Mode to cycle through six visual patterns. Sensitivity adjusts automatically.','Previous and Next change the test input. Play / pause stops the moving input.','Try Startup for the sweep and Custom for a moving pair of lights.']),
('Link and output',['Press Output to toggle PC and Bluetooth. These labels represent simulated devices.','Press Disconnect USB. After about 1.5 simulated seconds the USB dot goes dark.','Press Connect USB. Press Mute twice to check the indicator and restore the display.'])]):
 x=30+ix%2*375;y=121+ix//2*222
 box(x,y,357,209,'#f2f6f7');txt(x+15,y+26,title,16,teal,'Helvetica-Bold')
 for k,t in enumerate(steps):
  txt(x+15,y+53+49*k,str(k+1),12,teal,'Helvetica-Bold');wrap(x+36,y+53+49*k,t,303,11.5)
foot()
head('03   /   CIRCUIT MAP','Trace a connection on screen','Wiring.html isolates one signal at a time. Each numbered circle marks one end of the selected connection.')
pic('Map',30,126,448)
step(492,125,1,'Open Wiring.html','Use the first menu to filter by subsystem. The jumper menu lists matching IDs and signal names.')
step(492,217,2,'Find the example','Choose All connections and J86. The two blue circles show Ai62 and Ag63 in the alarm circuit.')
step(492,307,3,'Read the hole names','Ai62 means board A, row i, column 62. Uppercase G is the upper ground rail. Lowercase g is a signal row.')
step(492,398,4,'Inspect a component','Select a part below the diagram to see its numbered terminal list. Use Next to return to wires.')
note(485,'Rail labels and drawing conventions','P and G identify the upper positive and ground rails. The lower rails use + and -. Count actual rail sockets, skipping gaps. A straight line represents electrical connectivity. It does not specify physical wire length or routing.')
foot()
head('04   /   OPTIONAL','Run the project in Wokwi','The VS Code extension is installed. Wokwi licensing and simulation are separate from the offline browser simulator.')
step(30,125,1,'Open the project folder','In VS Code choose File > Open Folder. Select the sketch folder inside R3-OneChip. The file list should include wokwi.toml, diagram.json and sketch.ino.hex.',353)
step(30,237,2,'Check the license','If prompted, press F1 and choose Wokwi: Request a new License. Follow the Wokwi sign-in and activation prompts yourself. You can skip this for Simulator.html.',353)
step(30,352,3,'Start the virtual Uno','Press F1 and choose Wokwi: Start Simulator. Use its serial monitor at 115200 baud with LF line endings. A yellow test lamp represents the alarm.',353)
box(412,123,350,334,ink)
txt(430,153,'Serial monitor exercises',17,'#9df5cf','Helvetica-Bold')
for i,(a,b) in enumerate([('?','Expected reply is VINYL5.'),('D','Starts a single moving LED. D again stops it.'),('F 65535 0','Lights all 16 briefly. Frames expire after 1.5 s.'),('T 300','Starts a five-minute countdown.'),('T 0','Clears the timer or alarm.')]):
 txt(430,187+i*54,a,14,'#9df5cf','Courier-Bold');wrap(430,206+i*54,b,317,10.8,'#ffffff')
note(485,'What this checks','The R3 runs the single-chip firmware. Windows-dependent buttons report K events in the serial monitor. The browser version supplies a simulated host automatically. Neither environment validates real component currents.')
foot()
head('05   /   ARCHITECTURE','Where the signals go','The browser uses the compiled Uno R3 program. This revision targets the R3 only. Keep the R4 running V4.')
for x,y,w,h,title,lines in [(30,126,195,95,'Windows host',['Sound analysis and volume','Media and output selection']),(286,126,220,95,'Arduino',['Timer, key scanning and USB','Two analog inputs']),(566,126,196,95,'Display',['One 74HC595 register','16 visualization LEDs']),(30,296,195,104,'Virtual keys',['Ten switches in three rows','Four input columns']),(286,296,220,104,'Two knobs',['Two metal B5K controls','Volume and timer length']),(566,296,196,104,'Panel outputs',['Four status lights','Alarm driver and buzzer'])]:
 box(x,y,w,h,pale);txt(x+12,y+27,title,16,teal,'Helvetica-Bold')
 for k,t in enumerate(lines):txt(x+12,y+52+18*k,t,11,ink)
for x,y,X,Y,t in [(225,173,286,173,'USB'),(506,173,566,173,'D2-4 + banks'),(128,296,323,221,'D5-11'),(396,296,396,221,'A0, A2'),(665,296,468,221,'D12 / U1')]:
 c.setStrokeColor(HexColor(teal));c.setLineWidth(2);c.line(x,612-y,X,612-Y)
 mid=(x+X)/2;wd=len(t)*7+10;box(mid-wd/2,(y+Y)/2-10,wd,20,'#ffffff');txt(mid-wd/2+5,(y+Y)/2+4,t,11,teal,'Courier-Bold')
txt(30,437,'How to use the following reference sheets',14,ink,'Helvetica-Bold')
wrap(30,458,'Find the J number in Wiring.html. Each row gives both endpoints and the net name. The stripe matches the wire color. For individual device terminals, consult Review/Parts.csv.',730)
note(485,'Why assembly is on hold','The buzzer rating, transistor lead order, B5K pin order and switch geometry still need confirmation. Simulation cannot measure real current, verify LED brightness or establish mechanical fit.')
foot()
w=list(csv.reader(open('R3-OneChip/Review/Jumpers.csv')))[1:]
groups=[('Power, logic and alarm',list(range(1,12))+[32]+list(range(58,68))+[85,86]),('Button matrix',list(range(12,32))),('Display banks and knobs',list(range(33,51))),('Display columns and indicators',list(range(51,58))+list(range(68,85)))]
assert sorted(i for _,ids in groups for i in ids)==list(range(1,87))
for title,ids in groups:
 head('REFERENCE   /   NETS',title,'Jumper ID   /   First endpoint   /   Second endpoint   /   Signal name                  •                  Review only')
 per=(len(ids)+1)//2
 for col in range(2):
  x=30+375*col;box(x,123,356,26,ink,4)
  for dx,t in zip((15,78,182,277),('ID','FROM','TO','NET')):txt(x+dx,141,t,10,'#ffffff','Helvetica-Bold')
 for ix,j in enumerate(ids):
  x=30+375*(ix//per);y=153+23*(ix%per);i,a,b,n,color=w[j-1]
  box(x,y,356,21,'#edf3f5' if ix%per%2==0 else '#f8fafb',2);box(x,y,5,21,color,2)
  for dx,t in zip((15,78,182,277),('J'+i.zfill(2),a,b,n)):txt(x+dx,y+15,t,11.5,ink,'Courier-Bold')
 foot()
c.save()

