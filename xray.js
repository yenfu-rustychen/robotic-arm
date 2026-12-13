// Robotic Arm · 2.1 The arm in 3D, on the Try it page. One scene of the real parts and every wire,
// drawn on a canvas with no library: boxes and cylinders in millimetres, a perspective camera you
// orbit, faces and wire segments painted far to near. The controls send the lines the boards send,
// the message runs along the real wires, and the servos and the stepper move at the speeds the servo
// board's code allows; point at any wire or part to read what it does, or switch to the flat drawing
// of the same wiring. Under reduced motion nothing moves by itself.
(function () {
  // DATA START
  var WIRES = {"btn-sig": {"n": "Button → pin 2", "t": "One leg of the button goes to pin 2. The code switches on the pull-up inside the chip, so the pin reads 1 while the button is up; pressing joins it to ground and it reads 0. That 0 moves servo 1 and lights the 4th LED."}, "btn-gnd": {"n": "Button → GND", "t": "The other leg sits on ground. A press connects pin 2 to this wire. No resistor is needed: the pull-up inside the chip limits the current."}, "k2-wiper": {"n": "Knob 2 middle leg → A3", "t": "The middle leg is the wiper. As the knob turns it slides along the resistor track inside and picks off a voltage between 0 and 5 V; A3 reads it as 0 to 1023. Knob 2 only goes to the PC, as the gamepad’s Rz axis."}, "k2-5v": {"n": "Knob 2 outer leg → 5 V", "t": "One end of the knob’s track sits at 5 V. Which outer leg gets 5 V only decides which way round the knob counts."}, "k2-gnd": {"n": "Knob 2 outer leg → GND", "t": "The other end of the track sits at ground, so the wiper always lands somewhere between 0 and 5 V."}, "js-gnd": {"n": "Joystick GND → GND", "t": "The far end of both of the stick’s tracks. Inside the stick are two knobs like the ones on the left, one for each direction."}, "js-5v": {"n": "Joystick +5V → 5 V", "t": "Feeds both tracks inside the stick."}, "js-x": {"n": "Joystick VRx → A0", "t": "Left and right: the wiper of the stick’s first knob. Past the deadzone (40 counts from centre) it spins the stepper one way or the other, faster the further you push."}, "js-y": {"n": "Joystick VRy → A1", "t": "Up and down, the stick’s second knob. The PC sees it as the gamepad’s Y axis; the arm does not use it."}, "js-sw": {"n": "Joystick SW · not wired", "t": "Pressing the stick down would close this switch. Nothing is connected to it."}, "k1-wiper": {"n": "Knob 1 middle leg → A2", "t": "The wiper of knob 1. Its reading is smoothed (2.6 below) and sent down the wire as an angle for servo 2, which lifts the arm."}, "k1-5v": {"n": "Knob 1 outer leg → 5 V", "t": "One end of knob 1’s track at 5 V."}, "k1-gnd": {"n": "Knob 1 outer leg → GND", "t": "The other end at ground. Knob readings wander about ±7° because the sender’s WiFi bursts share these same 5 V and ground wires: see 2.6."}, "led11-sig": {"n": "Pin 11 → 220 Ω → the 4th LED", "t": "Lit while the button is held. A pin puts out 5 V, but an LED only wants about 2 V and 20 mA, so the 220 Ω resistor drops the rest. Without it the LED, or the pin, burns out."}, "led11-gnd": {"n": "The 4th LED, short leg → GND", "t": "The short leg is the cathode: current leaves the LED here and returns to ground. An LED only conducts one way round, so the legs cannot be swapped."}, "led9-sig": {"n": "Pin 9 → 220 Ω → knob 2’s LED", "t": "Its brightness follows knob 2. Pin 9 can dim: it switches on and off hundreds of times a second (PWM) and the eye sees the average. The resistor is the same 220 Ω."}, "led9-gnd": {"n": "Knob 2’s LED, short leg → GND", "t": "The short leg is the cathode: current leaves the LED here and returns to ground. An LED only conducts one way round, so the legs cannot be swapped."}, "led10-sig": {"n": "Pin 10 → 220 Ω → the joystick’s LED", "t": "Off with the stick at centre, brighter the further it goes, in any direction. Pin 10 dims it the same way, through 220 Ω."}, "led10-gnd": {"n": "The joystick’s LED, short leg → GND", "t": "The short leg is the cathode: current leaves the LED here and returns to ground. An LED only conducts one way round, so the legs cannot be swapped."}, "led13-sig": {"n": "Pin 13 → 220 Ω → knob 1’s LED", "t": "Follows knob 1. The board’s own L LED sits on pin 13 too, so it brightens along with this one. 220 Ω again."}, "led13-gnd": {"n": "Knob 1’s LED, short leg → GND", "t": "The short leg is the cathode: current leaves the LED here and returns to ground. An LED only conducts one way round, so the legs cannot be swapped."}, "leo-5v": {"n": "Leonardo 5V → the 5 V rail", "t": "The charger’s 5 V passes straight through the board to this pin and on to the rail. Every red wire on this side starts here, the sender’s included."}, "leo-gnd": {"n": "Leonardo GND → the GND rail", "t": "The reference every other voltage is measured against. Everything on this side shares it, or the parts could not agree on what a 1 or a 0 is."}, "rail-5v": {"n": "The 5 V rail", "t": "A breadboard rail: one long strip the red wires plug into. Drawn here running down beside the controls and along the bottom."}, "rail-gnd": {"n": "The GND rail", "t": "The other strip. Every dark wire on this side ends here."}, "tx-r1": {"n": "Pin 1 (TX) → the first resistor", "t": "The serial wire. Pin 1 flips between 0 and 5 V 19 200 times a second, spelling out a line like “knobs 512 512 0 1024”. A D1 mini pin takes 3.3 V at most, so the 5 V goes through three equal resistors first."}, "div-d5": {"n": "Between the resistors → sender D5", "t": "With one resistor above this point and two below, the 5 V splits 1 : 2 and D5 sees 3.3 V: still clearly a 1, and safe. Change the resistors in 2.5 below."}, "div-down": {"n": "Down through the two lower resistors", "t": "The same current flows through all three resistors, so each drops a third of the 5 V. The point between the first and second is the one that goes to D5."}, "div-gnd": {"n": "Third resistor → GND", "t": "The bottom of the divider. It leaks a little current to ground the whole time, 1.7 mA with 1 kΩ resistors: the price of the split."}, "snd-5v": {"n": "5 V rail → sender 5V", "t": "The sender has no USB cable of its own. This wire carries the Leonardo’s 5 V across, so one charger runs both boards. Never plug in both USB cables at once."}, "snd-gnd": {"n": "GND rail → sender G", "t": "Without this the sender could not read the serial wire: a voltage is always between two points, and this wire gives both boards the same zero."}, "leo-usb": {"n": "Phone charger → Leonardo USB", "t": "5 V in, through the one cable on this side. It powers the Leonardo and, through the red wire to the sender, the sender too. For the Serial Monitor the sender takes the laptop cable instead, and the Leonardo’s comes out."}, "wifi": {"n": "WiFi · no wire", "t": "The only link between the two halves. The sender turns the knobs line into angles and sends them over the home WiFi as UDP packets to port 4210. Nothing electrical crosses: the two grounds never meet."}, "s1-sig": {"n": "D7 → servo 1, yellow lead", "t": "A pulse 50 times a second, 500 to 2400 µs long, tells servo 1 where to stand (2.3 below). Servo 1 closes the claw: 90° at rest, 25° while the button is held."}, "s2-sig": {"n": "D6 → servo 2, yellow lead", "t": "The same kind of pulse for servo 2, which lifts the arm. Its angle follows knob 1."}, "sv-5v": {"n": "Servo board 5V → both servos’ red leads", "t": "The servos run off the board’s USB 5 V. Two SG90s starting a move can pull over an amp for a moment, which is why the code limits their speed and a 1 A charger is best."}, "sv-gnd": {"n": "Both servos’ brown leads → the ground rail", "t": "The servos’ return path, shared with the board and the driver."}, "in1": {"n": "D1 → driver IN1", "t": "One of the four wires that switch the stepper’s coils. A pin cannot drive a coil (the motor would destroy the board); it only tells the ULN2003 which coil to switch on, and the driver does the heavy lifting. The four fire in turn: 2.4 below."}, "in2": {"n": "D2 → driver IN2", "t": "One of the four wires that switch the stepper’s coils. A pin cannot drive a coil (the motor would destroy the board); it only tells the ULN2003 which coil to switch on, and the driver does the heavy lifting. The four fire in turn: 2.4 below."}, "in3": {"n": "D5 → driver IN3", "t": "One of the four wires that switch the stepper’s coils. A pin cannot drive a coil (the motor would destroy the board); it only tells the ULN2003 which coil to switch on, and the driver does the heavy lifting. The four fire in turn: 2.4 below."}, "in4": {"n": "D0 → driver IN4", "t": "One of the four wires that switch the stepper’s coils. A pin cannot drive a coil (the motor would destroy the board); it only tells the ULN2003 which coil to switch on, and the driver does the heavy lifting. The four fire in turn: 2.4 below."}, "drv-gnd": {"n": "Driver − → the ground rail", "t": "The driver’s − joins the same ground as the servo board, so a 1 from a board pin means the same thing to the driver."}, "drv-5v": {"n": "Driver + → the BreadVolt’s 5 V rail", "t": "The motor pulls about 200 mA whenever it turns. It takes that from the BreadVolt, not from the servo board’s USB, which the servos already lean on. 5 V only: the driver takes up to 12 V, but this motor is a 5 V one."}, "vb-gnd": {"n": "Servo board G → the ground rail", "t": "The board’s ground joins the rail the BreadVolt’s − sits on. One ground for the board, the servos, the driver and the supply."}, "rail-gndr": {"n": "The ground rail (servo side)", "t": "The breadboard’s − strip. The servo board, both servos, the driver and the BreadVolt all meet here."}, "rail-5vr": {"n": "The BreadVolt’s 5 V rail", "t": "The breadboard supply’s + strip. Its jumper picks 5 V; on the middle pins the rail is off and the motor does nothing while the driver’s LEDs still light."}, "motor": {"n": "Driver → motor, the white plug", "t": "Five wires in one plug: the four coils and their common 5 V. It only fits one way round. If the driver’s LEDs light but the shaft stays still, this plug or the + and − wires are the first things to check."}, "vb-usb": {"n": "1 A charger → servo board USB", "t": "The servo side’s own cable. It powers the board and, through the red wire, the servos. A phone charger of 1 A or more gives the most headroom."}, "bv-in": {"n": "USB-C → BreadVolt", "t": "The BreadVolt runs the motor. It has its own battery inside and a USB-C socket that charges it and feeds the rails."}};
  var PARTS = {"btn": {"n": "The button", "t": "A tactile push button: four legs, two pairs joined inside. Pressing bridges the pairs. The two legs on its right are the ones wired."}, "k2": {"n": "Knob 2", "t": "A 10 kΩ potentiometer: a resistor track with a wiper that slides along it. Three legs: the two ends of the track and the wiper in the middle."}, "js": {"n": "The joystick", "t": "A thumb-stick module: two potentiometers set at right angles under the stick, and a push switch. Five pins along its edge."}, "k1": {"n": "Knob 1", "t": "The same kind of potentiometer as knob 2. This one steers servo 2."}, "led11": {"n": "The 4th LED", "t": "A 5 mm LED. The long leg (anode, on the right here) takes the current in through the resistor; the short leg lets it out to ground. The 220 Ω resistor sits on the wire from the pin."}, "led9": {"n": "Knob 2’s LED", "t": "A 5 mm LED. The long leg (anode, on the right here) takes the current in through the resistor; the short leg lets it out to ground. The 220 Ω resistor sits on the wire from the pin."}, "led10": {"n": "The joystick’s LED", "t": "A 5 mm LED. The long leg (anode, on the right here) takes the current in through the resistor; the short leg lets it out to ground. The 220 Ω resistor sits on the wire from the pin."}, "led13": {"n": "Knob 1’s LED", "t": "A 5 mm LED. The long leg (anode, on the right here) takes the current in through the resistor; the short leg lets it out to ground. The 220 Ω resistor sits on the wire from the pin."}, "leo": {"n": "Arduino Leonardo", "t": "The controller. It reads the button, the knobs and the stick, lights the four LEDs, reports to the PC as a USB gamepad and spells out the knobs line on pin 1. Its 32U4 chip has USB built in, which is why it can be a gamepad."}, "r1": {"n": "Resistor 1 of the divider", "t": "1 kΩ, brown black red. The one above the tap: it drops a third of the 5 V before the wire reaches D5."}, "r2": {"n": "Resistor 2 of the divider", "t": "1 kΩ. The first of the two below the tap."}, "r3": {"n": "Resistor 3 of the divider", "t": "1 kΩ. The second below the tap, down to ground. Any equal value from 220 Ω to 10 kΩ works: only the count above and below the tap sets the voltage."}, "snd": {"n": "Sender D1 mini", "t": "Reads the knobs line on D5, turns it into servo angles and a motor speed, and sends them over WiFi. Its USB socket stays empty in normal use: the 5V wire feeds it."}, "vb": {"n": "Servo board D1 mini", "t": "Listens on the WiFi for the angles, puts the pulses on D7 and D6 and steps the driver through D1, D2, D5 and D0. D3, D4 and D8 are avoided because the board checks them when it starts."}, "sv1": {"n": "Servo 1, the claw", "t": "An SG90 micro servo. Three leads: brown is ground, red is 5 V, yellow is the pulse. Its horn swings the moving jaw of the claw."}, "sv2": {"n": "Servo 2, the arm", "t": "The second SG90. Its horn carries the arm up and down."}, "drv": {"n": "ULN2003 driver", "t": "The small green board with four LEDs. Its chip is seven Darlington switches; four of them turn the motor’s coils on and off on the board’s say-so, and the LEDs show which. Drawn with its input header on the right."}, "mot": {"n": "28BYJ-48 stepper", "t": "A 5 V stepper with a gearbox: 4096 half-steps per turn of the shaft. It turns the base of the arm. Never wired straight to a board pin."}, "bv": {"n": "BreadVolt supply", "t": "A SunFounder breadboard power module clipped on the rails: 5 V at up to 1.5 A on one rail, with a battery inside and a USB-C socket. Its jumper must sit on the 5V pins; on the middle pins the rail is off."}, "chg1": {"n": "Phone charger", "t": "Any USB charger. It is the only power on the controller side."}, "chg2": {"n": "1 A charger", "t": "The servo side’s charger. 1 A or more, on a USB-A to C cable: a USB-C D1 mini clone gets no power from a C to C cable."}};
  var TRACES = {"btn": {"n": "Press the button", "t": "Pin 2 drops to 0, the chip spells out the new knobs line on pin 1, the divider brings it down to 3.3 V for D5, the sender turns it into angles and sends them over WiFi, and the servo board puts a shorter pulse on D7: servo 1 closes the claw. LED 11 lights on the way.", "s": ["btn-gnd", "btn-sig", "led11-sig", "led11-gnd", "tx-r1", "div-d5", "wifi", "s1-sig"]}, "knob": {"n": "Turn knob 1", "t": "The wiper’s voltage reaches A2, the chip smooths it and puts the new line on pin 1, the divider drops it to 3.3 V, D5 reads it, the sender sends the angle over WiFi, and D6 changes its pulse: servo 2 lifts the arm. LED 13 follows the knob.", "s": ["k1-5v", "k1-gnd", "k1-wiper", "led13-sig", "led13-gnd", "tx-r1", "div-d5", "wifi", "s2-sig"]}, "stick": {"n": "Push the joystick", "t": "VRx reaches A0, the line on pin 1 carries a speed, the sender sends it over WiFi, and the servo board fires D1, D2, D5 and D0 in turn; the driver switches the motor’s coils and the base turns. LED 10 brightens with the push.", "s": ["js-5v", "js-gnd", "js-x", "led10-sig", "led10-gnd", "tx-r1", "div-d5", "wifi", "in1", "in2", "in3", "in4", "motor"]}, "power": {"n": "Where the power goes", "t": "Three supplies. The phone charger feeds the Leonardo, and through the red wire the sender too. The 1 A charger feeds the servo board and both servos. The BreadVolt feeds only the motor’s driver, so the motor’s 200 mA never lands on the servo board’s USB.", "s": ["leo-usb", "leo-5v", "rail-5v", "k2-5v", "js-5v", "k1-5v", "snd-5v", "vb-usb", "sv-5v", "bv-in", "rail-5vr", "drv-5v"]}, "gnd": {"n": "One ground on each side", "t": "Every voltage is measured against ground, so everything on a side must share one: the controls, the LEDs, the divider and the sender on the left; the board, the servos, the driver and the BreadVolt on the right. The two grounds never meet, because only WiFi crosses.", "s": ["leo-gnd", "rail-gnd", "btn-gnd", "k2-gnd", "js-gnd", "k1-gnd", "led11-gnd", "led9-gnd", "led10-gnd", "led13-gnd", "div-gnd", "snd-gnd", "vb-gnd", "rail-gndr", "sv-gnd", "drv-gnd"]}};
  // DATA END
  var still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var MONO = "'IBM Plex Mono', 'Cascadia Mono', Consolas, monospace";
  // Two palettes for the 3D view: white in the light theme, the night backdrop in the dark one. Wires keep their
  // meaning (red 5 V, grey ground, amber signal, blue WiFi), a shade deeper on white so they still stand out.
  var PAL = {
    dark: { bg: ["#1a1e28", "#090a0e"], grid: "rgba(255,255,255,.055)", edgeOn: "#dfe8ff", edge: "rgba(0,0,0,.35)",
      xfOn: "rgba(124,159,240,.22)", xfDim: "rgba(176,190,214,.035)", xf: "rgba(176,190,214,.085)",
      xsOn: "rgba(222,234,255,.95)", xsDim: "rgba(200,212,232,.13)", xs: "rgba(200,212,232,.42)",
      tagHalo: "rgba(8,10,14,.9)", tagOn: "#fff", tag: "#d7dde8",
      col: { "5v": "#ff6f62", gnd: "#aeb8c8", sig: "#f5b942", wifi: "#6ea8ff", usb: "#8a93a3", nc: "#5c6472" } },
    light: { bg: ["#ffffff", "#eef1f6"], grid: "rgba(20,32,60,.08)", edgeOn: "#2457d6", edge: "rgba(0,0,0,.28)",
      xfOn: "rgba(36,87,214,.13)", xfDim: "rgba(60,76,110,.03)", xf: "rgba(60,76,110,.07)",
      xsOn: "rgba(36,87,214,.9)", xsDim: "rgba(60,76,110,.14)", xs: "rgba(60,76,110,.45)",
      tagHalo: "rgba(255,255,255,.95)", tagOn: "#0b1220", tag: "#3a4456",
      col: { "5v": "#e5483a", gnd: "#7f8a9c", sig: "#e09b0e", wifi: "#2f7cf0", usb: "#7b8494", nc: "#9aa2ae" } }
  };
  function pal() { return document.documentElement.getAttribute("data-theme") === "dark" ? PAL.dark : PAL.light; }
  var MW = ["#2b6cd6", "#e86aa6", "#f2c623", "#f08a24", "#d0382c"];
  var SHORT = { btn: "Button", k2: "Knob 2", k1: "Knob 1", js: "Joystick", leo: "Leonardo", snd: "Sender", vb: "Servo board", chg1: "Phone charger", chg2: "1 A charger",
                bv: "BreadVolt", drv: "ULN2003", mot: "Stepper", sv2: "Servo 2 · arm", sv1: "Servo 1 · claw" };

  // Which parts each wire joins, and what kind it is, from the flat drawing on the same page.
  var wireParts = {}, wireKind = {};
  Array.prototype.forEach.call(document.querySelectorAll("#xr-svg .xr-w"), function (g) {
    wireParts[g.getAttribute("data-wire")] = (g.getAttribute("data-parts") || "").split(" ").filter(Boolean);
    wireKind[g.getAttribute("data-wire")] = g.getAttribute("data-kind");
  });
  function seg(id, attr, fn) {  // a segmented control: one button pressed at a time
    var btns = Array.prototype.slice.call(document.querySelectorAll("#" + id + " button"));
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        btns.forEach(function (o) { o.setAttribute("aria-pressed", o === b ? "true" : "false"); });
        fn(b.getAttribute(attr));
      });
    });
  }
  function press(id, v, attr) {  // show which button of a segmented control is on
    Array.prototype.forEach.call(document.querySelectorAll("#" + id + " button"), function (b) { b.setAttribute("aria-pressed", b.getAttribute(attr) === v ? "true" : "false"); });
  }

  // ------------------------------------------------------------------ the scene, in millimetres
  // x to the right, y up, z toward you; the table is y = 0. Pins are points on top of a part's
  // header; a wire is a smooth curve through its pin, up, over any via points, and down into the
  // other pin, like a jumper wire. The two breadboards' rails are the strips at z 73 and 77.
  // Every face and every wire point belongs to a group, which says what moves it in 2.1:
  // 0 the table, 1 the column (the stepper turns it), 2 the arm (servo 2 lifts it), 3 the claw's
  // moving jaw (servo 1 swings it).
  function build() {
    var parts = {}, order = [], wires = [], scenery = [];
    function P(x, y, z) { return [x, y, z]; }
    function boxF(x0, x1, y0, y1, z0, z1) {
      var a = P(x0, y0, z0), b = P(x1, y0, z0), c = P(x1, y0, z1), d = P(x0, y0, z1), e = P(x0, y1, z0), f = P(x1, y1, z0), g = P(x1, y1, z1), h = P(x0, y1, z1);
      return [[e, f, g, h], [a, d, c, b], [d, h, g, c], [a, b, f, e], [a, e, h, d], [b, c, g, f]];
    }
    function cylF(cx, cz, y0, y1, r, n, rz) {  // a vertical cylinder; rz squashes it along z
      var top = [], bot = [], sides = [], i, a0, a1;
      rz = rz || r;
      for (i = 0; i < n; i++) {
        a0 = i / n * Math.PI * 2; a1 = (i + 1) / n * Math.PI * 2;
        top.push(P(cx + r * Math.cos(a0), y1, cz + rz * Math.sin(a0)));
        bot.push(P(cx + r * Math.cos(a0), y0, cz + rz * Math.sin(a0)));
        sides.push([P(cx + r * Math.cos(a0), y0, cz + rz * Math.sin(a0)), P(cx + r * Math.cos(a1), y0, cz + rz * Math.sin(a1)),
                    P(cx + r * Math.cos(a1), y1, cz + rz * Math.sin(a1)), P(cx + r * Math.cos(a0), y1, cz + rz * Math.sin(a0))]);
      }
      return sides.concat([top, bot.slice().reverse()]);
    }
    function cylX(x0, x1, cy, cz, r, n) {  // a cylinder lying along x: a resistor, a servo horn shaft
      var fs = [], i, a0, a1, c0, c1;
      for (i = 0; i < n; i++) {
        a0 = i / n * Math.PI * 2; a1 = (i + 1) / n * Math.PI * 2;
        fs.push([P(x0, cy + r * Math.cos(a0), cz + r * Math.sin(a0)), P(x1, cy + r * Math.cos(a0), cz + r * Math.sin(a0)),
                 P(x1, cy + r * Math.cos(a1), cz + r * Math.sin(a1)), P(x0, cy + r * Math.cos(a1), cz + r * Math.sin(a1))]);
      }
      c0 = []; c1 = [];
      for (i = 0; i < n; i++) { a0 = i / n * Math.PI * 2; c0.push(P(x0, cy + r * Math.cos(a0), cz + r * Math.sin(a0))); c1.push(P(x1, cy + r * Math.cos(a0), cz + r * Math.sin(a0))); }
      return fs.concat([c0, c1.reverse()]);
    }
    function cylZ(cx, cy, z0, z1, r, n) {  // a cylinder lying along z: a servo horn's hub, pointing out of the column
      var fs = [], i, a0, a1, c0 = [], c1 = [];
      for (i = 0; i < n; i++) {
        a0 = i / n * Math.PI * 2; a1 = (i + 1) / n * Math.PI * 2;
        fs.push([P(cx + r * Math.cos(a0), cy + r * Math.sin(a0), z0), P(cx + r * Math.cos(a1), cy + r * Math.sin(a1), z0),
                 P(cx + r * Math.cos(a1), cy + r * Math.sin(a1), z1), P(cx + r * Math.cos(a0), cy + r * Math.sin(a0), z1)]);
        c0.push(P(cx + r * Math.cos(a0), cy + r * Math.sin(a0), z0)); c1.push(P(cx + r * Math.cos(a0), cy + r * Math.sin(a0), z1));
      }
      return fs.concat([c0.reverse(), c1]);
    }
    function part(id, col, faces, g, tag) {
      var p = parts[id];
      if (!p) { p = parts[id] = { id: id, col: col, faces: [], lab: SHORT[id] || (PARTS[id] && PARTS[id].n) || "", top: null, g: g || 0 }; order.push(p); }
      p.faces = p.faces.concat(faces.map(function (f) { return { pts: f, col: col, g: g || 0, tag: tag || null }; }));
    }
    function scene(col, faces, g) { scenery.push({ faces: faces.map(function (f) { return { pts: f, col: col, g: g || 0, tag: null }; }) }); }
    function labelAt(id, x, y, z, small) { parts[id].top = P(x, y, z); parts[id].small = !!small; }

    // the controller breadboard and what sits on it
    scene("#d9dde4", boxF(-205, 45, 0, 9, 70, 125));
    part("btn", "#1c1c1c", boxF(-193, -187, 9, 12.5, 94, 100)); part("btn", "#f2c623", cylF(-190, 97, 12.5, 15.5, 1.9, 10));
    function pot(id, x, z) { part(id, "#c7472a", boxF(x - 5, x + 5, 9, 12, z + 2, z + 8)); part(id, "#c3c7cd", cylF(x, z, 9, 15, 7.5, 16)); part(id, "#e3e6ea", cylF(x, z, 15, 24, 3, 10)); labelAt(id, x, 26, z); }
    pot("k2", -165, 104); pot("k1", -95, 104);
    part("js", "#151515", boxF(-140, -114, 9, 11, 86, 118)); part("js", "#2a2a2a", cylF(-127, 102, 11, 17, 9, 16)); part("js", "#1a1a1a", cylF(-127, 102, 17, 27, 6.5, 12)); labelAt("js", -127, 29, 102);
    function led(id, x) {
      part(id, "#ff5a4a", cylF(x, 82, 9, 14, 2.5, 10), 0, "led:" + id); part(id, "#d9c49a", cylX(x + 4, x + 12, 10.4, 88, 1.3, 8)); labelAt(id, x + 4, 17, 85, true);
    }
    led("led11", -180); led("led9", -155); led("led10", -110); led("led13", -80);
    part("leo", "#1d4b8f", boxF(-150, -82, 0, 1.6, 10, 63));
    part("leo", "#161616", boxF(-140, -84, 1.6, 10, 11, 13.5)); part("leo", "#161616", boxF(-136, -120, 1.6, 10, 59.5, 62)); part("leo", "#161616", boxF(-112, -94, 1.6, 10, 59.5, 62));
    part("leo", "#141414", boxF(-121, -111, 1.6, 3.4, 31, 41)); part("leo", "#bfc4cb", boxF(-152, -142, 1.6, 6, 30, 38)); part("leo", "#111", boxF(-150, -141, 1.6, 10, 50, 59));
    labelAt("leo", -116, 14, 36);
    part("r1", "#d9c49a", cylX(-22, -14, 10.4, 92, 1.3, 8)); part("r2", "#d9c49a", cylX(-16, -8, 10.4, 100, 1.3, 8)); part("r3", "#d9c49a", cylX(-16, -8, 10.4, 112, 1.3, 8));
    labelAt("r1", -18, 15, 92, true); labelAt("r2", -12, 15, 100, true); labelAt("r3", -12, 15, 112, true);
    function d1(id, x, z) {
      part(id, "#2259a9", boxF(x, x + 34, 9, 10.6, z, z + 26));
      part(id, "#161616", boxF(x + 3, x + 31, 10.6, 17, z + 0.5, z + 3)); part(id, "#161616", boxF(x + 3, x + 31, 10.6, 17, z + 23, z + 25.5));
      part(id, "#c3c7cd", boxF(x + 6, x + 25, 10.6, 13.6, z + 5, z + 21)); part(id, "#bfc4cb", boxF(x - 3, x + 1, 10.6, 14, z + 9, z + 17));
      labelAt(id, x + 17, 20, z + 13);
    }
    d1("snd", -5, 85); d1("vb", 110, 85);
    part("chg1", "#f4f4f1", boxF(-250, -232, 0, 12, 0, 24)); labelAt("chg1", -241, 15, 12);
    part("chg2", "#f4f4f1", boxF(60, 78, 0, 12, 20, 44)); labelAt("chg2", 69, 15, 32);

    // the servo side: its breadboard, the BreadVolt, the driver, the motor under the column, the arm
    scene("#d9dde4", boxF(95, 260, 0, 9, 70, 125));
    part("bv", "#1a1a1a", boxF(205, 260, 9, 24, 68, 127)); part("bv", "#bfc4cb", boxF(228, 236, 14, 20, 66, 69)); labelAt("bv", 232, 27, 97);
    part("drv", "#1f7a46", boxF(150, 180, 0, 1.6, 10, 45)); part("drv", "#141414", boxF(158, 172, 1.6, 4, 20, 36));
    part("drv", "#161616", boxF(153, 179, 1.6, 10, 43, 45.5)); part("drv", "#f4f4f1", boxF(160, 170, 1.6, 7, 10, 14));
    [0, 1, 2, 3].forEach(function (i) { part("drv", "#7d5555", boxF(152 + i * 6, 155 + i * 6, 1.6, 3.6, 15, 18), 0, "coil:" + i); });
    labelAt("drv", 165, 13, 28);
    part("mot", "#c3c7cd", cylF(215, 0, 0, 19, 14, 20)); part("mot", "#d7dadf", boxF(196, 234, 0, 2, -3, 3)); part("mot", "#2a5bb8", boxF(197, 203, 2, 7, -12, -4)); labelAt("mot", 215, 0, 22);
    scene("#c9a66b", boxF(201, 229, 19, 160, -14, 14), 1);                            // the cardboard column, on the motor's shaft
    // servo 2 is taped to the column's front face near the top with its shaft pointing out, as in the
    // photos; the taped cardboard arm hangs on its horn and tilts with it, degree for degree
    part("sv2", "#2f66c9", boxF(209, 221, 135, 158, 14, 37), 1); part("sv2", "#2a5bb8", boxF(204, 226, 144, 149, 14, 17), 1);
    part("sv2", "#e3e6ea", cylZ(215, 152, 37, 41, 4.5, 10), 1); labelAt("sv2", 215, 162, 25);
    scene("#2a2a2e", boxF(122, 222, 143, 161, 41, 45), 2);                               // the arm: cardboard wrapped in black tape
    part("sv1", "#2f66c9", boxF(118, 141, 119, 142, 38, 50), 2); part("sv1", "#2a5bb8", boxF(114, 145, 134, 139, 41, 44), 2);
    scene("#c3c7cd", boxF(124, 128, 99, 119, 39, 49), 2); scene("#c3c7cd", boxF(138, 142, 99, 119, 39, 49), 3);   // the metal claw's jaws: one fixed, one on servo 1's horn
    labelAt("sv1", 130, 146, 44);

    // the wires
    function curve(pts, per) {  // Catmull-Rom through the points, `per` steps a span
      var out = [], i, t, p0, p1, p2, p3, k;
      for (i = 0; i < pts.length - 1; i++) {
        p0 = pts[Math.max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[Math.min(i + 2, pts.length - 1)];
        for (k = 0; k < per; k++) {
          t = k / per;
          out.push([0, 1, 2].map(function (j) {
            return 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t * t * t);
          }));
        }
      }
      out.push(pts[pts.length - 1].slice());
      return out;
    }
    function hop(a, b, h, via) {  // a jumper: up out of pin a, over the via points, down into pin b
      var top = Math.max(a[1], b[1]) + h;
      return curve([a, [a[0], top, a[2]]].concat(via || []).concat([[b[0], top, b[2]], b]), 6);
    }
    function wire(id, kind, lines) { wires.push({ id: id, kind: kind, lines: lines }); }
    var LEO = { "2": P(-90, 10, 12.3), "9": P(-112, 10, 12.3), "10": P(-116, 10, 12.3), "11": P(-120, 10, 12.3), "13": P(-128, 10, 12.3), tx: P(-86, 10, 12.3),
                a0: P(-108, 10, 60.7), a1: P(-104, 10, 60.7), a2: P(-100, 10, 60.7), a3: P(-96, 10, 60.7), v5: P(-128, 10, 60.7), g: P(-124, 10, 60.7) };
    var R5 = function (x) { return P(x, 9.4, 73); }, RG = function (x) { return P(x, 9.4, 77); };
    wire("btn-sig", "sig", [hop(P(-186.5, 12.5, 94.5), LEO["2"], 22)]);
    wire("btn-gnd", "gnd", [hop(P(-186.5, 12.5, 99.5), RG(-183), 10)]);
    wire("k2-wiper", "sig", [hop(P(-165, 12, 112), LEO.a3, 26)]);
    wire("k2-5v", "5v", [hop(P(-168, 12, 112), R5(-172), 12)]);
    wire("k2-gnd", "gnd", [hop(P(-162, 12, 112), RG(-160), 9)]);
    wire("js-gnd", "gnd", [hop(P(-115.5, 11, 90), RG(-121), 8)]);
    wire("js-5v", "5v", [hop(P(-115.5, 11, 93), R5(-117), 11)]);
    wire("js-x", "sig", [hop(P(-115.5, 11, 96), LEO.a0, 24)]);
    wire("js-y", "sig", [hop(P(-115.5, 11, 99), LEO.a1, 20)]);
    wire("k1-wiper", "sig", [hop(P(-95, 12, 112), LEO.a2, 30)]);
    wire("k1-5v", "5v", [hop(P(-98, 12, 112), R5(-100), 12)]);
    wire("k1-gnd", "gnd", [hop(P(-92, 12, 112), RG(-90), 9)]);
    function ledWires(id, x, pin, h) {
      wire(id + "-sig", "sig", [hop(pin, P(x + 12, 10.4, 88), h), hop(P(x + 4, 10.4, 88), P(x + 1.5, 9.5, 84), 3)]);
      wire(id + "-gnd", "gnd", [hop(P(x - 1.5, 9.5, 84), RG(x - 1.5), 5)]);
    }
    ledWires("led11", -180, LEO["11"], 26); ledWires("led9", -155, LEO["9"], 23); ledWires("led10", -110, LEO["10"], 20); ledWires("led13", -80, LEO["13"], 17);
    wire("leo-5v", "5v", [hop(LEO.v5, R5(-128), 10)]);
    wire("leo-gnd", "gnd", [hop(LEO.g, RG(-124), 7)]);
    wire("rail-5v", "5v", [[R5(-200), R5(40)]]);
    wire("rail-gnd", "gnd", [[RG(-200), RG(40)]]);
    wire("tx-r1", "sig", [hop(LEO.tx, P(-22, 10.4, 92), 30)]);
    wire("div-d5", "sig", [hop(P(-14, 10.4, 92), P(10, 17, 86.7), 12)]);
    wire("div-down", "sig", [hop(P(-12, 10.4, 93), P(-16, 10.4, 100), 3), hop(P(-8, 10.4, 100), P(-16, 10.4, 112), 4)]);
    wire("div-gnd", "gnd", [hop(P(-8, 10.4, 112), RG(-24), 16)]);
    wire("snd-5v", "5v", [hop(R5(24), P(24, 17, 109.3), 24)]);
    wire("snd-gnd", "gnd", [hop(RG(20), P(20, 17, 109.3), 20)]);
    wire("leo-usb", "usb", [curve([P(-152, 4, 34), P(-190, 10, 30), P(-232, 6, 12)], 8)]);
    // the WiFi has no wire: draw() spreads rings from the two boards instead (see "WiFi: no wire")
    var VB = { d7: P(118, 17, 86.7), d6: P(122, 17, 86.7), d1: P(126, 17, 86.7), d2: P(130, 17, 86.7), d5: P(134, 17, 86.7), d0: P(138, 17, 86.7), v5: P(138, 17, 109.3), g: P(134, 17, 109.3) };
    // the servo leads climb the column's right face in a bundle, then run along the arm to the claw;
    // each point of them moves with whatever it lies on, so they bend when the arm moves
    function groupAt(q) {
      if (q[1] >= 128 && q[0] <= 226 && q[2] >= 39) return 2;
      if (q[1] >= 19 && Math.abs(q[0] - 215) <= 22 && Math.abs(q[2]) <= 46) return 1;
      return 0;
    }
    function tagged(pts) { pts.forEach(function (q) { q.g = groupAt(q); }); return pts; }
    function climb(start, dx, dz, h, end2, end1) {
      var lines = [], base = [start, P(start[0], start[1] + h, start[2]), P(150 + dx, 36 + h / 2, 62 + dz), P(232 + dx, 28, 10 + dz), P(232 + dx, 120, 10 + dz)];
      if (end2) lines.push(tagged(curve(base.concat([P(230 + dx, 132, 18 + dz), end2]), 6)));
      if (end1) lines.push(tagged(curve(base.concat([P(232 + dx, 150, 24 + dz), P(224, 164, 44 + dz / 2), P(180, 164, 47 + dz / 2), end1]), 6)));
      return lines;
    }
    wire("s1-sig", "sig", climb(VB.d7, 0, 0, 20, null, P(141, 142, 46)));
    wire("s2-sig", "sig", climb(VB.d6, 1.6, 1.6, 17, P(221, 137, 22), null));
    wire("sv-5v", "5v", climb(VB.v5, 3.2, 3.2, 26, P(221, 139, 24), P(141, 140, 47.5)));
    wire("sv-gnd", "gnd", climb(RG(150), 4.8, 4.8, 14, P(221, 141, 26), P(141, 138, 49)));
    var DRV = function (x) { return P(x, 10, 44.3); };
    wire("in1", "sig", [hop(VB.d1, DRV(155), 30)]);
    wire("in2", "sig", [hop(VB.d2, DRV(159), 25)]);
    wire("in3", "sig", [hop(VB.d5, DRV(163), 20)]);
    wire("in4", "sig", [hop(VB.d0, DRV(167), 15)]);
    wire("drv-gnd", "gnd", [hop(DRV(173), RG(173), 20)]);
    wire("drv-5v", "5v", [hop(DRV(177), R5(177), 25)]);
    wire("vb-gnd", "gnd", [hop(VB.g, RG(134), 22)]);
    wire("rail-gndr", "gnd", [[RG(100), RG(205)]]);
    wire("rail-5vr", "5v", [[R5(100), R5(205)]]);
    wire("motor", "mw", MW.map(function (c, i) { return curve([P(200, 4.5, -11 + i * 1.5), P(184, 9, -2 + i * 1.2), P(170 + (i - 2) * 1.2, 7, 9)], 8); }));
    wire("vb-usb", "usb", [curve([P(107, 12, 98), P(92, 16, 72), P(78, 6, 32)], 8)]);
    wire("bv-in", "usb", [curve([P(232, 18, 66), P(232, 14, 50), P(232, 4, 30)], 6)]);
    wires.forEach(function (w) { if (!wireKind[w.id]) wireKind[w.id] = w.kind; });
    return { parts: parts, order: order, wires: wires, scenery: scenery };
  }
  var SCENE = build();
  var CORE = { leo: 1, js: 1, snd: 1, vb: 1, sv1: 1, sv2: 1 };   // the names a phone-sized view keeps

  // ------------------------------------------------------------------ a view of the scene on a canvas
  // hk (hooks) is what the section tells the view: lit(now) -> {w, p, any} says which wires and parts
  // are in hand and whether the rest should fade; shown(id) whether a wire is drawn at all; look()
  // "xray" or "solid"; pose() how far the column, the arm and the jaw have moved; faceCol(tag) a
  // colour and a level for a lit LED or coil; flowPhase(id, now) a running dash on a wire; step(now, dt)
  // moves the section's own things and says whether anything still moves; tip() the name under the
  // pointer; onHover(h) and onClick(h) the thing under the pointer (or null); hidden() while another
  // view covers it; home the first camera.
  function makeView(canvas, hk) {
    var ctx = canvas.getContext("2d"), W = 0, H = 0, dpr = 1, f = 1;
    var HOME = hk.home, cam = { yaw: HOME.yaw, pitch: HOME.pitch, dist: HOME.dist, tx: HOME.tx, ty: HOME.ty, tz: HOME.tz };
    var dirty = true, spinning = !still, raf = 0, lastT = 0, over = false, dragging = false, moved = false, px = 0, py = 0, lx = 0, ly = 0, leftAt = 0, fly = null;
    var pickW = [], pickP = [], hover = null;
    function resize() {
      var w = canvas.clientWidth, h = canvas.clientHeight;
      if (!w || !h) return;
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) { canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr); }
      W = w; H = h; f = Math.min(W / (W < 560 ? 1.6 : 1.78), H) * 1.25; dirty = true;   // a phone's square view draws the scene a little bigger
    }
    function proj() {
      var cp = Math.cos(cam.pitch), sp = Math.sin(cam.pitch), cy = Math.cos(cam.yaw), sy = Math.sin(cam.yaw);
      var ex = cam.tx + cam.dist * cp * sy, ey = cam.ty + cam.dist * sp, ez = cam.tz + cam.dist * cp * cy;
      var fx = cam.tx - ex, fy = cam.ty - ey, fz = cam.tz - ez, fl = Math.hypot(fx, fy, fz); fx /= fl; fy /= fl; fz /= fl;
      var rx = -fz, ry = 0, rz = fx, rl = Math.hypot(rx, rz); rx /= rl; rz /= rl;            // right = forward × up
      var ux = ry * fz - rz * fy, uy = rz * fx - rx * fz, uz = rx * fy - ry * fx;              // up = right × forward
      return function (p) {
        var dx = p[0] - ex, dy = p[1] - ey, dz = p[2] - ez;
        var zc = dx * fx + dy * fy + dz * fz;
        if (zc < 20) zc = 20;
        return [W / 2 + f * (dx * rx + dy * ry + dz * rz) / zc, H / 2 - f * (dx * ux + dy * uy + dz * uz) / zc, zc];
      };
    }
    function poseFn() {  // where every point is right now: moved with its group, or at rest
      var po = hk.pose ? hk.pose() : null;
      if (!po || (!po.col && !po.arm && !po.jaw)) return function (p) { return p; };
      var cc = Math.cos(po.col), sc = Math.sin(po.col), ca = Math.cos(po.arm), sa = Math.sin(po.arm), cj = Math.cos(po.jaw), sj = Math.sin(po.jaw);
      return function (p, g) {
        if (!g) return p;
        var x = p[0], y = p[1], z = p[2], dx, dy, dz;
        if (g === 3) { dx = x - 140; dy = y - 119; x = 140 + dx * cj + dy * sj; y = 119 - dx * sj + dy * cj; }   // the jaw swings on servo 1's horn
        if (g >= 2) { dx = x - 215; dy = y - 152; x = 215 + dx * ca - dy * sa; y = 152 + dx * sa + dy * ca; }    // the arm tilts on servo 2's horn
        dx = x - 215; dz = z; x = 215 + dx * cc - dz * sc; z = dz * cc + dx * sc;                               // the column turns on the motor's shaft
        return [x, y, z];
      };
    }
    function bounds(id) {  // the box round a part as it stands now, and the sphere that holds it
      var p = SCENE.parts[id]; if (!p) return null;
      var xf = poseFn(), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
      p.faces.forEach(function (fc) { fc.pts.forEach(function (q) { var t = xf(q, fc.g); for (var i = 0; i < 3; i++) { if (t[i] < lo[i]) lo[i] = t[i]; if (t[i] > hi[i]) hi[i] = t[i]; } }); });
      return { c: [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2], r: Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) / 2 };
    }
    function flyTo(to, dur) {  // glide the camera to `to`: any of yaw, pitch, dist, tx, ty, tz
      var same = Object.keys(to).every(function (k) { return Math.abs(cam[k] - to[k]) < 1e-6; });
      if (same) return;
      fly = { from: { yaw: cam.yaw, pitch: cam.pitch, dist: cam.dist, tx: cam.tx, ty: cam.ty, tz: cam.tz }, to: to, t0: performance.now(), dur: dur || 750 };
      poke();
    }
    function zoomTo(id) {  // look at the part from the same direction, close enough that it fills the view
      var b = bounds(id); if (!b) return;
      flyTo({ dist: Math.max(60, Math.min(1100, b.r * 3.8)), tx: b.c[0], ty: b.c[1], tz: b.c[2] });
    }
    function flyBack() { flyTo({ dist: HOME.dist, tx: HOME.tx, ty: HOME.ty, tz: HOME.tz }); }  // back out, keep the turn
    function flyHome() {  // the first view, by the shortest turn
      var yaw = HOME.yaw + Math.round((cam.yaw - HOME.yaw) / (2 * Math.PI)) * 2 * Math.PI;
      flyTo({ yaw: yaw, pitch: HOME.pitch, dist: HOME.dist, tx: HOME.tx, ty: HOME.ty, tz: HOME.tz });
    }
    function hex(c, a) { var n = parseInt(c.slice(1), 16); return "rgba(" + (n >> 16) + "," + ((n >> 8) & 255) + "," + (n & 255) + "," + a + ")"; }
    function shade(c, k) { var n = parseInt(c.slice(1), 16); var r = (n >> 16) * k, g = ((n >> 8) & 255) * k, b = (n & 255) * k; return "rgb(" + Math.min(255, r | 0) + "," + Math.min(255, g | 0) + "," + Math.min(255, b | 0) + ")"; }
    function mix(c1, c2, k) {  // c1 toward c2 by k, as a hex colour
      var a = parseInt(c1.slice(1), 16), b = parseInt(c2.slice(1), 16), ch = function (s) { var v = Math.round(((a >> s) & 255) * (1 - k) + ((b >> s) & 255) * k); return (v < 16 ? "0" : "") + v.toString(16); };
      return "#" + ch(16) + ch(8) + ch(0);
    }
    function draw(now) {
      var pr = proj(), xf = poseFn(), L = hk.lit(now), solid = hk.look() === "solid", items = [], i, j, P = pal(), COL = P.col;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var g = ctx.createRadialGradient(W * 0.5, H * 0.42, 10, W * 0.5, H * 0.5, Math.max(W, H) * 0.75);
      g.addColorStop(0, P.bg[0]); g.addColorStop(1, P.bg[1]);
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
      // the table: a faint grid, so the eye knows which way is down
      ctx.strokeStyle = P.grid; ctx.lineWidth = 1; ctx.beginPath();
      for (i = -280; i <= 320; i += 40) { var a = pr([i, 0, -100]), b = pr([i, 0, 160]); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); }
      for (i = -100; i <= 160; i += 40) { var c = pr([-280, 0, i]), d = pr([320, 0, i]); ctx.moveTo(c[0], c[1]); ctx.lineTo(d[0], d[1]); }
      ctx.stroke();
      // every face and every wire segment, sorted far to near
      function addFaces(faces, on, dim) {
        var bb = { x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9, z: 0, n: 0 };
        faces.forEach(function (fc) {
          var tp = fc.pts.map(function (pt) { return xf(pt, fc.g); }), q = tp.map(pr), z = 0;
          for (var m = 0; m < q.length; m++) {
            z += q[m][2];
            if (q[m][0] < bb.x0) bb.x0 = q[m][0]; if (q[m][0] > bb.x1) bb.x1 = q[m][0]; if (q[m][1] < bb.y0) bb.y0 = q[m][1]; if (q[m][1] > bb.y1) bb.y1 = q[m][1];
          }
          bb.z += z; bb.n += q.length;
          items.push({ z: z / q.length, q: q, tp: tp, fc: fc, on: on, dim: dim, face: true });
        });
        bb.z /= bb.n || 1;
        return bb;
      }
      pickP = [];
      SCENE.order.forEach(function (p) {
        var on = !!L.p[p.id], bb = addFaces(p.faces, on, L.any && !on);
        pickP.push({ id: p.id, x0: bb.x0, x1: bb.x1, y0: bb.y0, y1: bb.y1, z: bb.z });
      });
      SCENE.scenery.forEach(function (s) { addFaces(s.faces, false, L.any); });
      pickW = [];
      SCENE.wires.forEach(function (w) {
        var on = !!L.w[w.id], vis = hk.shown(w.id), dim = !vis || (L.any && !on);
        var segs = [], run = 0;
        w.lines.forEach(function (ln, li) {
          var q = ln.map(function (pt) { return pr(xf(pt, pt.g || 0)); }), m;
          run = 0;
          for (m = 0; m < q.length - 1; m++) {
            var len = Math.hypot(q[m + 1][0] - q[m][0], q[m + 1][1] - q[m][1]);
            items.push({ z: (q[m][2] + q[m + 1][2]) / 2, a: q[m], b: q[m + 1], w: w, li: li, on: on, dim: dim, run: run, face: false });
            segs.push([q[m][0], q[m][1], q[m + 1][0], q[m + 1][1], (q[m][2] + q[m + 1][2]) / 2]);
            run += len;
          }
        });
        if (vis) pickW.push({ id: w.id, segs: segs });
      });
      items.sort(function (a, b) { return b.z - a.z; });
      for (i = 0; i < items.length; i++) {
        var it = items[i];
        if (it.face) {
          var fc = it.fc, oc = fc.tag && hk.faceCol ? hk.faceCol(fc.tag) : null;
          ctx.beginPath(); ctx.moveTo(it.q[0][0], it.q[0][1]);
          for (j = 1; j < it.q.length; j++) ctx.lineTo(it.q[j][0], it.q[j][1]);
          ctx.closePath();
          if (solid) {
            // flat shading from a lamp above and in front
            var u = it.tp, ax = u[1][0] - u[0][0], ay = u[1][1] - u[0][1], az = u[1][2] - u[0][2], bx = u[2][0] - u[0][0], by = u[2][1] - u[0][1], bz = u[2][2] - u[0][2];
            var nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx, nl = Math.hypot(nx, ny, nz) || 1;
            var lam = Math.max(0, (nx * 0.3 + ny * 0.85 + nz * 0.45) / nl);
            ctx.fillStyle = oc ? shade(mix(fc.col, oc.col, oc.k), 0.75 + 0.5 * lam) : shade(fc.col, 0.55 + 0.6 * lam);
            ctx.globalAlpha = it.dim ? 0.35 : 1;
            ctx.fill(); ctx.strokeStyle = it.on ? P.edgeOn : P.edge; ctx.lineWidth = it.on ? 1.4 : 0.7; ctx.stroke(); ctx.globalAlpha = 1;
          } else {
            ctx.fillStyle = oc ? hex(oc.col, 0.06 + 0.6 * oc.k) : it.on ? P.xfOn : it.dim ? P.xfDim : P.xf;
            ctx.fill();
            ctx.strokeStyle = it.on ? P.xsOn : it.dim ? P.xsDim : P.xs;
            ctx.lineWidth = it.on ? 1.2 : 0.8; ctx.stroke();
          }
        } else {
          var wk = it.w.kind, colr = wk === "mw" ? MW[it.li] : COL[wk], sc = Math.min(1.25, cam.dist / it.z);  // nearer is wider, but never fat
          var lw = (wk === "mw" ? 1.6 : wk === "usb" || wk === "nc" ? 1.8 : 2.6) * sc * (it.on ? 1.6 : 1);
          var ph = it.on && hk.flowPhase ? hk.flowPhase(it.w.id, now) : null;
          ctx.lineCap = "round"; ctx.lineWidth = lw;
          ctx.strokeStyle = colr; ctx.globalAlpha = it.dim ? 0.13 : 1;
          if (wk === "usb" || wk === "nc") ctx.setLineDash([2 * sc, 5 * sc]); else if (wk === "wifi") ctx.setLineDash([7 * sc, 5 * sc]); else if (ph !== null) ctx.setLineDash([10 * sc, 8 * sc]); else ctx.setLineDash([]);
          ctx.lineDashOffset = ph !== null ? -(ph * sc) - it.run : 0;
          if (it.on) { ctx.save(); ctx.lineWidth = lw * 2.2; ctx.strokeStyle = hex(colr, 0.22); ctx.setLineDash([]); ctx.beginPath(); ctx.moveTo(it.a[0], it.a[1]); ctx.lineTo(it.b[0], it.b[1]); ctx.stroke(); ctx.restore(); }
          ctx.beginPath(); ctx.moveTo(it.a[0], it.a[1]); ctx.lineTo(it.b[0], it.b[1]); ctx.stroke();
          ctx.setLineDash([]); ctx.lineDashOffset = 0; ctx.globalAlpha = 1;
        }
      }
      // WiFi: no wire. The usual fan of three arcs stands over the sender's antenna and over the servo
      // board's, lighting up arc by arc, faster while a message is on its way. Drawn in screen space over
      // the scene, sized by depth so it shrinks with distance like everything else.
      (function () {
        var on = !!L.w.wifi, vis = hk.shown("wifi"), dim = !vis || (L.any && !on), t = still ? 3 : now / (on ? 420 : 900), base = dim ? 0.1 : on ? 1 : 0.9;
        [[11, 13.6, 98], [127, 13.6, 98]].forEach(function (c, ci) {
          var q = pr([c[0], c[1] + 5, c[2]]), k = f / q[2], segs = [], a, m;   // k: screen px per scene unit at this depth
          if (q[2] <= 20) return;
          ctx.lineCap = "round"; ctx.lineWidth = Math.max(1.2, 1.4 * k) * (on ? 1.5 : 1);
          ctx.fillStyle = hex(COL.wifi, base); ctx.beginPath(); ctx.arc(q[0], q[1], Math.max(1.4, 1.2 * k), 0, 2 * Math.PI); ctx.fill();
          for (a = 0; a < 3; a++) {
            var lit = still ? 1 : (Math.floor(t + ci * 1.5) % 4 > a ? 1 : 0.35), r = (6 + 6 * a) * k;
            ctx.strokeStyle = hex(COL.wifi, base * lit); ctx.beginPath(); ctx.arc(q[0], q[1], r, -Math.PI * 0.78, -Math.PI * 0.22); ctx.stroke();
            if (a === 2 && vis) for (m = 0; m < 8; m++) {
              var a0 = -Math.PI * 0.78 + Math.PI * 0.56 * m / 8, a1 = a0 + Math.PI * 0.07;
              segs.push([q[0] + r * Math.cos(a0), q[1] + r * Math.sin(a0), q[0] + r * Math.cos(a1), q[1] + r * Math.sin(a1), q[2]]);
            }
          }
          if (segs.length) pickW.push({ id: "wifi", segs: segs });
        });
      })();
      // names float above the parts; the small parts (LEDs, resistors) are named only while in hand,
      // and a name that would land on another is pushed up out of its way
      ctx.font = "500 10.5px " + MONO; ctx.textAlign = "center"; ctx.textBaseline = "bottom";
      var tags = [];
      SCENE.order.forEach(function (p) {
        if (!p.top || !p.lab || (p.small && !L.p[p.id])) return;
        if (W < 560 && !CORE[p.id] && !L.p[p.id]) return;   // a phone-sized view names only the main parts, the rest while in hand
        var s = pr(xf(p.top, p.g)), sc = Math.min(1.2, Math.max(0.72, cam.dist / s[2])) * (W < 560 ? 0.9 : 1);
        tags.push({ t: p.lab, x: s[0], y: s[1] - 2, sc: sc, w: (ctx.measureText(p.lab).width + 8) * sc, h: 15 * sc, on: !!L.p[p.id], dim: L.any && !L.p[p.id] });
      });
      tags.sort(function (a, b) { return b.y - a.y; });
      var placed = [];
      tags.forEach(function (t) {
        var guard = 0, hitB;
        do {
          hitB = null;
          for (var m = 0; m < placed.length; m++) {
            var o = placed[m];
            if (Math.abs(t.x - o.x) < (t.w + o.w) / 2 && t.y > o.y - o.h && t.y - t.h < o.y) { hitB = o; break; }
          }
          if (hitB) t.y = hitB.y - hitB.h - 1;
        } while (hitB && ++guard < 12);
        placed.push(t);
        ctx.save(); ctx.translate(t.x, t.y); ctx.scale(t.sc, t.sc);
        ctx.globalAlpha = t.on ? 1 : t.dim ? 0.2 : 0.7;
        ctx.lineWidth = 3; ctx.strokeStyle = P.tagHalo; ctx.lineJoin = "round"; ctx.strokeText(t.t, 0, 0);
        ctx.fillStyle = t.on ? P.tagOn : P.tag; ctx.fillText(t.t, 0, 0);
        ctx.restore();
      });
      // the thing under the pointer, named at the pointer
      var nm = over && hk.tip ? hk.tip() : null;
      if (nm) {
        ctx.font = "500 12px " + MONO; ctx.textAlign = "left"; ctx.textBaseline = "middle";
        var tw = ctx.measureText(nm).width + 16, tx = Math.min(px + 14, W - tw - 6), ty = Math.max(16, py - 18);
        ctx.fillStyle = "rgba(14,16,22,.92)"; ctx.beginPath(); ctx.roundRect ? ctx.roundRect(tx, ty - 12, tw, 24, 6) : ctx.rect(tx, ty - 12, tw, 24); ctx.fill();
        ctx.strokeStyle = "rgba(255,255,255,.18)"; ctx.lineWidth = 1; ctx.stroke();
        ctx.fillStyle = "#fff"; ctx.fillText(nm, tx + 8, ty + 1);
      }
    }
    // Find the wire or part under a point: the nearest wire within 9 px wins, else a part's box.
    function hit(x, y) {
      var best = null, bd = 9 * 9, i, j, s, dx, dy, t, qx, qy, d;
      for (i = 0; i < pickW.length; i++) {
        for (j = 0; j < pickW[i].segs.length; j++) {
          s = pickW[i].segs[j]; dx = s[2] - s[0]; dy = s[3] - s[1];
          t = (dx || dy) ? Math.max(0, Math.min(1, ((x - s[0]) * dx + (y - s[1]) * dy) / (dx * dx + dy * dy))) : 0;
          qx = s[0] + t * dx - x; qy = s[1] + t * dy - y; d = qx * qx + qy * qy;
          if (d < bd || (d < bd + 4 && best && s[4] < best.z)) { bd = Math.min(bd, d); best = { type: "wire", id: pickW[i].id, z: s[4] }; }
        }
      }
      if (best) return best;
      var p = null;
      for (i = 0; i < pickP.length; i++) {
        var b = pickP[i];
        if (x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1 && (!p || b.z < p.z)) p = b;
      }
      return p ? { type: "part", id: p.id } : null;
    }
    function poke() { dirty = true; tick(); }
    if (window.MutationObserver) new MutationObserver(poke).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });  // redraw in the new palette
    function tick() {
      if (raf) return;
      raf = requestAnimationFrame(function (now) {
        raf = 0;
        var dt = lastT ? Math.min(0.05, (now - lastT) / 1000) : 0; lastT = now;
        if (hk.hidden && hk.hidden()) {  // another view covers the canvas: only the section's own things move
          dirty = true;
          if (hk.step && hk.step(now, dt)) tick();
          return;
        }
        if (fly) {
          var k = Math.min(1, (now - fly.t0) / fly.dur), e = 1 - Math.pow(1 - k, 3);
          Object.keys(fly.to).forEach(function (key) { cam[key] = fly.from[key] + (fly.to[key] - fly.from[key]) * e; });
          if (k >= 1) fly = null;
          dirty = true;
        }
        var spin = spinning && !over && !dragging && (now - leftAt > 1500);
        if (spin) { cam.yaw += dt * 0.13; dirty = true; }
        var busy = hk.step ? hk.step(now, dt) : false;
        var animating = spin || !!fly || busy;
        if (dirty || animating) { if (!W) resize(); draw(now); dirty = false; }
        if (animating || dirty) tick();
      });
    }
    canvas.addEventListener("pointerenter", function () { over = true; tick(); });
    canvas.addEventListener("pointerleave", function () { over = false; leftAt = performance.now(); hover = null; hk.onHover(null); poke(); });
    canvas.addEventListener("pointerdown", function (e) { dragging = true; moved = false; lx = e.clientX; ly = e.clientY; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener("pointermove", function (e) {
      var r = canvas.getBoundingClientRect(); px = e.clientX - r.left; py = e.clientY - r.top;
      if (dragging) {
        var ddx = e.clientX - lx, ddy = e.clientY - ly;
        if (Math.abs(ddx) + Math.abs(ddy) > 3) moved = true;
        if (moved) { cam.yaw -= ddx * 0.008;   /* the side nearest you follows the pointer, as when turning a real object */ cam.pitch = Math.max(0.08, Math.min(1.3, cam.pitch + ddy * 0.006)); lx = e.clientX; ly = e.clientY; canvas.classList.add("grab"); }
        poke(); return;
      }
      var h = hit(px, py);
      var same = (h && hover && h.type === hover.type && h.id === hover.id) || (!h && !hover);
      canvas.style.cursor = h ? "pointer" : "";
      if (!same) { hover = h; hk.onHover(h); }
      poke();
    });
    function up() {
      if (!dragging) return;
      dragging = false; canvas.classList.remove("grab");
      if (!moved) hk.onClick(hit(px, py));
      poke();
    }
    canvas.addEventListener("pointerup", up); canvas.addEventListener("pointercancel", up);
    canvas.addEventListener("dblclick", function () { flyHome(); });
    canvas.addEventListener("wheel", function (e) { if (!e.ctrlKey) return; e.preventDefault(); fly = null; cam.dist = Math.max(60, Math.min(1100, cam.dist * (1 + e.deltaY * 0.0012))); poke(); }, { passive: false });
    addEventListener("resize", function () { resize(); tick(); });
    if ("ResizeObserver" in window) new ResizeObserver(function () { resize(); tick(); }).observe(canvas);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(poke);
    resize();
    return { cam: cam, resize: resize, poke: poke, flyTo: flyTo, flyBack: flyBack, flyHome: flyHome, zoomTo: zoomTo,
             setSpin: function (v) { spinning = v; leftAt = 0; tick(); } };
  }

  // ------------------------------------------------------------------ 2.1 The arm in 3D: every wire, moving
  // The same numbers as the code on the boards: the button holds servo 1 at 25° (90° at rest), knob 1
  // turns servo 2 (0 to 1023 becomes 0 to 180°, kept between 5° and 175°), the joystick's left/right
  // position is the motor's speed (12 rpm at full tilt). The servos move at most 3° every 10 ms and the
  // motor's speed changes by at most 2 % every 10 ms. Point at a wire or a part and the panel reads its
  // note; click to keep it (a part zooms in). The flat drawing is the same wiring as a schematic, and
  // the pick list reaches every wire and part from the keyboard.
  (function () {
    var canvas = document.getElementById("arm-3d"), svg = document.getElementById("xr-svg");
    if (!canvas || !svg) return;
    var $ = function (id) { return document.getElementById(id); };
    var fig = $("arm"), btn = $("a3-btn"), knobIn = $("a3-knob"), knobV = $("a3-knob-v"), stickIn = $("a3-stick"), stickV = $("a3-stick-v"), pick = $("a3-pick");
    var status = $("a3-status"), nameEl = $("a3-name"), textEl = $("a3-text"), reads = Array.prototype.slice.call(document.querySelectorAll("#a3-read span"));
    var IDLE = { n: nameEl.textContent, t: textEl.textContent }, IDLE_S = status.textContent;
    var REST = 90, PRESSED = 25, MAX_RPM = 12, AMIN = 5, AMAX = 175, SERVO_DPS = 300, RAMP = 200, ARM_LOW = 20;   // the drawn arm stops 20° below level, where the real claw reaches the books
    var SEQ = [[0], [0, 1], [1], [1, 2], [2], [2, 3], [3], [3, 0]];
    var PATH = { btn: TRACES.btn.s, knob: TRACES.knob.s, stick: TRACES.stick.s };
    var KIND_NOTE = { "5v": TRACES.power, gnd: TRACES.gnd };   // what the Show filter explains when it narrows to one kind
    var LOOKS = { all: { yaw: -0.5, pitch: 0.42, dist: 520, tx: 30, ty: 95, tz: 40 }, arm: { yaw: -0.5, pitch: 0.35, dist: 400, tx: 180, ty: 120, tz: 25 }, ctl: { yaw: -0.5, pitch: 0.55, dist: 330, tx: -120, ty: 30, tz: 70 } };
    if (matchMedia("(max-width: 640px)").matches) { LOOKS.all.pitch = 0.72; LOOKS.all.dist = 480; LOOKS.all.ty = 70; }   // a phone's square view looks down from higher, so the flat chain fills it
    var k1 = 512, k2 = 512, sx = 0, pressed = false;
    var draw = "solid", kind = "all", flat = false, hover = null, pinned = null, lastAct = "", drove = null;
    var shown = { a1: REST, a2: REST, speed: 0 }, target = { a1: REST, a2: REST, speed: 0 }, rot = 0, coils = [];
    var flows = {}, busy = {}, latest = null;
    var svgWires = Array.prototype.slice.call(svg.querySelectorAll(".xr-w"));
    var svgParts = Array.prototype.slice.call(svg.querySelectorAll(".xr-part"));
    function a2p(a) { return Math.floor((a * 1023 + 90) / 180); }
    function p2a(p) { return Math.floor((p * 180 + 511) / 1023); }
    function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }
    function message() {  // what the Leonardo writes on pin 1, and what the sender makes of it
      var pos1 = a2p(pressed ? PRESSED : REST);
      return { line: "knobs " + pos1 + " " + k1 + " " + sx + " " + (pos1 + k1 + sx), a1: p2a(pos1), a2: p2a(k1), speed: sx };
    }
    function describe(w) {
      var c1 = clamp(w.a1, AMIN, AMAX), c2 = clamp(w.a2, AMIN, AMAX);
      var rpm = (MAX_RPM * Math.abs(w.speed) / 100).toFixed(1);
      return "Servo 1 to " + c1 + "°, servo 2 to " + c2 + "°" +
        (c2 !== w.a2 ? " (asked for " + w.a2 + "°, kept off the end stop)" : "") +
        (w.speed === 0 ? ", motor stopped." : ", motor at " + rpm + " rpm " + (w.speed > 0 ? "one way." : "the other way."));
    }

    // What is in hand: the message on its way (the wires it takes and the parts at each end), and the
    // wire or part pointed at or kept (a part brings all its wires).
    function lit(now) {
      var w = {}, p = {}, f = {}, any = false, k;
      for (k in flows) {
        var fl = flows[k], n = Math.min(PATH[k].length, Math.floor((now - fl.t0) / 55) + 1);
        any = true;
        PATH[k].slice(0, n).forEach(function (id) { w[id] = f[id] = true; (wireParts[id] || []).forEach(function (q) { p[q] = true; }); });
      }
      [pinned, hover].forEach(function (h) {
        if (!h) return;
        any = true;
        if (h.type === "wire") { w[h.id] = true; (wireParts[h.id] || []).forEach(function (q) { p[q] = true; }); }
        else { p[h.id] = true; Object.keys(wireParts).forEach(function (id) { if (wireParts[id].indexOf(h.id) >= 0) w[id] = true; }); }
      });
      return { w: w, p: p, f: f, any: any };
    }
    function shownW(id) {  // the Show filter, except that a wire in use is always drawn
      var k = wireKind[id];
      if (kind === "all" || k === kind || (kind === "sig" && k === "wifi")) return true;
      for (var key in flows) if (PATH[key].indexOf(id) >= 0) return true;
      return !!((pinned && pinned.id === id) || (hover && hover.id === id));
    }
    function note(h) { return h.type === "wire" ? WIRES[h.id] : PARTS[h.id]; }
    function show() {  // the panel reads whatever was touched last: a wire or part, a control, or the filter
      var d = hover ? note(hover)
        : lastAct === "drive" && drove ? drove
        : lastAct === "kind" && KIND_NOTE[kind] ? KIND_NOTE[kind]
        : pinned ? note(pinned)
        : KIND_NOTE[kind] || drove || IDLE;
      nameEl.textContent = d.n; textEl.textContent = d.t;
    }
    function paintSvg() {  // the flat drawing follows the same state
      if (!flat) return;
      var L = lit(performance.now());
      svgWires.forEach(function (g) {
        var id = g.getAttribute("data-wire"), on = !!L.w[id];
        g.classList.toggle("lit", on && !L.f[id]);
        g.classList.toggle("flow", !!L.f[id]);
        g.classList.toggle("dim", !shownW(id) || (L.any && !on));
      });
      svgParts.forEach(function (g) { g.classList.toggle("lit", !!L.p[g.getAttribute("data-part")]); });
    }
    function refresh() { paintSvg(); show(); view.poke(); }

    // the board's side: the message lands 0.4 s after a control moves, then the motors move at their own pace
    function land(w) {
      target.a1 = clamp(w.a1, AMIN, AMAX); target.a2 = clamp(w.a2, AMIN, AMAX); target.speed = w.speed;
      drove.n = describe(w);
      refresh();
    }
    function send(path) {  // a control changed: the message sets off along the wires
      var now = performance.now(), w = message();
      latest = w; lastAct = "drive";
      drove = { n: drove ? drove.n : "On its way to the servo board…",
                t: "The Leonardo writes “" + w.line + "” on pin 1; the sender turns it into “angles " + w.a1 + " " + w.a2 + " " + w.speed + "” and sends that over WiFi to the servo board." };
      knobV.textContent = k1; stickV.textContent = sx; knobIn.value = k1; stickIn.value = sx;
      btn.textContent = pressed ? "Holding… let go" : "Hold the button";
      status.textContent = path === "btn" ? (pressed ? "Button down: LED 11 lights and servo 1 closes the claw." : "Button up: servo 1 opens the claw again.")
        : path === "knob" ? "Knob 1 at " + k1 + ": LED 13 follows it, servo 2 moves the arm." : sx === 0 ? "Joystick centred: the motor slows to a stop." : "Joystick at " + sx + ": LED 10 brightens, the motor turns the base.";
      if (still) { land(w); return; }
      var fl = flows[path];
      if (!fl || fl.until < now) flows[path] = fl = { t0: now };
      fl.until = now + 1100;
      if (!busy[path]) { busy[path] = true; setTimeout(function () { busy[path] = false; land(latest); }, 420); }
      refresh();
    }
    var lastRead = "", hadFlows = false;
    function step(now, dt) {  // one frame of the servo board: servos at 3°/10 ms, motor ramping 2 %/10 ms
      var moving = false, k;
      ["a1", "a2"].forEach(function (key) {
        var d = target[key] - shown[key], st = SERVO_DPS * dt;
        if (still || Math.abs(d) <= st) shown[key] = target[key]; else { shown[key] += d > 0 ? st : -st; moving = true; }
      });
      var ds = target.speed - shown.speed, ss = RAMP * dt;
      if (still || Math.abs(ds) <= ss) shown.speed = target.speed; else { shown.speed += ds > 0 ? ss : -ss; moving = true; }
      var rpm = MAX_RPM * shown.speed / 100;
      if (Math.abs(rpm) > 0.01) { rot = (rot + rpm * 6 * dt) % 360; moving = true; }
      var i = Math.floor((((rot % 360) + 360) % 360) / 45) % 8;
      coils = Math.abs(shown.speed) < 0.5 ? [] : SEQ[rpm > 0 ? i : 7 - i];
      for (k in flows) { if (flows[k].until < now) delete flows[k]; else moving = true; }
      var anyFlows = Object.keys(flows).length > 0;
      if (flat && (anyFlows || hadFlows)) paintSvg();
      hadFlows = anyFlows;
      var read = ["Servo 1 · D7 · " + Math.round(shown.a1) + "°", "Servo 2 · D6 · " + Math.round(shown.a2) + "°",
                  "Stepper · " + Math.abs(rpm).toFixed(1) + " rpm · coils " + (coils.length ? coils.map(function (c) { return "IN" + (c + 1); }).join(" + ") : "none")];
      if (read.join("|") !== lastRead) { lastRead = read.join("|"); reads.forEach(function (el, n) { el.textContent = read[n]; }); }
      return moving;
    }
    var LEVEL = { led13: function () { return k1 / 1023; }, led9: function () { return k2 / 1023; }, led10: function () { return Math.abs(sx) / 100; }, led11: function () { return pressed ? 1 : 0; } };
    var view = makeView(canvas, {
      home: LOOKS.all,
      lit: lit,
      shown: shownW,
      look: function () { return draw; },
      pose: function () { return { col: -rot * Math.PI / 180,   /* minus: joystick right swings the arm to the right on screen */ arm: Math.min(REST - shown.a2, ARM_LOW) * Math.PI / 180,   /* the claw meets the books 20° below level */ jaw: (REST - shown.a1) * 0.68 * Math.PI / 180 }; },
      faceCol: function (tag) {
        if (tag.slice(0, 4) === "led:") return { col: "#ff5a4a", k: LEVEL[tag.slice(4)]() };
        if (tag.slice(0, 5) === "coil:") return { col: "#ff7a5a", k: coils.indexOf(Number(tag.slice(5))) >= 0 ? 1 : 0 };
        return null;
      },
      flowPhase: function (id, now) { for (var k in flows) if (PATH[k].indexOf(id) >= 0) return (now - flows[k].t0) / 1000 * 22; return null; },
      step: step,
      tip: function () { var h = hover; return h && !(pinned && pinned.type === h.type && pinned.id === h.id) ? note(h).n : null; },
      hidden: function () { return flat; },
      onHover: function (h) { setHover(h); },
      onClick: function (h) { if (h) pin(h, "Click it again"); else if (pinned) release(); }
    });

    // pointing, keeping and letting go, in either view
    function setHover(h) { hover = h; refresh(); }
    function settle(again) {  // the camera, the status line and the pick list follow what is kept
      if (pinned && pinned.type === "part") view.zoomTo(pinned.id); else if (!pinned) view.flyBack();
      status.textContent = !pinned ? IDLE_S : pinned.type === "part" ? "Zoomed in. " + again + ", or press Esc, to go back." : "Kept. " + again + ", or press Esc, to let go.";
      pick.value = pinned ? pinned.id : "";
    }
    function pin(h, again) {
      pinned = (pinned && h && pinned.type === h.type && pinned.id === h.id) ? null : h;
      hover = null; lastAct = "focus";
      settle(again);
      refresh();
    }
    function release() { pinned = null; hover = null; pick.value = ""; status.textContent = IDLE_S; view.flyBack(); refresh(); }
    svgWires.concat(svgParts).forEach(function (el) {
      var h = el.classList.contains("xr-w") ? { type: "wire", id: el.getAttribute("data-wire") } : { type: "part", id: el.getAttribute("data-part") };
      el.addEventListener("pointerenter", function () { setHover(h); });
      el.addEventListener("pointerleave", function () { setHover(null); });
      el.addEventListener("focus", function () { setHover(h); });
      el.addEventListener("blur", function () { setHover(null); });
      el.addEventListener("click", function (e) { e.preventDefault(); pin(h, "Click it again"); });
      el.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pin(h, "Press it again"); } });
    });
    svg.addEventListener("click", function (e) { if (e.target === svg && pinned) release(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && pinned) release(); });

    // the controls: the button is a hold, the sliders are the knob and the stick (which springs back)
    function setPressed(v) { if (pressed === v) return; pressed = v; send("btn"); }
    btn.addEventListener("pointerdown", function (e) { e.preventDefault(); try { btn.setPointerCapture(e.pointerId); } catch (err) {} setPressed(true); });
    ["pointerup", "pointercancel", "blur"].forEach(function (n) { btn.addEventListener(n, function () { setPressed(false); }); });
    btn.addEventListener("keydown", function (e) { if ((e.key === "Enter" || e.key === " ") && !e.repeat) { e.preventDefault(); setPressed(true); } });
    btn.addEventListener("keyup", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); setPressed(false); } });
    knobIn.addEventListener("input", function () { k1 = Number(knobIn.value); send("knob"); });
    stickIn.addEventListener("input", function () { sx = Number(stickIn.value); send("stick"); });
    ["pointerup", "pointercancel"].forEach(function (n) { stickIn.addEventListener(n, function () { if (sx !== 0) { sx = 0; send("stick"); } }); });
    seg("a3-view", "data-view", function (v) { flat = v === "flat"; fig.classList.toggle("flat", flat); if (!flat) view.resize(); refresh(); });
    seg("a3-draw", "data-draw", function (v) { draw = v; fig.classList.toggle("solid", v === "solid"); view.poke(); });
    seg("a3-motion", "data-motion", function (v) { view.setSpin(v === "spin"); });
    seg("a3-kind", "data-kind", function (v) { kind = v; lastAct = "kind"; refresh(); });
    if (still) press("a3-motion", "still", "data-motion");

    // The pick list: three ways to look, every wire by name, then every part (which zooms in), for the
    // keyboard and for phones.
    function opt(parent, value, text) { var o = document.createElement("option"); o.value = value; o.textContent = text; parent.appendChild(o); }
    var og = document.createElement("optgroup"); og.label = "Views";
    opt(og, "look:all", "Everything"); opt(og, "look:arm", "The arm"); opt(og, "look:ctl", "The controller");
    pick.appendChild(og);
    var groups = { "5v": "5 V", gnd: "Ground", sig: "Signals", wifi: "WiFi", usb: "USB", mw: "Motor", nc: "Not wired" };
    Object.keys(groups).forEach(function (g) {
      var ids = Object.keys(WIRES).filter(function (id) { return wireKind[id] === g; });
      if (!ids.length) return;
      og = document.createElement("optgroup"); og.label = groups[g];
      ids.forEach(function (id) { opt(og, id, WIRES[id].n); });
      pick.appendChild(og);
    });
    og = document.createElement("optgroup"); og.label = "Parts (zooms in)";
    Object.keys(PARTS).forEach(function (id) { if (SCENE.parts[id]) opt(og, id, PARTS[id].n); });
    pick.appendChild(og);
    pick.addEventListener("change", function () {
      var v = pick.value;
      if (v.slice(0, 5) === "look:") { pinned = null; hover = null; status.textContent = IDLE_S; view.flyTo(LOOKS[v.slice(5)], 900); refresh(); return; }
      if (!v) { release(); return; }
      pinned = null;
      pin({ type: WIRES[v] ? "wire" : "part", id: v }, "Pick another");
    });
    refresh();
  })();
})();
