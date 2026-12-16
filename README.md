<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="readme/banner-dark.svg">
  <img src="readme/banner-light.svg" width="860" alt="Robotic Arm: a homemade controller that turns two servos and a stepper motor over WiFi. No laptop in between.">
</picture>

### [Open the website →](https://yenfu-rustychen.github.io/robotic-arm/)

**Made by Mike and Marc**, the two people behind everything here.

[The 3D arm](https://yenfu-rustychen.github.io/robotic-arm/tryit.html) · [The parts](https://yenfu-rustychen.github.io/robotic-arm/components.html) · [How it was built](https://yenfu-rustychen.github.io/robotic-arm/process.html) · [Results and the video](https://yenfu-rustychen.github.io/robotic-arm/conclusion.html)

<br>

<img src="readme/arm.gif" width="720" alt="The real arm reaches down to a stack of books, closes its claw on a Jolly Rancher, lifts it and turns">

<sub>The real arm picking up a Jolly Rancher. Phone video, cut out and set on a dark backdrop.</sub>

</div>

<br>

## Two parts. Nothing between them but WiFi.

The controller stays in your hands. The arm stays on the table. Every move you make crosses the room as one short message.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="readme/chain-dark.svg">
  <img src="readme/chain-light.svg" width="860" alt="How a move travels: controls, then the Arduino Leonardo, then the sender D1 mini, over WiFi to the servo board D1 mini, then servo 1, servo 2 and the stepper">
</picture>

1. **The Leonardo** reads the button, the knobs and the joystick, and writes one line of text per update, such as `knobs 142 512 0 654`.
2. **The sender**, a D1 mini, reads that line and sends `angles 25 90 0` over WiFi.
3. **The servo board**, another D1 mini, moves servo 1 (the claw) and servo 2 (the arm), and steps the motor that turns the base.

| Control | What it does |
| --- | --- |
| 🕹️ Joystick | Turns the base (the stepper), faster the further it is pushed |
| 🎛️ Knob 1 | Lifts and lowers the arm (servo 2) |
| 🟡 Button | Closes the claw while held (servo 1), opens it when let go |
| 🎛️ Knob 2 | Nothing on the arm; it is for testing |

<table>
  <tr>
    <td width="50%" align="center"><img src="readme/controller.gif" width="100%" alt="A hand presses the yellow button on the controller breadboard, next to the two knobs"><br><sub>The controller: a Leonardo, a button, two knobs and a joystick on a breadboard.</sub></td>
    <td width="50%" align="center"><img src="readme/build/2026-12-06-arm-done.jpg" width="100%" alt="The finished cardboard arm"><br><sub>The arm: cardboard, tape, two servos and a stepper.</sub></td>
  </tr>
</table>

<br>

## Try it in 3D

<a href="https://yenfu-rustychen.github.io/robotic-arm/tryit.html"><img src="readme/arm3d.gif" width="100%" alt="The 3D arm on the website: the claw closes, the arm lifts and lowers, the base turns, and the wires light up as each message travels"></a>

The arm, its boards and every wire between them, pin to pin, in your browser. Hold the button, turn knob 1 or push the joystick: the wires the message takes light up in order, and the motors move at the same speeds and stop at the same limits as the real ones. Point at a wire to read what it does. It is plain JavaScript drawing on one canvas, with no 3D library.

**[Open the simulation →](https://yenfu-rustychen.github.io/robotic-arm/tryit.html)** The page also has the whole chain drawn flat, and small simulations of a servo pulse, the stepper's four coils, the voltage divider, knob smoothing and the sender's blue LED.

<br>

## The parts, about $80

<table>
  <tr>
    <td align="center" width="25%"><img src="readme/parts/2026-12-06-leonardo.jpg" width="100%" alt="Arduino Leonardo"><br><b>Arduino Leonardo</b><br><sub>about $25 · the controller</sub></td>
    <td align="center" width="25%"><img src="readme/parts/2026-12-06-d1-mini.jpg" width="100%" alt="Wemos D1 mini"><br><b>Wemos D1 mini ×2</b><br><sub>about $5 each · WiFi boards</sub></td>
    <td align="center" width="25%"><img src="readme/parts/2026-11-08-sg90-servo.jpg" width="100%" alt="SG90 micro servo"><br><b>SG90 micro servo ×2</b><br><sub>about $3 each · claw and arm</sub></td>
    <td align="center" width="25%"><img src="readme/parts/2026-12-06-stepper-and-driver.jpg" width="100%" alt="28BYJ-48 stepper with ULN2003 driver"><br><b>28BYJ-48 + ULN2003</b><br><sub>about $4 the pair · the base</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="readme/parts/2026-12-06-potentiometer.jpg" width="100%" alt="Potentiometer"><br><b>Knob ×2</b><br><sub>about $1 each · 0 to 1023</sub></td>
    <td align="center"><img src="readme/parts/2026-12-06-joystick.jpg" width="100%" alt="Joystick module"><br><b>Joystick module</b><br><sub>about $3 · two springy knobs</sub></td>
    <td align="center"><img src="readme/parts/2026-12-06-push-button.jpg" width="100%" alt="Push button"><br><b>Push button</b><br><sub>under $1 · the claw</sub></td>
    <td align="center"><img src="readme/parts/2026-12-06-led.jpg" width="100%" alt="LED"><br><b>LEDs + 220 Ω ×4</b><br><sub>about $1 · one per control</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="readme/parts/2026-12-06-resistor.jpg" width="100%" alt="Resistor"><br><b>Resistors ×3</b><br><sub>under $1 · 5 V to 3.3 V</sub></td>
    <td align="center"><img src="readme/parts/commons-capacitors.jpg" width="100%" alt="Capacitors"><br><b>Capacitor, 470–1000 µF</b><br><sub>about $1 · covers current spikes</sub></td>
    <td align="center"><img src="readme/parts/2026-12-06-breadvolt-jumpers.jpg" width="100%" alt="SunFounder BreadVolt power supply"><br><b>BreadVolt supply</b><br><sub>$10 · powers the stepper</sub></td>
    <td align="center"><img src="readme/parts/2026-12-06-breadboard.jpg" width="100%" alt="Breadboard"><br><b>Breadboard, wires, cables</b><br><sub>about $15 · and a phone charger</sub></td>
  </tr>
</table>

<sub>Capacitor photo: Elcap, Wikimedia Commons, CC0. All other photos are ours.</sub>

<br>

## How it was built

<div align="center">
<img src="readme/build.gif" width="100%" alt="The build in a few seconds: the parts on the carpet, the first wires, cutting the cardboard, the code on the laptop, and the finished arm">
</div>

| When | What happened |
| --- | --- |
| 8 Nov | Two projects start: a Leonardo as a USB gamepad, and a D1 mini moving two servos over WiFi |
| 11 Nov | A script resets the Leonardo and uploads in one go |
| 15 Nov | A test program checks a bare D1 mini: serial, flash, LED, WiFi |
| 18 Nov | The sender joins and carries the Leonardo's readings over WiFi. It works end to end |
| 21 Nov | The joystick drives a motor, and smoothing quiets the knobs |
| 26 Nov | The motor becomes a 28BYJ-48 stepper on a ULN2003 driver |
| 5 Dec | The button closes the claw and knob 1 lifts the arm |

<table>
  <tr>
    <td align="center" width="25%"><img src="readme/build/2026-11-07-parts-on-cardboard.jpg" width="100%" alt="The parts on a sheet of cardboard"><br><sub>The parts on cardboard</sub></td>
    <td align="center" width="25%"><img src="readme/build/2026-11-29-cutting-cardboard.jpg" width="100%" alt="Cutting the arm out of cardboard"><br><sub>Cutting the cardboard</sub></td>
    <td align="center" width="25%"><img src="readme/build/2026-11-29-first-tower.jpg" width="100%" alt="The first tower on the desk"><br><sub>The first tower</sub></td>
    <td align="center" width="25%"><img src="readme/build/2026-12-05-claw-goes-on.jpg" width="100%" alt="The claw going onto the arm"><br><sub>The claw goes on</sub></td>
  </tr>
</table>

Every wire, every setting and every fix is on the **[Build page](https://yenfu-rustychen.github.io/robotic-arm/process.html)**.

<br>

## Where it stands

It works end to end with no laptop. Lessons we learned along the way:

- **Two boards, two voltages.** The Leonardo speaks at 5 V and the D1 mini listens at 3.3 V, so three equal resistors bring the signal down to two thirds.
- **Power wires carry noise too.** The knobs wandered ±7° while the sender shared the Leonardo's 5 V, and only ±1° with its own cable.
- **A stepper is not a DC motor.** It wants its four coils switched on in order through a driver, and it skips steps if pushed past about 15 rpm.
- **Check the message, then trust it.** Each line ends with the sum of its numbers, so a garbled line is dropped.

<a href="https://yenfu-rustychen.github.io/robotic-arm/conclusion.html#video"><img src="video/servobot-summary.jpg" width="100%" alt="Watch the video: Mike presents the robotic arm and its controls, and Marc says what it cost to make"></a>

<p align="center"><b><a href="https://yenfu-rustychen.github.io/robotic-arm/conclusion.html#video">▶ Watch the video</a></b>: Mike presents the arm and its controls, and Marc says what it cost to make.</p>

<br>

## What is in this repository

This repository is the website. It is plain HTML, CSS and JavaScript, with no build step and no libraries.

| Path | What it is |
| --- | --- |
| `index.html`, `tryit.html`, `components.html`, `process.html`, `conclusion.html` | The five pages: Overview, Try it, Parts, Build, Results |
| `xray.js` | The 3D arm and its wiring, drawn on one canvas |
| `site.js`, `style.css` | Everything else that moves, and the look |
| `photos/`, `video/` | The photos and the phone videos |
| `serve.py` | A small local server that lets videos skip to any point |
| `tools/` | The scripts that cut the videos and drew this README's pictures |
| `NOTES.txt` | Working notes on how each part of the site was made |

**To run it on your computer:** run `python serve.py 8080` in this folder, then open <http://localhost:8080>. On Windows you can double-click `Start Robotic Arm site.cmd`.

<br>

<div align="center">
<b>Made by Mike and Marc.</b><br>
<sub>Text, diagrams and photos: <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. The code: MIT.</sub>
</div>
