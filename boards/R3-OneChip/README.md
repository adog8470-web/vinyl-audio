# VinylAudio V5 | ELEGOO Uno R3 single-chip prototype
**Design review only. No assembly or upload yet.** This revision is specific to a 16 MHz ATmega328P Uno R3. Keep the existing R4 and its Windows process unchanged. The old two-chip maps, binaries and pin assignments are incompatible with this revision.

## Offline review
1. Open R3-Checklist.html or Checklist.pdf. The resistor drawings assume four bands with gold tolerance. Prefer the kit labels.
2. Open Simulator.html. Startup advances one bit at a time. The visualizer is synthetic, with automatic sensitivity in the separate Python engine. Set 5–60 minutes in five-minute steps. The alarm is silent here. The Wokwi diagram substitutes an extra test lamp on D12 solely for virtual indication.
3. Wiring.html highlights one net segment or one component at a time. The single board is called A. Review/Parts.csv defines every pin, Review/Jumpers.csv defines every jumper. Review/Schematic.svg is a pin-based schematic. Guide.pdf includes the complete wire index. The schematic label Q1 on the register is its second output. Component Q1 is the separate buzzer transistor.
4. Confirm component details while everything remains loose. The user confirmed the SN74HC595N and PN2222 markings. Verify the transistor lead order, switch common pairs, LED ratings, trimmer pin pitch, polarity and buzzer current before releasing this layout. Jumper count is 67 internal links and 19 Arduino leads. The physical fit of the switches, jumper housings, pots, diode and buzzer is untested. Numbers refer to the one-board draft only.

## Substitution
The [REXQualis list](https://www.rexqualis.com/product/electronics-component-fun-kit-w-power-supply-module-male-to-female-jumper-wire-830-tie-points-breadboard-precision-potentiometer-resistor-for-arduino-raspberry-pi-stm32/) includes 1 kΩ and 5.1 kΩ parts. Two 1 kΩ parts in series equal 2 kΩ nominal. A single 5.1 kΩ limits current further but dims a lamp. Neither substitution is needed. The kit's 4N35 is an optocoupler and cannot substitute directly for a 595.

| Signal | Assignment |
|---|---|
| D0/D1 | USB UART reserved |
| D2/D3/D4 | U1 data, shift clock, latch |
| D5–D7 / D8–D11 | Button rows and columns, four 10 kΩ pulls. Inactive rows float. One key at a time with 35 ms debounce. |
| D12 | Active buzzer logic via RB 1 kΩ, RD 10 kΩ, PN2222 and 1N4007. No direct GPIO buzzer drive. |
| D13 | Unused |
| A0 / A2 | Volume with pickup / timer, two B5Ks |
| A1 / A3 / A4 / A5 | LED banks 1–4, one LOW sink at a time, all others inputs with pulls off |
| U1 QA–QD | Four display columns via R1–R4, 2 kΩ each |
| U1 QE–QH | USB, timer, mute, alarm via separate R5–R8, 2 kΩ each |

The upper LED strip represents LEDs 1–8 then USB and timer. The lower strip represents 9–16 then mute and alarm. The firmware updates a bank every 1 ms using Timer1, so the 4×4 display refreshes at 250 Hz and each lamp has at most 25% duty. All returns float while the latch changes. Status bits persist across banks. Do not combine this timer with a Servo or Timer1 PWM application. The display may be dimmer. Inactive LED reverse voltage, ghosting, rail noise and brightness require real validation.

## Calculations and limits
[TI SN74HC595 limits](https://www.ti.com/lit/ds/symlink/sn74hc595.pdf) apply to the confirmed SN74HC595N. At assumed 5.25 V maximum, 2 kΩ ±5% and zero forward drop, one column or status output draws at most 2.77 mA, below TI's 6 mA drive test at 4.5 V. Four simultaneous columns total at most 11.06 mA on the selected [ATmega328P](https://www.microchip.com/en-us/product/atmega328p) return, below the 20 mA sink test at 5 V. All eight paths together are at most 22.11 mA versus TI's 70 mA absolute supply limit. A 2 V red LED at nominal supply estimates 1.5 mA instantaneous and 0.375 mA average on the matrix. A 2 kΩ resistor dissipates at most 14.6 mW.

External allowance in mA: 22.11 LEDs + 2.22 keys + 2.63 pots + 5.53 base path + 20 provisional active buzzer + 5 logic = 57.49. Including a provisional 100 mA board allowance gives about 158 mA. This is an estimate. At assumed VOH 3.5 V and VBE 1.2 V, net base drive is at least (3.5-1.2)/1050 - 1.2/9500 = 2.06 mA. The [onsemi reference](https://www.onsemi.com/pdf/datasheet/p2n2222a-d.pdf) uses forced beta 10 at a different current. Actual PN2222 pin order, saturation, buzzer type, voltage, startup current and suitability of the clamp are unverified. The plus mark and housing shape do not establish these ratings.

## Test record
Arduino AVR Uno build completed, 6536 bytes flash and 327 bytes static RAM. The AVR8js run observed 14,919 scans without overlapping returns or a latch change while a return was active. Longest sampled scan interval was 1.007375 ms. Tests included walking bits, all-off/all-on, alternating masks, ten keys, two-key rejection, twelve timer settings and 200 synthetic serial frames at 12 ms intervals. The simulator reconstructs LED states from the latch and data direction register, not analog current. The browser test selected all 86 routes. The topology checker verified 38 nets and 139 component terminals. Two additional AVR8js tests each counted all 300 seconds. One verified 38 alarm pulses and automatic shutoff after 30 seconds. The second verified that Clear stopped the first pulse. See Review/Alarm-*.json for emulator timestamps in ms from reset. Physical hardware, real Windows audio, Wokwi runtime and audible output remain untested.


