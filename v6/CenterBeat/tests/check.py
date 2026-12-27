import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from types import SimpleNamespace
from center import *
from links import Pair
from app import demo_samples,ZERO,App
import tkinter as tk
import time

# All modes and silent test input. No hardware or audio access.
for mode in MODES:
    p=Panel(mode);a=Analyzer();p.cpu=60;p.ram=70
    masks=[]
    for i in range(240):
        t=i/40
        active=a.feed(demo_samples(t,1,60 if mode=="Speaker Travel" else 93.75),t)
        masks.append(p.render(a,t,45,False,active))
    assert all(0<=m<=4095 for m in masks)
    assert max(masks)>0 and a.bpm==120,(mode,a.bpm)
    print(mode,len(set(masks)),a.bpm)
for gain in (1,.05):
    a=Analyzer();p=Panel()
    assert a.feed(demo_samples(0,1)*gain,0)
    assert p.render(a,0,30,False,True)==bar(10)
    assert p.render(a,.1,50,False,True)==63
    assert p.render(a,1.2,50,True,False)==4095
    assert p.render(a,2,50,True,False)==0
for minutes in range(5,61,5):
    p=Panel();p.dial=minutes;p.event('TIMER',0)
    assert p.render(Analyzer(),0,45,True,False)==bar(minutes//5)
    p.event('TIMER',1);p.dial=5;p.event('PAUSE_TIMER',2)
    assert p.left(4)==minutes*60-1
    p.event('PAUSE_TIMER',5)
    assert p.tick(4+60*minutes) and not p.tick(5+60*minutes)
    assert p.flags(6+60*minutes,True)&4
    p.tick(34+60*minutes);assert p.timer=='idle'
p=Panel('Custom');p.active=0
assert not p.render(Analyzer(),61,35,False,False)
p.event('MODE',62);assert p.mode=='Bass'
p.event('MODE',63);assert p.mode=='Frequency'
print('Timers, overlays, sleep, bass normalization OK')

class Port:
    def __init__(self,port,*args,**kw):
        self.port=port;self.rx=b'';self.tx=[]
    @property
    def in_waiting(self):return len(self.rx)
    def read(self,n):v=self.rx[:n];self.rx=self.rx[n:];return v
    def write(self,x):self.tx.append(x)
    def close(self):pass
devs=[SimpleNamespace(device='COM7',vid=9025,pid=67),SimpleNamespace(device='COM6',vid=9025,pid=105)]
pairing=Pair(Port);devices=lambda:devs
pairing.receive(1,devices);r3=pairing.control.port;r4=pairing.display.port
assert r3.tx==r4.tx==[b'?\n']
r4.rx=b'CB6 CONTROL\n';pairing.receive(1.1,devices);assert not pairing.display.ready
r4.rx=b'CB6 DISPLAY\n';r3.rx=b'CB6 CONT'
pairing.receive(1.2,devices);assert not pairing.control.ready
r3.rx=b'ROL\nB 5\nK TIMER\n'
p=Panel()
for kind,value in pairing.receive(1.3,devices):
    if kind=='dial':p.dial=value
    else:p.event(value,1.3)
assert p.timer=='setup' and p.dial==25
pairing.transmit(p,1.3,p.render(Analyzer(),1.3,45,False,True),90)
assert r4.tx[-1]==b'F 31 90\n' and r3.tx[-1]==b'S 0\n'
r4.rx=b'A 31\n';pairing.receive(1.4,devices);pairing.transmit(p,1.4,31,90)
assert r3.tx[-1]==b'S 3\n'
devs.pop();pairing.receive(2.5,devices);assert not pairing.display.ready
devs.append(SimpleNamespace(device='COM9',vid=9025,pid=105))
pairing.receive(6,devices);assert pairing.display.port.port=='COM9'
pairing.close()
print('Mock USB routing, identity, frame ACK, disconnect and port change OK')

root=tk.Tk();root.withdraw();demo=App(root,False)
for k in ['MODE','MUTE','TIMER','TIMER','PAUSE_TIMER','PAUSE_TIMER','OUTPUT','EXTRA','CLEAR','FOCUS','SLEEP','WAKE']:
    demo.action(k);demo.step(time.monotonic());root.update()
assert demo.panel.timer=='running' and demo.mute
demo.finish();demo.step(time.monotonic()+4);assert demo.panel.timer=='alarm'
demo.close();print('Hidden offline dashboard smoke check OK')


p=Panel()
for i in range(len(PRIMARY)):
    assert p.mode==PRIMARY[i]
    p.event('MODE',i)
assert p.mode=='Bass'
for minutes in range(5,61,5):
    p=Panel();p.dial=minutes
    p.event('TIMER',0);p.event('TIMER',1)
    for expected in ('Frequency','Inverted bass','Center bass','Outside bass','Speaker Travel','Countdown'):
        p.event('MODE',1)
        assert ('Countdown' if p.countdown else p.mode)==expected
    for segment in range(minutes//5):
        t=1+segment*300
        n=minutes//5-segment
        assert p.render(None,t,30,True,False)==bar(n)
        assert p.render(None,t+.8,30,True,False)==bar(n-1)
        assert p.render(None,t+299,30,True,False)==bar(n)
    t+=1
    p.event('PAUSE_TIMER',t)
    assert p.left(t+15)==p.left(t)
    p.event('MODE',t+16);assert not p.countdown and p.mode=='Bass'
    p.event('TIMER',t+18);assert p.timer=='paused'
    p.event('TIMER',t+19);assert p.timer=='paused'
    p.event('TIMER',t+19.3);assert p.timer=='idle'
    p.event('FOCUS',t+20);p.event('TIMER',t+21);p.event('TIMER',t+21.25)
    assert p.timer=='idle'
print('All timer lengths, mode rotation, toggle, pause and cancellation OK')


from app import BrightnessDial
knob=BrightnessDial()
b=10
for raw in [900,700,300,100,55]:
    b=knob.read(raw,b,False)
    assert b==10
assert knob.read(1023,b,False)==100
assert knob.read(0,100,True)==100
assert knob.read(0,100,False)==100
assert knob.read(1023,100,False)==100
assert knob.read(0,100,False)==5
print('Brightness pickup, timer isolation and limits OK')

for rate in (44100,48000):
    for hz in (45,65,90,100,125,150,200,400,800):
        a=Analyzer(rate)
        tone=.25*np.sin(2*np.pi*hz*np.arange(2048)/rate)
        a.feed(np.column_stack((tone,tone)),0)
        assert (a.bass>0)==(hz<=100),(rate,hz,a.bass)
print('Bass selectivity OK')

for hz in (45,65,90):
    for case in ('steady','punch','changing'):
        a=Analyzer(); touched=set()
        panels=[Panel(m) for m in ('Bass','Inverted bass','Center bass','Outside bass')]
        for i in range(180):
            t=i*.01
            gain={'steady':.25,'punch':.25 if i%40<15 else 0,'changing':.25 if i%30<15 else .06}[case]
            x=gain*np.sin(2*np.pi*hz*(np.arange(2048)/48000+t))
            a.feed(np.column_stack((x,x)),t)
            age=a.sustain
            if age is not None:
                assert case=='steady' and t>=.36
                for panel in panels:
                    mask=panel.render(a,t,40,False,True)
                    a.sustain=None
                    diff=mask^panel.render(a,t,40,False,True)
                    a.sustain=age
                    assert diff==0
                    touched.add(age)
        if case=='steady':assert touched
        a.feed(ZERO,1.8);assert a.sustain is None
print('Sustain, punch, changing level and release OK')


random.seed(7)
for mode in ('Bass','Inverted bass','Center bass','Outside bass'):
    p=Panel(mode);a=Analyzer();a.bass=5;a.sustain=None
    base=p.render(a,0,50,False,True)
    assert not any(p.dims)
    seen=set();asymmetric=False
    for i in range(500):
        a.sustain=i/100
        assert p.render(a,1+i/100,50,False,True)==base
        assert p.dims[5:7]==[0,0]
        asymmetric |= p.dims!=p.dims[::-1]
        seen.update(j for j,v in enumerate(p.dims) if v)
    assert asymmetric and len(seen)==6
    a.sustain=None;p.render(a,7,50,False,True);assert not any(p.dims)
print('Independent edge dimming and steady center OK')

def travel_test(hz):
    a=Analyzer();p=Panel('Speaker Travel');positions=set()
    for i in range(140):
        tone=.32*np.sin(2*np.pi*hz*(np.arange(2048)/48000+i*.01))
        t=i*.01;active=a.feed(np.column_stack((tone,tone)),t)
        m=p.render(a,t,40,False,active)
        assert m==int(f'{m:012b}'[::-1],2)
        if i>40:positions.add(m)
    stroke=a.stroke
    assert a.rebound==0
    tail=[]
    for i in range(50):
        a.feed(ZERO,1.4+i*.01)
        tail.append(a.rebound)
    assert max(tail)<=.38 and tail[-1]==0
    if hz==50:assert max(tail)>.08
    assert p.render(a,2,40,False,False)==0
    return stroke,len(positions)
deep=travel_test(50);upper=travel_test(95)
print(deep,upper)
assert deep[0]>upper[0] and deep[1]<=2 and travel_test(200)[0]==0
print('Speaker Travel depth, motion, symmetry and release OK')

def excursion_at(gain,hz):
    a=Analyzer()
    for i in range(120):
        tone=gain*np.sin(2*np.pi*hz*(np.arange(2048)/48000+i*.01))
        a.feed(np.column_stack((tone,tone)),i*.01)
    return a.stroke
assert excursion_at(.02,60)<.5<excursion_at(.2,60)<.95
assert excursion_at(.2,95)<.5
print('JBL level and frequency checks OK')


for rate in (44100,48000):
    for freq in (60,95,110,150,220,440,1000):
        a=Analyzer(rate);levels=[]
        for j in range(80):
            t=j*.008
            x=np.arange(-2048,0)/rate+t
            signal=np.where(x>=0,.16*np.sin(2*np.pi*freq*x),0)
            a.feed(np.column_stack((signal,signal)),t)
            levels.append(a.stroke)
        if freq==60:
            print(rate,'kick vs sustained',round(max(levels),2),round(levels[-1],2))
            assert max(levels)>levels[-1]+.09 and a.kick_at<.1
        else:assert max(levels)<.02,(freq,max(levels))
print('Kick accent and upper-note rejection OK')
