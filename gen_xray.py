# The wiring of the arm for 2.1 The arm in 3D on tryit.html: every real wire, pin to pin, with the
# note the page shows for each wire and part, and the flat drawing (the Flat view) in colour over
# ghosted drawings of the real parts. The wires and parts are the tables below; the script that
# draws them in 3D and makes them interactive is xray.js.
#   python gen_xray.py            writes xray_section.html (the flat drawing) and xray_data.js next to this file
#   python gen_xray.py --update   also replaces the flat drawing in tryit.html and the data tables in xray.js
# To change a wire, edit its line in the table and run with --update.
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SITE = HERE if os.path.exists(os.path.join(HERE, "tryit.html")) else os.path.join(os.path.expanduser("~"), "servobot-site")

# ---------------------------------------------------------------- wires
W = []
def w(id, kind, d, name, text, parts):
    W.append(dict(id=id, kind=kind, d=d, name=name, text=text, parts=parts.split()))

LX = 257.5   # Leonardo left-header pin x
RX = 392.5   # Leonardo right-header pin x
# -- the button (centre 70,70; legs at x 95)
w("btn-sig", "sig", "M95 51 H120 V70 H%s" % LX, "Button → pin 2",
  "One leg of the button goes to pin 2. The code switches on the pull-up inside the chip, so the pin reads 1 while the button is up; pressing joins it to ground and it reads 0. That 0 moves servo 1 and lights the 4th LED.", "btn leo")
w("btn-gnd", "gnd", "M95 73 H150", "Button → GND",
  "The other leg sits on ground. A press connects pin 2 to this wire. No resistor is needed: the pull-up inside the chip limits the current.", "btn railg")
# -- knob 2 (centre 70,160; legs face right at x 104)
w("k2-wiper", "sig", "M104 160 H%s" % LX, "Knob 2 middle leg → A3",
  "The middle leg is the wiper. As the knob turns it slides along the resistor track inside and picks off a voltage between 0 and 5 V; A3 reads it as 0 to 1023. Knob 2 only goes to the PC, as the gamepad’s Rz axis.", "k2 leo")
w("k2-5v", "5v", "M104 145.5 H138", "Knob 2 outer leg → 5 V",
  "One end of the knob’s track sits at 5 V. Which outer leg gets 5 V only decides which way round the knob counts.", "k2 rail5")
w("k2-gnd", "gnd", "M104 174.5 H150", "Knob 2 outer leg → GND",
  "The other end of the track sits at ground, so the wiper always lands somewhere between 0 and 5 V.", "k2 railg")
# -- joystick (centre 70,265; header pins at x 107: GND 253, +5V 259, VRx 265, VRy 271, SW 277)
w("js-gnd", "gnd", "M107 253 H150", "Joystick GND → GND",
  "The far end of both of the stick’s tracks. Inside the stick are two knobs like the ones on the left, one for each direction.", "js railg")
w("js-5v", "5v", "M107 259 H138", "Joystick +5V → 5 V",
  "Feeds both tracks inside the stick.", "js rail5")
w("js-x", "sig", "M107 265 H%s" % LX, "Joystick VRx → A0",
  "Left and right: the wiper of the stick’s first knob. Past the deadzone (40 counts from centre) it spins the stepper one way or the other, faster the further you push.", "js leo")
w("js-y", "sig", "M107 271 H%s" % LX, "Joystick VRy → A1",
  "Up and down, the stick’s second knob. The PC sees it as the gamepad’s Y axis; the arm does not use it.", "js leo")
w("js-sw", "nc", "M107 277 H122", "Joystick SW · not wired",
  "Pressing the stick down would close this switch. Nothing is connected to it.", "js")
# -- knob 1 (centre 70,370)
w("k1-wiper", "sig", "M104 370 H%s" % LX, "Knob 1 middle leg → A2",
  "The wiper of knob 1. Its reading is smoothed (2.6 below) and sent down the wire as an angle for servo 2, which lifts the arm.", "k1 leo")
w("k1-5v", "5v", "M104 355.5 H138", "Knob 1 outer leg → 5 V",
  "One end of knob 1’s track at 5 V.", "k1 rail5")
w("k1-gnd", "gnd", "M104 384.5 H150", "Knob 1 outer leg → GND",
  "The other end at ground. Knob readings wander about ±7° because the sender’s WiFi bursts share these same 5 V and ground wires: see 2.6.", "k1 railg")
# -- the four LEDs (dome at x 200; resistor body 215..241 on the wire)
LEDS = [("led11", 100, "11", "the 4th LED", "Lit while the button is held. A pin puts out 5 V, but an LED only wants about 2 V and 20 mA, so the 220 Ω resistor drops the rest. Without it the LED, or the pin, burns out."),
        ("led9", 192, "9", "knob 2’s LED", "Its brightness follows knob 2. Pin 9 can dim: it switches on and off hundreds of times a second (PWM) and the eye sees the average. The resistor is the same 220 Ω."),
        ("led10", 300, "10", "the joystick’s LED", "Off with the stick at centre, brighter the further it goes, in any direction. Pin 10 dims it the same way, through 220 Ω."),
        ("led13", 400, "13", "knob 1’s LED", "Follows knob 1. The board’s own L LED sits on pin 13 too, so it brightens along with this one. 220 Ω again.")]
for id, y, pin, what, text in LEDS:
    w(id + "-sig", "sig", "M%s %d H241 M215 %d H206" % (LX, y, y), "Pin %s → 220 Ω → %s" % (pin, what), text, "leo " + id)
    w(id + "-gnd", "gnd", "M194 %d H150" % y, "%s, short leg → GND" % (what[0].upper() + what[1:]),
      "The short leg is the cathode: current leaves the LED here and returns to ground. An LED only conducts one way round, so the legs cannot be swapped.", id + " railg")
# -- the Leonardo's power pins and the rails
w("leo-5v", "5v", "M%s 340 H430 V520" % RX, "Leonardo 5V → the 5 V rail",
  "The charger’s 5 V passes straight through the board to this pin and on to the rail. Every red wire on this side starts here, the sender’s included.", "leo rail5")
w("leo-gnd", "gnd", "M%s 365 H445 V545" % RX, "Leonardo GND → the GND rail",
  "The reference every other voltage is measured against. Everything on this side shares it, or the parts could not agree on what a 1 or a 0 is.", "leo railg")
w("rail-5v", "5v", "M138 56 V520 H600", "The 5 V rail",
  "A breadboard rail: one long strip the red wires plug into. Drawn here running down beside the controls and along the bottom.", "rail5")
w("rail-gnd", "gnd", "M150 56 V545 H612", "The GND rail",
  "The other strip. Every dark wire on this side ends here.", "railg")
# -- serial wire and the divider
w("tx-r1", "sig", "M%s 250 H460" % RX, "Pin 1 (TX) → the first resistor",
  "The serial wire. Pin 1 flips between 0 and 5 V 19 200 times a second, spelling out a line like “knobs 512 512 0 1024”. A D1 mini pin takes 3.3 V at most, so the 5 V goes through three equal resistors first.", "leo r1")
w("div-d5", "sig", "M490 250 H625", "Between the resistors → sender D5",
  "With one resistor above this point and two below, the 5 V splits 1 : 2 and D5 sees 3.3 V: still clearly a 1, and safe. Change the resistors in 2.5 below.", "r1 r2 snd")
w("div-down", "sig", "M520 250 V262 M520 292 V304", "Down through the two lower resistors",
  "The same current flows through all three resistors, so each drops a third of the 5 V. The point between the first and second is the one that goes to D5.", "r2 r3")
w("div-gnd", "gnd", "M520 334 V545", "Third resistor → GND",
  "The bottom of the divider. It leaks a little current to ground the whole time, 1.7 mA with 1 kΩ resistors: the price of the split.", "r3 railg")
# -- the sender's power and the Leonardo's USB
w("snd-5v", "5v", "M600 520 V325 H625", "5 V rail → sender 5V",
  "The sender has no USB cable of its own. This wire carries the Leonardo’s 5 V across, so one charger runs both boards. Never plug in both USB cables at once.", "rail5 snd")
w("snd-gnd", "gnd", "M612 545 V345 H625", "GND rail → sender G",
  "Without this the sender could not read the serial wire: a voltage is always between two points, and this wire gives both boards the same zero.", "railg snd")
w("leo-usb", "usb", "M325 420 V452", "Phone charger → Leonardo USB",
  "5 V in, through the one cable on this side. It powers the Leonardo and, through the red wire to the sender, the sender too. For the Serial Monitor the sender takes the laptop cable instead, and the Leonardo’s comes out.", "chg1 leo")
# -- WiFi
w("wifi", "wifi", "M770 280 H830", "WiFi · no wire",
  "The only link between the two halves. The sender turns the knobs line into angles and sends them over the home WiFi as UDP packets to port 4210. Nothing electrical crosses: the two grounds never meet.", "snd vb")
# -- the servo board (left header x 835: D1 290, D2 304, D5 318, D0 332, G 346; right header x 975: 5V 244, D7 258, D6 272)
w("s1-sig", "sig", "M975 258 H1012 V80 H1082", "D7 → servo 1, yellow lead",
  "A pulse 50 times a second, 500 to 2400 µs long, tells servo 1 where to stand (2.3 below). Servo 1 closes the claw: 90° at rest, 25° while the button is held.", "vb sv1")
w("s2-sig", "sig", "M975 272 H1024 V190 H1082", "D6 → servo 2, yellow lead",
  "The same kind of pulse for servo 2, which lifts the arm. Its angle follows knob 1.", "vb sv2")
w("sv-5v", "5v", "M975 244 H1000 V75 H1082 M1000 185 H1082", "Servo board 5V → both servos’ red leads",
  "The servos run off the board’s USB 5 V. Two SG90s starting a move can pull over an amp for a moment, which is why the code limits their speed and a 1 A charger is best.", "vb sv1 sv2")
w("sv-gnd", "gnd", "M1082 70 H1070 V520 M1082 180 H1070", "Both servos’ brown leads → the ground rail",
  "The servos’ return path, shared with the board and the driver.", "sv1 sv2 railgr")
INS = [("in1", 290, 796, 412, "D1", "IN1"), ("in2", 304, 804, 424, "D2", "IN2"), ("in3", 318, 812, 436, "D5", "IN3"), ("in4", 332, 820, 448, "D0", "IN4")]
for id, y, tx, dy, pin, inp in INS:
    w(id, "sig", "M835 %d H%d V%d H791" % (y, tx, dy), "%s → driver %s" % (pin, inp),
      "One of the four wires that switch the stepper’s coils. A pin cannot drive a coil (the motor would destroy the board); it only tells the ULN2003 which coil to switch on, and the driver does the heavy lifting. The four fire in turn: 2.4 below.", "vb drv")
w("drv-gnd", "gnd", "M791 462 H812 V520", "Driver − → the ground rail",
  "The driver’s − joins the same ground as the servo board, so a 1 from a board pin means the same thing to the driver.", "drv railgr")
w("drv-5v", "5v", "M791 474 H804 V545", "Driver + → the BreadVolt’s 5 V rail",
  "The motor pulls about 200 mA whenever it turns. It takes that from the BreadVolt, not from the servo board’s USB, which the servos already lean on. 5 V only: the driver takes up to 12 V, but this motor is a 5 V one.", "drv rail5r")
w("vb-gnd", "gnd", "M835 346 V520", "Servo board G → the ground rail",
  "The board’s ground joins the rail the BreadVolt’s − sits on. One ground for the board, the servos, the driver and the supply.", "vb railgr")
w("rail-gndr", "gnd", "M812 520 H1150", "The ground rail (servo side)",
  "The breadboard’s − strip. The servo board, both servos, the driver and the BreadVolt all meet here.", "railgr bv")
w("rail-5vr", "5v", "M804 545 H1150", "The BreadVolt’s 5 V rail",
  "The breadboard supply’s + strip. Its jumper picks 5 V; on the middle pins the rail is off and the motor does nothing while the driver’s LEDs still light.", "rail5r bv")
w("motor", "mw", "", "Driver → motor, the white plug",
  "Five wires in one plug: the four coils and their common 5 V. It only fits one way round. If the driver’s LEDs light but the shaft stays still, this plug or the + and − wires are the first things to check.", "drv mot")
w("vb-usb", "usb", "M905 360 V392", "1 A charger → servo board USB",
  "The servo side’s own cable. It powers the board and, through the red wire, the servos. A phone charger of 1 A or more gives the most headroom.", "chg2 vb")
w("bv-in", "usb", "M1200 500 V478", "USB-C → BreadVolt",
  "The BreadVolt runs the motor. It has its own battery inside and a USB-C socket that charges it and feeds the rails.", "bv")

# ---------------------------------------------------------------- parts (ghosted drawings of the real things)
P = {}
def p(id, name, text, svg):
    P[id] = dict(name=name, text=text, svg=svg)

def pot(cx, cy):
    return ('<g transform="translate(%d %d) rotate(-90)">' % (cx, cy) +
      '<rect x="-22" y="10" width="44" height="22" rx="3" class="pot-base"/>'
      '<rect x="-17" y="31" width="5" height="5" class="pot-leg"/><rect x="-2.5" y="31" width="5" height="5" class="pot-leg"/><rect x="12" y="31" width="5" height="5" class="pot-leg"/>'
      '<circle r="27" class="pot-body"/><circle r="13" class="pot-shaft"/><line x1="0" y1="-3" x2="0" y2="-22" class="d-dial-ptr"/></g>')

p("btn", "The button", "A tactile push button: four legs, two pairs joined inside. Pressing bridges the pairs. The two legs on its right are the ones wired.",
  '<rect x="45" y="49" width="7" height="4" class="tact-leg"/><rect x="88" y="49" width="7" height="4" class="tact-leg"/><rect x="45" y="71" width="7" height="4" class="tact-leg"/><rect x="88" y="71" width="7" height="4" class="tact-leg"/>'
  '<rect x="51" y="43" width="38" height="38" rx="4" class="tact-base"/><circle cx="70" cy="62" r="13" class="tact-collar"/><circle cx="70" cy="62" r="10" class="d-btn-cap"/>')
p("k2", "Knob 2", "A 10 kΩ potentiometer: a resistor track with a wiper that slides along it. Three legs: the two ends of the track and the wiper in the middle.", pot(70, 160))
p("js", "The joystick", "A thumb-stick module: two potentiometers set at right angles under the stick, and a push switch. Five pins along its edge.",
  '<g transform="translate(70 265)"><rect x="-34" y="-34" width="68" height="68" rx="4" class="js-pcb"/>'
  '<circle cx="-28" cy="-28" r="2.5" class="js-hole"/><circle cx="28" cy="-28" r="2.5" class="js-hole"/><circle cx="-28" cy="28" r="2.5" class="js-hole"/><circle cx="28" cy="28" r="2.5" class="js-hole"/>'
  '<rect x="30" y="-15" width="7" height="30" fill="url(#xr-pins6)"/><circle r="24" class="js-gimbal"/><circle r="19" class="js-gimbal2"/><circle r="12" class="js-cap"/></g>')
p("k1", "Knob 1", "The same kind of potentiometer as knob 2. This one steers servo 2.", pot(70, 370))
for id, y, pin, what, text in LEDS:
    p(id, what[0].upper() + what[1:], "A 5 mm LED. The long leg (anode, on the right here) takes the current in through the resistor; the short leg lets it out to ground. The 220 Ω resistor sits on the wire from the pin.",
      '<rect x="215" y="%d" width="26" height="8" rx="2" class="xr-res"/><rect x="219" y="%d" width="3" height="8" class="xr-band-r"/><rect x="224" y="%d" width="3" height="8" class="xr-band-r"/><rect x="229" y="%d" width="3" height="8" class="xr-band-br"/>' % (y - 4, y - 4, y - 4, y - 4) +
      '<path d="M194 %d V%d A6 6 0 0 1 206 %d V%d Z" class="xr-led"/>' % (y, y - 2, y - 2, y))
p("leo", "Arduino Leonardo", "The controller. It reads the button, the knobs and the stick, lights the four LEDs, reports to the PC as a USB gamepad and spells out the knobs line on pin 1. Its 32U4 chip has USB built in, which is why it can be a gamepad.",
  '<rect x="250" y="30" width="150" height="390" rx="6" class="pcb pcb-leo"/><rect x="253" y="46" width="9" height="360" fill="url(#xr-pins)"/><rect x="388" y="46" width="9" height="360" fill="url(#xr-pins)"/>'
  '<rect x="291" y="64" width="22" height="9" rx="4" class="xtal"/><rect x="307" y="92" width="36" height="36" rx="2" class="chip" transform="rotate(45 325 110)"/><text x="325" y="113" text-anchor="middle" class="chip-txt">32U4</text>'
  '<text x="325" y="200" text-anchor="middle" class="d-title on-pcb">Arduino</text><text x="325" y="220" text-anchor="middle" class="d-title on-pcb">Leonardo</text>'
  '<rect x="310" y="284" width="30" height="20" rx="2" fill="url(#xr-pins)"/><circle cx="293" cy="296" r="6" class="ecap"/><circle cx="293" cy="311" r="6" class="ecap"/>'
  '<rect x="278" y="326" width="16" height="16" rx="2" class="tact-base-sm"/><circle cx="286" cy="334" r="5" class="tact-cap-sm"/>'
  '<rect x="258" y="392" width="30" height="30" rx="2" class="jack"/><circle cx="273" cy="407" r="5" class="jack-hole"/>'
  '<rect x="312" y="406" width="26" height="14" rx="3" class="usb"/><rect x="317" y="412" width="16" height="4" rx="1" class="usb-slot"/>')
def res_h(x, y):  # horizontal resistor body, 30 wide, centred on the wire at y
    return ('<rect x="%d" y="%s" width="30" height="9" rx="2" class="xr-res"/><rect x="%d" y="%s" width="3" height="9" class="xr-band-br"/><rect x="%d" y="%s" width="3" height="9" class="xr-band-k"/><rect x="%d" y="%s" width="3" height="9" class="xr-band-r"/>'
            % (x, y - 4.5, x + 5, y - 4.5, x + 11, y - 4.5, x + 17, y - 4.5))
def res_v(x, y):  # vertical resistor body, 30 tall
    return ('<rect x="%s" y="%d" width="9" height="30" rx="2" class="xr-res"/><rect x="%s" y="%d" width="9" height="3" class="xr-band-br"/><rect x="%s" y="%d" width="9" height="3" class="xr-band-k"/><rect x="%s" y="%d" width="9" height="3" class="xr-band-r"/>'
            % (x - 4.5, y, x - 4.5, y + 5, x - 4.5, y + 11, x - 4.5, y + 17))
p("r1", "Resistor 1 of the divider", "1 kΩ, brown black red. The one above the tap: it drops a third of the 5 V before the wire reaches D5.", res_h(460, 250) + '<circle cx="520" cy="250" r="3.5" class="xr-node"/>')
p("r2", "Resistor 2 of the divider", "1 kΩ. The first of the two below the tap.", res_v(520, 262))
p("r3", "Resistor 3 of the divider", "1 kΩ. The second below the tap, down to ground. Any equal value from 220 Ω to 10 kΩ works: only the count above and below the tap sets the voltage.", res_v(520, 304))
def d1mini(x, y, name1, name2, led_on=True):
    return ('<rect x="%d" y="%d" width="150" height="160" rx="6" class="pcb pcb-d1"/><rect x="%d" y="%d" width="9" height="110" fill="url(#xr-pins)"/><rect x="%d" y="%d" width="9" height="110" fill="url(#xr-pins)"/>' % (x, y, x + 5, y + 40, x + 136, y + 40) +
            '<rect x="%d" y="%d" width="54" height="58" rx="2" class="esp-pcb"/><path d="M%d %d h6 v5 h6 v-5 h6 v5 h6 v-5 h6 v5 h6 v-5 h6 v5 h6 v-5 h6" class="ant"/>' % (x + 48, y + 6, x + 52, y + 15) +
            '<rect x="%d" y="%d" width="48" height="37" rx="2" class="can"/><text x="%d" y="%d" text-anchor="middle" class="can-txt">ESP8266</text>' % (x + 51, y + 24, x + 75, y + 46) +
            '<circle cx="%d" cy="%d" r="4.5" class="d-led led-ring%s"/>' % (x + 116, y + 18, " on" if led_on else "") +
            '<text x="%d" y="%d" text-anchor="middle" class="d-title on-pcb">%s</text><text x="%d" y="%d" text-anchor="middle" class="d-title on-pcb">%s</text>' % (x + 75, y + 86, name1, x + 75, y + 106, name2) +
            '<rect x="%d" y="%d" width="34" height="13" rx="1.5" class="chip"/><rect x="%d" y="%d" width="13" height="13" rx="2" class="tact-base-sm"/><circle cx="%s" cy="%s" r="4" class="tact-cap-sm"/>' % (x + 58, y + 133, x + 21, y + 135, x + 27.5, y + 141.5) +
            '<rect x="%d" y="%d" width="28" height="13" rx="3" class="usb"/><rect x="%d" y="%d" width="18" height="4" rx="1" class="usb-slot"/>' % (x + 61, y + 149, x + 66, y + 154))
p("snd", "Sender D1 mini", "Reads the knobs line on D5, turns it into servo angles and a motor speed, and sends them over WiFi. Its USB socket stays empty in normal use: the 5V wire feeds it.", d1mini(620, 200, "Sender", "D1 mini"))
p("vb", "Servo board D1 mini", "Listens on the WiFi for the angles, puts the pulses on D7 and D6 and steps the driver through D1, D2, D5 and D0. D3, D4 and D8 are avoided because the board checks them when it starts.", d1mini(830, 200, "Servo board", "D1 mini"))
def sg90(x, y, label):
    return ('<g transform="translate(%d %d)">' % (x, y) +
            '<rect x="-2" y="37" width="124" height="11" rx="2" class="sg-flange"/><circle cx="4" cy="42.5" r="2.5" class="sg-hole"/><circle cx="116" cy="42.5" r="2.5" class="sg-hole"/>'
            '<rect x="10" y="20" width="100" height="50" rx="5" class="sg-body"/><rect x="16" y="46" width="38" height="18" rx="2" class="sg-label"/><text x="35" y="59" text-anchor="middle" class="sg-txt">SG90</text>'
            '<circle cx="63" cy="45" r="8" class="sg-top"/><circle cx="85" cy="45" r="16" class="sg-top"/><circle cx="85" cy="45" r="3.5" class="screw"/></g>')
p("sv1", "Servo 1, the claw", "An SG90 micro servo. Three leads: brown is ground, red is 5 V, yellow is the pulse. Its horn swings the moving jaw of the claw.", sg90(1080, 30, "servo 1"))
p("sv2", "Servo 2, the arm", "The second SG90. Its horn carries the arm up and down.", sg90(1080, 140, "servo 2"))
p("drv", "ULN2003 driver", "The small green board with four LEDs. Its chip is seven Darlington switches; four of them turn the motor’s coils on and off on the board’s say-so, and the LEDs show which. Drawn with its input header on the right.",
  '<g transform="translate(740 400)"><rect x="0" y="0" width="56" height="84" rx="3" class="pcb-green"/><rect x="47" y="6" width="7" height="76" fill="url(#xr-pins)"/>'
  '<rect x="26" y="12" width="12" height="60" rx="1.5" class="chip"/><rect x="2" y="24" width="10" height="36" rx="1.5" class="jst"/>'
  '<circle cx="18" cy="16" r="3.5" class="drv-led"/><circle cx="18" cy="30" r="3.5" class="drv-led"/><circle cx="18" cy="44" r="3.5" class="drv-led"/><circle cx="18" cy="58" r="3.5" class="drv-led"/></g>')
p("mot", "28BYJ-48 stepper", "A 5 V stepper with a gearbox: 4096 half-steps per turn of the shaft. It turns the base of the arm. Never wired straight to a board pin.",
  '<rect x="704" y="468" width="18" height="14" rx="2" class="mot-plug"/><rect x="622" y="468" width="16" height="14" rx="2" class="mot-ear"/><circle cx="629" cy="475" r="2.5" class="sg-hole"/>'
  '<circle cx="672" cy="475" r="36" class="mot-can"/><circle cx="672" cy="475" r="27" class="mot-ring"/><text x="672" y="459" text-anchor="middle" class="mot-txt">28BYJ-48</text><text x="672" y="498" text-anchor="middle" class="mot-txt">5V DC</text>'
  '<g transform="translate(672 475)"><circle r="12" class="hub"/><circle cx="0" cy="-7.5" r="2.8" class="d-rot-n"/><circle r="4" class="shaft"/></g>')
p("bv", "BreadVolt supply", "A SunFounder breadboard power module clipped on the rails: 5 V at up to 1.5 A on one rail, with a battery inside and a USB-C socket. Its jumper must sit on the 5V pins; on the middle pins the rail is off.",
  '<g transform="translate(1150 500)"><rect x="0" y="0" width="100" height="62" rx="4" class="xr-bv"/><text x="50" y="26" text-anchor="middle" class="xr-bv-txt">BreadVolt</text><text x="50" y="40" text-anchor="middle" class="xr-bv-sub">5V · OFF · 3V3</text>'
  '<rect x="8" y="46" width="22" height="9" rx="1.5" fill="url(#xr-pins6)"/><rect x="11" y="44" width="7" height="13" rx="1.5" class="xr-jumper"/><rect x="70" y="46" width="22" height="9" rx="1.5" fill="url(#xr-pins6)"/><rect x="73" y="44" width="7" height="13" rx="1.5" class="xr-jumper"/>'
  '<rect x="40" y="-6" width="20" height="9" rx="3" class="usb"/><circle cx="6" cy="20" r="2.5" class="d-led led-ring on"/></g>')
def charger(cx, y):
    return ('<rect x="%d" y="%d" width="22" height="26" rx="4" class="xr-plug"/><rect x="%d" y="%d" width="4" height="7" class="xr-prong"/><rect x="%d" y="%d" width="4" height="7" class="xr-prong"/>' % (cx - 11, y, cx - 7, y + 26, cx + 3, y + 26))
p("chg1", "Phone charger", "Any USB charger. It is the only power on the controller side.", charger(325, 452))
p("chg2", "1 A charger", "The servo side’s charger. 1 A or more, on a USB-A to C cable: a USB-C D1 mini clone gets no power from a C to C cable.", charger(905, 392))

# motor cable: five curves from the driver's socket to the motor's plug
MW = ["#2b6cd6", "#e86aa6", "#f2c623", "#f08a24", "#d0382c"]
def mw_d(i): return "M742 %d C732 %d 730 %s 722 %s" % (426 + 6 * i, 426 + 6 * i, 470 + 2.5 * i, 470 + 2.5 * i)
motor_paths = "".join('<path d="%s" class="xr-line xr-mw" stroke="%s"/>' % (mw_d(i), MW[i]) for i in range(5))
motor_hit = "".join('<path d="%s" class="xr-hit"/>' % mw_d(i) for i in range(5))

# ---------------------------------------------------------------- labels (never ghosted)
LAB = []
def lab(x, y, t, anchor="middle", cls="xr-lab"):
    LAB.append('<text x="%s" y="%s" text-anchor="%s" class="%s">%s</text>' % (x, y, anchor, cls, t))
lab(70, 30, "Button"); lab(70, 120, "Knob 2"); lab(70, 225, "Joystick"); lab(70, 330, "Knob 1")
for y, t in [(70, "2"), (100, "11"), (160, "A3"), (192, "9"), (262, "A0"), (300, "10"), (370, "A2"), (400, "13")]:
    lab(266, y + 3, t, "start", "xr-pin")
lab(266, 280, "A1", "start", "xr-pin")
for y, t in [(250, "1 TX"), (340, "5V"), (365, "GND")]:
    lab(384, y + 3, t, "end", "xr-pin")
lab(132, 50, "5 V", "end", "xr-pin"); lab(156, 50, "GND", "start", "xr-pin")
lab(200, 86, "LED 11"); lab(200, 178, "LED 9"); lab(200, 286, "LED 10"); lab(200, 386, "LED 13")
lab(228, 114, "220 Ω", "middle", "xr-pin"); lab(475, 240, "1 kΩ", "middle", "xr-pin"); lab(533, 282, "1 kΩ", "start", "xr-pin"); lab(533, 324, "1 kΩ", "start", "xr-pin")
lab(570, 240, "3.3 V", "middle", "xr-pin"); lab(440, 240, "5 V", "middle", "xr-pin")
lab(615, 246, "D5", "end", "xr-pin"); lab(615, 321, "5V", "end", "xr-pin"); lab(615, 341, "G", "end", "xr-pin")
lab(800, 258, "WiFi"); lab(800, 274, "no wire", "middle", "xr-pin")
for y, t in [(290, "D1"), (304, "D2"), (318, "D5"), (332, "D0"), (346, "G")]:
    lab(847, y + 3, t, "start", "xr-pin")
for y, t in [(244, "5V"), (258, "D7"), (272, "D6")]:
    lab(984, y - 4, t, "start", "xr-pin")
for y, t in [(412, "IN1"), (424, "IN2"), (436, "IN3"), (448, "IN4"), (462, "−"), (474, "+")]:
    lab(785, y + 3, t, "end", "xr-pin")
lab(1250, 24, "servo 1 · the claw", "end"); lab(1250, 134, "servo 2 · the arm", "end")
lab(1094, 66, "brown · red · yellow", "start", "xr-pin"); lab(1094, 176, "brown · red · yellow", "start", "xr-pin")
lab(672, 530, "stepper · the base"); lab(768, 395, "ULN2003")
lab(1140, 512, "− rail · one ground", "end", "xr-pin"); lab(1140, 560, "+ rail · 5 V from the BreadVolt", "end", "xr-pin")
lab(596, 512, "5 V rail", "end", "xr-pin"); lab(608, 560, "GND rail", "end", "xr-pin")
lab(334, 440, "USB", "start", "xr-pin"); lab(914, 380, "USB", "start", "xr-pin"); lab(1209, 492, "USB-C", "start", "xr-pin")
lab(325, 496, "phone charger"); lab(905, 436, "1 A charger")

# ---------------------------------------------------------------- assemble the SVG
KCLS = {"5v": "xr-5v", "gnd": "xr-gnd", "sig": "xr-sig", "usb": "xr-usb", "wifi": "xr-wifi", "nc": "xr-nc"}
parts_svg = []
for id, d in P.items():
    parts_svg.append('<g class="xr-part" data-part="%s" tabindex="0" role="button" aria-label="%s">%s</g>' % (id, d["name"], d["svg"]))
wires_svg = []
for x in W:
    if x["kind"] == "mw":
        inner = motor_paths + motor_hit
    elif x["id"] == "wifi":  # WiFi is never a wire: the usual fan of three arcs and a dot, between the two boards
        fan = "M792.9 304.9 A10 10 0 0 1 807.1 304.9 M787.3 299.3 A18 18 0 0 1 812.7 299.3 M781.6 293.6 A26 26 0 0 1 818.4 293.6"
        inner = '<path class="xr-halo" d="%s"/><path class="xr-line xr-wifi" d="%s M799.5 312 H800.5"/><path class="xr-hit" d="M770 300 H830"/>' % (fan, fan)
    else:
        inner = '<path class="xr-halo" d="%s"/><path class="xr-line %s" d="%s"/><path class="xr-hit" d="%s"/>' % (x["d"], KCLS[x["kind"]], x["d"], x["d"])
    wires_svg.append('<g class="xr-w" data-wire="%s" data-kind="%s" data-parts="%s" tabindex="0" role="button" aria-label="%s">%s</g>' % (x["id"], x["kind"], " ".join(x["parts"]), x["name"].replace("→", "to"), inner))

svg = ('<svg id="xr-svg" viewBox="0 0 1280 580" role="img" aria-label="Every wire of the arm, pin to pin, drawn over faded pictures of the real parts. On the left the button, two knobs and the joystick go into the Arduino Leonardo; four LEDs hang off pins 11, 9, 10 and 13 through 220 ohm resistors; pin 1 goes through a three-resistor divider to the sender D1 mini’s D5, and the Leonardo’s 5V and GND feed the sender. WiFi links the sender to the servo board D1 mini, whose D7 and D6 drive the two servos and whose D1, D2, D5 and D0 drive the ULN2003 motor driver, powered from the BreadVolt’s 5 V rail. Everything on each side shares one ground. Hover or focus a wire or a part to read what it does.">'
       '<defs><pattern id="xr-pins" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#161616"/><circle cx="5" cy="5" r="1.8" fill="#d2b35a"/></pattern>'
       '<pattern id="xr-pins6" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#161616"/><circle cx="3" cy="3" r="1.2" fill="#d2b35a"/></pattern>'
       '<linearGradient id="xr-metal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3f4f6"/><stop offset=".55" stop-color="#bfc4cb"/><stop offset="1" stop-color="#e3e6ea"/></linearGradient>'
       '<radialGradient id="xr-can" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#f6f7f8"/><stop offset=".65" stop-color="#c3c7cd"/><stop offset="1" stop-color="#969ba3"/></radialGradient>'
       '<radialGradient id="xr-knob" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#ffffff"/><stop offset=".7" stop-color="#cdd1d6"/><stop offset="1" stop-color="#8f949b"/></radialGradient>'
       '<radialGradient id="xr-cap" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#6a6a6a"/><stop offset=".6" stop-color="#1c1c1c"/><stop offset="1" stop-color="#050505"/></radialGradient></defs>\n'
       '<g class="xr-parts">\n' + "\n".join(parts_svg) + '\n</g>\n'
       '<g class="xr-wires">\n' + "\n".join(wires_svg) + '\n</g>\n'
       '<g class="xr-labels" aria-hidden="true">\n' + "\n".join(LAB) + '\n</g>\n</svg>')

section = svg  # the flat drawing; the section around it (2.1 The arm in 3D) is written by hand in tryit.html
with open(os.path.join(HERE, "xray_section.html"), "w", encoding="utf-8") as f:
    f.write(section)

# ---------------------------------------------------------------- the data tables the script reads
wires_js = {x["id"]: dict(n=x["name"], t=x["text"]) for x in W}
parts_js = {k: dict(n=v["name"], t=v["text"]) for k, v in P.items()}
traces = {
  "btn": dict(n="Press the button", t="Pin 2 drops to 0, the chip spells out the new knobs line on pin 1, the divider brings it down to 3.3 V for D5, the sender turns it into angles and sends them over WiFi, and the servo board puts a shorter pulse on D7: servo 1 closes the claw. LED 11 lights on the way.",
              s=["btn-gnd", "btn-sig", "led11-sig", "led11-gnd", "tx-r1", "div-d5", "wifi", "s1-sig"]),
  "knob": dict(n="Turn knob 1", t="The wiper’s voltage reaches A2, the chip smooths it and puts the new line on pin 1, the divider drops it to 3.3 V, D5 reads it, the sender sends the angle over WiFi, and D6 changes its pulse: servo 2 lifts the arm. LED 13 follows the knob.",
               s=["k1-5v", "k1-gnd", "k1-wiper", "led13-sig", "led13-gnd", "tx-r1", "div-d5", "wifi", "s2-sig"]),
  "stick": dict(n="Push the joystick", t="VRx reaches A0, the line on pin 1 carries a speed, the sender sends it over WiFi, and the servo board fires D1, D2, D5 and D0 in turn; the driver switches the motor’s coils and the base turns. LED 10 brightens with the push.",
                s=["js-5v", "js-gnd", "js-x", "led10-sig", "led10-gnd", "tx-r1", "div-d5", "wifi", "in1", "in2", "in3", "in4", "motor"]),
  "power": dict(n="Where the power goes", t="Three supplies. The phone charger feeds the Leonardo, and through the red wire the sender too. The 1 A charger feeds the servo board and both servos. The BreadVolt feeds only the motor’s driver, so the motor’s 200 mA never lands on the servo board’s USB.",
                s=["leo-usb", "leo-5v", "rail-5v", "k2-5v", "js-5v", "k1-5v", "snd-5v", "vb-usb", "sv-5v", "bv-in", "rail-5vr", "drv-5v"]),
  "gnd": dict(n="One ground on each side", t="Every voltage is measured against ground, so everything on a side must share one: the controls, the LEDs, the divider and the sender on the left; the board, the servos, the driver and the BreadVolt on the right. The two grounds never meet, because only WiFi crosses.",
              s=["leo-gnd", "rail-gnd", "btn-gnd", "k2-gnd", "js-gnd", "k1-gnd", "led11-gnd", "led9-gnd", "led10-gnd", "led13-gnd", "div-gnd", "snd-gnd", "vb-gnd", "rail-gndr", "sv-gnd", "drv-gnd"]),
}
data = ("  var WIRES = " + json.dumps(wires_js, ensure_ascii=False) + ";\n" +
        "  var PARTS = " + json.dumps(parts_js, ensure_ascii=False) + ";\n" +
        "  var TRACES = " + json.dumps(traces, ensure_ascii=False) + ";\n")
with open(os.path.join(HERE, "xray_data.js"), "w", encoding="utf-8") as f:
    f.write(data)
def fill(js_path):
    js = open(js_path, encoding="utf-8").read()
    a = js.index("  // DATA START\n") + len("  // DATA START\n"); b = js.index("  // DATA END")
    open(js_path, "w", encoding="utf-8", newline="").write(js[:a] + data + js[b:])
if os.path.exists(os.path.join(HERE, "xray.js")):
    fill(os.path.join(HERE, "xray.js"))
print("wires", len(W), "parts", len(P), "svg bytes", len(svg))

if "--update" in sys.argv:
    tryit = os.path.join(SITE, "tryit.html")
    html = open(tryit, encoding="utf-8").read()
    a = html.index('<svg id="xr-svg"'); b = html.index("</svg>", a) + len("</svg>")
    html = html[:a] + section + html[b:]
    open(tryit, "w", encoding="utf-8", newline="").write(html)
    if SITE != HERE: fill(os.path.join(SITE, "xray.js"))
    print("tryit.html and xray.js updated")
