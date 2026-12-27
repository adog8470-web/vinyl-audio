from pathlib import Path
def edit(f,*pairs):
 p=Path(f);s=p.read_text('utf8')
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 p.write_text(s,'utf8')
edit('center.py',('import math','import math,random'),('        self.frames=frames or DEFAULT','''        self.frames=frames or DEFAULT
        self.dims=[0]*12
        self.pulses={}
        self.tip_age=None'''),('    def render(self,a,t,vol,mute,active):','''    def scatter(self,mask,age):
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
        if getattr(a,'sustain',None) is None:self.tip_age=None'''),('            return mask\n        if self.mode==\'Stereo\'','''            if a.sustain is not None:self.scatter(mask,a.sustain)
            return mask
        if self.mode=='Stereo' '''.strip()))

edit('links.py',("        self.display.send(f'F {int(mask)&4095} {max(0,min(100,int(brightness)))}',t)","""        suffix=' '+''.join(format(x,'x') for x in panel.dims) if any(panel.dims) else ''
        self.display.send(f'F {int(mask)&4095} {max(0,min(100,int(brightness)))}{suffix}',t)"""))
edit('R4_Display/R4_Display.ino',('unsigned int brightness=100;', 'unsigned int brightness=100;\nuint16_t duty[12];'),('unsigned long m,b;char tail;', 'unsigned long m,b;char tail,levels[13]={0};'),('else if(sscanf(buf,"F %lu %lu %c",&m,&b,&tail)==2 && m<=4095 && b<=100){','''else {
    int fields=sscanf(buf,"F %lu %lu %12[0-9a-f] %c",&m,&b,levels,&tail);
    if((fields==2 || (fields==3 && strlen(levels)==12)) && m<=4095 && b<=100){
     for(byte j=0;j<12;j++){
      char h=levels[j];
      byte dim=fields==2?0:(h<='9'?h-'0':h-'a'+10);
      duty[j]=40UL*b*(15-dim)/15;
     }'''),('linked=true;opening=false;', 'linked=true;opening=false;\n    }'),(' if(shown!=target){',''' if(linked && target){
  for(byte j=0;j<12;j++)if(phase>=duty[j])target&=~(1U<<j);
 }
 if(shown!=target){'''))
edit('app.py',("            c.create_oval(x-14,y-14,x+14,y+14,fill=colors[min(i,11-i)] if mask>>i&1 else", """            color=colors[min(i,11-i)]
            if p.dims[i]:color='#'+''.join('%02x'%round(int(color[j:j+2],16)*(1-p.dims[i]/15)) for j in (1,3,5))
            c.create_oval(x-14,y-14,x+14,y+14,fill=color if mask>>i&1 else"""))
