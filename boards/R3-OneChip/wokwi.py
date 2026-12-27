import json
from pathlib import Path
parts=[];links=[]
def add(id,type,x,y,**attrs):parts.append(dict(id=id,type='wokwi-'+type,left=x,top=y,attrs=attrs))
def link(a,b,c='green'):links.append([a,b,c,[]])
def power(a):link(a,'uno:5V','red')
def ground(a):link(a,'uno:GND.1','black')
add('uno','arduino-uno',315,280)
for i in range(1):
    u='u'+str(i+1)
    add(u,'74hc595',150+i*485,90)
    for pin in ['VCC','MR']:power(u+':'+pin)
    for pin in ['GND','OE']:ground(u+':'+pin)
    for pin,num in [('SHCP',3),('STCP',4)]:link(u+':'+pin,'uno:'+str(num),'purple')
link('u1:DS','uno:2')
for i in range(8):
    r='r'+str(i+1)
    add(r,'resistor',80+108*i,0,value='2000')
    link('u1:Q'+str(i),r+':1','blue')
for i in range(20):
    l='led'+str(i+1)
    add(l,'led',90+108*(i%4)+(432 if i>=16 else 0),-420+90*(i//4 if i<16 else 1),color='red' if i<16 else ['green','yellow','blue','red'][i-16],label=str(i+1))
    link('r'+str(1+i%4+(4 if i>=16 else 0))+':2',l+':A','blue')
    if i<16:link(l+':C','uno:'+['A1','A3','A4','A5'][i//4],'orange')
    else:ground(l+':C')
for i in range(10):
    s='s'+str(i+1)
    add(s,'pushbutton',20+115*(i%4),570+95*(i//4),label=['Mode','Mute','Play','Prev','Next','Timer','Clear','Output','Boot','FX'][i],color='blue',key=str((i+1)%10))
    link(s+':1.l','uno:'+str(5+i//4))
    link(s+':2.r','uno:'+str(8+i%4),'orange')
    if i<4:
        r='pull'+str(i);add(r,'resistor',20+115*i,510,value='10000')
        power(r+':1');link(r+':2',s+':2.l','orange')
for i in range(2):
    p='p'+str(i+1);add(p,'potentiometer',560+120*i,580,label=['B5K Volume','B5K Time'][i],value='0' if i==1 else '512')
    power(p+':VCC');ground(p+':GND');link(p+':SIG','uno:A'+str(i*2))
add('sound','led',730,320,color='yellow',label='Alarm logic only')
add('rs','resistor',730,415,value='2000')
ground('sound:C');link('sound:A','rs:2');link('rs:1','uno:12')
Path(__file__).with_name('sketch').joinpath('diagram.json').write_text(json.dumps(dict(version=1,author='VinylAudio',editor='wokwi',parts=parts,connections=links,dependencies={},serialMonitor=dict(display='always',newline='lf')),indent=2))
