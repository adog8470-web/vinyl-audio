"""Center Beat V6. Starts offline unless --live is explicitly passed."""
import argparse,ctypes,json,logging,os,sys,time
from pathlib import Path
from logging.handlers import RotatingFileHandler
import tkinter as tk
from tkinter import ttk
import numpy as np
from center import Analyzer,Panel,MODES,DEFAULT
from links import Pair

HOME=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'CenterBeatV6'
FILE=HOME/'settings.json'
START=Path(os.environ.get('APPDATA',str(Path.home())))/'Microsoft/Windows/Start Menu/Programs/Startup/CenterBeatV6.cmd'
DARK='#0d1a26';CARD='#182c3c';WHITE='#eef7ff';MINT='#69edc5';DIM='#abc6d6'
ZERO=np.zeros((2048,2))
def load_settings():
    cfg=dict(mode='Bass',brightness=100,auto_sleep=True,frames=DEFAULT)
    if FILE.exists():
        try:
            data=json.loads(FILE.read_text(encoding='utf8'))
            if data.get('mode') in MODES:cfg['mode']=data['mode']
            cfg['brightness']=min(100,max(5,int(data.get('brightness',100))))
            cfg['auto_sleep']=bool(data.get('auto_sleep',True))
            frames=data.get('frames')
            if isinstance(frames,list) and frames and all(type(i)==int and 0<=i<=4095 for i in frames):cfg['frames']=frames
            for k in ['outputs','r3','r4']:
                if k in data:cfg[k]=data[k]
        except Exception:logging.exception('Settings read failed')
    return cfg

def save(cfg):
    HOME.mkdir(parents=True,exist_ok=True)
    temp=FILE.with_suffix('.tmp')
    temp.write_text(json.dumps(cfg,indent=2),encoding='utf8')
    temp.replace(FILE)

def demo_samples(t,track,hz=93.75):
    # Test arrays only. No audio device is opened.
    x=np.arange(2048)/48000
    pulse=.56*np.exp(-13*(t%.5))*np.sin(2*np.pi*hz*x)
    upper=.065*np.sin(2*np.pi*375*(track+1)*x)
    return np.column_stack((pulse+upper,pulse*.28+upper*.5))

class BrightnessDial:
    def __init__(self):
        self.previous=self.output=None
    def read(self,raw,current,setup):
        target=5+95*raw/1023
        old=self.previous
        self.previous=target
        if setup or old is None:
            self.output=None
            return current
        if self.output!=current:
            if abs(target-current)>2.5 and (old-current)*(target-current)>0:
                self.output=None
                return current
            self.output=current
        if abs(target-current)>=3.2:
            self.output=5*round(target/5)
        return self.output

class App:
    def __init__(self,root,live):
        self.root=root;self.live=live
        self.cfg=load_settings() if live else dict(mode='Bass',brightness=100,auto_sleep=True,frames=DEFAULT)
        self.panel=Panel(self.cfg['mode'],self.cfg['frames'])
        self.panel.auto_sleep=self.cfg['auto_sleep']
        self.vol=40;self.mute=False;self.playing=True;self.track=1
        self.analyzer=Analyzer();self.rate=48000
        self.last=self.stats=self.drawn=self.endpointCheck=-100
        self.connection=False;self.volume=None;self.endpoint=None
        self.link=None;self.source=None;self.audioName='';self.notice=''
        self.pending=None;self.taps=0
        self.knob=BrightnessDial()
        if live:
            import serial,psutil
            from serial.tools.list_ports import comports
            from pycaw.pycaw import AudioUtilities
            from audio_input import Capture
            self.psutil=psutil;self.au=AudioUtilities;self.ports=comports
            self.link=Pair(serial.Serial,self.cfg.get('r3','COM7'),self.cfg.get('r4','COM6'))
            self.source=Capture()
        root.title('VinylAudio V6   /   Center Beat'+('' if live else '   •   Offline demo'))
        root.configure(bg=DARK,padx=22,pady=15)
        root.protocol('WM_DELETE_WINDOW',self.close)
        self.ui()
        self.panel.fx('startup',time.monotonic())
        self.run()
    def label(self,parent,s,size=11,color=WHITE):
        v=tk.Label(parent,text=s,bg=parent.cget('bg'),fg=color,font=('Segoe UI',size,'bold'),anchor='w')
        v.pack(fill='x',pady=3)
        return v
    def row(self):
        r=tk.Frame(self.root,bg=DARK);r.pack(fill='x',pady=5);return r
    def btn(self,row,label,fn):
        b=tk.Button(row,text=label,command=fn,font=('Segoe UI',10,'bold'),bg='#234357',fg=WHITE,activebackground=MINT,relief='flat',pady=8,padx=10)
        b.pack(side='left',expand=True,fill='x',padx=3);return b
    def ui(self):
        self.label(self.root,'CENTER BEAT     /     V6     •     '+('WINDOWS' if self.live else 'OFFLINE DEMO'),17,MINT)
        self.devices=self.label(self.root,'Starting',10,DIM)
        self.canvas=tk.Canvas(self.root,bg=CARD,width=740,height=124,highlightthickness=0)
        self.canvas.pack(pady=5,fill='x')
        self.summary=self.label(self.root,'',13)
        self.audio=self.label(self.root,'',10,DIM)
        r=self.row()
        self.btn(r,'Media ×1/2/3',self.tap)
        for name,k in [('Timer','TIMER'),('Mode','MODE'),('Mute','MUTE'),('Extra modes','EXTRA')]:
            self.btn(r,name,lambda v=k:self.action(v))
        r=self.row()
        self.select=ttk.Combobox(r,values=MODES,state='readonly',width=16,font=('Segoe UI',11))
        self.select.set(self.panel.mode);self.select.pack(side='left',padx=5)
        self.select.bind('<<ComboboxSelected>>',lambda ev:self.choose())
        self.btn(r,'Edit custom',self.custom)
        self.btn(r,'Replay startup',lambda:self.action('STARTUP'))
        self.btn(r,'Sleep / wake',lambda:self.action('WAKE' if self.panel.sleep else 'SLEEP'))
        self.btn(r,'Switch output',lambda:self.action('OUTPUT'))
        r=self.row()
        self.btn(r,'Pause / resume',lambda:self.action('PAUSE_TIMER'))
        self.btn(r,'Cancel timer',lambda:self.action('CLEAR'))
        self.btn(r,'Focus · 25 min',lambda:self.action('FOCUS'))
        if not self.live:self.btn(r,'Last 3 seconds',self.finish)
        r=self.row()
        def slider(label,first,last,step,value):
            v=tk.Scale(r,label=label,from_=first,to=last,resolution=step,orient='horizontal',bg=DARK,fg=WHITE,troughcolor=CARD,highlightthickness=0,activebackground=MINT,length=220)
            v.set(value);v.pack(side='left',expand=True,fill='x',padx=5);return v
        self.bright=slider('Display brightness',5,100,5,self.cfg['brightness'])
        self.bright.config(command=self.change_bright)
        if not self.live:
            self.minutes=slider('Timer dial · minutes',5,60,5,25)
            self.volumeDemo=slider('Windows volume',0,100,1,40)
        else:self.label(r,'   Dial adjusts brightness • Timer setup selects minutes',10,DIM)
        self.autovar=tk.BooleanVar(value=self.panel.auto_sleep)
        tk.Checkbutton(self.root,text='Auto sleep after 60 seconds of silence',variable=self.autovar,command=self.set_sleep,bg=DARK,fg=DIM,selectcolor=CARD,activebackground=DARK,activeforeground=WHITE).pack(anchor='w')
        self.message=self.label(self.root,'',10,MINT)
        self.label(self.root,'Mode   Bass → Frequency → Inverted → Center → Outside → Speaker Travel → Timer*',10,DIM)
        if not self.live:self.label(self.root,'Synthetic input only. This demo never opens the USB ports or changes Windows audio.',10,DIM)
    def persist(self):
        self.cfg.update(mode=self.panel.mode,brightness=self.bright.get(),auto_sleep=self.panel.auto_sleep)
        if self.live:
            try:save(self.cfg)
            except OSError:self.notice='Settings could not be saved.'
    def change_bright(self,v):self.persist()
    def set_sleep(self):
        self.panel.auto_sleep=self.autovar.get();self.persist()
    def choose(self):
        if self.select.get()=='Countdown':
            self.panel.countdown=self.panel.timer in ('running','paused');self.action('WAKE');return
        self.panel.countdown=False;self.panel.mode=self.select.get();self.action('WAKE');self.persist()
    def custom(self):
        from tkinter import simpledialog,messagebox
        source=', '.join(f'{mask:012b}' for mask in self.panel.frames)
        text=simpledialog.askstring('Custom lights','One frame per comma, 12 digits each. Leftmost digit = left red LED.\n1 lights a position and 0 clears it. Nine frames per second.',initialvalue=source,parent=self.root)
        if text is None:return
        values=[f.strip() for f in text.split(',')]
        if not all(len(f)==12 and set(f)<={'0','1'} for f in values):
            messagebox.showerror('Invalid frames','Each frame needs exactly 12 zeros or ones.')
            return
        self.cfg['frames']=self.panel.frames=[int(f[::-1],2) for f in values]
        self.select.set('Custom')
        self.choose()
    def finish(self):
        self.panel.last_timer=-100;self.panel.total=3;self.panel.timer='running';self.panel.deadline=time.monotonic()+3
    def tap(self):
        if self.pending:self.root.after_cancel(self.pending)
        self.taps+=1
        if self.taps>=3:self.fire()
        else:self.pending=self.root.after(350,self.fire)
    def fire(self):
        k=['','PLAY','NEXT','PREV'][self.taps]
        self.pending=None;self.taps=0;self.action(k)
    def action(self,k):
        p=self.panel;t=time.monotonic()
        self.notice=''
        p.event(k,t)
        if k=='TIMER' and p.last_timer==t:self.notice='Tap Timer again within 0.45 s to cancel'
        if k in ('MODE','EXTRA'):
            self.persist()
        if k=='MUTE':
            if self.live:
                if self.volume is None:self.notice='No active Windows endpoint.';return
                try:self.volume.SetMute(int(not self.volume.GetMute()),None)
                except Exception:self.notice='Mute failed. Checking audio endpoint.';self.volume=None
            else:self.mute=not self.mute
        if k in ('PLAY','NEXT','PREV'):
            if self.live:
                for flag in (0,2):ctypes.windll.user32.keybd_event({'PLAY':179,'NEXT':176,'PREV':177}[k],0,flag,0)
            elif k=='PLAY':self.playing=not self.playing
            else:self.track=(self.track-1+(1 if k=='NEXT' else -1))%6+1
            self.notice={'PLAY':'Play / pause','NEXT':'Next track','PREV':'Previous track'}[k]
        if k=='OUTPUT':
            if not self.live:self.demo_output=not getattr(self,'demo_output',False);self.notice='Demo • Bluetooth' if self.demo_output else 'Demo • PC';return
            try:
                from pycaw.constants import ERole
                ids=self.cfg.get('outputs',[])
                if len(ids)==2 and self.endpoint in ids and set(ids)<={x.id for x in self.au.GetAllDevices(0,1)}:
                    self.au.SetDefaultDevice(ids[1-ids.index(self.endpoint)],[ERole.eConsole,ERole.eMultimedia])
                    self.volume=None
                else:os.startfile('ms-settings:sound')
            except Exception:self.notice='Unable to switch output.'
    def read_audio(self,t):
        if not self.live:
            self.panel.dial=self.minutes.get();self.vol=self.volumeDemo.get()
            return demo_samples(t,self.track,60 if self.panel.mode=="Speaker Travel" else 93.75) if self.playing else ZERO
        if t-self.endpointCheck>.5:
            self.endpointCheck=t
            try:
                dev=self.au.GetSpeakers()
                if dev.id!=self.endpoint or self.volume is None:
                    self.volume=dev.EndpointVolume;self.endpoint=dev.id
                    self.analyzer=Analyzer(self.rate)
            except Exception:self.volume=None
        if self.volume is not None and t-getattr(self,'volume_check',-100)>.05:
            self.volume_check=t
            try:
                self.vol=round(self.volume.GetMasterVolumeLevelScalar()*100)
                self.mute=bool(self.volume.GetMute())
            except Exception:self.volume=None
        stamp,rate,buf=self.source.current
        if rate!=self.rate:self.rate=rate;self.analyzer=Analyzer(rate)
        return buf if t-stamp<.06 else ZERO
    def step(self,t):
        p=self.panel
        x=self.read_audio(t)
        if self.live:
            for kind,value in self.link.receive(t,self.ports):
                if kind=='key':self.action(value)
                elif kind=='dial':p.dial=value
                elif kind=='pot':
                    current=self.bright.get()
                    new=self.knob.read(value,current,p.timer=='setup')
                    if new!=current:self.bright.set(new)
            if not self.link.control.ready:self.knob.previous=None
            if self.link.display.ready and not self.connection:p.fx('startup',t)
            self.connection=self.link.display.ready
        if t-self.stats>.5:
            self.stats=t
            if self.live:
                p.cpu=self.psutil.cpu_percent();p.ram=self.psutil.virtual_memory().percent
            else:p.cpu=45+35*np.sin(t);p.ram=55
        if self.notice.startswith('Tap Timer') and t-p.last_timer>.45:self.notice=''
        if p.timer=='alarm' and t>=p.deadline:self.notice=''
        if p.tick(t):
            self.notice='Time is up! Press Timer to dismiss.'
            if self.live:ctypes.windll.user32.MessageBeep(0x40)
        a=self.analyzer
        active=a.feed(x,t)
        mask=p.render(a,t,self.vol,self.mute,active)
        if self.live:
            self.link.transmit(p,t,mask,self.bright.get())
            if self.link.display.ack is not None:
                if not hasattr(self,'intervals'):
                    self.intervals=[]
                elif len(self.intervals)<200:
                    self.intervals.append((t-self.previous_frame)*1000)
                    if len(self.intervals)==200:
                        logging.info('LED timing sampled')
                        try:(HOME/'timing.txt').write_text(str(np.percentile(self.intervals,[50,95])))
                        except OSError:pass
                self.previous_frame=t
        if t-self.drawn>.045:
            self.drawn=t
            self.draw(t,mask)
    def draw(self,t,mask):
        p=self.panel;a=self.analyzer
        if self.live:
            status=(self.link.control.status,self.link.display.status,self.link.display.ack is not None,self.source.status)
            if status!=getattr(self,'last_status',None):
                try:(HOME/'connection.txt').write_text(str(status),encoding='utf8')
                except OSError:logging.warning('Could not save connection status')
                self.last_status=status
        self.devices.config(text=('R3  '+self.link.control.status+'     •     R4  '+self.link.display.status if self.live else 'R3 controls + R4 display   /   simulated'))
        self.audio.config(text=self.source.status[:88] if self.live else 'Demo track '+str(self.track)+('  •  playing' if self.playing else '  •  paused'))
        s=p.left(t)
        options=MODES+(('Countdown',) if p.timer in ('running','paused') else ())
        if getattr(self,'choices',None)!=options:
            self.choices=options
            self.select.configure(values=options)
        view='Countdown' if p.countdown else p.mode
        if self.select.get()!=view:self.select.set(view)
        self.summary.config(text=f'{"Countdown" if p.countdown else p.mode}    /    {a.bpm or "—"} BPM    /    Volume {self.vol}%    /    Timer {p.timer}  {s//60:02d}:{s%60:02d}')
        c=self.canvas;c.delete('all');w=c.winfo_width()
        colors=['#ff545b']*2+['#ffca44']*3+['#57eab2']
        for i in range(12):
            x=(i+.5)*w/12;y=24+min(i,11-i)*6
            color=colors[min(i,11-i)]
            if p.dims[i]:color='#'+''.join('%02x'%round(int(color[j:j+2],16)*(1-p.dims[i]/15)) for j in (1,3,5))
            c.create_oval(x-14,y-14,x+14,y+14,fill=color if mask>>i&1 else '#324759',outline='')
        flags=p.flags(t,not self.live or self.link.control.ready and self.link.display.ready and self.link.display.ack is not None)
        for i,name in enumerate(['LINK','TIMER','ALARM','MUTE']):
            c.create_text((i+.5)*w/4,99,text='● '+name,font=('Segoe UI',11,'bold'),fill=[MINT,'#ffca44','#ff545b','#6daaff'][i] if flags>>i&1 else '#7e95a8')
        self.message.config(text=self.notice or ('Sleeping' if p.sleep else 'Press Timer to set • press again to start' if p.timer=='idle' else 'Each LED = 5 minutes  •  Double-tap Timer to cancel' if p.countdown else 'Timer '+p.timer))
    def run(self):
        try:
            t=time.monotonic()
            if t-self.last>=(.007 if self.live else .022):self.last=t;self.step(t)
        except Exception as e:
            logging.exception('Update error')
            self.message.config(text=str(e)[:95])
            self.root.after(500,self.run);return
        self.root.after(2 if self.live else 8,self.run)
    def close(self):
        if self.link:
            self.link.close()
            self.source.close()
        self.root.destroy()




