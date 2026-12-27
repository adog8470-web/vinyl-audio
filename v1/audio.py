import sys
import time
import numpy as np
import pyaudiowpatch as audio
import serial
from serial.tools import list_ports

EDGES = [40,80,160,320,640,1280,2560,5120,10240]
N = 4096

def main():
    ports = list(list_ports.comports())
    for port in ports:
        print(port.device, port.description)
    port = input('Arduino COM port (e.g. COM4): ').strip()
    if not port:
        return
    threshold = float(sys.argv[1]) if len(sys.argv)>1 else -42.0
    with serial.Serial(port, 115200, write_timeout=1) as board, audio.PyAudio() as p:
        time.sleep(2)
        device = p.get_default_wasapi_loopback()
        rate = int(device['defaultSampleRate'])
        channels = int(device['maxInputChannels'])
        print('Listening to:', device['name'])
        window = np.hanning(N)
        freq = np.fft.rfftfreq(N, 1/rate)
        bands = [(freq>=lo)&(freq<hi) for lo,hi in zip(EDGES,EDGES[1:])]
        active = np.zeros(8, dtype=bool)
        try:
            with p.open(format=audio.paInt16, channels=channels, rate=rate,
                        input=True, input_device_index=device['index'], frames_per_buffer=N) as stream:
                while True:
                    raw = stream.read(N, exception_on_overflow=False)
                    samples = np.frombuffer(raw, dtype=np.int16).reshape(-1,channels).astype(np.float64)/32768
                    samples -= samples.mean(axis=0)
                    spectrum = np.fft.rfft(samples*window[:,None], axis=0)
                    power = np.mean(np.abs(spectrum)**2, axis=1)*2/(N*np.sum(window**2))
                    db = np.array([10*np.log10(max(power[b].sum(),1e-12)) for b in bands])
                    active = db >= np.where(active,threshold-4,threshold)
                    mask = sum(1<<i for i,on in enumerate(active) if on)
                    board.write(bytes([mask]))
                    print('\rBass  '+''.join('#' if on else '.' for on in active)+'  Treble', end='', flush=True)
        except KeyboardInterrupt:
            print('\nStopped.')
        finally:
            board.write(b'\x00')

if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print('\nError:', exc)
        print('Check COM port, close Arduino Serial Monitor, and check default Windows playback device.')
        sys.exit(1)
