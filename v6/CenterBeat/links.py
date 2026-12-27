"""Independent USB connections, non-blocking role check before any commands."""
import logging

class Link:
    def __init__(self,role,vidpid,preferred,serial_factory):
        self.role=role
        self.ids=vidpid
        self.preferred=preferred
        self.factory=serial_factory
        self.port=None
        self.retry=0
        self.status='Waiting'
        self.reset()
    def reset(self):
        self.buffer=b''
        self.ready=False
        self.last=self.opened=self.poll=-100
        self.ack=None
    def close(self,t,reason='Offline'):
        if self.port:
            try:self.port.close()
            except Exception:pass
        self.port=None
        self.retry=t+3
        self.status=reason
        self.reset()
    def connect(self,devices,t):
        eligible=[d.device for d in devices if (d.vid,d.pid)==self.ids]
        if self.port:
            if self.port.port not in eligible:self.close(t)
            return
        if t<self.retry:return
        target=self.preferred if self.preferred in eligible else eligible[0] if len(eligible)==1 else None
        if not target:
            self.status='Ambiguous ports' if eligible else 'Offline'
            return
        try:
            self.port=self.factory(target,115200,timeout=0,write_timeout=.08)
            self.reset()
            self.opened=self.last=t
            self.status=target+' checking'
        except Exception as e:
            self.close(t,'Busy '+target)
            logging.warning('%s open: %s',self.role,e)
    def send(self,message,t):
        if self.port and (self.ready or message=='?'):
            try:self.port.write((message+'\n').encode('ascii'))
            except Exception:self.close(t,'Write failed')
    def read(self,t):
        events=[]
        if not self.port:return events
        try:
            n=self.port.in_waiting
            if n:self.buffer+=self.port.read(min(n,4096))
            while b'\n' in self.buffer:
                raw,self.buffer=self.buffer.split(b'\n',1)
                msg=raw.decode('ascii','ignore').strip()
                if msg=='CB6 '+self.role:
                    self.ready=True;self.last=t;self.status=self.port.port+' online'
                elif self.ready:
                    cmd,_,value=msg.partition(' ')
                    if self.role=='CONTROL':
                        if cmd=='B' and value.isdecimal() and 1<=int(value)<=12:
                            self.last=t;events.append(('dial',int(value)*5))
                        elif cmd=='P' and value.isdecimal() and int(value)<=1023:
                            events.append(('pot',int(value)))
                        elif cmd=='K' and value in ('PLAY','NEXT','PREV','TIMER','PAUSE_TIMER','MODE','EXTRA','MUTE'):
                            events.append(('key',value))
                    elif cmd=='A' and value.isdecimal() and int(value)<=4095:
                        self.last=t;self.ack=int(value)
            if len(self.buffer)>256:self.buffer=b''
            if not self.ready and t-self.poll>.4:
                self.send('?',t);self.poll=t
            if t-self.last>(2.5 if self.ready else 6):
                self.close(t,'No V6 reply')
        except Exception as e:
            logging.warning('%s read: %s',self.role,e);self.close(t)
        return events

class Pair:
    def __init__(self,factory,r3='COM7',r4='COM6'):
        self.control=Link('CONTROL',(0x2341,0x43),r3,factory)
        self.display=Link('DISPLAY',(0x2341,0x69),r4,factory)
        self.links=[self.control,self.display]
        self.scan=self.sent=-100
    def receive(self,t,devices):
        if t-self.scan>=1:
            self.scan=t
            try:available=list(devices())
            except OSError:
                logging.exception('Port scan failed')
                available=[]
            for link in self.links:link.connect(available,t)
        self.display.read(t)
        return self.control.read(t)
    def transmit(self,panel,t,mask,brightness):
        if t-self.sent<.006:return
        self.sent=t
        suffix=' '+''.join(format(x,'x') for x in panel.dims) if any(panel.dims) else ''
        self.display.send(f'F {int(mask)&4095} {max(0,min(100,int(brightness)))}{suffix}',t)
        flags=panel.flags(t,self.display.ready and self.display.ack is not None)
        if flags!=getattr(self,'flags',None) or t-self.control_sent>.1:
            self.control.send('S '+str(flags),t)
            self.flags=flags
            self.control_sent=t
    def close(self):
        for link in self.links:link.close(0)

