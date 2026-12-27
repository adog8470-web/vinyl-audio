# VinylAudio V5 • R3 prototype with PC alarm
Open Guided.html. This revision supersedes the one-chip buzzer layout for this build. Keep the R4 running separately. Do not use the earlier wire numbers. No connections to a battery, kit power module, R3 power pins or USB during unpowered work.

The main terminal grid has 63 columns numbered from the left with the photo rotated 90 degrees counterclockwise.

First checkpoint: phase 1 only, six bridges. Use the middle gap by main grid position 32 between the printed 30 and 35. One short bridge on each stripe. The two long links use the last holes past 60, red to red and blue to blue. Never connect red to blue. The CSV rail numbers are internal identifiers only. Use the visual guide. Stop after phase 1 for a visual check.

The R3 remains physically disconnected. The last two stages preview the R3 leads. Confirm the actual button contact pairs, LED polarity and pot footprint before using those parts. The knob bodies face away from each other on opposite edges. A0 is volume on row a, columns 54, 56, 58. A2 is time on row j, columns 57, 59, 61 with outer connections reversed. Check for interference with power rails or jumper housings. Do not bend or force pins to match the drawing.

This build omits the buzzer, transistor, diode, 1 kΩ base resistor, 10 kΩ base pulldown and D12 wire. The timed visual alert is independent. On expiry the R3 sends ALARM over the USB serial link. The matching Windows bridge requests one system notification via MessageBeep. The PC must be connected with the matching bridge active and sound enabled. Muting Windows may silence it. D12 is unused. The browser simulator is silent.

Review/Parts.csv and Review/Jumpers.csv define this revision. 46 components, 81 jumpers including 18 R3 leads. Four 10 kΩ pulls, eight 2 kΩ LED paths. Assuming 5.25 V, 5% resistors, zero LED drop and -20% pot tolerance, the previous conservative external allowance drops to 22.11 mA LEDs + 2.22 mA keys + 2.63 mA pots + 5 mA logic allowance = 31.96 mA excluding the Uno. No hardware current measurements.
Checked 35 electrical nets and compiled the Uno R3 firmware. AVR8js ran 300 seconds of countdown, one serial alarm and 30 seconds of alert. 200 synthetic serial updates matched at the Windows bridge's 21 ms interval. A faster 12 ms stress run saw a stale frame. Use the matching bridge. No firmware upload, live alarm sound test or physical fit validation performed.

Five-hole knob revision. Before step 108 correct J64 at step 82 (i59 to i57) and J63 at step 83 (b56 to b58). Leave both rail ends and both grounds unchanged. A2 now maps to g59 and A0 to d56. USB stays disconnected.
