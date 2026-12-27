"""Read-only Windows loopback analyzer. No playback, recording file or network."""
import threading,time,logging
import numpy as np

class Capture:
    def __init__(self):
        self.stop=threading.Event()
        self.current=(0,48000,np.zeros((2048,2)))
        self.status='Starting'
        self.thread=threading.Thread(target=self.worker,daemon=True)
        self.thread.start()
    def worker(self):
        import pyaudiowpatch as pa
        import comtypes
        from pycaw.pycaw import AudioUtilities as AU
        comtypes.CoInitialize()
        try:
            while not self.stop.is_set():
                try:
                    endpoint=AU.GetSpeakers().id
                    with pa.PyAudio() as audio:
                        dev=audio.get_default_wasapi_loopback()
                        rate=int(dev['defaultSampleRate'])
                        count=int(dev['maxInputChannels'])
                        buf=np.zeros((2048,2))
                        # Publish only the newest window, independent of GUI scheduling.
                        def capture(data,frames,timing,status):
                            nonlocal buf
                            stamp=time.monotonic()
                            if data:
                                x=np.frombuffer(data,np.int16).reshape(-1,count)
                                buf=np.concatenate((buf,x[:,[0,min(1,count-1)]]/32768.))[-2048:]
                                self.current=(stamp,rate,buf)
                            return None,pa.paContinue
                        with audio.open(format=pa.paInt16,input=True,rate=rate,channels=count,
                                        input_device_index=dev['index'],frames_per_buffer=128,
                                        stream_callback=capture) as stream:
                            self.status=dev['name']
                            while not self.stop.wait(.5):
                                if not stream.is_active() or AU.GetSpeakers().id!=endpoint:break
                except Exception as e:
                    self.status='Retrying audio: '+str(e)[:70]
                    logging.warning('%s',self.status)
                    self.stop.wait(1)
        finally:comtypes.CoUninitialize()
    def close(self):
        self.stop.set()
        self.thread.join(1)

