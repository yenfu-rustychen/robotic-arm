# The README's animated drawings, in a light and a dark version each (GitHub picks one by the reader's theme):
#   readme/banner-light.svg, banner-dark.svg  the arm mark doing its pick-up loop, the title and the opening line
#   readme/chain-light.svg,  chain-dark.svg   how a move travels: controls -> Leonardo -> sender ~WiFi~ servo board -> motors
# Plain SVG with SMIL animation, so it plays inside an <img> on GitHub; no scripts, no web fonts.
# Run: python tools/readme/make_svgs.py   (from the site folder)
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "readme")
os.makedirs(OUT, exist_ok=True)

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', 'Cascadia Mono', Consolas, 'Liberation Mono', monospace"

THEMES = {
    "light": dict(fg="#0b0d12", muted="#5a6272", accent="#2f5de0", box="#ffffff", line="#d0d6e0", amber="#d99a1c", red="#d64545", soft="#eef2fc"),
    "dark":  dict(fg="#e6edf3", muted="#8b949e", accent="#7c9ff0", box="#161b22", line="#30363d", amber="#e3b341", red="#f06b6b", soft="#1a2440"),
}

# The arm mark from the site's nav (viewBox 160 110 780 800) and its pick-up loop, the same keys as site.js.
PIV = {"sh": (462, 712), "el": (308, 415), "wr": (670, 281), "jt": (715, 262), "jb": (715, 300)}
KT = [0, .16, .22, .3, .36, .56, .62, .68, .74, .9, 1]
ANG = {"sh": [0, 7, 7, 7, 7, -5, -5, -5, -5, 0, 0], "el": [0, 16, 16, 16, 16, -12, -12, -12, -12, 0, 0],
       "wr": [0, -14, -14, -14, -14, 10, 10, 10, 10, 0, 0], "jt": [0, -6, -6, 14, 14, 14, 14, -4, -4, 0, 0]}
ANG["jb"] = [-a for a in ANG["jt"]]


def turn(key, dur="6s"):
    cx, cy = PIV[key]
    vals = ";".join("%g %d %d" % (a, cx, cy) for a in ANG[key])
    return ('<animateTransform attributeName="transform" type="rotate" dur="%s" repeatCount="indefinite" calcMode="spline" '
            'keyTimes="%s" values="%s" keySplines="%s"/>' % (dur, ";".join("%g" % k for k in KT), vals, ";".join(["0.65 0 0.35 1"] * (len(KT) - 1))))


def mark(x, y, size, color, dur="6s"):
    return ('<svg x="%g" y="%g" width="%g" height="%g" viewBox="160 110 780 800" overflow="visible"><g fill="%s">'
            '<path d="M329 796C345 739 402 696 480 696C558 696 615 739 631 796C661 798 681 811 681 835V870C681 889 660 897 631 897H329C300 897 279 889 279 870V835C279 811 299 798 329 796Z"/>'
            '<g>%s<path d="M269 515L389 476L524 704L389 737Z"/>'
            '<g>%s<path d="M355 324L624 234L655 328L406 420Z"/>'
            '<g>%s<circle cx="670" cy="281" r="75"/>'
            '<path d="M686 228L758 161Q773 146 793 152L878 175C896 180 904 195 899 212C895 229 881 237 863 232L793 214L736 267V281H686Z">%s</path>'
            '<path d="M686 281H736V291L792 340L862 319C879 314 895 323 899 339C904 356 894 372 879 377L792 403Q772 410 757 396L687 333Z">%s</path>'
            '</g></g>'
            '<path fill-rule="evenodd" d="M418 415A110 112 0 1 1 198 415A110 112 0 1 1 418 415ZM357 415A48 50 0 1 0 261 415A48 50 0 1 0 357 415Z"/>'
            '</g></g></svg>') % (x, y, size, size, color, turn("sh", dur), turn("el", dur), turn("wr", dur), turn("jt", dur), turn("jb", dur))


def banner(t):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 250" width="960" height="250" role="img" aria-label="Robotic Arm: a homemade controller that turns two servos and a stepper motor over WiFi">
<title>Robotic Arm</title>
{mark(18, 26, 190, t['accent'])}
<text x="250" y="78" font-family="{MONO}" font-size="15" letter-spacing="2.5" fill="{t['accent']}">CARDBOARD · TAPE · THREE BOARDS · WIFI</text>
<text x="246" y="148" font-family="{SANS}" font-size="72" font-weight="700" letter-spacing="-2" fill="{t['fg']}">Robotic Arm</text>
<text x="250" y="190" font-family="{SANS}" font-size="23" fill="{t['muted']}">A homemade controller that turns two servos and a stepper motor</text>
<text x="250" y="220" font-family="{SANS}" font-size="23" fill="{t['muted']}">over WiFi. No laptop in between.</text>
</svg>
"""


def fan(cx, cy, t, delay):
    """The WiFi symbol: a dot and three arcs that light one after another, over a board (never a line between boards)."""
    arcs = []
    for i, r in enumerate((10, 18, 26)):
        arcs.append(f'<path d="M{cx - r * .72:.1f} {cy - r * .69:.1f}A{r} {r} 0 0 1 {cx + r * .72:.1f} {cy - r * .69:.1f}" fill="none" stroke="{t["accent"]}" stroke-width="3.2" stroke-linecap="round" opacity=".25">'
                    f'<animate attributeName="opacity" values=".25;1;.25" keyTimes="0;.3;1" dur="1.6s" begin="{delay + i * .18:.2f}s" repeatCount="indefinite"/></path>')
    return f'<circle cx="{cx}" cy="{cy}" r="3.6" fill="{t["accent"]}"/>' + "".join(arcs)


def box(x, y, w, h, title, lines, t, glow_kt=None):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{t["box"]}" stroke="{t["line"]}" stroke-width="1.5">']
    if glow_kt:  # the box outline lights while the message is in it
        out.append(f'<animate attributeName="stroke" values="{t["line"]};{t["line"]};{t["accent"]};{t["accent"]};{t["line"]};{t["line"]}" keyTimes="{glow_kt}" dur="4s" repeatCount="indefinite"/>')
    out.append('</rect>')
    out.append(f'<text x="{x + 16}" y="{y + 32}" font-family="{SANS}" font-size="19" font-weight="700" fill="{t["fg"]}">{title}</text>')
    for i, l in enumerate(lines):
        out.append(f'<text x="{x + 16}" y="{y + 58 + i * 22}" font-family="{SANS}" font-size="16" fill="{t["muted"]}">{l}</text>')
    return "".join(out)


def dot(path_d, kt_start, kt_end, t, color=None):
    """A bright dot that runs along a wire during [kt_start, kt_end] of the 4 s cycle and is hidden otherwise."""
    c = color or t["accent"]
    return (f'<circle r="6" fill="{c}" opacity="0">'
            f'<animateMotion dur="4s" repeatCount="indefinite" path="{path_d}" keyPoints="0;0;1;1" keyTimes="0;{kt_start};{kt_end};1" calcMode="linear"/>'
            f'<animate attributeName="opacity" dur="4s" repeatCount="indefinite" values="0;0;1;1;0;0" keyTimes="0;{kt_start - .001:.3f};{kt_start};{kt_end};{kt_end + .001:.3f};1"/>'
            f'</circle>')


def chip(x, y, text, kt, t, anchor="middle"):
    """A message written out; it brightens while the dot carries it."""
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{MONO}" font-size="16" font-weight="600" fill="{t["fg"]}" opacity=".45">{text}'
            f'<animate attributeName="opacity" dur="4s" repeatCount="indefinite" values=".45;.45;1;1;.45;.45" keyTimes="{kt}"/></text>')


def chain(t):
    a, am = t["accent"], t["amber"]
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 420" width="960" height="420" role="img" '
         f'aria-label="How a move travels: the controls go into the Arduino Leonardo, which writes a line such as knobs 142 512 0 654 to the sender D1 mini; '
         f'the sender sends angles 25 90 0 over WiFi to the servo board D1 mini, which moves servo 1 (the claw), servo 2 (the arm) and the stepper (the base).">',
         '<title>How a move travels</title>']
    # row 1: controls -> Leonardo -> sender
    s.append(box(20, 78, 170, 104, "Controls", ["button, 2 knobs,", "joystick"], t))
    s.append(box(250, 78, 200, 104, "Arduino Leonardo", ["reads the controls,", "writes one line"], t, "0;.02;.04;.28;.3;1"))
    s.append(box(690, 78, 250, 104, "Sender D1 mini", ["turns the line into", "a WiFi message"], t, "0;.26;.28;.46;.48;1"))
    for i, yy in enumerate((104, 120, 136, 152)):
        s.append(f'<line x1="190" y1="{yy}" x2="250" y2="{yy}" stroke="{am}" stroke-width="2.6"/>')
    s.append(f'<line x1="450" y1="130" x2="690" y2="130" stroke="{am}" stroke-width="3"/>')
    s.append(chip(570, 116, "knobs 142 512 0 654", "0;.03;.05;.28;.32;1", t))
    s.append(f'<text x="570" y="154" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{t["muted"]}">pin 1 → D5 · 19200 baud</text>')
    s.append(dot("M450 130H690", .04, .27, t, am))
    # the WiFi hop: a fan over each board, and the message crosses with no wire
    s.append(fan(815, 66, t, 0))
    s.append(box(690, 268, 250, 104, "Servo board D1 mini", ["moves the servos", "and the stepper"], t, "0;.5;.52;.72;.74;1"))
    s.append(fan(815, 256, t, .8))
    s.append(chip(670, 222, "angles 25 90 0", "0;.44;.47;.62;.66;1", t, "end"))
    s.append(f'<text x="670" y="244" text-anchor="end" font-family="{MONO}" font-size="13" fill="{t["muted"]}">over WiFi · UDP port 4210</text>')
    s.append(dot("M815 184V228", .47, .55, t))
    # row 2: servo board -> motors (to the left)
    motors = [("Servo 1 · claw", "D7", 280), ("Servo 2 · arm", "D6", 320), ("Stepper · base", "ULN2003", 360)]
    for i, (name, pin, yy) in enumerate(motors):
        s.append(f'<line x1="540" y1="{yy - 6}" x2="690" y2="{yy - 6}" stroke="{am}" stroke-width="2.6"/>')
        s.append(f'<text x="615" y="{yy - 12}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{t["muted"]}">{pin}</text>')
        s.append(f'<rect x="330" y="{yy - 22}" width="210" height="32" rx="9" fill="{t["box"]}" stroke="{t["line"]}" stroke-width="1.5">'
                 f'<animate attributeName="fill" values="{t["box"]};{t["box"]};{t["soft"]};{t["soft"]};{t["box"]};{t["box"]}" keyTimes="0;{.74 + i * .02:.2f};{.76 + i * .02:.2f};.94;.97;1" dur="4s" repeatCount="indefinite"/>'
                 f'<animate attributeName="stroke" values="{t["line"]};{t["line"]};{a};{a};{t["line"]};{t["line"]}" keyTimes="0;{.74 + i * .02:.2f};{.76 + i * .02:.2f};.94;.97;1" dur="4s" repeatCount="indefinite"/></rect>')
        s.append(f'<text x="346" y="{yy - 1}" font-family="{SANS}" font-size="16" font-weight="600" fill="{t["fg"]}">{name}</text>')
        s.append(dot(f"M690 {yy - 6}H540", .6 + i * .03, .74 + i * .02, t, am))
    # the arm itself, bottom left: the mark picks up on the same rhythm
    s.append(mark(70, 262, 120, a, "4s"))
    s.append(f'<text x="130" y="404" text-anchor="middle" font-family="{SANS}" font-size="15" fill="{t["muted"]}">the arm moves</text>')
    s.append('</svg>\n')
    return "".join(s)


for name, t in THEMES.items():
    for kind, fn in (("banner", banner), ("chain", chain)):
        p = os.path.join(OUT, "%s-%s.svg" % (kind, name))
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(fn(t))
        print("wrote", os.path.relpath(p, os.path.join(HERE, "..", "..")), os.path.getsize(p), "bytes")
