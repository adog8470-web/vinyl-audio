"""Foreground V5 bridge. No startup registration unless explicitly requested."""
import argparse,ctypes,json,os,sys,time,logging
from pathlib import Path
import numpy as np
from engine import Engine,Pickup,MODES
import serial
from serial.tools.list_ports import comports
import pyaudiowpatch as pa
from pycaw.pycaw import AudioUtilities as AU
from pycaw.constants import ERole

home=Path(os.environ['LOCALAPPDATA'])/'VinylAudioTwin8'
settings=home/'settings.json'
def save(cfg):
    tmp=settings.with_suffix('.tmp')
    tmp.write_text(json.dumps(cfg,indent=2))
    tmp.replace(settings)
def outputs():
    return AU.GetAllDevices(0,1)
def switch(dev,cfg):
    ids=cfg.get('outputs',[])
    if len(ids)==2 and dev.id in ids and all(i in {d.id for d in outputs()} for i in ids):
        AU.SetDefaultDevice(ids[1-ids.index(dev.id)],[ERole.eConsole,ERole.eMultimedia])
        return True
    os.startfile('ms-settings:sound')
    return False
def session(port,cfg):
    with serial.Serial(port,115200,timeout=.08,write_timeout=.3) as board:
        for _ in range(40):
            board.write(b'?\n')
            if board.readline().strip()==b'VINYL5':break
        else:raise RuntimeError('No V5 handshake')
        dev=AU.GetSpeakers()
        volume=dev.EndpointVolume
        pickup=Pickup()
        with pa.PyAudio() as audio:
            info=audio.get_default_wasapi_loopback()
            rate,ch=int(info['defaultSampleRate']),int(info['maxInputChannels'])
            engine=Engine(rate,cfg['mode'],cfg.get('frames'))
            buf=np.zeros((2048,ch))

            check=sent=received=0
            seconds=0
            pending=b''
            with audio.open(format=pa.paInt16,channels=ch,rate=rate,input=True,
                            input_device_index=info['index'],frames_per_buffer=512) as stream:
                while True:
                    t=time.monotonic()
                    if t-check>=.6:
                        if AU.GetSpeakers().id!=dev.id:return
                        check=t
                        logging.info('%s | %s | %s BPM | %ss',dev.FriendlyName,MODES[engine.mode],engine.bpm,seconds)
                    n=min(8192,stream.get_read_available())
                    if n:
                        x=np.frombuffer(stream.read(n,exception_on_overflow=False),np.int16).reshape(-1,ch)/32768.
                        buf=np.concatenate((buf,x))[-2048:]
                        received=t
                    elif t-received>.08:buf.fill(0)
                    pending+=board.read(board.in_waiting) if board.in_waiting else b''
                    while b'\n' in pending:
                        line,pending=pending.split(b'\n',1)
                        if line.strip()==b'ALARM':
                            ctypes.windll.user32.MessageBeep(0x40)
                            continue
                        v=line.split()
                        if len(v)==4 and v[0]==b'P':
                            knob,_,seconds=map(int,v[1:])

                            target=pickup.step(knob,round(volume.GetMasterVolumeLevelScalar()*100))
                            if target is not None:volume.SetMasterVolumeLevelScalar(target/100,None)
                        if len(v)!=2 or v[0]!=b'K':continue
                        k=int(v[1])
                        engine.active=t
                        if k in (1,10):
                            engine.mode=(engine.mode+1)%6 if k==1 else 5
                            cfg['mode']=engine.mode
                            save(cfg)
                        if k==2:volume.SetMute(int(not volume.GetMute()),None)
                        if k in (3,4,5):
                            code={3:179,4:177,5:176}[k]
                            for flag in (0,2):ctypes.windll.user32.keybd_event(code,0,flag,0)
                        if k==8 and switch(dev,cfg):return
                    if t-sent>=.021:
                        mute=int(volume.GetMute())
                        mask=engine.render(buf,t,round(volume.GetMasterVolumeLevelScalar()*100),mute)
                        board.write(f'F {mask} {mute}\n'.encode())
                        sent=t
                    time.sleep(.005)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--port')
    p.add_argument('--list',action='store_true')
    p.add_argument('--outputs',nargs=2,type=int)
    p.add_argument('--startup',choices=['on','off'])
    a=p.parse_args()
    if a.list:
        for i,d in enumerate(outputs()):print(i,d.FriendlyName)
        for b in comports():print(b.device,b.description)
        return
    home.mkdir(exist_ok=True)
    cfg=json.loads(settings.read_text()) if settings.exists() else dict(mode=0)
    if a.port:
        b=next(b for b in comports() if b.device.upper()==a.port.upper())
        cfg.update(port=b.device,vid=b.vid,pid=b.pid,serial=b.serial_number)
        save(cfg)
    if a.outputs:
        ds=outputs()
        cfg['outputs']=[ds[i].id for i in a.outputs]
        save(cfg)
        return
    if a.startup:
        link=Path(os.environ['APPDATA'])/'Microsoft/Windows/Start Menu/Programs/Startup/VinylAudioTwin8.cmd'
        if a.startup=='off':link.unlink(missing_ok=True)
        elif 'port' in cfg:link.write_text(f'@start "" "{Path(sys.executable).with_name("pythonw.exe")}" "{Path(__file__).resolve()}"\n')
        else:p.error('Select port first')
        return
    if 'port' not in cfg:p.error('Select V5 port with --port COMx')
    from logging.handlers import RotatingFileHandler
    logging.basicConfig(level=logging.INFO,handlers=[RotatingFileHandler(home/'bridge.log',maxBytes=500000,backupCount=1),logging.StreamHandler()])
    while True:
        try:
            matches=[b.device for b in comports() if (b.vid,b.pid)==(cfg['vid'],cfg['pid']) and
                     (b.serial_number==cfg['serial'] if cfg['serial'] else b.device==cfg['port'])]
            if len(matches)==1:session(matches[0],cfg)
        except Exception:logging.exception('Reconnecting')
        time.sleep(1)
if __name__=='__main__':main()
