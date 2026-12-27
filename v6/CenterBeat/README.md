# VinylAudio V6 • Center Beat

## Try it without hardware

Open **Demo.cmd** on this PC. It runs main.py with the demo flag. No serial ports, Windows audio devices, media commands or settings files are used by the demo. Its pulsing input is a synthetic test array. The Last 3 seconds button lets you preview the alarm without waiting. The demo is silent.

The CMD launchers target the existing Python 3.14 installation under the current user's Local AppData. If the folder moves to a different PC, run python main.py --demo with NumPy and Tk available. No installer is included.

## One PC, two USB cables

The control R3 sends button events and timer dial positions to the Windows bridge. The bridge reads Windows loopback levels, tracks the countdown, issues requested Windows controls and sends the 12 LED bits to the R4. The R4 acknowledges frames. The bridge returns link, timer, alarm and mute flags to the R3. No wires or shared power connections between the boards are used.

The two sketches are independent source folders. R3_Controls is for the ELEGOO Uno R3, R4_Display for the Uno R4 Minima. Neither needs extra Arduino libraries. The separate diagnostic sketches are unchanged. There is no automatic flashing.

## Controls

| Action | Result |
|---|---|
| Media ×1, ×2, ×3 | Play/pause, next, previous. Allow 350 ms between presses at most. Single and double taps wait for the window to close. |
| Timer once | Begin setup. Each of the 12 LEDs represents five minutes. Yellow blinks. |
| Turn B5K, press Timer again | Start 5 to 60 minutes. The selected duration flashes briefly and then the visualizer returns. Dial movements during a running timer do not change it. |
| Timer while running or paused | Double-tap within 450 ms to cancel. During the alarm one tap it dismisses the alarm. |
| Hold Timer for 0.8 s, release | Pause or resume. The countdown freezes while paused. Holding during setup cancels. |
| Short Mode | Cycle Bass (left to right), Frequency, Inverted bass (right to left), Center bass (center outward), Outside bass (edges inward), then Countdown only while running or paused. Each LED represents five minutes. The rightmost active LED blinks until its block expires. |
| Hold Mode for 0.8 s, release | Advance through all visualizations even during a timer. The dashboard can select any mode directly. |
| Mute | Toggle Windows default output mute. The blue lamp follows Windows. |

Green means the bridge has a control link and has received a display acknowledgement. Yellow is steady during countdown. Red indicates a 30-second visual alarm. Live mode requests one Windows notification sound at expiry. No physical buzzer is needed. Muting Windows or disabling system sounds can silence the notification. The app must stay running for the timer to work. Closing it loses timer state. A sleeping PC cannot issue an alarm until it wakes.

## Display and dashboard

Bass grows outward from the green pair. Frequency shows 12 individual logarithmic band thresholds from low to high. Stereo shows left and right energy on the two halves. VU, Peak hold, Beat, Mirror and Wave respond to audio. CPU and RAM display current percentages. Clock uses five bits for hours, one flashing separator and six bits for minutes, least significant bit first within each group. Custom cycles editable 12-bit frames, nine per second. Leftmost character in the editor controls the leftmost red LED.

Bass targets 30–110 Hz. Automatic gain and the noise gate run on the PC. BPM is a bass-onset estimate and can read half or twice actual tempo. Audio is analyzed in RAM only. Stereo uses the first two channels and duplicates mono. The live app follows changes of the default render endpoint. Only system master mute and volume changes are tracked. The dial sets 5–60 minutes during timer setup and display brightness (5–100%) otherwise. After timer setup, reconnect or slider adjustment, turn through the saved brightness to take control. The two green centers run at one fifth of display duty. Green Link runs at fixed 0.8% duty. Use Windows for volume. The display briefly shows an external volume change and animates mute changes. Silence sleep applies after 60 seconds to music modes and Custom. CPU, RAM and Clock remain active. The dashboard includes manual sleep, brightness, a 25-minute Focus shortcut and a startup sweep. Brightness below 100% uses software PWM on the R4. Check actual flicker on hardware.

## Live mode reference for later

Only Live.cmd or python main.py --live starts the actual bridge. Use it only when both matching V6 sketches are present. Shut down any competing serial monitor or older visualizer before using live mode. Leave the dashboard open or minimized. The old COM6 and COM7 ports are preferred. Device matching uses the USB IDs previously observed on this PC and a role-specific serial handshake. One unambiguous matching device can change ports. The software retries after disconnects. If several boards share an ID, preferred ports take precedence. An old test sketch will not answer the handshake. Do not leave live mode retrying against unrelated boards.

Dependencies for live mode: Tk, NumPy, pyserial, PyAudioWPatch, pycaw, comtypes and psutil. Live settings and error log are isolated under %LOCALAPPDATA%/CenterBeatV6. The Windows app stores mode, custom frames, brightness and auto-sleep. No startup or output changes are made by default.

Optional switches for main.py:
- --list lists active audio outputs.
- --outputs 0 1 saves two different active output indices as a pair. Replace these example numbers with the intended devices. Switch output toggles Windows console and multimedia defaults between them. If unconfigured or absent it opens Sound settings. It does not pair devices or force a Bluetooth reconnection.
- Run main.py --startup on after editing the project to refresh the local copy in %LOCALAPPDATA%/CenterBeatV6/Runtime and its CenterBeatV6.lnk sign-in shortcut. Failed launches retry after 5, 15, 30 and 60 seconds. See startup.log in %LOCALAPPDATA%/CenterBeatV6. Closing the window normally stops it until the next launch. Use --startup off to disable sign-in startup.

## Wiring reference

Keep the tested Center Beat V6 order. The 12 R4 LEDs from left to right are D2 through D12 then A0. The R3 Media, Timer, Mode and Mute inputs are D2 through D5 with internal pull-ups. Link, timer, alarm and mute LEDs are D6 through D9. The R3 timer wiper is A0. Both boards use 115200 baud, LF-terminated ASCII.

Host probe ? returns CB6 DISPLAY or CB6 CONTROL. Host to display F mask brightness uses decimal 0–4095 and 0–100. Display replies A mask for commanded data, not actual LED feedback. Host to controls S flags uses bits 0–3 in lamp order. Control reports B blocks (1–12) and K action. Control input reports are enabled by S heartbeats. LEDs go dark after around 1.5 seconds without host communication.

## Tests run

Native Arduino CLI compile only, no upload: Uno AVR 1.8.8 and renesas_uno 1.6.0 Minima. The AVR8js tests ran the R3 sketch and an AVR surrogate of the R4 display logic, not native Renesas execution. Synthetic mode, timer, mocked serial and hidden Tk checks ran with tests/check.py. No real two-board session, live WASAPI capture, Windows controls, hardware brightness, startup registration or Bluetooth switching tested.

For offline regression use python -B tests/check.py. The optional CJS CPU tests accept the compiled AVR HEX path and absolute path to avr8js as their two arguments. The display CJS requires a separate temporary AVR build of the display logic with the four-line R4 target guard omitted. That test build is not for hardware.


Speaker Travel follows Outside bass on the Mode button. Two points move with estimated bass excursion, slowed to 1.4–2.6 cycles per second. This is a visual estimate from PC audio, without position feedback.
