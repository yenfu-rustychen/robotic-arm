# Builds the opening scroll film in one orientation: the build montage (stills in date order, the carpet
# clip, the wiring X-ray, the code, the arm in 3D) followed by the whole cut-out pickup film. No captions
# burned in (the page's own chapter copy tells the story), only a small date or name label per clip.
#   python build_film.py land   -> film/arm-film.mp4 (1920x1080) + arm-film.jpg
#   python build_film.py port   -> film/arm-film-small.mp4 (720x1280) + arm-film-small.jpg
import os, subprocess, sys, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FF = imageio_ffmpeg.get_ffmpeg_exe(); PH = r"C:\Users\marcc\servobot-site\photos"
ORI = sys.argv[1] if len(sys.argv) > 1 else "land"
LAND = ORI == "land"
W, H = (1920, 1080) if LAND else (1080, 1920)
FPS = 24; STILL = 1.2
FILM = r"..\armvid\land4_24.mp4" if LAND else r"..\armvid\port4_24.mp4"
CARPET = r"..\phone\new\IMG_1112.MOV"
XR = "frames/xrayL_%03d.jpg" if LAND else "frames/xray_%03d.jpg"
AR = "frames/armL_%03d.jpg" if LAND else "frames/arm_%03d.jpg"
CODE = "frames/codeL.png" if LAND else "frames/code.png"
CUT = [("still", "2026-11-07-parts-on-cardboard.jpg", STILL, "7 Nov 2026"), ("still", "2026-11-08-sg90-servo.jpg", STILL, "8 Nov 2026"),
       ("still", "2026-11-08-wired-as-a-gamepad.jpg", STILL, "8 Nov 2026"), ("still", "2026-11-21-stepper-arrives.jpg", STILL, "21 Nov 2026"),
       ("still", "2026-11-26-driver-wired.jpg", STILL, "26 Nov 2026"), ("still", "2026-11-29-cutting-cardboard.jpg", STILL, "29 Nov 2026"),
       ("still", "2026-11-29-first-tower.jpg", STILL, "29 Nov 2026"), ("still", "2026-11-29-controller-bench.jpg", STILL, "29 Nov 2026"),
       ("still", "2026-12-05-claw-goes-on.jpg", STILL, "5 Dec 2026"), ("still", "2026-12-06-lift-servo-taped.jpg", STILL, "6 Dec 2026"),
       ("still", "2026-12-06-arm-done.jpg", STILL, "6 Dec 2026"), ("video", CARPET, 1.6, "9 Dec 2026"),
       ("frames", XR, 1.6, "every wire, drawn"), ("card", CODE, 1.5, "the code"), ("frames", AR, 1.6, "the arm, simulated"),
       ("film", FILM, 19.92, None)]
OUT = os.path.join("film", ORI); os.makedirs(OUT, exist_ok=True)
def run(args):
    r = subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error"] + args, capture_output=True, text=True)
    if r.returncode: sys.exit("ffmpeg failed: " + r.stderr[-1500:] + " || " + " ".join(args)[-600:])
# ---- overlays: the dark backdrop with the panel's shadow (landscape), the panel mask, the labels
PW, PH_ = 750, 1000; PX, PY = (W - PW - 210 if LAND else (W - PW) // 2), (H - PH_) // 2
if LAND:
    bg = Image.new("RGB", (W, H)); px = bg.load()
    for y in range(H):
        for x in range(W):
            d = (((x - (PX + PW * .5)) / (W * .62)) ** 2 + ((y - H * .38) / (H * .8)) ** 2) ** .5
            v = 44 - 30 * min(1, d); px[x, y] = (int(v * .93), int(v * .95), int(v * 1.08))
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((PX + 6, PY + 28, PX + PW - 6, PY + PH_ + 18), 28, fill=170)
    sh = sh.filter(ImageFilter.GaussianBlur(34)); bg = Image.composite(Image.new("RGB", (W, H), (4, 5, 8)), bg, sh); bg.save(os.path.join(OUT, "bg.png"))
    m = Image.new("L", (PW, PH_), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PW - 1, PH_ - 1), 24, fill=255); m.save(os.path.join(OUT, "mask.png"))
    sc = Image.new("RGBA", (W, H), (0, 0, 0, 0)); spx = sc.load()
    for x in range(W):
        u = min(1.0, x / 1050.0); a = int(190 * (1 - u * u * (3 - 2 * u)))
        for y in range(H): spx[x, y] = (3, 4, 7, a)
    sc.save(os.path.join(OUT, "scrim.png"))
mono = ImageFont.truetype("fonts/PlexMono-500.ttf", 38 if LAND else 44)
def label(text, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    bb = d.textbbox((0, 0), text, font=mono); tw = bb[2] - bb[0]; fs = mono.size
    x, y = (150 + int(fs * .9), 180) if LAND else (150 + int(fs * .9), 430)
    ds.text((x, y + 6), text, font=mono, fill=(0, 0, 0, 255)); d.text((x, y), text, font=mono, fill=(255, 255, 255, 235))
    d.ellipse((x - fs * .95, y + fs * .42, x - fs * .95 + fs * .42, y + fs * .84), fill=(124, 159, 240, 255))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); a = sh.split()[3].point(lambda v: int(v * .7)); sh.putalpha(a)
    Image.alpha_composite(sh, im).save(path)
# ---- one intermediate clip per cut
clips = []
for k, (kind, src, d, lab) in enumerate(CUT):
    out = os.path.join(OUT, "c%02d.mp4" % k); clips.append(out)
    zoom = "(1+0.10*t/%.3f)" % d if k % 2 else "(1.10-0.10*t/%.3f)" % d
    enc = ["-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", "-t", "%.3f" % d, out]
    labpng = None
    if lab: labpng = os.path.join(OUT, "lab%02d.png" % k); label(lab, labpng)
    def with_label(chain_out, idx):   # overlays the label (input number idx) on the chain's output stream
        return ("[%s][%d:v]overlay=0:0:shortest=1,format=yuv420p[v]" % (chain_out, idx), ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % d, "-i", labpng]) if labpng else ("[%s]format=yuv420p[v]" % chain_out, [])
    if kind == "film":
        run(["-i", src, "-vf", "scale=%d:%d,fps=%d" % (W, H, FPS), "-an"] + enc); continue
    if LAND and kind in ("still", "video"):
        # the photo (or the carpet clip) as a rounded panel on the dark backdrop; zoompan keeps the panel's size fixed
        nf = int(round(d * FPS))
        inputs = ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % d, "-i", os.path.join(OUT, "bg.png")]
        if kind == "still":
            inputs += ["-i", os.path.join(PH, src)]
            z = "1+0.10*on/%d" % nf if k % 2 else "1.10-0.10*on/%d" % nf
            pchain = "[1:v]scale=1500:2000:force_original_aspect_ratio=increase,crop=1500:2000,zoompan=z='%s':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=%d:s=%dx%d:fps=%d,format=rgba[p]" % (z, nf, PW, PH_, FPS)
        else:
            inputs += ["-ss", "4.0", "-t", "%.3f" % (d + .3), "-i", src]
            pchain = "[1:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,fps=%d,format=rgba[p]" % (PW, PH_, PW, PH_, FPS)
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % d, "-i", os.path.join(OUT, "mask.png")]
        fc = pchain + ";[2:v]format=gray[m];[p][m]alphamerge[q];[0:v][q]overlay=%d:%d:shortest=1[b]" % (PX, PY)
        tail, lin = with_label("b", 3); fc += ";" + tail
        run(inputs + lin + ["-filter_complex", fc, "-map", "[v]"] + enc); continue
    if kind == "still":
        inputs = ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % (d + .2), "-i", os.path.join(PH, src)]
        fc = "[0:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,scale=w='trunc(%d*%s/2)*2':h='trunc(%d*%s/2)*2':eval=frame,crop=%d:%d,setsar=1,fps=%d[b]" % (W, H, W, H, W, zoom, H, zoom, W, H, FPS)
    elif kind == "video":
        inputs = ["-ss", "4.0", "-t", "%.3f" % (d + .3), "-i", src]
        fc = "[0:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1,fps=%d[b]" % (W, H, W, H, FPS)
    elif kind == "frames":
        inputs = ["-framerate", "30", "-i", src]
        fc = "[0:v]scale=%d:%d,setsar=1,fps=%d[b]" % (W, H, FPS)
    else:   # card
        inputs = ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % (d + .2), "-i", src]
        fc = "[0:v]scale=w='trunc(%d*(1+0.05*t/%.3f)/2)*2':h='trunc(%d*(1+0.05*t/%.3f)/2)*2':eval=frame,crop=%d:%d,setsar=1,fps=%d[b]" % (W, d, H, d, W, H, FPS)
    if LAND and kind in ("frames", "card"):
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % d, "-i", os.path.join(OUT, "scrim.png")]
        fc += ";[b][1:v]overlay=0:0:shortest=1[s]"; tail, lin = with_label("s", 2)
    else:
        tail, lin = with_label("b", 1)
    fc += ";" + tail
    run(inputs + lin + ["-filter_complex", fc, "-map", "[v]"] + enc)
print("clips rendered", len(clips))
# ---- the film: concat, sharpen a touch, keyframes close together so scrubbing can seek anywhere
lst = os.path.join(OUT, "list.txt"); open(lst, "w").write("".join("file '%s'\n" % os.path.abspath(c).replace("\\", "/") for c in clips))
name = "arm-film" if LAND else "arm-film-small"
final = os.path.join("film", name + ".mp4")
vf = "unsharp=5:5:0.6:5:5:0.0" if LAND else "scale=720:1280:flags=lanczos,unsharp=5:5:0.6:5:5:0.0"
run(["-f", "concat", "-safe", "0", "-i", lst, "-an", "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "20" if LAND else "23", "-pix_fmt", "yuv420p",
     "-g", "8" if LAND else "4", "-keyint_min", "8" if LAND else "4", "-sc_threshold", "0", "-movflags", "+faststart", final])
run(["-ss", "19.6", "-i", final, "-frames:v", "1", "-q:v", "3", "-update", "1", os.path.join("film", name + ".jpg")])
run(["-i", final, "-vf", "fps=1/1.5,scale=%d:-1,tile=%s" % (200 if LAND else 120, "7x4" if LAND else "9x3"), "-frames:v", "1", "-update", "1", os.path.join("film", name + "_sheet.jpg")])
print(final, os.path.getsize(final) // 1024, "KB")
