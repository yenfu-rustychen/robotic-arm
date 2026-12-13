# Robotic Arm video script (about a minute and a half)

This is my robotic arm. A controller I built moves two servos and a motor over WiFi, with no laptop in between. An Arduino Leonardo reads two knobs, a joystick and a button, and each one has its own LED so I can see it working. The Leonardo sends the numbers down one wire to a second board, the sender. The Leonardo runs on 5 volts and the sender can only take 3.3, so three resistors lower the signal on the way. The sender checks the numbers and sends them over WiFi to the servo board. Every message ends with a check number, so if one gets messed up, the board just ignores it. The button turns servo one, the knob turns servo two, and the joystick spins the motor, faster the harder you push. If the messages stop for one second, the servos go back to the middle and the motor stops on its own. I learned three big things. Boards can use different voltages, so you have to check every wire between them. Power wires can be noisy: the WiFi chip made the knobs shake until I gave the sender its own power. And one blinking LED can tell you what is wrong before you even open the laptop. I put it all on a website: why I made it, every part with a photo, every wire, how it was built, and a Try it page where the whole thing runs in your browser. Four weeks, three boards, and no laptop needed. That's ServoBot.

## What to film while you say it

1. The servos and the motor moving, for the first and last lines.
2. A close-up of the Leonardo while you turn a knob, push the joystick and press the button.
3. The wire from the Leonardo to the sender, then the servo board.
4. Each control and the part it moves, one at a time.
5. The capacitor, the BreadVolt supply and the sender's blinking blue LED for the three things you learned.
6. A screen recording of the website: Introduction, Components, then a dial being dragged on the Try it page.
