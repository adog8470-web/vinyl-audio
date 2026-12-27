"""Silent interactive bench using V5's actual DSP and pickup code."""
import time
import numpy as np
from engine import Engine,Pickup,MODES
KEYS=['Mode','Mute','Play / pause','Previous','Next','Timer','Clear','Output','Startup','Custom']
def sample(t,track=0):
    # Synthetic measurement blocks, never sent to an audio device.
    x=np.arange(2048)/48000
    burst=.5 if t%.5<.10 else 0
    a=burst*np.sin(2*np.pi*93.75*x)
    b=.07*np.sin(2*np.pi*(750+375*track)*x)
    return np.column_stack((a+b,a*.25+b*.1))
class Bench:
    def __init__(self):
        self.engine=Engine()
        self.pickup=Pickup()
        self.play=True
        self.link=True
        self.vol=42
        self.mute=False
        self.track=self.output=0
        self.end=None
        self.boot=0
        self.pots=[0,0]
    def key(self,k,t):
        e=self.engine
        e.active=t
        if k==1:e.mode=(e.mode+1)%6
        if k==2:self.mute=not self.mute
        if k==3:self.play=not self.play
        if k in (4,5):self.track=(self.track+(-1 if k==4 else 1))%5
        if k==6:self.end=None if self.end is not None else t+300*(1+self.pots[1]*12//1024)
        if k==7:self.end=None
        if k==8:self.output^=1;self.pickup=Pickup()
        if k==9:self.boot=t
        if k==10:e.mode=5
    def tick(self,t):
        if self.end is not None and t>=self.end+30:self.end=None
        alarm=self.end is not None and t>=self.end
        pulse=alarm and (t-self.end)%.8<.18
        if self.link:
            value=self.pickup.step(self.pots[0],self.vol)
            if value is not None:self.vol=value
        else:self.pickup=Pickup()
        x=sample(t,self.track) if self.play else np.zeros((2048,2))
        mask=self.engine.render(x,t,self.vol,self.mute) if self.link else 0
        if 0<=t-self.boot<1.28:mask=1<<int((t-self.boot)/.08)
        if alarm:mask=65535 if pulse else 0
        return mask,[self.link,self.end is not None and not alarm,self.mute and self.link,alarm],pulse
def gui():
    import tkinter as tk
    root=tk.Tk();root.title('VinylAudio   /   V5 laboratory')
    bg='#101922';fg='#ebf4fc';mint='#5cedbc'
    root.configure(bg=bg,padx=26,pady=24)
    b=Bench();start=time.monotonic()
    now=lambda:time.monotonic()-start
    def title(s,size=11):
        w=tk.Label(root,text=s,font=('Segoe UI',size,'bold'),bg=bg,fg=fg)
        w.pack(anchor='w',pady=6);return w
    title('VINYL    /    05       •       SILENT SIMULATION',16)
    canvas=tk.Canvas(root,width=720,height=115,bg=bg,highlightthickness=0);canvas.pack()
    info=title('')
    grid=tk.Frame(root,bg=bg);grid.pack()
    for i,name in enumerate(KEYS):
        tk.Button(grid,text=f'{i+1}  {name}',width=16,pady=8,bg='#263746',fg=fg,relief='flat',command=lambda k=i+1:b.key(k,now())).grid(row=i//5,column=i%5,padx=4,pady=4)
    slides=[]
    for i,name in enumerate(['Volume knob','Timer (minutes)','Windows volume']):
        v=tk.Scale(root,from_=5 if i==1 else 0,to=[1023,60,100][i],resolution=5 if i==1 else 1,orient='horizontal',length=702,bg=bg,fg=fg,troughcolor='#263746',activebackground=mint,label=name,highlightthickness=0)
        v.set([0,5,b.vol][i]);v.pack();slides.append(v)
    tk.Button(root,text='Toggle USB link',command=lambda:setattr(b,'link',not b.link)).pack(pady=8)
    title('Match the Windows level slowly to take control. Alarm pulses are visual only.',10)
    def draw():
        t=now();b.pots=[slides[0].get(),int((slides[1].get()/5-.5)*1024/12)];b.vol=slides[2].get()
        mask,states,pulse=b.tick(t);slides[2].set(b.vol)
        canvas.delete('all')
        for i in range(16):
            x=6+i*44;canvas.create_rectangle(x,10,x+35,65,fill=mint if mask>>i&1 else '#263746',outline='')
        for i,n in enumerate(['USB','TIMER','MUTE','ALARM']):
            canvas.create_text(60+157*i,94,text=n,fill='#ffb74d' if states[i] else '#668296',font=('Segoe UI',12,'bold'))
        sec=300*(1+b.pots[1]*12//1024) if b.end is None else max(0,int(b.end-t+.999))
        info.config(text=f'{MODES[b.engine.mode]}    /    {b.engine.bpm} BPM    /    {sec}s    /    Track {b.track+1}    /    {["PC","Bluetooth"][b.output]}    /    '+('BEEP' if pulse else 'Linked knob' if b.pickup.armed else 'Pickup'))
        root.after(25,draw)
    draw();root.mainloop()
if __name__=='__main__':gui()
