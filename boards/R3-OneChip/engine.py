import math
import numpy as np
LED_COUNT=16
RELEASE=.105
MODES=['Bass','Spectrum','Center','Stereo','Beat','Custom']
DEFAULT=[0x0180,0x0240,0x0420,0x0810,0x1008,0x2004,0x4002,0x8001]
def bar(n):
    return (1<<min(16,max(0,round(n))))-1
def pair(a,b):
    return (int(f'{bar(min(8,a)):08b}'[::-1],2)<<0)|(bar(min(8,b))<<8)

class Pickup:
    def __init__(self):
        self.target=self.last=None
        self.armed=False
    def step(self,raw,actual):
        p=round(raw*100/1023)
        if actual!=self.target:
            self.target=actual
            self.armed=False
            self.last=p
            return
        if p==self.last:return
        if not self.armed:
            self.armed=abs(p-actual)<=1
            self.last=p
            return
        if abs(p-actual)>5:
            self.armed=False
            self.last=p
            return
        if abs(p-actual)>=2 or p in (0,100):
            self.last=self.target=p
            return p

class Engine:
    def __init__(self,rate=48000,mode=0,frames=None):
        self.bass=AdaptiveBass()
        self.mode=mode
        self.frames=frames or DEFAULT
        self.window=np.hanning(2048)
        f=np.fft.rfftfreq(2048,1/rate)
        self.low=(f>=30)&(f<=160)
        edges=np.geomspace(40,14000,17)
        self.bands=[(f>=l)&(f<h) for l,h in zip(edges,edges[1:])]
        self.last=0
        self.beat=-10
        self.history=[]
        self.bpm=0
        self.avg=0
        self.ref=None
        self.was=False
        self.active=0
        self.vol=self.mute=None
        self.overlay=-10
        self.kind=''
    def render(self,x,t,vol,mute):
        dt=min(.2,max(.001,t-self.last))
        self.last=t
        rms=np.sqrt(np.mean(x*x,axis=0))
        mag=np.abs(np.fft.rfft(x*self.window[:,None],axis=0)).max(axis=1)/512
        low=float(mag[self.low].max())
        # Shared stereo reference preserves channel balance. Freeze below noise floor.
        peak=20*math.log10(float(max(rms))+1e-10)
        if peak>-68 and not mute:
            self.ref=peak if self.ref is None else max(peak,self.ref-5*dt)
        gain=max(-12,min(30,-16-self.ref)) if self.ref is not None else 0
        db=lambda v:20*math.log10(v+1e-10)
        level=self.bass.update(db(low),db(max(rms)),dt)
        hit=low>max(.003,self.avg*1.65)
        if hit and not self.was and t-self.beat>.26:
            gap=t-self.beat
            self.history=(self.history+[gap])[-8:] if gap<1.5 else []
            self.beat=t
            self.bpm=round(60/np.median(self.history)) if len(self.history)>=3 else 0
        self.was=hit
        self.avg+=(low-self.avg)*(1-math.exp(-dt/.32))
        if t-self.beat>2:self.bpm=0
        if max(rms)>.0004 and not mute:self.active=t
        if self.vol is not None and (mute!=self.mute or vol!=self.vol):
            self.kind='mute' if mute!=self.mute else 'volume'
            self.overlay=self.active=t
        self.vol,self.mute=vol,mute
        age=t-self.overlay
        if self.kind=='mute' and age<.5:
            n=round(age*16)
            return pair(*([8-n if mute else n]*2))
        if self.kind=='volume' and age<1:return bar(vol*.16)
        if mute or (peak<=-68 and self.mode in (1,3)) or t-self.active>=60:return 0
        if self.mode==0:return bar(level)
        if self.mode==1:return sum(1<<i for i,b in enumerate(self.bands) if db(mag[b].max(initial=0))+gain>-44)
        if self.mode==2:return pair(level/2,level/2)
        if self.mode==3:return pair(*[(db(v)+54+gain)/6 for v in (rms[0],rms[-1])])
        if self.mode==4:return bar(16-80*(t-self.beat))
        return self.frames[int(t*9)%len(self.frames)]

class AdaptiveBass:
    """Slow peak normalization with an absolute noise gate and fast display decay.

    Reference tracks stronger hits immediately and falls only while usable bass
    is present. Silence never increases sensitivity. State resets on device change.
    """
    def __init__(self):
        self.reference = None
        self.level = 0.0

    def update(self, bass_db, rms_db, dt, gain=0., adaptive=True):
        active = bass_db > -72 and rms_db > -72 and bass_db > rms_db - 32
        if not active:
            target = 0.
        elif adaptive:
            if self.reference is None:
                self.reference = max(-60., min(0., bass_db + 5.))
            # Keep headroom above the peak. Slow downward adjustment prevents pumping.
            self.reference = max(-60., min(0., max(bass_db + 1.5, self.reference - 4.0 * dt)))
            target = LED_COUNT * max(0., min(1., (bass_db - self.reference + 24. + gain) / 24.))
        else:
            target = LED_COUNT * max(0., min(1., (bass_db + gain + 48.) / 30.))
        self.level = max(target, self.level * math.exp(-dt / RELEASE))
        return self.level

    def clear_display(self):
        self.level = 0.

