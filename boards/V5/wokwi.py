import json
from pathlib import Path
parts=[];links=[]
def add(id,type,x,y,**attrs):parts.append(dict(id=id,type='wokwi-'+type,left=x,top=y,attrs=attrs))
def link(a,b,c='green'):links.append([a,b,c,[]])
def power(a):link(a,'uno:5V','red')
def ground(a):link(a,'uno:GND.1','black')
add('uno','arduino-uno',315,280)
for i in range(2):
    u='u'+str(i+1)
    add(u,'74hc595',150+i*485,90)
    for pin in ['VCC','MR']:power(u+':'+pin)
    for pin in ['GND','OE']:ground(u+':'+pin)
    for pin,num in [('SHCP',3),('STCP',4)]:link(u+':'+pin,'uno:'+str(num),'purple')
link('u1:DS','uno:2')
link('u2:DS','u1:Q7S')
for i in range(20):
    x,y=(60*i,-120) if i<16 else (60*(i-16),260)
    l='led'+str(i+1);r='r'+str(i+1)
    add(l,'led',x,y,color='red' if i<16 else ['green','yellow','blue','red'][i-16],label=str(i+1))
    add(r,'resistor',x-14,y+90,value='2000')
    link('u'+str(1+i//8)+':Q'+str(i%8) if i<16 else 'uno:'+['13','A3','A4','A5'][i-16],l+':A','blue')
    link(l+':C',r+':1');ground(r+':2')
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
add('sound','buzzer',730,320,volume='0.05')
ground('sound:1');link('sound:2','uno:12')
Path(__file__).with_name('sketch').joinpath('diagram.json').write_text(json.dumps(dict(version=1,author='VinylAudio',editor='wokwi',parts=parts,connections=links,dependencies={},serialMonitor=dict(display='always',newline='lf')),indent=2))
