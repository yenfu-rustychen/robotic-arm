# Builds the "from scratch" reel (1080x1920, 30 fps, silent): the cut-out film as the hook, the build photos
# with a slow zoom under "How it all started..." and "How it's going", the real arm on the carpet, the
# wiring X-ray orbiting, the servo board's code, the arm in 3D tilting, the pickup, and an end card.
import os, subprocess, sys, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FF = imageio_ffmpeg.get_ffmpeg_exe()
SITE = r"C:\Users\marcc\servobot-site"; PH = SITE + r"\photos"
FILM = r"..\armvid\port4_24.mp4"; CARPET = r"..\phone\new\IMG_1112.MOV"
PARTS = r"..\phone8\IMG_1117.MOV"; FLOOR = r"..\phone8\IMG_1118.MOV"; LAPTOP = r"..\phone8\IMG_1120.MOV"   # 12 Dec 2026
W, H, FPS = 1080, 1920, 30
STILL = 0.85
# ---- the cut: (kind, source, duration, label, extra)
CUT = [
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
starts = []; t = 0.0
for c in CUT: starts.append(t); t += c[2]
TOTAL = t
mark = {c[4]["ch"]: k for k, c in enumerate(CUT) if c[4].get("ch")}
CH_A = (starts[mark["a"]], starts[mark["b"]])        # "How it all started..."
CH_B = (starts[mark["b"]], starts[mark["end"]])      # "How it's going"
print("total %.1f s; chapters at %.1f and %.1f; finale at %.1f" % (TOTAL, CH_A[0], CH_B[0], starts[mark["end"]]))
import json; json.dump({"total": TOTAL, "starts": starts, "srcs": [c[1] for c in CUT], "lens": [c[2] for c in CUT], "from": [c[4].get("start") for c in CUT], "chapters": [0, CH_A[0], CH_B[0], CH_B[1]]}, open("timeline.json", "w"), indent=1)
# ---- overlays
os.makedirs("ov", exist_ok=True)
def outfit(size, wght=600):
    return ImageFont.truetype("fonts/Outfit-600.ttf", size)
def mono(size): return ImageFont.truetype("fonts/PlexMono-500.ttf", size)
def text_layer(lines, font, y, align="center", x=64, fill=(255, 255, 255, 255), dot=False):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    lh = int(font.size * 1.18); yy = y
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=font); tw = bb[2] - bb[0]
        xx = (W - tw) // 2 if align == "center" else x + (font.size * 0.9 if dot else 0)
        ds.text((xx, yy + 8), ln, font=font, fill=(0, 0, 0, 255))
        d.text((xx, yy), ln, font=font, fill=fill)
        if dot: d.ellipse((x, yy + font.size * .42, x + font.size * .42, yy + font.size * .84), fill=(124, 159, 240, 255))
        yy += lh
    sh = sh.filter(ImageFilter.GaussianBlur(14)); a = sh.split()[3].point(lambda v: int(v * .72)); sh.putalpha(a)
    return Image.alpha_composite(sh, im)
def gradient():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); px = im.load()
    for y in range(H):
        a = 0
        if y < 560: a = int(150 * (1 - y / 560) ** 1.4)
        if y > H - 460: a = int(135 * ((y - (H - 460)) / 460) ** 1.4)
        for x in range(W): px[x, y] = (0, 0, 0, a)
    return im
gradient().save("ov/grad.png")
text_layer(["Building a robotic arm", "from scratch"], outfit(92), 150).save("ov/cap_hook.png")
text_layer(["How it all started\u2026"], outfit(84), 160).save("ov/cap_a.png")
text_layer(["How it\u2019s going"], outfit(84), 160).save("ov/cap_b.png")
labels = {}
for k, c in enumerate(CUT):
    if c[3]:
        p = "ov/label_%02d.png" % k; text_layer([c[3]], mono(44), H - 72 - 58, align="left", x=64, dot=True).save(p); labels[k] = p
# ---- ffmpeg
args = [FF, "-y", "-hide_banner", "-loglevel", "error", "-stats"]; fc = []; segs = []
def still_chain(i, k, c):
    fx = c[4].get("fx", .5); d = c[2]
    zoom = "(1+0.10*t/%.3f)" % d if k % 2 else "(1.10-0.10*t/%.3f)" % d
    return ("[%d:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d:x='(in_w-%d)*%.3f':y='(in_h-%d)/2',"
            "scale=w='trunc(%d*%s/2)*2':h='trunc(%d*%s/2)*2':eval=frame,crop=%d:%d,setsar=1,fps=%d,trim=duration=%.3f,setpts=PTS-STARTPTS[s%d]"
            % (i, W, H, W, H, W, fx, H, W, zoom, H, zoom, W, H, FPS, d, k))
for k, c in enumerate(CUT):
    kind, src, d, _, x = c; i = len(segs)
    if kind == "film" or kind == "video":
        args += ["-ss", "%.3f" % x["start"], "-t", "%.3f" % (d + .5), "-i", src]
        fx = x.get("fx", .5)   # where the portrait window sits across a landscape clip
        fc.append("[%d:v]trim=duration=%.3f,setpts=PTS-STARTPTS,scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d:x='(in_w-%d)*%.3f':y='(in_h-%d)/2',setsar=1,fps=%d[s%d]" % (i, d, W, H, W, H, W, fx, H, FPS, k))
    elif kind == "still":
        args += ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % (d + .2), "-i", os.path.join(PH, src)]
        fc.append(still_chain(i, k, c))
    elif kind == "frames":
        args += ["-framerate", str(FPS), "-i", src]
        fc.append("[%d:v]scale=%d:%d,setsar=1,fps=%d,trim=duration=%.3f,setpts=PTS-STARTPTS[s%d]" % (i, W, H, FPS, d, k))
    elif kind == "card":
        args += ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % (d + .2), "-i", src]
        fc.append("[%d:v]scale=w='trunc(%d*(1+0.05*t/%.3f)/2)*2':h='trunc(%d*(1+0.05*t/%.3f)/2)*2':eval=frame,crop=%d:%d,setsar=1,fps=%d,trim=duration=%.3f,setpts=PTS-STARTPTS[s%d]" % (i, W, d, H, d, W, H, FPS, d, k))
    elif kind == "end":
        args += ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % (d + .2), "-i", src]
        fc.append("[%d:v]scale=%d:%d,setsar=1,fps=%d,trim=duration=%.3f,setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.35,fade=t=out:st=%.3f:d=0.4[s%d]" % (i, W, H, FPS, d, d - .4, k))
    segs.append(k)
fc.append("".join("[s%d]" % k for k in segs) + "concat=n=%d:v=1:a=0[cat]" % len(segs))
# the gradient and the captions
def ov(path, a, b, fin=.3, fout=.3):
    i = len(args_inputs); args_inputs.append(path)
    return i
args_inputs = []
gi = len(args_inputs); args_inputs.append("ov/grad.png")
hook = len(args_inputs); args_inputs.append("ov/cap_hook.png")
ca = len(args_inputs); args_inputs.append("ov/cap_a.png")
cb = len(args_inputs); args_inputs.append("ov/cap_b.png")
lab = []
for k in labels: lab.append((len(args_inputs), k)); args_inputs.append(labels[k])
base = len(segs)
for p in args_inputs: args += ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % (TOTAL + .5), "-i", p]
cur = "cat"
fc.append("[%s][%d:v]overlay=0:0:shortest=1[g0]" % (cur, base + gi)); cur = "g0"
def fade_ov(idx, a, b, name, fd=.3):
    global cur
    fc.append("[%d:v]format=rgba,fade=t=in:st=%.3f:d=%.3f:alpha=1,fade=t=out:st=%.3f:d=%.3f:alpha=1[%sk]" % (base + idx, a, fd, b - fd, fd, name))
    fc.append("[%s][%sk]overlay=0:0:enable='between(t,%.3f,%.3f)':shortest=1[%s]" % (cur, name, a, b, name)); cur = name
fade_ov(hook, starts[0] + .15, starts[1], "hk")
fade_ov(ca, CH_A[0], CH_A[1], "ca")
fade_ov(cb, CH_B[0], CH_B[1], "cb")
for idx, k in lab:
    a0 = starts[k] + (.4 if CUT[k][4].get("late") else .03)
    fade_ov(idx, a0, starts[k] + CUT[k][2], "l%d" % k, fd=min(.3, (starts[k] + CUT[k][2] - a0) * .25))
fc.append("[%s]format=yuv420p[out]" % cur)
out = sys.argv[1] if len(sys.argv) > 1 else "master.mp4"
args += ["-filter_complex", ";".join(fc), "-map", "[out]", "-an", "-t", "%.3f" % TOTAL, "-c:v", "libx264", "-crf", "21", "-preset", "medium", "-g", "60", "-movflags", "+faststart", out]
open("ffmpeg_cmd.txt", "w", encoding="utf-8").write(" ".join(args))
r = subprocess.run(args); print("ffmpeg exit", r.returncode, out, os.path.getsize(out) // 1024 if os.path.exists(out) else 0, "KB")
