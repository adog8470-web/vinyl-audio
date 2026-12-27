# VinylAudio V5  |  Engineering preview

**HOLD • no physical assembly, connection, upload or installation.** The design is conditional. Open Simulator.html in Edge for the offline AVR firmware simulator. Guide.pdf has the illustrated walkthrough. Wiring.html shows individual jumpers and terminals. Nothing here replaces V4.

## Explore without hardware

1. For the separate Python DSP model, open PythonSimulator.cmd in the extracted V5 folder on this computer. It uses the existing Python 3.14 and NumPy. On another machine the equivalent is python simulator.py. No Arduino, network or Windows audio access is involved.
2. Mode cycles through bass, spectrum, center-out, stereo, beat and editable animation. The first 1.28 seconds show one LED at a time. The test signal contains synthetic half-second bursts. There is no playback.
3. Move simulated Windows volume to 30. The knob stays disconnected until its reading approaches 307 of 1023. Move it slowly through that point. Fast changes greater than five percentage points disengage it. External changes and endpoint changes reset pickup. This intentionally makes fast movements conservative.
4. Duration selects 5 through 60 minutes in five-minute steps. The AVR preview briefly shows one light per five minutes after an idle setting change. A running countdown keeps its original duration. Timer toggles the countdown. Clear cancels or acknowledges it. The simulated alarm flashes for 180 ms every 800 ms for up to 30 seconds. The GUI shows BEEP silently. Output toggles a simulated PC/Bluetooth state.
5. Open Review/00 Overview.svg in a browser and zoom. The six layers isolate jumper groups. Review/07 Schematic.svg is a named-net block schematic. Parts.csv and Jumpers.csv are authoritative for individual holes, including terminals hidden by wire crossings. The order of these review sheets is not an assembly sequence.

## Wokwi R3 substitute

The sketch folder is a local Wokwi project. It includes sketch.ino, Panel.h, diagram.json, wokwi.toml and compiled AVR HEX/ELF. With an already available Wokwi VS Code environment, open that folder and use Wokwi Start Simulator. Wokwi VS Code 5.0.0 was installed. License activation and running Wokwi are still unverified. No project was published. If using the web editor privately, an Uno project needs the two sketch sources and diagram.json together. No extra Arduino libraries. The virtual buzzer represents the alarm signal only. Never use the direct virtual buzzer connection as a physical circuit.

Serial monitor at 115200, LF. Each line below is an independent test:
- ? returns VINYL5.
- D toggles a walking bit and virtual USB state.
- F 65535 0 displays all 16 with mute off. F 32769 1 lights the two ends with mute on. A frame expires after 1.5 s. The mask already contains any mute animation.
- T 300 starts five minutes. T 0 clears. Only multiples of 300 seconds through 3600 are accepted.
- K 1 through K 10 are board events. P volume duration secondsRemaining reports two raw 10-bit ADC readings and time. Buttons 6, 7 and 9 act locally. The remaining keys require a host to act on K events.
- Optional simulator-only serial host: python serial_bench.py rfc2217://localhost:4000 with an existing local Wokwi serial bridge on that port. Close competing monitors. This host maps synthetic frames and mock Windows actions. The serial bridge has not been exercised here.

## Windows bridge reference • inactive

vinyl_v5.py is a separate foreground process using V4's AdaptiveBass and the existing numpy, pyserial, PyAudioWPatch and pycaw packages. Capture is default WASAPI loopback. The spectrum uses binary thresholds over 16 log bands. Stereo uses first and last captured channels, so multichannel layouts need separate mapping. BPM is an energy onset estimate, susceptible to half/double tempo. Six modes are saved by index. Sensitivity is automatic. Bass and center use adaptive bass tracking. Stereo and spectrum share a peak reference with a silence gate. Beat detection tracks recent bass energy. Volume pickup remains independent. Use this firmware with the matching bridge because the P report changed. Sleep blanks visualization after 60 seconds of silence while retaining monitoring, link LED and timer. It does not suspend Windows or power off the MCU.

Interface for later validation only. --list enumerates outputs and ports. --port COMx saves the selected device and runs the bridge. USB reconnect matches VID/PID and serial where available, otherwise the same COM port. The app waits for a VINYL5 response. --outputs i j stores two active render endpoints by ID. Output toggles default console and multimedia roles between them, including an already connected Bluetooth device. Otherwise it opens Windows Sound settings. No Bluetooth pairing or radio reconnection is implemented. The bridge reopens capture when Windows changes default output. Play, previous and next use global Windows media keys. Not all apps follow the default device.

--startup on/off manages only VinylAudio5.cmd in the current user's Startup folder. It references this folder in place. No startup change was made. Avoid concurrent bridges owning the same port. Settings and rotating log live in %LOCALAPPDATA%/VinylAudio5. An optional frames array in settings.json accepts nonempty decimal 16-bit masks, e.g. [1,2,4,8,4,2]. Index 0 is LED1. The Custom button selects this sequence at nine frames per second. Settings should be edited only with the bridge closed.

| Key | Function | Key | Function |
|---|---|---|---|
|1|Mode|6|Start/cancel timer|
|2|Mute|7|Clear alarm/timer|
|3|Play/pause|8|Switch output|
|4|Previous|9|Replay startup|
|5|Next|10|Custom|

The firmware runs the timer independently while USB power remains. Reset loses an active timer. A lit USB indicator means recent valid host frames, not simply VBUS. Windows logs show mode, estimated BPM and remaining seconds. No general Windows GUI or tray service is included.

## Validation record

- Arduino CLI compiled AVR Uno (core 1.8.8, 7118 flash / 343 static RAM bytes) and R4 Minima (renesas_uno 1.6.0, 44288 / 4420 bytes). No upload.
- Local Python model checks in check.py cover 16 startup positions, six modes, synthetic 120 BPM, key actions, timer range, pulse, sleep, sensitivity, volume pickup, indicator states and all 1024 static switch subsets. These Python checks are separate from firmware execution. No contact bounce, timing jitter or electrical transients were simulated.
- layout.py regenerated 8 SVG sheets and two CSV tables, checked unique terminal/jumper holes and reconstructed 59 isolated named nets using the assumed breadboard strips and switch internal pairs. This is a topology check only. Wokwi JSON component references and SVG XML parsed. The AVR8js bench separately executed the R3 HEX with mock ADC, UART, switch and shift-register wiring. All 16 startup outputs, ten key events, rejection of a two-key press, mute and link, all twelve timer selections and clear were observed. Edge UI checks exercised Mode, Timer, Clear and Output. The offline browser supplies illustrative masks and simulated Windows actions. Use the separate Python model for the DSP algorithm. Alarm expiry was tested in the Python model only for this revision. No Wokwi runtime, analog circuit solver, physical test, live audio, USB handshake, media keys, default-device switch, sign-in startup or real alarm test. Windows imports and a hidden Tk startup/close smoke test ran.
- Review/Engineering.md lists unresolved parts. A numbered physical assembly guide is deliberately deferred until the circuit has been verified and simulated. The supplied Phase 4 message cut off after “Develop modular Arduino”. These software interfaces are provisional.



