"""Synthetic frame source for a Wokwi serial bridge. No Windows audio controls."""
import argparse,time,serial
from simulator import Bench
p=argparse.ArgumentParser()
p.add_argument('url',help='Simulator serial port or rfc2217://localhost:4000')
a=p.parse_args()
if a.url.startswith('rfc2217://') and not a.url.startswith(('rfc2217://localhost:','rfc2217://127.0.0.1:')):
    p.error('Only local simulator sockets are supported')
b=Bench()
start=time.monotonic()
with serial.serial_for_url(a.url,baudrate=115200,timeout=.03) as link:
    for _ in range(100):
        link.write(b'?\n')
        if link.readline().strip()==b'VINYL5':break
    else:raise RuntimeError('Expected V5 simulator')
    while True:
        t=time.monotonic()-start
        while link.in_waiting:
            line=link.readline().split()
            if len(line)==4 and line[0]==b'P':b.pots=list(map(int,line[1:3]))
            if len(line)==2 and line[0]==b'K':
                k=int(line[1])
                if k not in (6,7,9):b.key(k,t)
                print('Key',k,'mode',b.engine.mode,'track',b.track,'output',b.output)
        mask,_,_=b.tick(t)
        link.write(f'F {mask} {int(b.mute)}\n'.encode())
        time.sleep(.025)

