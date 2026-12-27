VINYL AUDIO - 8 LED prototype
1. Unplug USB. Disconnect all jumpers linking breadboard 2 to Arduino or breadboard 1, including D5/D6 and QA/QB. Leave the original working eight LEDs and their shift register unchanged.
2. Open VinylAudio/VinylAudio.ino in Arduino IDE, select UNO R4 Minima and your COM port, upload. Close Serial Monitor.
3. In the extracted folder open PowerShell. With Python installed, run:
   py -m pip install numpy pyserial PyAudioWPatch
   py audio.py
4. Enter Arduino COM port. Play music through default Windows playback device. Eight LEDs represent eight frequency bands, bass to treble. Ctrl+C stops. No audio is saved.
5. If too dim/inactive try py audio.py -50; if too many stay on try py audio.py -34. These are dBFS thresholds, not LED brightness settings.
Requires Windows and Python with compatible packages. Not tested on physical hardware.
