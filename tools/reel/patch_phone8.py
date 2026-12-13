# Puts the 12 Dec 2026 phone clips into the reel's cut and drives the sound mix from the new timeline.
import io, py_compile
BS = chr(92)

p = "build.py"; s = io.open(p, encoding="utf-8").read()
def sub1(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70]); s = s.replace(old, new)

old_src = 'FILM = r"..' + BS + 'armvid' + BS + 'port4_24.mp4"; CARPET = r"..' + BS + 'phone' + BS + 'new' + BS + 'IMG_1112.MOV"'
new_src = old_src + '\nPARTS = r"..' + BS + 'phone8' + BS + 'IMG_1117.MOV"; FLOOR = r"..' + BS + 'phone8' + BS + 'IMG_1118.MOV"; LAPTOP = r"..' + BS + 'phone8' + BS + 'IMG_1120.MOV"   # 12 Dec 2026'
sub1(old_src, new_src)

i = s.index("CUT = ["); j = s.index("]\n", i) + 2
CUT = '''CUT = [
    ("film", FILM, 3.0, None, dict(start=15.0)),
    ("video", PARTS, 1.0, None, dict(start=1.2, ch="a")),              # the parts laid out on the carpet
    ("video", FLOOR, 1.8, None, dict(start=1.5)),                      # a board pressed into the breadboard
    ("video", FLOOR, 1.5, None, dict(start=53.0)),                     # the first wires going in
    ("still", "2026-11-07-parts-on-cardboard.jpg", STILL, "7 Nov 2026", dict(fx=.5)),
    ("still", "2026-11-08-sg90-servo.jpg", STILL, "8 Nov 2026", dict(fx=.5)),
    ("still", "2026-11-21-stepper-arrives.jpg", STILL, "21 Nov 2026", dict(fx=.5)),
    ("still", "2026-11-26-driver-wired.jpg", STILL, "26 Nov 2026", dict(fx=.5)),
    ("still", "2026-11-29-cutting-cardboard.jpg", STILL, "29 Nov 2026", dict(fx=.5)),
    ("still", "2026-11-29-first-tower.jpg", STILL, "29 Nov 2026", dict(fx=.5)),
    ("still", "2026-11-29-controller-bench.jpg", STILL, "29 Nov 2026", dict(fx=.5)),
    ("still", "2026-12-05-claw-goes-on.jpg", STILL, "5 Dec 2026", dict(fx=.5, ch="b")),
    ("still", "2026-12-06-lift-servo-taped.jpg", STILL, "6 Dec 2026", dict(fx=.5)),
    ("still", "2026-12-06-arm-done.jpg", STILL, "6 Dec 2026", dict(fx=.5)),
    ("video", CARPET, 1.5, "9 Dec 2026", dict(start=4.0)),
    ("frames", "frames/xray_%03d.jpg", 1.4, "every wire, drawn", {}),
    ("video", LAPTOP, 2.4, "the code", dict(start=8.0, fx=.14)),      # the code pane and the keyboard lighting up
    ("frames", "frames/arm_%03d.jpg", 1.4, "the arm, simulated", {}),
    ("film", FILM, 6.0, "6 Dec 2026 · it picks up a Jolly Rancher", dict(start=7.5, ch="end", late=True)),
    ("end", "frames/end.png", 2.2, None, {}),
]
'''
s = s[:i] + CUT + s[j:]
sub1("STILL = 1.2", "STILL = 0.85")
sub1('CH_A = (starts[1], starts[8])           # "How it all started..." over clips 1..7\n'
     'CH_B = (starts[8], starts[16])          # "How it\'s going" over clips 8..15\n'
     'print("total %.1f s; chapters at %.1f and %.1f; finale at %.1f" % (TOTAL, CH_A[0], CH_B[0], starts[16]))',
     'mark = {c[4]["ch"]: k for k, c in enumerate(CUT) if c[4].get("ch")}\n'
     'CH_A = (starts[mark["a"]], starts[mark["b"]])        # "How it all started..."\n'
     'CH_B = (starts[mark["b"]], starts[mark["end"]])      # "How it\'s going"\n'
     'print("total %.1f s; chapters at %.1f and %.1f; finale at %.1f" % (TOTAL, CH_A[0], CH_B[0], starts[mark["end"]]))\n'
     'import json; json.dump({"total": TOTAL, "starts": starts, "srcs": [c[1] for c in CUT], "lens": [c[2] for c in CUT], '
     '"from": [c[4].get("start") for c in CUT], "chapters": [0, CH_A[0], CH_B[0], CH_B[1]]}, open("timeline.json", "w"), indent=1)')
sub1('''        fc.append("[%d:v]trim=duration=%.3f,setpts=PTS-STARTPTS,scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1,fps=%d[s%d]" % (i, d, W, H, W, H, FPS, k))''',
     '''        fx = x.get("fx", .5)   # where the portrait window sits across a landscape clip
        fc.append("[%d:v]trim=duration=%.3f,setpts=PTS-STARTPTS,scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d:x='(in_w-%d)*%.3f':y='(in_h-%d)/2',setsar=1,fps=%d[s%d]" % (i, d, W, H, W, H, W, fx, H, FPS, k))''')
sub1('''def fade_ov(idx, a, b, name):
    global cur
    fc.append("[%d:v]format=rgba,fade=t=in:st=%.3f:d=0.3:alpha=1,fade=t=out:st=%.3f:d=0.3:alpha=1[%sk]" % (base + idx, a, b - .3, name))''',
     '''def fade_ov(idx, a, b, name, fd=.3):
    global cur
    fc.append("[%d:v]format=rgba,fade=t=in:st=%.3f:d=%.3f:alpha=1,fade=t=out:st=%.3f:d=%.3f:alpha=1[%sk]" % (base + idx, a, fd, b - fd, fd, name))''')
sub1('''    fade_ov(idx, starts[k] + (.4 if k == 16 else .05), starts[k] + CUT[k][2], "l%d" % k)''',
     '''    a0 = starts[k] + (.4 if CUT[k][4].get("late") else .03)
    fade_ov(idx, a0, starts[k] + CUT[k][2], "l%d" % k, fd=min(.3, (starts[k] + CUT[k][2] - a0) * .25))''')
io.open(p, "w", encoding="utf-8").write(s)
py_compile.compile(p, doraise=True); print("build.py: new cut")

m = io.open("mix.py", encoding="utf-8").read()
old = 'SEG = [(RAW, 15.5, 0.0, 3.0, 18), (CARPET, 4.0, 16.2, 1.6, 12), (RAW, 8.0, 22.5, 6.0, 20)]'
assert m.count(old) == 1
new = ('import json; TL = json.load(open("timeline.json")); TOTAL = round(TL["total"], 2)\n'
       'def at(src, n=1):   # the reel start, length and source start of the n-th clip cut from src\n'
       '    ks = [k for k, s in enumerate(TL["srcs"]) if s == src]; k = ks[n - 1]; return TL["starts"][k], TL["lens"][k], TL["from"][k]\n'
       'LAPTOP = r"..' + BS + 'phone8' + BS + 'IMG_1120.MOV"; FILM = r"..' + BS + 'armvid' + BS + 'port4_24.mp4"\n'
       'fin = at(FILM, 2); car = at(CARPET); lap = at(LAPTOP)\n'
       '# the cut-out film runs 0.5 s behind the raw footage, so its sound comes from 0.5 s later in IMG_0933\n'
       'SEG = [(RAW, 15.5, 0.0, 3.0, 18), (CARPET, car[2], car[0], car[1], 12), (LAPTOP, lap[2], lap[0], lap[1], 14), (RAW, fin[2] + .5, fin[0], fin[1], 20)]\n'
       'print("sound segments", [(round(q[2], 2), round(q[3], 2)) for q in SEG])')
m = m.replace(old, new)
assert m.count("TOTAL = 30.7\n") == 1; m = m.replace("TOTAL = 30.7\n", "")
io.open("mix.py", "w", encoding="utf-8").write(m)
py_compile.compile("mix.py", doraise=True); print("mix.py: segments from the timeline")
