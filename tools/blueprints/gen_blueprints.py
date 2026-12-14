#!/usr/bin/env python3
"""The part blueprints the Parts lightbox shows beside each photo (components.html).

    python tools/blueprints/gen_blueprints.py            writes blueprints/*.svg
    python tools/blueprints/gen_blueprints.py led sg90   only those

Isometric line drawings on blueprint teal. Every size comes from the part's datasheet
(sources in NOTES.txt). No drawing library: each part is boxes, cylinders, prisms and
rods in millimetres, projected here and drawn back to front. The labels and dimension
lines are laid out around the drawing; the title block sits bottom right.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "blueprints"))

C30, S30 = math.cos(math.pi / 6), 0.5
W, H = 800, 600
BG = (27, 102, 120)
WHITE, BLACK = (255, 255, 255), (0, 0, 0)


def mix(c, t, to=WHITE):
    return "#%02x%02x%02x" % tuple(int(round(a + (b - a) * t)) for a, b in zip(c, to))


BG_HEX = mix(BG, 0)
INK = "#eefafc"
HOLE = mix(BG, .5, BLACK)
# (top, left = the +y face, right = the +x face): light from the upper left
TONES = {
    "mid": (mix(BG, .15), mix(BG, .06), mix(BG, .14, BLACK)),
    "dark": (mix(BG, .12, BLACK), mix(BG, .22, BLACK), mix(BG, .32, BLACK)),
    "light": (mix(BG, .34), mix(BG, .24), mix(BG, .12)),
    "metal": (mix(BG, .24), mix(BG, .13), mix(BG, .04, BLACK)),
}
MONO = "IBM Plex Mono, Cascadia Mono, Consolas, monospace"
SANS = "Outfit, system-ui, Segoe UI, sans-serif"


def pr(p):
    x, y, z = p
    return ((x - y) * C30, (x + y) * S30 - z)


def add(p, q):
    return (p[0] + q[0], p[1] + q[1], p[2] + q[2])


def hull(pts):
    pts = sorted(set((round(u, 4), round(v, 4)) for u, v in pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def circ(c, r, axis, t):
    a, b = r * math.cos(t), r * math.sin(t)
    x, y, z = c
    if axis == "z":
        return (x + a, y + b, z)
    if axis == "x":
        return (x, y + a, z + b)
    return (x + a, y, z + b)


def ring(c, r, axis="z", n=72):
    return [circ(c, r, axis, 2 * math.pi * i / n) for i in range(n)]


def arc(c, r, axis, t0, t1, n=40):
    return [circ(c, r, axis, t0 + (t1 - t0) * i / n) for i in range(n + 1)]


VIS0, VIS1 = -math.pi / 4, 3 * math.pi / 4      # the half of a ring that faces the viewer


def stadium_xy(c1, r1, c2, r2, n=48):
    """Footprint of two circles joined by tangents (a servo horn, a stepper flange), in order."""
    pts = [(c1[0] + r1 * math.cos(2 * math.pi * i / n), c1[1] + r1 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    pts += [(c2[0] + r2 * math.cos(2 * math.pi * i / n), c2[1] + r2 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return hull(pts)


class Solid:
    def __init__(self, pts3, els, seq):
        xs, ys, zs = zip(*pts3)
        self.bb = (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))
        self.els, self.seq = els, seq


def before(a, b, e=1e-6):
    A, B = a.bb, b.bb
    return A[3] <= B[0] + e or A[4] <= B[1] + e or A[5] <= B[2] + e


class BP:
    def __init__(self, slug, title, spec):
        self.slug, self.title, self.spec = slug, title, spec
        self.solids, self.labels, self.dims, self.over = [], [], [], []
        self.area = (400, 262, 420, 370)       # centre x, centre y, width, height the drawing may fill
        self.lx, self.rx = 182, 618             # label columns: left text ends here, right text starts here
        self.sheet = ""

    # ---- solids -------------------------------------------------------------------------------
    def solid(self, pts3, els):
        s = Solid(pts3, els, len(self.solids))
        self.solids.append(s)
        return s

    def box(self, x, y, z, dx, dy, dz, tone="mid", sw=1.2):
        x1, y1, z1 = x + dx, y + dy, z + dz
        t, l, r = TONES[tone]
        top = [pr(p) for p in ((x, y, z1), (x1, y, z1), (x1, y1, z1), (x, y1, z1))]
        rgt = [pr(p) for p in ((x1, y, z), (x1, y1, z), (x1, y1, z1), (x1, y, z1))]
        lft = [pr(p) for p in ((x, y1, z), (x1, y1, z), (x1, y1, z1), (x, y1, z1))]
        return self.solid([(x, y, z), (x1, y1, z1)], [("poly", lft, l, sw), ("poly", rgt, r, sw), ("poly", top, t, sw)])

    def cyl(self, c, r, h, axis="z", tone="mid", r2=None, sw=1.2, cap=True, op=1.0):
        r2 = r if r2 is None else r2
        e = {"x": (h, 0, 0), "y": (0, h, 0), "z": (0, 0, h)}[axis]
        c2 = add(c, e)
        A, B = ring(c, r, axis), ring(c2, r2, axis)
        t, l, rr = TONES[tone]
        els = [("poly", hull([pr(p) for p in A + B]), l if axis == "z" else t, sw, op)]
        if cap:
            els.append(("poly", [pr(p) for p in B], {"z": t, "x": rr, "y": l}[axis], sw, op))
        return self.solid(A + B, els)

    def lathe(self, c, prof, tone="mid", sw=1.2, cap=False, op=1.0):
        """Round body about a vertical axis: prof = [(height, radius), ...] from c upward."""
        rings = [ring(add(c, (0, 0, h)), max(r, 1e-3)) for h, r in prof]
        pts = [p for rg in rings for p in rg]
        t, l, _ = TONES[tone]
        els = [("poly", hull([pr(p) for p in pts]), l, sw, op)]
        if cap:
            els.append(("poly", [pr(p) for p in rings[-1]], t, sw, op))
        return self.solid(pts, els)

    def prism(self, xy, z0, h, tone="mid", sw=1.2):
        A = [(x, y, z0) for x, y in xy]
        B = [(x, y, z0 + h) for x, y in xy]
        t, l, _ = TONES[tone]
        return self.solid(A + B, [("poly", hull([pr(p) for p in A + B]), l, sw), ("poly", [pr(p) for p in B], t, sw)])

    def rod(self, pts, w, tone="metal"):
        r = w / 2
        ext = [add(p, (dx, dy, dz)) for p in pts for dx in (-r, r) for dy in (-r, r) for dz in (-r, r)]
        return self.solid(ext, [("rod", [pr(p) for p in pts], w, TONES[tone][1])])

    # ---- marks on a solid ---------------------------------------------------------------------
    @staticmethod
    def hole(c, r, fill=HOLE, sw=0.8):
        return ("ell", pr(c), r, fill, sw)

    @staticmethod
    def line(pts, sw=1.0, dash=None, op=1.0):
        return ("line", [pr(p) for p in pts], sw, dash, op)

    @staticmethod
    def face(pts, fill, sw=1.0, op=1.0):
        return ("poly", [pr(p) for p in pts], fill, sw, op)

    @staticmethod
    def text(p, s, size, plane="x", anchor="middle", font=MONO, weight=500, op=.9):
        return ("ftext", pr(p), s, size, plane, anchor, font, weight, op)

    # ---- annotation ---------------------------------------------------------------------------
    def label(self, p, main, sub=(), side="l"):
        self.labels.append((p, main, [sub] if isinstance(sub, str) else list(sub), side))

    def dim(self, p1, p2, q1, q2, text):
        self.dims.append((p1, p2, q1, q2, text))

    def dimo(self, p1, p2, off, text):
        self.dim(p1, p2, add(p1, off), add(p2, off), text)

    # ---- output -------------------------------------------------------------------------------
    def ordered(self):
        S = self.solids
        n = len(S)
        succ = [[] for _ in range(n)]
        indeg = [0] * n
        for i in range(n):
            for j in range(i + 1, n):
                ij, ji = before(S[i], S[j]), before(S[j], S[i])
                if ij and not ji:
                    succ[i].append(j); indeg[j] += 1
                elif ji and not ij:
                    succ[j].append(i); indeg[i] += 1
        out, ready = [], sorted(i for i in range(n) if indeg[i] == 0)
        while ready:
            i = ready.pop(0)
            out.append(S[i])
            for j in succ[i]:
                indeg[j] -= 1
                if indeg[j] == 0:
                    ready.append(j); ready.sort()
        if len(out) < n:                       # a cycle: fall back to insertion order for the rest
            done = {id(s) for s in out}
            out += [s for s in S if id(s) not in done]
        return out

    def svg(self):
        order = self.ordered()
        pts = []
        for s in order:
            for e in s.els:
                if e[0] in ("poly", "line", "rod"):
                    pts += e[1]
                elif e[0] == "ell":
                    pts.append(e[1])
        for p1, p2, q1, q2, _ in self.dims:
            pts += [pr(q1), pr(q2)]
        u0, u1 = min(p[0] for p in pts), max(p[0] for p in pts)
        v0, v1 = min(p[1] for p in pts), max(p[1] for p in pts)
        cx, cy, aw, ah = self.area
        k = min(aw / (u1 - u0), ah / (v1 - v0))
        ox, oy = cx - k * (u0 + u1) / 2, cy - k * (v0 + v1) / 2

        def T(q):
            return (ox + k * q[0], oy + k * q[1])

        def P(q):
            return "%.1f,%.1f" % T(q)

        def pts_attr(lst):
            return " ".join(P(q) for q in lst)

        o = []
        o.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-label="Blueprint of the %s, sizes in millimetres">' % (W, H, esc(self.title.title())))
        o.append('<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG_HEX))
        g = []
        for x in range(20, W, 20):
            g.append('<path d="M%d 10V%d" stroke-opacity="%s"/>' % (x, H - 10, ".12" if x % 100 == 0 else ".055"))
        for y in range(20, H, 20):
            g.append('<path d="M10 %dH%d" stroke-opacity="%s"/>' % (y, W - 10, ".12" if y % 100 == 0 else ".055"))
        o.append('<g stroke="%s" stroke-width="1">%s</g>' % (INK, "".join(g)))
        o.append('<rect x="10.5" y="10.5" width="%d" height="%d" fill="none" stroke="%s" stroke-opacity=".55"/>' % (W - 21, H - 21, INK))

        o.append('<g stroke="%s" stroke-linejoin="round" stroke-linecap="round">' % INK)
        for s in order:
            for e in s.els:
                o.append(self.el(e, T, P, pts_attr, k))
        for e in self.over:
            o.append(self.el(e, T, P, pts_attr, k))
        o.append("</g>")

        o += self.render_dims(T)
        o += self.render_labels(T)
        o += self.title_block()
        o.append("</svg>")
        return "\n".join(x for x in o if x)

    def el(self, e, T, P, pts_attr, k):
        kind = e[0]
        if kind == "poly":
            _, q, fill, sw = e[:4]
            op = e[4] if len(e) > 4 else 1.0
            extra = ' fill-opacity="%.2f"' % op if op < 1 else ""
            return '<polygon points="%s" fill="%s" stroke-width="%.2f"%s/>' % (pts_attr(q), fill, sw, extra)
        if kind == "line":
            _, q, sw, dash, op = e
            extra = (' stroke-dasharray="%s"' % dash if dash else "") + (' stroke-opacity="%.2f"' % op if op < 1 else "")
            return '<polyline points="%s" fill="none" stroke-width="%.2f"%s/>' % (pts_attr(q), sw, extra)
        if kind == "band":
            _, q, w = e
            return '<polyline points="%s" fill="none" stroke-width="%.2f" stroke-linecap="butt"/>' % (pts_attr(q), w * k)
        if kind == "rod":
            _, q, w, fill = e
            a = pts_attr(q)
            return ('<polyline points="%s" fill="none" stroke-width="%.2f"/>' % (a, w * k + 2.2) +
                    '<polyline points="%s" fill="none" stroke="%s" stroke-width="%.2f"/>' % (a, fill, max(w * k - 0.2, 0.6)))
        if kind == "ell":
            _, c, r, fill, sw = e
            x, y = T(c)
            return '<ellipse cx="%.1f" cy="%.1f" rx="%.2f" ry="%.2f" fill="%s" stroke-width="%.2f"/>' % (x, y, r * math.sqrt(2) * C30 * k, r * math.sqrt(2) * S30 * k, fill, sw)
        if kind == "holes":
            _, centres, half, fill = e
            d = []
            corners = [pr((-half, -half, 0)), pr((half, -half, 0)), pr((half, half, 0)), pr((-half, half, 0))]
            for c in centres:
                x, y = T(c)
                q = ["%.1f %.1f" % (x + k * cu, y + k * cv) for cu, cv in corners]
                d.append("M%sL%sL%sL%sZ" % tuple(q))
            return '<path d="%s" fill="%s" stroke="none"/>' % ("".join(d), fill)
        if kind == "ftext":
            _, c, s, size, plane, anchor, font, weight, op = e
            x, y = T(c)
            ax = {"x": (C30, S30, -C30, S30), "-y": (C30, -S30, C30, S30),
                  "side-x": (C30, S30, 0, 1), "side-y": (C30, -S30, 0, 1)}[plane]
            m = "matrix(%.4f %.4f %.4f %.4f %.1f %.1f)" % (ax[0] * k, ax[1] * k, ax[2] * k, ax[3] * k, x, y)
            return ('<text transform="%s" font-family="%s" font-size="%.2f" font-weight="%d" text-anchor="%s" fill="%s" fill-opacity="%.2f" stroke="none">%s</text>'
                    % (m, font, size, weight, anchor, INK, op, esc(s)))
        raise ValueError(kind)

    def render_dims(self, T):
        o = ['<g stroke="%s" stroke-width="1" fill="%s">' % (INK, INK)]
        for p1, p2, q1, q2, text in self.dims:
            a, b, qa, qb = T(pr(p1)), T(pr(p2)), T(pr(q1)), T(pr(q2))
            for s, q in ((a, qa), (b, qb)):
                dx, dy = q[0] - s[0], q[1] - s[1]
                L = math.hypot(dx, dy)
                if L < 1:
                    continue
                ux, uy = dx / L, dy / L
                o.append('<path d="M%.1f %.1fL%.1f %.1f" stroke-opacity=".7"/>' % (s[0] + ux * 3, s[1] + uy * 3, q[0] + ux * 5, q[1] + uy * 5))
            dx, dy = qb[0] - qa[0], qb[1] - qa[1]
            L = math.hypot(dx, dy)
            ux, uy = dx / L, dy / L
            o.append('<path d="M%.1f %.1fL%.1f %.1f"/>' % (qa[0], qa[1], qb[0], qb[1]))
            for (tx, ty), sgn in ((qa, 1), (qb, -1)):
                bx, by = tx + sgn * ux * 8, ty + sgn * uy * 8
                o.append('<path d="M%.1f %.1fL%.1f %.1fL%.1f %.1fZ" stroke="none"/>' % (tx, ty, bx - uy * 2.8, by + ux * 2.8, bx + uy * 2.8, by - ux * 2.8))
            ang = math.degrees(math.atan2(dy, dx))
            if ang > 90:
                ang -= 180
            elif ang <= -90:
                ang += 180
            mx, my = (qa[0] + qb[0]) / 2, (qa[1] + qb[1]) / 2
            wtxt = len(text) * 7.3 + 10
            o.append('<g transform="translate(%.1f %.1f) rotate(%.1f)"><rect x="%.1f" y="-8" width="%.1f" height="16" fill="%s" stroke="none"/>'
                     '<text y="4.3" font-family="%s" font-size="12" text-anchor="middle" stroke="none">%s</text></g>'
                     % (mx, my, ang, -wtxt / 2, wtxt, BG_HEX, MONO, esc(text)))
        o.append("</g>")
        return o

    def render_labels(self, T):
        o = ['<g fill="%s">' % INK]
        for side in "lr":
            L = [(T(pr(p)), main, sub) for p, main, sub, sd in self.labels if sd == side]
            L.sort(key=lambda t: t[0][1])
            top, bottom = 40, (566 if side == "l" else 488)
            ys, prev = [], top
            for (ax, ay), main, sub in L:
                y = max(ay + 4.5, prev + 11)
                ys.append(y)
                prev = y + 4 + 14 * len(sub) + 16
            over = (ys[-1] + 4 + 14 * len(L[-1][2])) - bottom if ys else 0
            if over > 0:                                   # push the stack back up from the bottom
                limit = bottom
                for i in range(len(ys) - 1, -1, -1):
                    hgt = 4 + 14 * len(L[i][2])
                    ys[i] = min(ys[i], limit - hgt)
                    limit = ys[i] - 11 - 16
            for ((ax, ay), main, sub), y in zip(L, ys):
                ly = y - 4.5
                if side == "l":
                    tx, ex, anchor = self.lx, self.lx + 24, "end"
                    lead = (self.lx + 7, ly)
                else:
                    tx, ex, anchor = self.rx, self.rx - 24, "start"
                    lead = (self.rx - 7, ly)
                width = max([len(main) * 8.3] + [len(s) * 6.9 for s in sub])
                if (side == "l" and tx - width < 16) or (side == "r" and tx + width > W - 16):
                    print("  ! label too wide on %s: %s" % (self.slug, main))
                o.append('<polyline points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="%s" stroke-width="1" stroke-dasharray="4 3" stroke-opacity=".85"/>'
                         % (ax, ay, ex, ly, lead[0], lead[1], INK))
                o.append('<circle cx="%.1f" cy="%.1f" r="2.6"/>' % (ax, ay))
                o.append('<text x="%.1f" y="%.1f" font-family="%s" font-size="13" font-weight="500" letter-spacing=".5" text-anchor="%s">%s</text>' % (tx, y, MONO, anchor, esc(main)))
                for i, s in enumerate(sub):
                    o.append('<text x="%.1f" y="%.1f" font-family="%s" font-size="11" fill-opacity=".72" text-anchor="%s">%s</text>' % (tx, y + 15 + 14 * i, MONO, anchor, esc(s)))
        o.append("</g>")
        return o

    def title_block(self):
        x0, y0, x1, y1 = 496, 506, 780, 580
        return [
            '<g fill="%s">' % INK,
            '<rect x="%d.5" y="%d.5" width="%d" height="%d" fill="%s" stroke="%s" stroke-opacity=".7"/>' % (x0, y0, x1 - x0, y1 - y0, BG_HEX, INK),
            '<text x="%d" y="%d" font-family="%s" font-size="19" font-weight="600" letter-spacing=".3">%s</text>' % (x0 + 12, y0 + 25, SANS, esc(self.title)),
            '<text x="%d" y="%d" font-family="%s" font-size="10.5" fill-opacity=".8">%s</text>' % (x0 + 12, y0 + 43, MONO, esc(self.spec)),
            '<path d="M%d %d.5H%d" stroke="%s" stroke-opacity=".5"/>' % (x0, y0 + 53, x1, INK),
            '<text x="%d" y="%d" font-family="%s" font-size="9.5" fill-opacity=".65" letter-spacing=".4">ROBOTIC ARM · SIZES IN MM</text>' % (x0 + 12, y1 - 7, MONO),
            '<text x="%d" y="%d" font-family="%s" font-size="9.5" fill-opacity=".65" letter-spacing=".4" text-anchor="end">%s</text>' % (x1 - 12, y1 - 7, MONO, esc(self.sheet)),
            "</g>",
        ]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


P254 = 2.54


# ================================================================================================
def leonardo():
    d = BP("leonardo", "ARDUINO LEONARDO", "ATMEGA32U4 · 16 MHZ · 5 V LOGIC")
    d.area = (400, 262, 440, 370)
    L, Wd, t = 68.6, 53.3, 1.6
    pcb = d.box(0, 0, 0, L, Wd, t)
    for hx, hy in ((54.6, 50.8), (53.3, 2.5), (2.5, 45.7), (2.5, 17.8)):
        pcb.els += [d.hole((hx, hy, t), 1.9, TONES["mid"][0]), d.hole((hx, hy, t), 1.6)]

    def female(x0, y0, n):
        b = d.box(x0, y0, t, n * P254, P254, 8.5, "dark")
        for i in range(n):
            c = (x0 + P254 * (i + .5), y0 + P254 / 2, t + 8.5)
            b.els.append(d.face([add(c, (-.45, -.45, 0)), add(c, (.45, -.45, 0)), add(c, (.45, .45, 0)), add(c, (-.45, .45, 0))], HOLE, .6))
    female(3.8, 0.9, 8)          # digital 7..0
    female(25.9, 0.9, 10)        # digital 13..8, GND, AREF, SDA, SCL
    female(3.6, 49.9, 6)         # analog A5..A0
    female(21.6, 49.9, 8)        # power

    # ICSP, 2 x 3 male pins at the far end
    d.box(2.0, 22.2, t, 5.08, 7.62, 2.5, "dark")
    for i in range(2):
        for j in range(3):
            d.rod([(3.27 + P254 * i, 23.47 + P254 * j, t + 2.5), (3.27 + P254 * i, 23.47 + P254 * j, t + 8.3)], .64)

    chip = d.box(29, 21, t, 10, 10, 1.2, "dark")
    chip.els.append(d.text((34, 26.4, t + 1.2), "ATMEGA32U4", 1.3, op=.8))
    for i in range(11):
        chip.els.append(d.line([(29.75 + .8 * i + .4, 31, t + .6), (29.75 + .8 * i + .4, 32, t)], .8))
        chip.els.append(d.line([(39, 21.75 + .8 * i + .4, t + .6), (40, 21.75 + .8 * i + .4, t)], .8))

    d.box(58.5, 4.5, t, 6, 4, 1.5, "metal")
    d.cyl((61.5, 6.5, t + 1.5), 1.3, .9, tone="dark")

    usb = d.box(64.6, 14.6, t, 5.0, 7.6, 2.6, "metal")
    usb.els.append(d.face([(69.6, 15.6, t + .6), (69.6, 21.2, t + .6), (69.6, 21.2, t + 2.0), (69.6, 15.6, t + 2.0)], HOLE, .8))
    jack = d.box(56.4, 40, t, 14, 9, 11, "dark")
    jack.els += [d.face(ring((70.4, 44.5, t + 5.5), 3.1, "x"), HOLE, .9),
                 d.face(ring((70.4, 44.5, t + 5.5), 1.0, "x"), TONES["metal"][0], .8)]

    d.label((67, 18.4, t + 2.6), "MICRO-USB", ["POWER AND CODE"], "r")
    d.label((70.4, 44.5, t + 9.5), "DC JACK", ["7–12 V, NOT USED"], "r")
    d.label((61.5, 6.5, t + 2.4), "RESET", [], "r")
    d.label((34, 26, t + 1.2), "ATMEGA32U4", ["16 MHZ, USB BUILT IN"], "r")
    d.label((14, 2.2, t + 8.5), "DIGITAL PINS", ["D0–D13, 7 WITH PWM"], "l")
    d.label((11, 51.2, t + 8.5), "ANALOG IN", ["A0–A5"], "l")
    d.label((31.8, 51.2, t + 8.5), "POWER PINS", ["5V · 3.3V · GND · VIN"], "l")
    d.dimo((0, Wd, 0), (L, Wd, 0), (0, 9, 0), "68.6")
    d.dimo((0, 0, 0), (0, Wd, 0), (-9, 0, 0), "53.3")
    return d


def d1mini():
    d = BP("d1-mini", "WEMOS D1 MINI", "ESP8266 · WIFI · 3.3 V LOGIC")
    L, Wd, t = 34.2, 25.6, 1.0
    pcb = d.box(0, 0, 0, L, Wd, t)
    xs = [8.2 + P254 * i for i in range(8)]
    back = ["RST", "A0", "D0", "D5", "D6", "D7", "D8", "3V3"]
    front = ["TX", "RX", "D1", "D2", "D3", "D4", "G", "5V"]
    for row, y, ty in ((back, 1.6, 3.9), (front, 24.0, 22.6)):
        for x, name in zip(xs, row):
            pcb.els += [d.hole((x, y, t), .95, TONES["light"][0], .7), d.hole((x, y, t), .45)]
            pcb.els.append(d.text((x, ty, t), name, 1.05, op=.75))
    mod = d.box(0.6, 4.8, t, 24, 16, .8, "dark")
    zig = [(1.4, 6.4)]
    for i in range(6):
        x = 1.4 + i * 1.1
        zig += [(x, 6.4 if i % 2 == 0 else 19.2), (x + 1.1, 6.4 if i % 2 == 0 else 19.2)]
    mod.els.append(d.line([(x, y, t + .8) for x, y in zig], 1.1))
    can = d.box(9, 6.8, t + .8, 15, 12, 2.4, "metal")
    can.els.append(d.text((16.5, 11.6, t + 3.2), "ESP8266", 1.6, op=.75))
    can.els.append(d.text((16.5, 14.2, t + 3.2), "WI-FI", 1.3, op=.6))
    usb = d.box(28, 8.8, t, 7, 8.9, 3.2, "metal")
    usb.els.append(d.face([(35, 9.9, t + .8), (35, 15.7, t + .8), (35, 16.3, t + 1.6), (35, 15.7, t + 2.4), (35, 9.9, t + 2.4), (35, 9.3, t + 1.6)], HOLE, .8))
    d.box(28.6, 1.4, t, 3.6, 3.0, 1.4, "metal")
    d.cyl((30.4, 2.9, t + 1.4), .9, .6, tone="dark")

    d.label((16.5, 12.8, t + 3.2), "ESP8266", ["WIFI, 80 MHZ, 4 MB"], "l")
    d.label((3.5, 12.8, t + .8), "PCB ANTENNA", ["2.4 GHZ"], "l")
    d.label((35, 12.8, t + 1.6), "USB-C", ["POWER AND CODE"], "r")
    d.label((30.4, 2.9, t + 2.0), "RESET", [], "r")
    d.label((xs[3], 24.0, t), "16 PINS, 3.3 V", ["D0–D8 · A0 · 5V · G"], "r")
    d.dimo((0, Wd, 0), (L, Wd, 0), (0, 7, 0), "34.2")
    d.dimo((0, 0, 0), (0, Wd, 0), (-7, 0, 0), "25.6")
    return d


def sg90():
    d = BP("sg90", "TOWER PRO SG90", "MICRO SERVO · 9 G · 1.8 KG·CM AT 4.8 V")
    Lc, Wc = 22.2, 11.8
    d.box(0, 0, 0, Lc, Wc, 15.9)
    tab = d.box(-5, 0, 15.9, 32.2, Wc, 2.5)
    tab.els += [d.hole((-2.6, Wc / 2, 18.4), 1.0), d.hole((24.8, Wc / 2, 18.4), 1.0)]
    top = d.box(0, 0, 18.4, Lc, Wc, 4.3)
    top.els.append(d.text((14.5, 9.8, 22.7), "SG90", 2.2, op=.6))
    d.cyl((5.9, 5.9, 22.7), 5.9, 4.0)
    d.cyl((13.0, 5.9, 22.7), 2.9, 2.3)
    d.cyl((5.9, 5.9, 26.7), 2.4, 2.0, tone="metal")
    horn = d.prism(stadium_xy((5.9, 5.9), 3.6, (20.4, 5.9), 2.1), 28.7, 1.5, "light")
    for i in range(6):
        horn.els.append(d.hole((10.2 + 1.9 * i, 5.9, 30.2), .42))
    hub = d.cyl((5.9, 5.9, 30.2), 3.0, 1.4, tone="light")
    hub.els.append(d.hole((5.9, 5.9, 31.6), .9))
    for y in (4.4, 5.9, 7.4):
        d.rod([(Lc, y, 2.6), (27, y, 2.6), (31, y, 1.6), (36, y, -1.5), (40, y, -3)], 1.15)

    d.label((13.4, 5.9, 30.2), "HORN", ["TURNS WITH THE SHAFT"], "r")
    d.label((5.9, 8.9, 31.6), "OUTPUT SHAFT", ["0° TO 180°"], "l")
    d.label((5.9, 11.8, 24.7), "GEARBOX", ["NYLON GEARS"], "l")
    d.label((-3.5, 11.8, 17.2), "MOUNTING TABS", ["2 MM SCREW HOLES"], "l")
    d.label((14, Wc, 8), "MOTOR + BOARD", ["READ THE PULSE WIDTH"], "l")
    d.label((34, 5.9, -.3), "3-WIRE LEAD", ["BROWN = GND", "RED = 5 V", "ORANGE = SIGNAL"], "r")
    d.dimo((0, Wc, 0), (Lc, Wc, 0), (0, 8, 0), "22.2")
    d.dimo((-5, 0, 18.4), (27.2, 0, 18.4), (0, -15, 0), "32.2")
    d.dimo((Lc, 0, 22.7), (Lc, Wc, 22.7), (7, 0, 0), "11.8")
    d.dimo((Lc, 0, 0), (Lc, 0, 22.7), (8, -8, 0), "22.7")
    return d


def stepper():
    d = BP("28byj-48", "28BYJ-48 + ULN2003", "5 V STEPPER · 4096 HALF-STEPS PER TURN")
    d.area = (400, 262, 440, 370)
    d.cyl((0, 0, 0), 14, 19, tone="metal")
    d.box(12.2, -8.5, 1, 5.4, 17, 16.5)
    ears = [(3.5 * math.cos(a), 17.5 * sg + 3.5 * math.sin(a)) for sg in (-1, 1) for a in [i * math.pi / 24 for i in range(48)]]
    fl = d.prism(hull([(14 * math.cos(a), 14 * math.sin(a)) for a in [i * math.pi / 36 for i in range(72)]] + ears), 19, .8, "metal")
    fl.els += [d.hole((0, -17.5, 19.8), 2.1), d.hole((0, 17.5, 19.8), 2.1)]
    d.cyl((-8, 0, 19.8), 4.6, 1.5, tone="metal")
    sh = d.cyl((-8, 0, 21.3), 2.5, 10, tone="light")
    sh.els += [d.line([(-10, 1.5, 31.3), (-6, 1.5, 31.3)], 1.0), d.line([(-10, -1.5, 31.3), (-6, -1.5, 31.3)], 1.0),
               d.line([(-6, 1.5, 23.3), (-6, 1.5, 31.3)], .8, op=.7)]
    for i, y in enumerate((-4, -2, 0, 2, 4)):
        d.rod([(17.6, y, 7), (22, y, 4.6), (27, y * 1.1, 4.4), (31.5, y * 1.25, 5.6)], 1.0)
    board = d.box(30, -16, 0, 35, 32, 1.6)
    for hx, hy in ((33, -13), (62, -13), (33, 13), (62, 13)):
        board.els.append(d.hole((hx, hy, 1.6), 1.5))
    for i, ch in enumerate("ABCD"):
        board.els.append(d.text((55.4, -7.5 + 5 * i + .6, 1.6), ch, 1.8))
    for i, nm in enumerate(("IN1", "IN2", "IN3", "IN4")):
        board.els.append(d.text((58.6, -3.81 + P254 * i + .45, 1.6), nm, 1.15, anchor="end"))
    board.els.append(d.text((58.6, 9.0 + .45, 1.6), "−", 1.6, anchor="end"))
    board.els.append(d.text((58.6, 11.54 + .45, 1.6), "+", 1.6, anchor="end"))
    sock = d.box(31.5, -6.25, 1.6, 5.8, 12.5, 7, "light")
    for i in range(5):
        y = -5.0 + 2.5 * i
        sock.els.append(d.face([(32.4, y - .7, 8.6), (36.4, y - .7, 8.6), (36.4, y + .7, 8.6), (32.4, y + .7, 8.6)], HOLE, .6))
    chip = d.box(40.5, -9.65, 2.1, 6.4, 19.3, 3.3, "dark")
    chip.els.append(d.text((43.9, 0, 5.4), "ULN2003", 1.6, plane="-y", op=.8))
    for i in range(8):
        y = -8.89 + P254 * i
        d.rod([(46.9, y, 3.0), (47.7, y, 3.0), (47.7, y, 1.6)], .5)
    for i in range(4):
        d.lathe((52.5, -7.5 + 5 * i, 1.6), [(0, 1.5), (2.6, 1.5), (3.4, 1.2), (3.9, .6), (4.1, 0)], "light")
    for y0, n in ((-5.08, 4), (7.73, 2)):
        d.box(60.23, y0, 1.6, P254, n * P254, 2.5, "dark")
        for i in range(n):
            d.rod([(61.5, y0 + P254 * (i + .5), 4.1), (61.5, y0 + P254 * (i + .5), 10.1)], .64)

    d.label((-8, 0, 31.3), "5 MM SHAFT", ["TWO FLATS, OFF CENTRE"], "l")
    d.label((0, 17.5, 19.8), "MOUNTING EARS", ["HOLES 35 MM APART"], "l")
    d.label((-4, 13.4, 9), "BODY Ø28", ["64:1 GEARS INSIDE"], "l")
    d.label((24, 0, 4.4), "5-WIRE LEAD", ["4 COILS + COMMON"], "l")
    d.label((43.7, -4, 5.4), "ULN2003", ["SWITCHES THE COILS"], "r")
    d.label((52.5, 7.5, 5.7), "LEDS A–D", ["ONE PER COIL"], "r")
    d.label((61.5, -1.27, 10.1), "IN1–IN4", ["FROM THE D1 MINI"], "r")
    d.label((61.5, 10.27, 10.1), "POWER PINS", ["5 V FROM THE BREADVOLT"], "r")
    d.dimo((30, 16, 0), (65, 16, 0), (0, 8, 0), "35")
    d.dimo((65, -16, 0), (65, 16, 0), (8, 0, 0), "32")
    return d


def potentiometer():
    d = BP("potentiometer", "POTENTIOMETER B10K", "10 KΩ LINEAR · 16 MM BODY · 3 LEGS")
    for y in (-5, 0, 5):
        x0 = math.sqrt(64 - y * y) - .3
        d.box(x0, y - 1, .6, 12 - x0, 2, .5, "metal")
    d.cyl((0, 0, 0), 8, 2.2, tone="mid")
    d.cyl((0, 0, 2.2), 8, 4.8, tone="metal")
    d.box(5.4, -.7, 7, 1.2, 1.4, 1.8, "metal")
    bush = d.cyl((0, 0, 7), 3.5, 7, tone="metal")
    for z in (8.2, 9.4, 10.6, 11.8, 13.0):
        bush.els.append(("line", [pr(p) for p in arc((0, 0, z), 3.5, "z", VIS0, VIS1)], .7, None, .8))
    sh = d.cyl((0, 0, 14), 3, 15, tone="light")
    for i in range(1, 9):
        a = VIS0 + (VIS1 - VIS0) * i / 9
        sh.els.append(d.line([circ((0, 0, 20), 3, "z", a), circ((0, 0, 29), 3, "z", a)], .6, op=.75))
    sh.els.append(d.face([(-3, -.55, 29), (3, -.55, 29), (3, .55, 29), (-3, .55, 29)], HOLE, .8))
    for y in (-5, 0, 5):
        d.rod([(11.6, y, .85), (12.6, y, .3), (12.6, y, -9)], .8)

    d.label((0, 0, 29), "SPLIT SHAFT", ["Ø6, KNURLED FOR A KNOB"], "l")
    d.label((0, 3.5, 11), "M7 BUSHING", ["A NUT CLAMPS IT"], "l")
    d.label((-5.66, 5.66, 4.5), "BODY Ø16", ["10 KΩ TRACK INSIDE"], "l")
    d.label((12.6, 0, -6), "MIDDLE LEG", ["WIPER: 0 TO 5 V"], "r")
    d.label((12.6, 5, -8), "OUTER LEGS", ["5 V AND GND"], "r")
    d.dim((-2.12, 2.12, 14), (-2.12, 2.12, 29), (-8.5, 8.5, 14), (-8.5, 8.5, 29), "15")
    d.dimo((12.6, -5, -9), (12.6, 5, -9), (0, 0, -4), "5 + 5")
    return d


def joystick():
    d = BP("joystick", "JOYSTICK MODULE HW-504", "TWO 10 KΩ POTS · 34 × 26 MM BOARD")
    L, Wd, t = 34, 26, 1.6
    pcb = d.box(0, 0, 0, L, Wd, t)
    for hx, hy in ((3.3, 3.3), (3.3, 22.7), (30.0, 3.3), (30.0, 22.7)):
        pcb.els += [d.hole((hx, hy, t), 2.0, TONES["light"][0], .7), d.hole((hx, hy, t), 1.6)]
    names = ["SW", "VRY", "VRX", "+5V", "GND"]
    ys = [7.92 + P254 * i for i in range(5)]
    for y, nm in zip(ys, names):
        pcb.els.append(d.text((30.4, y + .45, t), nm, 1.15, anchor="end"))
    d.box(5, 4, t, 18, 18, 10.9, "dark")
    d.box(8, 22, t, 12, 3.4, 9.4, "dark")
    d.box(23, 7, t, 3.4, 12, 9.4, "dark")
    d.cyl((14, 13, 12.5), 2.3, 3.5, tone="metal")
    cap = d.lathe((14, 13, 15.5), [(0, 7.5), (1.5, 10.5), (4.5, 11.6), (8, 11.1), (11.5, 9.2), (13.5, 6.4), (14.6, 3), (14.9, 0)], "mid")
    cap.els.append(("line", [pr(p) for p in ring((14, 13, 15.5 + 14.4), 3.6, "z")] + [pr(circ((14, 13, 29.9), 3.6, "z", 0))], .8, None, .7))
    d.box(31.5, 6.65, t, 2.5, 12.7, 2.5, "dark")
    for y in ys:
        d.rod([(33.8, y, 2.85), (41, y, 2.85)], .64)

    d.label((14, 13, 30.4), "THUMB CAP", ["PUSH IT ANY WAY"], "l")
    d.label((24.7, 13, 11), "VRX POT", ["LEFT–RIGHT, 0–1023"], "r")
    d.label((14, 23.7, 11), "VRY POT", ["UP–DOWN, 0–1023"], "l")
    d.label((6.5, 22, 7), "GIMBAL + SPRINGS", ["BACK TO THE MIDDLE"], "l")
    d.label((41, ys[2], 2.85), "5-PIN HEADER", ["GND +5V VRX VRY SW", "SW (CLICK) NOT USED"], "r")
    d.dimo((0, Wd, 0), (L, Wd, 0), (0, 8, 0), "34")
    return d


def push_button():
    d = BP("push-button", "PUSH BUTTON", "12 × 12 MM TACTILE SWITCH · ROUND CAP")
    for y in (3.5, 8.5):
        d.rod([(0, y, 1.2), (-.25, y, 1.0), (-.25, y, -3.8)], .7)
    d.box(0, 0, 0, 12, 12, 3.6, "dark")
    d.box(0, 0, 3.6, 12, 12, .3, "metal")
    d.lathe((6, 6, 3.9), [(0, 5.8), (5.2, 5.8), (5.9, 5.5), (6.3, 4.9)], "light", cap=True)
    for y in (3.5, 8.5):
        d.rod([(12, y, 1.2), (12.25, y, 1.0), (12.25, y, -3.8)], .7)

    d.label((6, 6, 10.2), "ROUND CAP", ["SNAPS ON THE PLUNGER"], "l")
    d.label((4, 12, 1.8), "SWITCH BODY", ["CLICKS WHEN PRESSED"], "l")
    d.label((12.25, 8.5, -3.8), "FOUR LEGS", ["EACH PAIR IS JOINED", "PRESS JOINS THE PAIRS"], "r")
    d.dimo((0, 12, 0), (12, 12, 0), (0, 6, -2), "12")
    d.dimo((12, 0, 3.9), (12, 12, 3.9), (6, 0, 0), "12")
    d.dimo((12.25, 3.5, -3.8), (12.25, 8.5, -3.8), (0, 0, -3.5), "5")
    return d


def led():
    d = BP("led", "5 MM LED", "CLEAR LENS · 20 MA MAX · 220 Ω IN SERIES")
    d.rod([(-1.27, 0, 0), (-1.27, 0, -15)], .5)
    d.rod([(1.27, 0, 0), (1.27, 0, -17)], .5)
    flat = [(x, y) for x, y in ((2.9 * math.cos(a), 2.9 * math.sin(a)) for a in [i * math.pi / 36 for i in range(72)]) if x > -2.55]
    c = math.sqrt(2.9 ** 2 - 2.55 ** 2)
    d.prism(hull(flat + [(-2.55, -c), (-2.55, c)]), 0, 1.0, "light")
    d.rod([(1.27, 0, 1.0), (1.27, 0, 5.2)], .5)
    d.rod([(-1.27, 0, 1.0), (-1.27, 0, 3.8)], .5)
    d.box(-2.0, -.3, 3.8, 1.6, .6, 1.5, "metal")
    body = d.lathe((0, 0, 1.0), [(0, 2.5), (5.1, 2.5), (5.9, 2.42), (6.6, 2.2), (7.1, 1.8), (7.45, 1.15), (7.6, 0)], "light", op=.42)
    body.els.insert(0, ("line", [pr(p) for p in ((1.27, 0, 5.2), (.6, 0, 6.3), (-.3, 0, 6.2), (-1.0, 0, 5.3))], .8, None, .9))

    d.label((0, 0, 8.6), "DOME LENS", ["SPREADS THE LIGHT"], "l")
    d.label((-1.3, 0, 5.3), "ANVIL", ["CATHODE (−), INSIDE"], "l")
    d.label((-2.55, .9, 1.0), "FLAT ON THE RIM", ["CATHODE SIDE"], "l")
    d.label((-1.27, 0, -13), "SHORTER LEG", ["CATHODE (−), TO GND"], "l")
    d.label((1.27, 0, 4.4), "POST", ["ANODE (+), INSIDE"], "r")
    d.label((1.27, 0, -15.5), "LONGER LEG", ["ANODE (+), VIA 220 Ω"], "r")
    r = 2.5 / math.sqrt(2)
    d.dim((-r, r, 6.1), (r, -r, 6.1), (-r, r, 11.4), (r, -r, 11.4), "Ø5")
    d.dim((-2.05, 2.05, 0), (-2.05, 2.05, 8.6), (-5.6, 5.6, 0), (-5.6, 5.6, 8.6), "8.6")
    d.dim((-1.27, 0, -15), (1.27, 0, -17), (-1.27, 0, -19.5), (1.27, 0, -19.5), "2.54")
    return d


def resistor():
    d = BP("resistor", "RESISTOR, 1/4 W", "AXIAL · ±5 % · THE BANDS GIVE THE VALUE")
    d.rod([(.3, 0, 0), (-1.6, 0, 0), (-1.93, 0, -.45), (-1.93, 0, -11)], .6)
    d.cyl((0, 0, 0), 1.25, 1.4, axis="x", tone="light")
    d.cyl((1.4, 0, 0), 1.1, 3.5, axis="x", tone="light")
    end = d.cyl((4.9, 0, 0), 1.25, 1.4, axis="x", tone="light")
    bands = []
    for x, r in ((.75, 1.25), (1.95, 1.1), (2.85, 1.1), (5.6, 1.25)):
        bands.append(("band", [pr(p) for p in arc((x, 0, 0), r + .01, "x", VIS0, VIS1)], .42))
    d.solids[-2].els += bands[1:3]
    d.solids[-3].els += bands[:1]
    end.els.append(bands[3])
    d.rod([(6.0, 0, 0), (7.9, 0, 0), (8.23, 0, -.45), (8.23, 0, -11)], .6)

    d.label((1.95, 0, 1.1), "COLOUR BANDS", ["RED RED BROWN = 220 Ω"], "l")
    d.label((3.6, .78, .78), "CARBON FILM BODY", ["Ø2.5, 1/4 W"], "l")
    d.label((5.6, 0, 1.25), "GOLD BAND", ["±5 %"], "r")
    d.label((8.23, 0, -8), "LEADS", ["BEND TO 10.16 MM", "= 4 BREADBOARD HOLES"], "r")
    d.dimo((0, 0, 1.25), (6.3, 0, 1.25), (0, 0, 2.6), "6.3")
    d.dimo((-1.93, 0, -11), (8.23, 0, -11), (0, 0, -2.4), "10.16")
    return d


def capacitor():
    d = BP("capacitor", "ELECTROLYTIC CAPACITOR", "1000 µF · 10 V · Ø10 × 16 MM")
    d.rod([(0, -2.5, 0), (0, -2.5, -14)], .6)
    d.rod([(0, 2.5, 0), (0, 2.5, -12)], .6)
    can = d.cyl((0, 0, 0), 5, 16, tone="metal")
    a0, a1 = math.radians(72), math.radians(108)
    stripe = [pr(p) for p in arc((0, 0, 15.0), 5.01, "z", a0, a1, 12)] + [pr(p) for p in arc((0, 0, 1.0), 5.01, "z", a1, a0, 12)]
    can.els.append(("poly", stripe, INK, .8, .22))
    for z in (3.5, 6.5, 9.5, 12.5):
        can.els.append(d.line([(-.7, 5.0, z), (.7, 5.0, z)], 1.8))
    for z in (14.6, 15.4):
        can.els.append(("line", [pr(p) for p in arc((0, 0, z), 5.0, "z", VIS0, VIS1)], .8, None, .75))
    can.els.append(("line", [pr(p) for p in ring((0, 0, 16), 4.2)] + [pr(circ((0, 0, 16), 4.2, "z", 0))], .8, None, .75))
    can.els += [d.line([(-3, 0, 16), (3, 0, 16)], 1.3), d.line([(0, -3, 16), (0, 3, 16)], 1.3)]

    d.label((0, 1.8, 16), "SAFETY VENT", ["OPENS IF OVERLOADED"], "l")
    d.label((0, 5, 8), "− STRIPE", ["MARKS THE − LEG"], "l")
    d.label((0, 2.5, -10), "SHORTER LEG = −", ["TO G"], "l")
    d.label((4.6, 1.95, 9), "ALUMINIUM CAN", ["VALUE PRINTED ON IT"], "r")
    d.label((0, -2.5, -13), "LONGER LEG = +", ["TO 5V"], "r")
    r = 5 / math.sqrt(2)
    d.dim((-r, r, 16), (r, -r, 16), (-r, r, 20.5), (r, -r, 20.5), "Ø10")
    d.dim((-r, r, 0), (-r, r, 16), (-r - 3.5, r + 3.5, 0), (-r - 3.5, r + 3.5, 16), "16")
    d.dim((0, -2.5, -14), (0, 2.5, -14), (0, -2.5, -17), (0, 2.5, -17), "5")
    return d


def breadvolt():
    d = BP("breadvolt", "SUNFOUNDER BREADVOLT", "5 V 1.5 A · 3.3 V 1 A · 52 × 32 × 24 MM")
    L, Wd, z0, t = 52, 32, 15, 1.6
    zt = z0 + t
    for x0 in (0, 46.92):
        for y0 in (1.73, 27.73):
            d.box(x0, y0, z0 - 2.5, 5.08, P254, 2.5, "dark")
            for dx in (1.27, 3.81):
                d.rod([(x0 + dx, y0 + 1.27, z0 - 2.5), (x0 + dx, y0 + 1.27, -4)], .64)
    d.cyl((1, 17, 7.6), 7.2, 50, axis="x", tone="mid")
    pcb = d.box(0, 0, z0, L, Wd, t, "dark")
    pcb.els.append(d.text((12, 15.5, zt), "BreadVolt", 3.4, font=SANS, weight=600, op=.7))
    for i, nm in enumerate(("3V3", "OFF", "5V")):
        pcb.els.append(d.text((8.4, 21.67 + P254 * i + .45, zt), nm, 1.25, anchor="start"))
        pcb.els.append(d.text((43.6, 21.67 + P254 * i + .45, zt), nm, 1.25, anchor="end"))
    pcb.els.append(d.text((39.6, 24.45, zt), "CHG", 1.2, anchor="start"))
    pcb.els.append(d.text((39.6, 27.95, zt), "PWR", 1.2, anchor="start"))
    d.box(19, -1.0, zt, 13.2, 14, 5.8, "metal")
    usbc = d.box(45.2, 9, zt, 7.4, 9, 3.2, "metal")
    usbc.els.append(d.face([(52.6, 10.6, zt + .9), (52.6, 16.4, zt + .9), (52.6, 16.9, zt + 1.6), (52.6, 16.4, zt + 2.3), (52.6, 10.6, zt + 2.3), (52.6, 10.1, zt + 1.6)], HOLE, .8))
    d.box(6, 1.5, zt, 8.6, 3.6, 3.5, "metal")
    d.box(9, 2.3, zt + 3.5, 2.6, 2.0, 1.5, "dark")
    for x0, cap_row in ((2.5, 2), (44.42, 1)):
        d.box(x0, 20.4, zt, 5.08, 7.62, 2.5, "dark")
        for row in range(3):
            if row == cap_row:
                continue
            for col in range(2):
                d.rod([(x0 + 1.27 + P254 * col, 21.67 + P254 * row, zt + 2.5), (x0 + 1.27 + P254 * col, 21.67 + P254 * row, zt + 8.3)], .64)
        d.box(x0, 20.4 + P254 * cap_row, zt + 2.5, 5.08, P254, 6.0, "light")
    d.box(37.2, 23.6, zt, 1.6, .8, .6, "light")
    d.box(37.2, 27.1, zt, 1.6, .8, .6, "light")

    d.label((52.6, 13.5, zt + 1.6), "USB-C IN", ["CHARGES THE CELL"], "r")
    d.label((25.6, 6, zt + 5.8), "USB-A OUT", ["5 V FOR A CABLE"], "l")
    d.label((10.3, 3.3, zt + 5.0), "ON / OFF", [], "l")
    d.label((5.04, 20.4 + P254 * 2.5, zt + 8.5), "J2 · J3 JUMPERS", ["3V3, OFF OR 5V", "FOR EACH SIDE"], "l")
    d.label((38, 24, zt + .6), "CHG · PWR LEDS", ["RED = CHARGING"], "r")
    d.label((30, 24.2, 7.6), "14500 CELL", ["3.7 V, 500 MAH"], "r")
    d.label((3.81, 29, -4), "RAIL PINS", ["INTO + AND − RAILS"], "l")
    d.dimo((0, 0, zt), (L, 0, zt), (0, -9, 0), "52")
    return d


def breadboard():
    d = BP("breadboard", "BREADBOARD, 830 POINTS", "165 × 55 MM · 2.54 MM PITCH")
    d.area = (432, 250, 480, 380)
    L, Wd, h = 165.1, 54.6, 8.5
    b = d.box(0, 0, 0, L, Wd, h, "light")
    cols = [3.81 + P254 * i for i in range(63)]
    rows = [13.33 + P254 * i for i in range(5)] + [31.11 + P254 * i for i in range(5)]
    rails = [8.89 + P254 * (i + i // 5) for i in range(50)]
    centres = [(x, y, h) for x in cols for y in rows] + [(x, y, h) for x in rails for y in (3.0, 5.54, 49.06, 51.6)]
    b.els.append(d.face([(1.5, 25.9, h), (163.6, 25.9, h), (163.6, 28.5, h), (1.5, 28.5, h)], TONES["mid"][2], .8))
    b.els.append(("holes", [pr(c) for c in centres], .55, HOLE))
    for y, dash in ((1.45, None), (7.1, "5 3"), (47.5, "5 3"), (53.15, None)):
        b.els.append(d.line([(7, y, h), (158, y, h)], 1.2, dash))
    for y, s in ((3.0, "−"), (5.54, "+"), (49.06, "−"), (51.6, "+")):
        b.els.append(d.text((5.2, y + .6, h), s, 2.0))
    for n in [1] + list(range(5, 64, 5)):
        b.els.append(d.text((cols[n - 1], 11.6, h), str(n), 1.5, op=.75))
    for y, ch in zip(rows, "abcdefghij"):
        b.els.append(d.text((1.5, y + .5, h), ch, 1.5, op=.75))

    d.label((120, 4.27, h), "POWER RAILS", ["+ AND − RUN THE LENGTH"], "r")
    d.label((cols[30], 11.6, h), "ROWS 1–63", ["HOLES 2.54 MM APART"], "r")
    d.label((cols[6], 18.4, h), "5-HOLE STRIPS", ["A–E JOINED, F–J JOINED"], "l")
    d.label((cols[18], 27.2, h), "CENTRE CHANNEL", ["A CHIP STRADDLES IT"], "l")
    d.dimo((0, Wd, 0), (L, Wd, 0), (0, 14, 0), "165.1")
    d.dimo((L, 0, 0), (L, Wd, 0), (14, 0, 0), "54.6")
    return d


PARTS = [leonardo, d1mini, sg90, stepper, potentiometer, joystick, push_button, led, resistor, capacitor, breadvolt, breadboard]


def main():
    want = set(sys.argv[1:])
    os.makedirs(OUT, exist_ok=True)
    for i, f in enumerate(PARTS):
        d = f()
        if want and d.slug not in want:
            continue
        d.sheet = "SHEET %02d / %02d" % (i + 1, len(PARTS))
        path = os.path.join(OUT, d.slug + ".svg")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(d.svg() + "\n")
        print("%-15s %6.1f KB" % (d.slug, os.path.getsize(path) / 1024))


if __name__ == "__main__":
    main()
