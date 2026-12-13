# Builds the From-scratch reel for the wide tile on the front page: the same cut as build.py (the parts, the first
# wires, the build photos, the arm on the carpet, the X-ray, the code, the arm in 3D, the pickup), with no captions,
# date labels or end card, as a silent loop.
#   python build_land.py wide    -> video/build-reel.mp4      (1920x800, for screens over 720 px)
#   python build_land.py square  -> video/build-reel-sq.mp4   (1080x1080, for phones)
# Landscape sources fill the frame. In the wide one, a portrait clip or photo stands full height right of centre on a
# blurred, darkened copy of itself (left clear for the tile's words); in the square one it fills the frame.
import os, subprocess, sys, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FF = imageio_ffmpeg.get_ffmpeg_exe()
SITE = r"C:\Users\marcc\servobot-site"; PH = SITE + r"\photos"
FILM = r"..\armvid\land4_24.mp4"; CARPET = r"..\phone\new\IMG_1112.MOV"
PARTS = r"..\phone8\IMG_1117.MOV"; FLOOR = r"..\phone8\IMG_1118.MOV"; LAPTOP = r"..\phone8\IMG_1120.MOV"
MODE = sys.argv[1] if len(sys.argv) > 1 else "wide"
W, H = (1920, 800) if MODE == "wide" else (1080, 1080)
FPS = 30; STILL = 0.85
# (kind, source, duration, extra): fx/fy place the crop window (0 = left/top, 1 = right/bottom)
CUT = [
    ("film", FILM, 3.0, dict(start=15.0, fx=.6)),
    ("pvideo", PARTS, 1.0, dict(start=1.2)),
    ("pvideo", FLOOR, 1.8, dict(start=1.5)),
    ("pvideo", FLOOR, 1.5, dict(start=53.0)),
    ("still", "2026-11-07-parts-on-cardboard.jpg", STILL, {}),
    ("still", "2026-11-08-sg90-servo.jpg", STILL, {}),
    ("still", "2026-11-21-stepper-arrives.jpg", STILL, {}),
    ("still", "2026-11-26-driver-wired.jpg", STILL, {}),
    ("still", "2026-11-29-cutting-cardboard.jpg", STILL, {}),
    ("still", "2026-11-29-first-tower.jpg", STILL, {}),
    ("still", "2026-11-29-controller-bench.jpg", STILL, {}),
    ("still", "2026-12-05-claw-goes-on.jpg", STILL, {}),
    ("still", "2026-12-06-lift-servo-taped.jpg", STILL, {}),
    ("still", "2026-12-06-arm-done.jpg", STILL, {}),
    ("pvideo", CARPET, 1.5, dict(start=4.0)),
    ("frames", "frames/xrayL_%03d.jpg", 1.4, dict(fy=.55, fx=.45)),
    ("lvideo", LAPTOP, 2.4, dict(start=8.0, fy=.45, fx=.5)),
    ("frames", "frames/armL_%03d.jpg", 1.4, dict(fy=.4, fx=.55)),
    ("film", FILM, 6.0, dict(start=7.5, fx=.6)),
]
OUT = os.path.join("land", MODE); os.makedirs(OUT, exist_ok=True)
def run(args):
    r = subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error"] + args, capture_output=True, text=True)
    if r.returncode: sys.exit("ffmpeg failed: " + r.stderr[-1500:] + " || " + " ".join(args)[-600:])
# the panel for portrait shots in the wide frame: 3:4, full height less a margin, centred at 62% across
PH_ = H - 80; PW = PH_ * 3 // 4; PW -= PW % 2; PX = int(W * .62 - PW / 2); PY = 40
if MODE == "wide":
    m = Image.new("L", (PW, PH_), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PW - 1, PH_ - 1), 26, fill=255); m.save(os.path.join(OUT, "mask.png"))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); a = Image.new("L", (W, H), 0)
    ImageDraw.Draw(a).rounded_rectangle((PX + 8, PY + 22, PX + PW - 8, PY + PH_ + 14), 28, fill=150)
    a = a.filter(ImageFilter.GaussianBlur(30)); sh.putalpha(a); sh.save(os.path.join(OUT, "shadow.png"))
def cover(w, h, fx=.5, fy=.5):   # scale to cover w x h, then crop at (fx, fy)
    return "scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d:x='(in_w-%d)*%.3f':y='(in_h-%d)*%.3f'" % (w, h, w, h, w, fx, h, fy)
def zoom(w, h, k, d):   # a slow push in or out, alternating; zoompan on a double-size picture keeps the steps fine
    nf = max(1, int(round(d * FPS)))
    z = "1+0.10*on/%d" % nf if k % 2 else "1.10-0.10*on/%d" % nf
    return "%s,zoompan=z='%s':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=%dx%d:fps=%d" % (cover(2 * w, 2 * h), z, w, h, FPS)
clips = []
for k, (kind, src, d, x) in enumerate(CUT):
    out = os.path.join(OUT, "c%02d.mp4" % k); clips.append(out)
    enc = ["-an", "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", "-t", "%.3f" % d, out]
    fx, fy = x.get("fx", .5), x.get("fy", .5)
    if kind in ("film", "lvideo"):
        inp = ["-ss", "%.3f" % x["start"], "-t", "%.3f" % (d + .3), "-i", src]
        run(inp + ["-vf", "fps=%d,%s,setsar=1" % (FPS, cover(W, H, fx if MODE != "wide" else .5, fy if MODE == "wide" else .5))] + enc); continue
    if kind == "frames":
        run(["-framerate", "30", "-i", src, "-vf", "%s,setsar=1,fps=%d" % (cover(W, H, fx if MODE != "wide" else .5, fy if MODE == "wide" else .5), FPS)] + enc); continue
    # portrait sources: a clip or a photo
    if kind == "pvideo": inp = ["-ss", "%.3f" % x["start"], "-t", "%.3f" % (d + .3), "-i", src]
    else: inp = ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % (d + .2), "-i", os.path.join(PH, src)]
    if MODE != "wide":
        chain = ("fps=%d,%s" % (FPS, cover(W, H))) if kind == "pvideo" else zoom(W, H, k, d) + ",fps=%d" % FPS
        run(inp + ["-vf", chain + ",setsar=1"] + enc); continue
    panel = ("fps=%d,%s" % (FPS, cover(PW, PH_))) if kind == "pvideo" else zoom(PW, PH_, k, d) + ",fps=%d" % FPS
    fc = ("[0:v]split[a][b];"
          "[a]fps=%d,%s,boxblur=40:2,eq=brightness=-0.16:saturation=1.15,setsar=1[bg];"
          "[b]%s,format=rgba[p];[2:v]format=gray[m];[p][m]alphamerge[q];"
          "[bg][1:v]overlay=0:0:shortest=1[s];[s][q]overlay=%d:%d:shortest=1,format=yuv420p[v]") % (FPS, cover(W // 4, H // 4) + ",scale=%d:%d" % (W, H), panel, PX, PY)
    lin = ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % d, "-i", os.path.join(OUT, "shadow.png"),
           "-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % d, "-i", os.path.join(OUT, "mask.png")]
    run(inp + lin + ["-filter_complex", fc, "-map", "[v]"] + enc)
    print("  clip", k, kind, d)
total = sum(c[2] for c in CUT); print("clips", len(clips), "total %.2f s" % total)
lst = os.path.join(OUT, "list.txt"); open(lst, "w").write("".join("file '%s'\n" % os.path.abspath(c).replace("\\", "/") for c in clips))
name = "build-reel" if MODE == "wide" else "build-reel-sq"
final = os.path.join(SITE, "video", name + ".mp4")
run(["-f", "concat", "-safe", "0", "-i", lst, "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-pix_fmt", "yuv420p", "-g", "60", "-movflags", "+faststart", final])
run(["-ss", "24.5", "-i", final, "-frames:v", "1", "-q:v", "3", "-update", "1", os.path.join(SITE, "video", name + ".jpg")])
run(["-i", final, "-vf", "fps=1,scale=%d:-1,tile=6x5" % (320 if MODE == "wide" else 200), "-frames:v", "1", "-update", "1", os.path.join(OUT, "sheet.jpg")])
print(final, os.path.getsize(final) // 1024, "KB")
