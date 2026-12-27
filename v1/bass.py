"""VinylAudio: eight-LED bass level meter for the existing Arduino firmware."""
import argparse
import math
import time
import numpy as np

N = 4096
HOP = 1024
LOW_HZ, HIGH_HZ = 30, 160
FLOOR_DB, FULL_DB = -48.0, -18.0
RELEASE_SECONDS = 0.13


def bass_db(samples, rate, window):
    """Window-corrected average channel power in the bass band, in dBFS."""
    samples = samples - samples.mean(axis=0)
    spectrum = np.fft.rfft(samples * window[:, None], axis=0)
    power = np.mean(np.abs(spectrum) ** 2, axis=1) * 2 / (N * np.sum(window ** 2))
    freq = np.fft.rfftfreq(N, 1 / rate)
    band = (freq >= LOW_HZ) & (freq <= HIGH_HZ)
    return 10 * np.log10(max(float(power[band].sum()), 1e-12))


def bar_level(db, gain):
    return 8 * float(np.clip((db + gain - FLOOR_DB) / (FULL_DB - FLOOR_DB), 0, 1))


def main():
    import pyaudiowpatch as audio
    import serial
    from serial.tools import list_ports

    parser = argparse.ArgumentParser(description='Bass-only LED meter; optional gain in dB.')
    parser.add_argument('gain', nargs='?', type=float, default=0.0)
    args = parser.parse_args()
    if not math.isfinite(args.gain):
        parser.error('Gain must be a finite number.')
    gain = max(-30.0, min(30.0, args.gain))
    for port in list_ports.comports():
        print(port.device, port.description)
    port = input('Arduino COM port (e.g. COM6): ').strip()
    if not port:
        return
    with serial.Serial(port, 115200, write_timeout=1) as board, audio.PyAudio() as p:
        time.sleep(2)
        board.write(b'\x00')
        device = p.get_default_wasapi_loopback()
        rate = int(device['defaultSampleRate'])
        channels = int(device['maxInputChannels'])
        print('Listening to:', device['name'])
        print(f'Bass: {LOW_HZ}-{HIGH_HZ} Hz | gain {gain:+g} dB | Ctrl+C to stop')
        window = np.hanning(N)
        buffer = np.zeros((N, channels), dtype=np.float64)
        release = math.exp(-HOP / rate / RELEASE_SECONDS)
        level = 0.0
        try:
            with p.open(format=audio.paInt16, channels=channels, rate=rate,
                        input=True, input_device_index=device['index'], frames_per_buffer=HOP) as stream:
                while True:
                    raw = stream.read(HOP, exception_on_overflow=False)
                    samples = np.frombuffer(raw, dtype=np.int16).reshape(-1, channels).astype(np.float64) / 32768
                    if len(samples) != HOP:
                        continue
                    buffer[:-HOP] = buffer[HOP:].copy()
                    buffer[-HOP:] = samples
                    db = bass_db(buffer, rate, window)
                    target = bar_level(db, gain)
                    # Immediate attack on a hit, smooth release between hits.
                    level = max(target, release * level)
                    count = max(0, min(8, int(level + 0.5)))
                    board.write(bytes([(1 << count) - 1]))
                    print(f'\rBass [{"#" * count}{"." * (8-count)}] {db:6.1f} dBFS', end='', flush=True)
        except KeyboardInterrupt:
            print('\nStopped.')
        finally:
            try:
                board.write(b'\x00')
            except (OSError, serial.SerialException):
                pass


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nStopped.')
    except Exception as exc:
        print('\nError:', exc)
        print('Select the desired Windows playback device, close Arduino Serial Monitor, and restart.')
        raise SystemExit(1)
