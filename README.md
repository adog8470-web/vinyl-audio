# Vinyl Audio · Center Beat

An Arduino and Python audio visualizer. The V6 build separates the display from the controls. Earlier versions show the progression from individual LED tests to the two-board display.

![Center Beat screen layout](v6/CenterBeat/Screen.png)

## Preview without a board

Open the [browser demo](v6/CenterBeat/Demo.html) or read the [V6 setup guide](v6/CenterBeat/README.md). For a silent desktop demo on a configured Windows machine, run this in the same directory as [main.py](v6/CenterBeat/main.py):

~~~powershell
python main.py --demo
~~~

## Source map

- [Layout and board map](v6/Layout.png) · [UI review](v6/Review.md)
- [Controls sketch](v6/CenterBeat/R3_Controls/R3_Controls.ino) · [Display sketch](v6/CenterBeat/R4_Display/R4_Display.ino)
- [Earlier versions](v1/) and [board experiments](boards/) are independent alternatives. Do not combine different revisions.

The original Windows launchers expect a specific local Python installation. If it differs on your machine, use the Python entry point directly.
