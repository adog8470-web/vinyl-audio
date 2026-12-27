"""VinylAudio Windows startup helper. Install: python bass_startup.py --install COM6"""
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
RELEASE = 0.025


def shortcut_path():
    return Path(os.environ['APPDATA']) / 'Microsoft' / 'Windows' / 'Start Menu' / 'Programs' / 'Startup' / 'VinylAudio Bass.lnk'


def install(port):
    from serial.tools import list_ports
    board = next((p for p in list_ports.comports() if p.device.upper() == port.upper()), None)
    if board is None or board.vid is None or board.pid is None:
        raise SystemExit('Arduino USB device not found. Plug it in and verify the COM port in Arduino IDE.')
    import numpy
    import pyaudiowpatch
    APP.mkdir(parents=True, exist_ok=True)
    target = APP / 'bass_startup.py'
    if Path(__file__).resolve() != target.resolve():
        shutil.copy2(__file__, target)
    CONFIG.write_text(json.dumps({'vid': board.vid, 'pid': board.pid, 'serial': board.serial_number,
                                  'location': board.location}, indent=2), encoding='utf-8')
    pythonw = Path(sys.executable).with_name('pythonw.exe')
    if not pythonw.is_file():
        raise SystemExit('pythonw.exe was not found alongside Python. No startup shortcut was created.')
    link = shortcut_path()
    link.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, VA_LINK=str(link), VA_PYTHON=str(pythonw), VA_SCRIPT=str(target), VA_DIR=str(APP))
    ps = "$ErrorActionPreference='Stop'; $s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:VA_LINK); $s.TargetPath=$env:VA_PYTHON; $s.Arguments='\"'+$env:VA_SCRIPT+'\"'; $s.WorkingDirectory=$env:VA_DIR; $s.Description='VinylAudio bass visualizer'; $s.Save()"
    subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',ps], env=env, check=True)
    STOP.unlink(missing_ok=True)
    subprocess.Popen([str(pythonw), str(target)], cwd=APP, creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print('Installed! VinylAudio will start automatically at Windows sign-in.')
    print('It waits for your Arduino and uses -12 dB sensitivity. Log:', APP / 'bass.log')
    print('Disable and stop: python bass_startup.py --uninstall')


def matching_port(config):
    from serial.tools import list_ports
    matches = [p for p in list_ports.comports() if p.vid == config['vid'] and p.pid == config['pid']]
    if config.get('serial'):
        matches = [p for p in matches if p.serial_number == config['serial']]
    elif config.get('location'):
        matches = [p for p in matches if p.location == config['location']]
    return matches[0].device if len(matches) == 1 else None


def session(port, config):
    import numpy as np
    import pyaudiowpatch as audio
    import serial
    with serial.Serial(port, 115200, write_timeout=1) as board, audio.PyAudio() as p:
        time.sleep(2)
        board.write(b'\x00')
        device = p.get_default_wasapi_loopback()
        rate, channels = int(device['defaultSampleRate']), int(device['maxInputChannels'])
        window = np.hanning(N)
        buffer = np.zeros((N, channels), dtype=np.float64)
        band = (np.fft.rfftfreq(N, 1 / rate) >= 30) & (np.fft.rfftfreq(N, 1 / rate) <= 160)
        release = math.exp(-HOP / rate / RELEASE)
        level = 0.0
        last_data = last_check = time.monotonic()
        logging.info('Connected to %s; audio: %s', port, device['name'])
        try:
            with p.open(format=audio.paInt16, channels=channels, rate=rate, input=True,
                        input_device_index=device['index'], frames_per_buffer=HOP) as stream:
                while not STOP.exists():
                    now = time.monotonic()
                    if now - last_check >= 2:
                        if matching_port(config) != port:
                            return
                        last_check = now
                    if stream.get_read_available() < HOP:
                        if now - last_data > 8:
                            raise RuntimeError('Audio stream idle or interrupted; reopening.')
                        time.sleep(0.005)
                        continue
                    raw = stream.read(HOP, exception_on_overflow=False)
                    samples = np.frombuffer(raw, dtype=np.int16).reshape(-1, channels).astype(np.float64) / 32768
                    if len(samples) != HOP:
                        continue
                    last_data = time.monotonic()
                    buffer[:-HOP] = buffer[HOP:].copy()
                    buffer[-HOP:] = samples
                    spectrum = np.fft.rfft((buffer - buffer.mean(axis=0)) * window[:, None], axis=0)
                    power = np.mean(np.abs(spectrum)**2, axis=1) * 2 / (N * np.sum(window**2))
                    db = 10 * np.log10(max(float(power[band].sum()), 1e-12))
                    target = 8 * float(np.clip((db + GAIN + 48) / 30, 0, 1))
                    level = max(target, release * level)
                    count = max(0, min(8, int(level + 0.5)))
                    board.write(bytes([(1 << count) - 1]))
        finally:
            try:
                board.write(b'\x00')
            except (OSError, serial.SerialException):
                pass


def run():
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
        logging.info('Started; waiting for the configured Arduino.')
        while not STOP.exists():
            try:
                port = matching_port(config)
                if port:
                    session(port, config)
            except Exception as exc:
                logging.warning('Retrying: %s', exc)
            for _ in range(20):
                if STOP.exists():
                    break
                time.sleep(0.1)
    finally:
        kernel.CloseHandle(handle)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--install', metavar='COM_PORT')
    group.add_argument('--uninstall', action='store_true')
    args = parser.parse_args()
    if os.name != 'nt':
        raise SystemExit('This helper is for Windows.')
    if args.install:
        install(args.install)
    elif args.uninstall:
        shortcut_path().unlink(missing_ok=True)
        APP.mkdir(parents=True, exist_ok=True)
        STOP.touch()
        print('Automatic startup disabled; background visualizer will stop. Program files remain in', APP)
    else:
        run()

if __name__ == '__main__':
    main()
