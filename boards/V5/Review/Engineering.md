# V5 electrical review • HOLD

The board is a USB-powered UNO R4 Minima. The R3 is a simulator surrogate only. The proposed 5 V domain is common to the logic, buttons, pots and alarm. No external supply module, VIN input, or second board is part of the circuit.

## Conditional bill of materials

|Quantity|Reference|Provisional specification|
|---:|---|---|
|1 + 2|UNO, A/B|Minima with existing USB data cable, two 830-point boards|
|2|U1–U2|74HC595 DIP-16, TI SN74HC595N used as reference only|
|2|C1–C2|100 nF ceramic VCC bypass, one per package|
|16 + 4|LED1–20|16 red, green link, yellow timer, blue mute, red alarm|
|20|R1–20|2 kΩ LED series, assumed ±5%, ≥1/8 W|
|10 + 4|S1–10, RP1–4|Normally open 4-leg tactiles and 10 kΩ column pulls|
|1|P1 / A0|Metal B5K, 5 kΩ nominal, presumed linear, volume with pickup|
|1|P2 / A2|Metal B5K, 5 kΩ nominal, timer in five-minute steps|
|1 each|Q1, RB, RD|PN2222 NPN, 1 kΩ base and 10 kΩ base-emitter pull-down|
|1 each|BZ1, D1|Active 5 V buzzer, provisional 20 mA peak limit, 1N4007 clamp|
|82|Jumper schedule|63 board links and 19 UNO leads including power, lengths unverified|

[REXQualis inventory](https://www.rexqualis.com/product/electronics-component-fun-kit-w-power-supply-module-male-to-female-jumper-wire-830-tie-points-breadboard-precision-potentiometer-resistor-for-arduino-raspberry-pi-stm32/) lists one precision pot, one 595, active and passive buzzers and 1N4007 per kit. Two matching metal B5Ks replace the blue trimmers. Board A has proposed shaft centers at columns 18 and 46, about 71.1 mm apart at 2.54 mm pitch. The footprint assumes three adjacent pins. Body clearance, terminal pitch and actual pin order remain unverified. At 5 V the B5K draws 1 mA and dissipates 5 mW. At 5.25 V and assumed -20% tolerance it dissipates 6.9 mW. The ADC reads a voltage ratio, so no firmware scaling change is needed. The listing does not guarantee the exact supplied electrical ratings.

## Pin and net schedule

|R4|Function|
|---|---|
|D0,D1|Reserved, no circuit loads|
|D2|U1 DS 14, U1 pin 9 to U2 DS 14. U2 pin 9 open|
|D3,D4|Both shift clocks 11 and latch clocks 12 respectively|
|D5–7|Rows 1–3, active low, unselected high impedance|
|D8–11|Columns 1–4 with external 10 kΩ to 5 V|
|D12|RB to Q1 base. RD to emitter ground. Collector SW to BZ1 negative and D1 anode. D1 band and BZ1 positive at 5 V|
|D13,A3,A4,A5|Link, countdown, mute, alarm, active high|
|A1|Unused|
|A0,A2|Pot wipers, outer terminals GND and 5 V, default 10-bit reads|
|5V,GND|Both boards, both rail pairs, both halves|

U1 outputs QA–QH (15,1–7) map to LEDs 1–8, U2 to 9–16. High byte shifts first, MSB first. Each output feeds anode then cathode through its own resistor to ground. Both packages have 16 and 10 high, 8 and 13 low. OE permanently low means undefined LEDs may briefly appear before the first zero latch. No boot blanking guarantee. D13 also has onboard LED circuitry. A4/A5 are unavailable for I²C.

Matrix rows are 1–4, 5–8, 9–10 with two empty positions. Only one LOW output at a time, with a 40 µs settling period. Other rows float. The first stable single key after 35 ms is accepted, then release must be stable before another. Ambiguous scans lock out until release. No simultaneous chords. A valid first key can precede a later overlapping press. Physical switch bounce and noise still need testing.

## Coordinate convention and review order

1. Board A holds the display and two knobs, B the buttons, indicators and alarm. Lowercase j through f are above the trench and e through a below. Columns increase left to right. AP/AG denote A upper positive/ground. A+ and A- are lower positive/ground. B uses the same syntax. Rail holes count actual sockets 1–50, omitting spaces. A possible center break is bridged at 25/26. Coordinates assume 63 columns. Drawn rail spacing is illustrative.
2. Parts.csv defines every terminal. DIP notches face left with pin 1 at lower left. LED A is anode, K cathode. Switch pairs 1a/1b and 2a/2b are assumed internally common vertically across the trench. Pot W is wiper. Q1 E/B/C are electrical labels, **not a verified flat-face direction**. D1 K is the band. C1/C2 as part names mean capacitors, as net names mean matrix columns.
3. Jumpers.csv defines endpoints. Red is supply, dark ground, purple latch, ochre clock, green rows, orange columns and blue signal. Crossings carry no connection. The schematic is pin-based and includes separate entries for each device. The board layers show component locations with selected groups of wires. Verify package dimensions, LED body clearances, lead reach, jumper lengths, rail geometry and switch pairing before release. The long inter-register run needs clock integrity review.

## Limits and budget

[Arduino pinout](https://docs.arduino.cc/resources/pinouts/ABX00080-full-pinout.pdf) and [datasheet](https://docs.arduino.cc/resources/datasheets/ABX00080-datasheet.pdf) specify 8 mA per GPIO and 60 mA overall. The latter is not a USB power allowance. [TI SN74HC595](https://www.ti.com/lit/ds/symlink/sn74hc595.pdf) specifies QA–QH drive at 6 mA at 4.5 V. ±35 mA per output and ±70 mA through supply or ground are absolute maxima, not operating targets.

Model range 4.5–5.25 V is an engineering assumption. The USB path may drop voltage. A red LED at assumed Vf 2.0 V gives (5−2)/2000 = 1.50 mA nominal, blue at 3.2 V gives 0.90 mA. With Vf conservatively zero, 5.25/1900 = 2.77 mA max per path, 14.6 mW resistor, 22.11 mA per 595 excluding internal switching. Brightness and actual forward drops remain unknown.

[onsemi P2N2222A](https://www.onsemi.com/pdf/datasheet/p2n2222a-d.pdf) tests saturation at 150 mA with 15 mA base drive. This is a reference for forced beta 10 only. PN2222 variants can have different ratings and lead orders. Assuming GPIO high ≥3.5 V, VBE ≤1.2 V and ±5% resistors, base drive ≥(3.5−1.2)/1050−1.2/9500 = 2.06 mA. Conditional collector ceiling 20 mA including inrush. RB path worst case 5.25/950 = 5.53 mA, 29.1 mW. The clamp is reverse biased during normal operation. Actual buzzer technology, operating voltage, stall/inrush current, clamp suitability, transistor saturation and GPIO high voltage under load are not verified. A passive transducer is not interchangeable with the R4 DC pulse design.

|External 5 V load|Conservative mA|
|---|---:|
|16 visualization LED paths|44.22|
|4 status LED paths|11.06|
|4 column pulls low|2.22|
|Two B5Ks at 4 kΩ each, assumed minimum|2.63|
|Base drive including pull-down|5.53|
|Buzzer provisional ceiling|20.00|
|595 logic and switching allowance, estimated|5.00|
|Total excluding Minima|90.66|

R4 static GPIO load subtotal 11.06 + 2.22 + 5.53 = 18.81 mA plus logic inputs and onboard effects. No selected row sinks over 2.22 mA in the modeled matrix. A provisional 100 mA board reserve yields 191 mA / about 1 W at 5.25 V. This is a planning estimate, not measured consumption or a verified USB allocation. Actual USB source capability, startup current, rail drop, switching peaks, LED limits, board draw and cable loss remain release gates.

**Release blocked.** Required evidence includes exact component markings, buzzer datasheet, potentiometer pin order and body clearance, R4-specific validation, power/transient review and a controlled validation plan. No physical assembly sequence is authorized by this document.

