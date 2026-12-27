1. Keep the eight working LEDs; disconnect the unfinished matrix.
2. Install the button between D7 and GND using opposite switch contacts; unplug USB while wiring.
3. Close any manually running visualizer. If installed, stop the old startup helper using python bass_startup.py --uninstall from the original folder before uploading.
4. Open VinylAudioV2/VinylAudioV2.ino in Arduino IDE and upload. Close Serial Monitor.
5. In PowerShell in this extracted folder: python -m pip install pycaw
6. Test: python vinyl_v2.py --test COM6 (use actual Arduino port). Press Ctrl+C to stop.
7. Permanent startup: python vinyl_v2.py --install COM6
8. Disable startup: python vinyl_v2.py --uninstall
Volume overlay reads Windows master output level; it cannot detect a separate analog volume knob. Volume display is rounded to 8 LEDs. Mode defaults to bass each session. Tested for Python syntax, not on Windows/Arduino hardware.
