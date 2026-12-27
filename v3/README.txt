VinylAudio V3 — no wiring changes, D7 button, seven LEDs (original LED 2 omitted).

1. Stop any running visualizer with Ctrl+C. Open PowerShell in the extracted V3 folder and run:
   python vinyl_v3.py --uninstall
   This removes the old startup shortcut and asks the background version to stop.
2. Close Arduino Serial Monitor. Open VinylAudioV3/VinylAudioV3.ino in Arduino IDE, select UNO R4 Minima and your current USB COM port, and upload.
3. Close Serial Monitor, if open. Run:
   python vinyl_v3.py --test COM6
   (Substitute the current COM port if different.)
4. Single press cycles bass, spectrum, center-out. Double press within about 300 ms replays startup. Hold about one second to mute/unmute Windows. Windows mute changes also trigger an animation. The LEDs stay off while muted except when explicitly replaying the startup animation. Volume changes retain the existing volume display.
5. Once tested, Ctrl+C and run:
   python vinyl_v3.py --install COM6
   Automatic startup at sign-in replaces the old version. Disconnect/reconnect is handled by the background program; audio endpoint changes retain the current mode while the program runs.
6. To disable automatic startup and stop the background program:
   python vinyl_v3.py --uninstall

Existing Python packages are required: numpy, pyserial, PyAudioWPatch, pycaw. No new packages compared with V2.1.
Simulated button timing and animation masks were checked. Real Windows audio, Arduino upload and automatic startup have not been tested here.
