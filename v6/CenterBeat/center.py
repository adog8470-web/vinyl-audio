"""Center Beat logic. No device access, audio playback or Windows dependencies."""
import math,random
from datetime import datetime
from statistics import median
import numpy as np

MODES = ('Bass','Frequency','Stereo','VU','Peak hold','Beat','Mirror','Wave',
         'CPU','RAM','Clock','Speaker Travel','Custom','Inverted bass','Center bass','Outside bass')
PRIMARY=('Bass','Frequency','Inverted bass','Center bass','Outside bass','Speaker Travel')
DEFAULT = [96,144,264,516,1026,2049,1026,516,264,144]
def bar(n):
    return (1 << max(0,min(12,round(n)))) - 1

def split(l,r):
    left=int(f'{bar(min(6,l)):06b}'[::-1],2)
    return left | (bar(min(6,r))<<6)

def pair(n):
    return split(n,n)

def db(a):
    return 20*math.log10(float(a)+1e-10)

class Analyzer:
    def __init__(self,rate=48000):
        self.window=np.hanning(2048)[:,None]
        f=np.fft.rfftfreq(2048,1/rate)
        # Short attack window for bass, full resolution for frequency mode.
        self.attack=np.hanning(1024)[:,None]
        self.low=(f>=30)&(f<=110)
        self.frequencies=f
        self.stroke=self.rebound=0.
        self.release_at=None
        self.hz=65.
        self.deep=(f>=30)&(f<=85)
        self.near=(f>85)&(f<=300)
        self.kick_at=-100.
        self.kick_peak=self.floor_bass=0.
        self.upper=(f>110)&(f<=300)
        edges=np.geomspace(35,min(16000,rate*.48),13)
        self.bands=[(f>=lo)&(f<hi) for lo,hi in zip(edges,edges[1:])]
        self.last=None
        self.ref=self.bref=None
        self.bass=self.vu=self.peak=self.avg=self.bpm=0
        self.beat=-100
        self.history=[]
        self.hold_start=None
        self.sustain=None
        self.hit=False
        self.spectrum=np.zeros(12)
        self.left=self.right=0
    def feed(self,x,t):
        dt=.025 if self.last is None else max(.001,min(.25,t-self.last))
        if self.last is not None and t-self.last>.1:self.hold_start=None
        self.last=t
        rms=np.sqrt(np.mean(x*x,axis=0))
        mag=np.abs(np.fft.rfft(self.window*x,axis=0)).max(axis=1)/512
        fast=np.abs(np.fft.rfft(self.attack*x[-1024:],n=2048,axis=0))/256
        low=fast[self.low].max(initial=0.)
        # Reject upper notes leaking into the short bass window.
        if low<0.95*fast[self.upper].max(initial=0.) or low<.12*max(rms):low=0.
        level=db(max(rms))
        active=level>-68
        if active:
            self.ref=level if self.ref is None else max(level,self.ref-4*dt)
        ref=self.ref if self.ref is not None else -30
        auto=lambda d:max(0,min(1,(d-ref+32)/34)) if active else 0.
        self.left=6*auto(db(rms[0]))
        self.right=6*auto(db(rms[min(1,len(rms)-1)]))
        self.vu=max(12*auto(level),self.vu*math.exp(-dt/.12))
        self.peak=max(self.vu,self.peak-dt*5)
        ld=db(low)
        target=0
        if active and ld>-72 and ld>level-32:
            self.bref=ld+5 if self.bref is None else max(ld+3.2,self.bref-4*dt)
            target=6*max(0,min(1,(ld-self.bref+24)/24))
        self.bass=max(target,self.bass*math.exp(-dt/.055))
        # Compare actual level, not the auto-scaled bar or its decay tail.
        if target<2.5 or ld< -58:
            self.hold_start=None
        elif self.hold_start is None or abs(ld-self.anchor)>3.5:
            self.hold_start=t
            self.anchor=ld
        self.sustain=None
        if self.hold_start is not None and t-self.hold_start>=.36:
            self.sustain=t-self.hold_start-.36
        # Depth-weighted visual model of excursion, independent of the bass meter.
        if target>0:
            band=mag[self.low]**2
            hz=float(self.frequencies[self.low]@band)/(float(band.sum())+1e-16)
            self.hz+=(hz-self.hz)*(1-math.exp(-dt/.08))
        # JBL clip reference: favor lower bass and avoid normalizing
        # every quiet note to the same excursion as a strong transient.
        weight=float(np.interp(self.hz,[30,45,60,75,95,110,130],
                                      [.48,.82,1,.72,.32,.12,0]))
        strength=max(0,min(1,(ld+55)/45))
        demand=min(.98,weight*(target/5.2)**2.1*(.18+.80*strength**1.45))
        # Confirm short-window attacks against the longer spectrum.
        deep=mag[self.deep].max(initial=0.)
        nearby=mag[self.near].max(initial=0.)
        confirmed=target>0 and deep>max(.0015,.4*max(rms),1.10*nearby)
        if not confirmed:demand=0.
        # A big rise over recent bass earns one brief accent, not repeated boosts.
        if confirmed and deep>max(.045,2.3*self.floor_bass) and t-self.kick_at>.18:
            self.kick_at=t
            self.kick_peak=0.
        self.floor_bass+=(deep-self.floor_bass)*(1-math.exp(-dt/.105))
        age=t-self.kick_at
        if confirmed and age<.095:
            self.kick_peak=max(self.kick_peak,min(1,(deep-.035)/.115))
            demand=min(1,demand+.32*self.kick_peak*min(1,(.095-age)/.055))
        # One small settling motion on release, never a repeating oscillator.
        if demand>=.10:
            self.release_at=None
        elif self.release_at is None and self.stroke>.24:
            self.release_at=t
            self.release_strength=self.stroke
        self.rebound=0.
        if self.release_at is not None:
            u=(t-self.release_at-.145)/.125
            if 0<u<1:self.rebound=.38*self.release_strength*math.sin(math.pi*u)**2
        delta=demand-self.stroke
        if abs(delta)>.018 or demand==0:
            self.stroke+=delta*(1-math.exp(-dt/(.012 if delta>0 else .068)))
        hit=active and low>max(.001,self.avg*1.65)
        if hit and not self.hit and t-self.beat>.26:
            gap=t-self.beat
            self.history=(self.history+[gap])[-8:] if gap<1.5 else []
            self.beat=t
            self.bpm=round(60/median(self.history)) if len(self.history)>=3 else 0
        if t-self.beat>2:self.bpm=0
        self.hit=hit
        self.avg+=(low-self.avg)*(1-math.exp(-dt/.32))
        for i,b in enumerate(self.bands):
            self.spectrum[i]=max(0,self.spectrum[i]-dt)
            if active and db(mag[b].max(initial=0))>ref-24:self.spectrum[i]=.095
        return active

class Panel:
    def __init__(self,mode='Bass',frames=None):
        self.mode=mode if mode in MODES else 'Bass'
        self.frames=frames or DEFAULT
        self.dims=[0]*12
        self.pulses={}
        self.tip_age=None
        self.timer='idle'
        self.countdown=False
        self.last_timer=-100
        self.dial=5
        self.deadline=self.remaining=self.total=0
        self.vol=self.mute=None
        self.active=None
        self.effect=''
        self.start=-100
        self.sleep=False
        self.cpu=self.ram=0
        self.auto_sleep=True
    def fx(self,what,t):
        self.effect=what
        self.start=t
        self.active=t
    def event(self,k,t):
        self.active=t
        self.sleep=False
        if k!='TIMER':self.last_timer=-100
        if k=='MODE':
            self.effect=''
            if self.countdown or self.mode not in PRIMARY:
                self.countdown=False
                self.mode='Bass'
            elif self.mode==PRIMARY[-1] and self.timer in ('running','paused'):
                self.countdown=True
            else:self.mode=PRIMARY[(PRIMARY.index(self.mode)+1)%len(PRIMARY)]
        elif k=='EXTRA':
            self.countdown=False
            self.mode=MODES[(MODES.index(self.mode)+1)%len(MODES)]
        elif k=='CLEAR':
            self.timer='idle';self.countdown=False;self.effect=''
        elif k=='TIMER':
            if self.timer in ('running','paused'):
                if 0<=t-self.last_timer<=.45:self.event('CLEAR',t)
                else:self.last_timer=t
                return
            self.countdown=False
            if self.timer=='idle':self.timer='setup'
            elif self.timer=='setup':
                self.total=self.dial*60
                self.deadline=t+self.total
                self.timer='running'
                self.fx('remaining',t)
            else:self.timer='idle';self.effect=''
        elif k=='PAUSE_TIMER':
            if self.timer=='running':
                self.remaining=max(0,self.deadline-t)
                self.timer='paused'
            elif self.timer=='paused':
                self.deadline=t+self.remaining
                self.timer='running'
            elif self.timer in ('setup','alarm'):self.timer='idle'
        elif k=='FOCUS':
            self.countdown=False
            self.total=1500
            self.deadline=t+1500
            self.timer='running'
            self.fx('remaining',t)
        elif k=='SLEEP':self.sleep=True
        elif k=='STARTUP':self.fx('startup',t)
    def left(self,t):
        return max(0,math.ceil(self.deadline-t)) if self.timer=='running' else (math.ceil(self.remaining) if self.timer=='paused' else self.dial*60 if self.timer=='setup' else 0)
    def tick(self,t):
        if self.timer=='running' and t>=self.deadline:
            self.countdown=False;self.timer='alarm';self.deadline=t+30;self.sleep=False
            return True
        if self.timer=='alarm' and t>=self.deadline:self.timer='idle'
        return False
    def flags(self,t,connected):
        timing=self.timer=='running' or (self.timer in ('paused','setup') and int(3*t)%2==0)
        return int(connected)+2*int(timing)+4*int(self.timer=='alarm')+8*int(bool(self.mute))
    def scatter(self,mask,age):
        if self.tip_age is None or age<self.tip_age:
            self.pulses.clear()
        self.tip_age=age
        u=age*1.35
        for side,indices in enumerate((range(5),range(11,6,-1))):
            lit=[i for i in indices if mask&(1<<i)]
            for k,i in enumerate(lit[:3]):
                key=side,k
                pulse=self.pulses.get(key)
                if pulse is None or u>=pulse[0]+pulse[1]:
                    delay=random.uniform(0,.32) if pulse is None else random.uniform(.09,.54)
                    pulse=(u+delay,random.uniform(.12,.27),random.uniform(.38,.80))
                    self.pulses[key]=pulse
                start,width,depth=pulse
                if u>=start:
                    amount=math.sin(math.pi*(u-start)/width)**2
                    self.dims[i]=round(15*amount*depth*(1,.72,.45)[k]*min(1,age/.35))

    def render(self,a,t,vol,mute,active):
        self.dims=[0]*12
        if getattr(a,'sustain',None) is None:self.tip_age=None
        if active and not mute or self.active is None:self.active=t
        if self.vol is not None and (vol!=self.vol or mute!=self.mute):
            self.fx('mute' if mute!=self.mute else 'volume',t)
        self.vol,self.mute=vol,mute
        age=t-self.start
        if self.timer=='alarm':return 4095 if int(t*4)%2==0 else 0
        if self.timer=='setup':return bar(self.dial//5)
        if self.countdown and self.timer in ('running','paused') and not self.sleep:
            # The highest active LED blinks throughout its five-minute block.
            blocks=math.ceil(self.left(t)/300)
            return bar(blocks-int(t%1>=.65))
        if self.sleep:return 0
        if self.effect=='remaining' and age<1.25:return bar(math.ceil(self.left(t)/300))
        if self.effect=='startup' and age<.96:return 1<<int(age/.08)
        if self.effect=='mute' and age<.5:return pair((.5-age if mute else age)*12)
        if self.effect=='volume' and age<1:return bar(vol*.12)
        if mute:return 0
        if self.mode=='CPU':return bar(self.cpu*.12)
        if self.mode=='RAM':return bar(self.ram*.12)
        if self.mode=='Clock':
            now=datetime.now()
            return (now.hour<<7)|(int(t*2)%2<<6)|now.minute
        if self.auto_sleep and t-self.active>=60:return 0
        if self.mode in ('Bass','Inverted bass','Center bass','Outside bass'):
            if self.mode=='Bass':mask=bar(2*a.bass)
            elif self.mode=='Inverted bass':mask=int(f'{bar(2*a.bass):012b}'[::-1],2)
            elif self.mode=='Center bass':mask=pair(a.bass)
            else:mask=4095^pair(6-a.bass)
            if a.sustain is not None:self.scatter(mask,a.sustain)
            return mask
        if self.mode=='Speaker Travel':
            pos=6*a.stroke+a.rebound
            if pos<.12:return 0
            mask=0
            for j in range(6):
                weight=max(0,min(1,pos-j))
                level=round(15*weight)
                if level:
                    mask|=(1<<(5-j))|(1<<(6+j))
                    self.dims[5-j]=self.dims[6+j]=15-level
            return mask
        if self.mode=='Stereo':return split(a.left,a.right)
        if self.mode=='VU':return bar(a.vu)
        if self.mode=='Peak hold':return bar(a.vu)|(1<<(round(a.peak)-1) if a.peak>=.5 else 0)
        if self.mode=='Beat':return pair(max(0,6-24*(t-a.beat)))
        if self.mode=='Mirror':return 4095^pair(6-a.vu/2)
        if self.mode=='Wave':
            return sum(1<<i for i in range(12) if a.vu>0.5 and math.sin(i*.78-t*6)>1-a.vu/7)
        return self.frames[int(t*9)%len(self.frames)]



