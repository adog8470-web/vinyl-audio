"""VinylAudio V3: seven LEDs, three modes, startup animation and mute indicator."""
import argparse
import ctypes
import json
import logging
from logging.handlers import RotatingFileHandler
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

APP = Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'VinylAudio'
CONFIG = APP / 'board.json'
STOP = APP / 'stop.flag'
N, HOP = 2048, 512
GAIN = -12.0
DIAGNOSTICS = False
RELEASE = 0.025
LED_COUNT = 7
MISSING_LED = 2

def led_bits():
    return [1 << i for i in range(8) if i != MISSING_LED - 1]


def shortcut_path():
    return Path(os.environ['APPDATA']) / 'Microsoft' / 'Windows' / 'Start Menu' / 'Programs' / 'Startup' / 'VinylAudio Bass.lnk'


def stop_old():
    APP.mkdir(parents=True, exist_ok=True)
    STOP.touch()
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.OpenMutexW.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_wchar_p]
    kernel.OpenMutexW.restype = ctypes.c_void_p
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    for _ in range(100):
        handle = kernel.OpenMutexW(0x00100000, False, 'Local\\VinylAudioBassStartup')
        if not handle:
            if ctypes.get_last_error() == 2:
                return
            raise ctypes.WinError(ctypes.get_last_error())
        kernel.CloseHandle(handle)
        time.sleep(.1)
    raise SystemExit('Previous visualizer is still running. Close it or restart Windows before retrying.')


def install(port):
    from serial.tools import list_ports
    board = next((p for p in list_ports.comports() if p.device.upper() == port.upper()), None)
    if board is None or board.vid is None or board.pid is None:
        raise SystemExit('Arduino USB device not found. Plug it in and verify the COM port in Arduino IDE.')
    import numpy
    import pyaudiowpatch
    import pycaw
    stop_old()
    target = APP / 'vinyl_v2.py'
    if Path(__file__).resolve() != target.resolve():
        shutil.copy2(__file__, target)
    CONFIG.write_text(json.dumps({'vid': board.vid, 'pid': board.pid, 'serial': board.serial_number,
                                  'location': board.location, 'missing_led': MISSING_LED, 'gain': GAIN}, indent=2), encoding='utf-8')
    pythonw = Path(sys.executable).with_name('pythonw.exe')
    if not pythonw.is_file():
        raise SystemExit('pythonw.exe was not found alongside Python. No startup shortcut was created.')
    link = shortcut_path()
    link.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, VA_LINK=str(link), VA_PYTHON=str(pythonw), VA_SCRIPT=str(target), VA_DIR=str(APP))
    ps = "$ErrorActionPreference='Stop'; $s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:VA_LINK); $s.TargetPath=$env:VA_PYTHON; $s.Arguments='\"'+$env:VA_SCRIPT+'\"'; $s.WorkingDirectory=$env:VA_DIR; $s.Description='VinylAudio V3 seven-LED visualizer'; $s.Save()"
    subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',ps], env=env, check=True)
    STOP.unlink(missing_ok=True)
    subprocess.Popen([str(pythonw), str(target)], cwd=APP, creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print('Installed! VinylAudio will start automatically at Windows sign-in.')
    print('It waits for your Arduino. Log:', APP / 'bass.log')
    print('Disable and stop: python vinyl_v31.py --uninstall')


def matching_port(config):
    from serial.tools import list_ports
    matches = [p for p in list_ports.comports() if p.vid == config['vid'] and p.pid == config['pid']]
    if config.get('serial'):
        matches = [p for p in matches if p.serial_number == config['serial']]
    elif config.get('location'):
        matches = [p for p in matches if p.location == config['location']]
    return matches[0].device if len(matches) == 1 else None


def bar(count):
    return sum(led_bits()[:max(0, min(LED_COUNT, int(count)))])


def trim(mask, fraction):
    """Keep a fraction of lit LEDs, clearing from the high end first."""
    bits = [bit for bit in led_bits() if mask & bit]
    return sum(bits[:int(len(bits) * max(0., min(1., fraction)) + .5)])


class Overlay:
    def __init__(self):
        self.start = self.last_change = -100.0
        self.origin = self.target = 0

    def change(self, now, volume, shown):
        if now - self.last_change >= 1.35:
            self.start, self.origin = now, shown
        self.last_change = now
        self.target = bar(int(volume * LED_COUNT + .5))

    def mask(self, now, normal):
        age = now - self.start
        idle = now - self.last_change
        if idle >= 1.35:
            return normal
        if age < .15:
            return trim(self.origin, 1 - age / .15)
        if age < .35:
            return trim(self.target, (age - .15) / .20)
        if idle < .85:
            return self.target
        if idle < 1.05:
            return trim(self.target, 1 - (idle - .85) / .20)
        return trim(normal, (idle - 1.05) / .30)


MODES = ('bass', 'spectrum', 'center-out')


def center_bar(level):
    """Four symmetric levels around the middle physical LED."""
    steps = max(0, min(4, int(float(level) * 4 / LED_COUNT + .5)))
    bits = led_bits()
    if not steps:
        return 0
    return sum(bits[4-steps:3+steps])


class Effects:
    def __init__(self):
        self.kind = None
        self.start = 0.
        self.origin = 0

    def trigger(self, kind, now, shown=0):
        self.kind, self.start, self.origin = kind, now, shown

    def mask(self, now, volume, normal):
        age = max(0., now-self.start)
        if self.kind == 'startup':
            if age < .70:
                index = min(6, int(age/.10))
                return led_bits()[index] | (led_bits()[index-1] if index else 0)
            if age < 1.10:
                return center_bar(LED_COUNT * min(1., (age-.70)/.30))
            if age < 1.40:
                return center_bar(LED_COUNT * (1-(age-1.10)/.30))
        elif self.kind == 'mute':
            if age < .24:
                return trim(self.origin, 1-age/.24)
            if age < .48:
                return led_bits()[3]
            if age < .64:
                return 0
        elif self.kind == 'unmute':
            if age < .28:
                return trim(bar(int(volume*LED_COUNT+.5)), age/.28)
            if age < .80:
                return bar(int(volume*LED_COUNT+.5))
            if age < 1.00:
                return trim(bar(int(volume*LED_COUNT+.5)), 1-(age-.80)/.20)
            if age < 1.24:
                return trim(normal, (age-1.00)/.24)
        self.kind = None
        return None


def session(port, config=None, state=None):
    if state is None:
        state = {'mode': 'bass'}
    import numpy as np
    import pyaudiowpatch as audio
    import serial
    from pycaw.pycaw import AudioUtilities
    with serial.Serial(port, 115200, timeout=0, write_timeout=1) as board, audio.PyAudio() as p:
        time.sleep(2)
        board.write(b'\x00')
        endpoint = AudioUtilities.GetSpeakers()
        if endpoint is None:
            raise RuntimeError('No default playback device.')
        volume = endpoint.EndpointVolume
        last_volume = (volume.GetMasterVolumeLevelScalar(), bool(volume.GetMute()))
        device = p.get_default_wasapi_loopback()
        rate, channels = int(device['defaultSampleRate']), int(device['maxInputChannels'])
        window = np.hanning(N)
        buffer = np.zeros((N, channels), dtype=np.float64)
        frequencies = np.fft.rfftfreq(N, 1 / rate)
        band = (frequencies >= 30) & (frequencies <= 160)
        edges = np.geomspace(40, 10240, LED_COUNT + 1)
        bands = [(frequencies >= lo) & (frequencies < hi) for lo,hi in zip(edges,edges[1:])]
        release = math.exp(-HOP / rate / RELEASE)
        level = 0.0
        mode = state['mode']
        overlay = Overlay()
        effects = Effects()
        if state.get('startup_port') != port:
            effects.trigger('startup', time.monotonic())
            state['startup_port'] = port
        normal = shown = 0
        last_data = last_check = last_poll = last_send = time.monotonic()
        logging.info('V3.1 Connected to %s; audio: %s | %s Hz | %s channels | gain %+.1f dB', port, device['name'], rate, channels, GAIN)
        last_report = time.monotonic()
        peak_bass = peak_rms = -120.0
        blocks = 0
        try:
            with p.open(format=audio.paInt16, channels=channels, rate=rate, input=True,
                        input_device_index=device['index'], frames_per_buffer=HOP) as stream:
                while not STOP.exists():
                    now = time.monotonic()
                    if now - last_check >= 1:
                        if config and matching_port(config) != port:
                            return
                        new_endpoint = AudioUtilities.GetSpeakers()
                        if new_endpoint is None or new_endpoint.id != endpoint.id:
                            return
                        last_check = now
                    if board.in_waiting:
                        events = board.read(board.in_waiting)
                        for event in events:
                            if event == ord('M'):
                                mode = MODES[(MODES.index(mode)+1) % len(MODES)]
                                state['mode'] = mode
                                logging.info('Mode: %s', mode)
                            elif event == ord('A'):
                                effects.trigger('startup', now)
                                logging.info('Startup animation replay')
                            elif event == ord('U'):
                                volume.SetMute(not bool(volume.GetMute()), None)
                                logging.info('Mute toggled by button')
                    if now - last_poll >= .05:
                        current = (volume.GetMasterVolumeLevelScalar(), bool(volume.GetMute()))
                        if current[1] != last_volume[1]:
                            effects.trigger('mute' if current[1] else 'unmute', now, shown)
                            overlay = Overlay()
                            logging.info('Windows %s', 'muted' if current[1] else 'unmuted')
                        elif abs(current[0]-last_volume[0]) > .001 and not current[1]:
                            overlay.change(now, current[0], shown)
                        last_volume = current
                        last_poll = now
                    if stream.get_read_available() >= HOP:
                        raw = stream.read(HOP, exception_on_overflow=False)
                        samples = np.frombuffer(raw, dtype=np.int16).reshape(-1, channels).astype(np.float64) / 32768
                        if len(samples) == HOP:
                            last_data = now
                            blocks += 1
                            peak_rms = max(peak_rms, 20 * math.log10(max(float(np.sqrt(np.mean(samples**2))), 1e-6)))
                            buffer[:-HOP] = buffer[HOP:].copy()
                            buffer[-HOP:] = samples
                            spectrum = np.fft.rfft((buffer-buffer.mean(axis=0))*window[:,None], axis=0)
                            power = np.mean(np.abs(spectrum)**2, axis=1)*2/(N*np.sum(window**2))
                            db = 10*np.log10(max(float(power[band].sum()),1e-12))
                            peak_bass = max(peak_bass, float(db))
                            target = LED_COUNT*float(np.clip((db+GAIN+48)/30,0,1))
                            level = max(target,release*level)
                            if mode == 'bass':
                                normal = bar(int(level+.5))
                            elif mode == 'center-out':
                                normal = center_bar(level)
                            else:
                                normal = sum(bit for bit,b in zip(led_bits(), bands)
                                    if 10*np.log10(max(float(power[b].sum()),1e-12)) > -43 - (GAIN + 12))
                    elif now-last_data > .15:
                        normal = 0
                        level = 0
                    if DIAGNOSTICS and now-last_report >= 1.0:
                        logging.info('Audio: blocks=%d RMS peak=%.1f dBFS bass peak=%.1f dBFS | mode=%s | muted=%s | LEDs=%d', blocks, peak_rms, peak_bass, mode, last_volume[1], normal.bit_count())
                        last_report = now
                        blocks = 0
                        peak_bass = peak_rms = -120.0
                    if now-last_data > 8:
                        # Reopen potentially stalled capture after device changes/idle.
                        return
                    if now-last_send >= .016:
                        effect = effects.mask(now, last_volume[0], normal)
                        if effect is not None:
                            shown = effect
                        elif last_volume[1]:
                            shown = 0
                        else:
                            shown = overlay.mask(now,normal)
                        board.write(bytes([shown]))
                        last_send = now
                    time.sleep(.002)
        finally:
            try:
                board.write(b'\x00')
            except (OSError, serial.SerialException):
                pass


def run():
    global MISSING_LED, GAIN
    # One background instance per Windows session.
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
    kernel.CreateMutexW.restype = ctypes.c_void_p
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    handle = kernel.CreateMutexW(None, False, 'Local\\VinylAudioBassStartup')
    error = ctypes.get_last_error()
    if not handle:
        raise ctypes.WinError(error)
    if error == 183:
        kernel.CloseHandle(handle)
        return
    try:
        APP.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(level=logging.INFO, handlers=[RotatingFileHandler(APP / 'bass.log', maxBytes=200000, backupCount=1, encoding='utf-8')], format='%(asctime)s %(levelname)s %(message)s')
        config = json.loads(CONFIG.read_text(encoding='utf-8'))
        MISSING_LED = int(config.get('missing_led', 2))
        GAIN = float(config.get('gain', -12.0))
        if not 1 <= MISSING_LED <= 8:
            raise ValueError('Invalid missing LED number in configuration.')
        logging.info('Started; waiting for the configured Arduino.')
        state = {'mode': 'bass'}
        while not STOP.exists():
            try:
                port = matching_port(config)
                if port:
                    session(port, config, state)
                else:
                    state.pop('startup_port', None)
            except Exception as exc:
                logging.warning('Retrying: %s', exc)
            for _ in range(20):
                if STOP.exists():
                    break
                time.sleep(0.1)
    finally:
        kernel.CloseHandle(handle)


def main():
    global MISSING_LED, GAIN, DIAGNOSTICS
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--install', metavar='COM_PORT')
    group.add_argument('--uninstall', action='store_true')
    group.add_argument('--test', metavar='COM_PORT')
    parser.add_argument('--missing-led', type=int, choices=range(1,9), default=2, help='Original disconnected LED number (default: 2).')
    parser.add_argument('--gain', type=float, default=-12.0, help='Audio sensitivity in dB; default -12.')
    parser.add_argument('--diagnostics', action='store_true', help='Show live audio capture levels in test mode.')
    args = parser.parse_args()
    if not math.isfinite(args.gain) or not -30 <= args.gain <= 30:
        parser.error('--gain must be between -30 and +30 dB.')
    GAIN = args.gain
    DIAGNOSTICS = args.diagnostics
    MISSING_LED = args.missing_led
    if os.name != 'nt':
        raise SystemExit('This helper is for Windows.')
    if args.install:
        install(args.install)
    elif args.test:
        stop_old()
        STOP.unlink(missing_ok=True)
        logging.basicConfig(level=logging.INFO)
        state = {'mode': 'bass'}
        try:
            while not STOP.exists():
                try:
                    session(args.test, state=state)
                except Exception as exc:
                    logging.warning('Reconnecting: %s', exc)
                time.sleep(1)
        except KeyboardInterrupt:
            pass
    elif args.uninstall:
        shortcut_path().unlink(missing_ok=True)
        APP.mkdir(parents=True, exist_ok=True)
        STOP.touch()
        print('Automatic startup disabled; background visualizer will stop. Program files remain in', APP)
    else:
        run()

if __name__ == '__main__':
    main()
