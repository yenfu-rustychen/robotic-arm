# Layered film: backdrop, a soft floor shadow, fixed cut-out stills (the book stack) and the moving arm's
# alpha video, all placed in one shared "source" coordinate system (the original 1920x1080 clip) and
# mapped to the canvas by scale s and offset (ox, oy): canvas = src * s + (ox, oy).
# spec: size, fps, s, offset, spot, out, range [ss,t],
#       stills: [{png, src_pos:[x,y], fade_bottom, fade_right}],
#       video: {src, src_size:[w,h], src_pos:[x,y], fade_left, fade_bottom, alpha_curve, erase:[[x0,y0,x1,y1] in video px]},
#       shadow_at: [cx, cy, w, h] (source px), shadow_strength
import sys, json, subprocess, numpy as np, imageio_ffmpeg
from PIL import Image, ImageFilter, ImageDraw
import compose
def place(canvas, rgb, a, x, y):
    H, W = canvas.shape[:2]; h, w = a.shape
    cx0, cy0 = max(x, 0), max(y, 0); cx1, cy1 = min(x + w, W), min(y + h, H)
    if cx1 <= cx0 or cy1 <= cy0: return
    sx0, sy0 = cx0 - x, cy0 - y; sx1, sy1 = sx0 + (cx1 - cx0), sy0 + (cy1 - cy0)
    aa = a[sy0:sy1, sx0:sx1][..., None]
    canvas[cy0:cy1, cx0:cx1] = canvas[cy0:cy1, cx0:cx1] * (1 - aa) + rgb[sy0:sy1, sx0:sx1] * aa
def ramp_for(h, w, left=0, right=0, bottom=0, top=0):
    r = np.ones((h, w), np.float32)
    if left: r[:, :left] *= np.linspace(0, 1, left, dtype=np.float32)[None, :] ** 1.5
    if right: r[:, w - right:] *= np.linspace(1, 0, right, dtype=np.float32)[None, :] ** 1.5
    if bottom: r[h - bottom:, :] *= np.linspace(1, 0, bottom, dtype=np.float32)[:, None]
    if top: r[:top, :] *= np.linspace(0, 1, top, dtype=np.float32)[None, :].T if False else np.linspace(0, 1, top, dtype=np.float32)[:, None]
    return r
def run(spec):
    W, H = spec["size"]; s = float(spec["s"]); ox, oy = spec["offset"]; ff = imageio_ffmpeg.get_ffmpeg_exe()
    bg = np.asarray(compose.backdrop(W, H, spot=tuple(spec["spot"])).convert("RGB")).astype(np.float32)
    if spec.get("shadow_at"):
        cx, cy, w, h = [v * s for v in spec["shadow_at"]]; pad = int(60 * s) + 1
        lay = Image.new("L", (int(w) + 2 * pad, int(h) + 2 * pad), 0)
        ImageDraw.Draw(lay).ellipse((pad, pad, pad + int(w), pad + int(h)), fill=255)
        lay = np.asarray(lay.filter(ImageFilter.GaussianBlur(int(28 * s) + 1))).astype(np.float32) / 255.0 * spec.get("shadow_strength", 0.75)
        x, y = int(ox + cx - w / 2 - pad), int(oy + cy - h / 2 - pad)
        ya, yb = max(y, 0), min(y + lay.shape[0], H); xa, xb = max(x, 0), min(x + lay.shape[1], W)
        if yb > ya and xb > xa: bg[ya:yb, xa:xb] *= (1 - lay[ya - y:yb - y, xa - x:xb - x])[..., None]
    for st in spec.get("stills", []):   # fixed cut-outs under the moving arm
        im = Image.open(st["png"]).convert("RGBA"); w, h = round(im.width * s), round(im.height * s)
        im = im.resize((w, h), Image.LANCZOS); arr = np.asarray(im).astype(np.float32)
        a = arr[..., 3] / 255.0 * ramp_for(h, w, bottom=int(st.get("fade_bottom", 0) * s), right=int(st.get("fade_right", 0) * s), left=int(st.get("fade_left", 0) * s))
        place(bg, arr[..., :3], a, round(ox + st["src_pos"][0] * s), round(oy + st["src_pos"][1] * s))
    v = spec["video"]; vw, vh = v["src_size"]; cw, ch = round(vw * s), round(vh * s); vx, vy = round(ox + v["src_pos"][0] * s), round(oy + v["src_pos"][1] * s)
    ramp = ramp_for(ch, cw, left=int(v.get("fade_left", 0) * s), bottom=int(v.get("fade_bottom", 0) * s), right=int(v.get("fade_right", 0) * s))
    for (ex0, ey0, ex1, ey1) in v.get("erase", []): ramp[int(ey0 * s):int(ey1 * s), int(ex0 * s):int(ex1 * s)] = 0
    lo, hi = v.get("alpha_curve", [50, 200]); ss, t = spec["range"]
    dec = subprocess.Popen([ff, "-loglevel", "error", "-c:v", "libvpx-vp9", "-ss", str(ss), "-i", v["src"], "-t", str(t),
                            "-vf", "scale=%d:%d:flags=lanczos" % (cw, ch), "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(spec.get("fps", 24)), "-i", "-",
                            "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", spec["out"]], stdin=subprocess.PIPE)
    n = cw * ch * 4; i = 0
    while True:
        buf = dec.stdout.read(n)
        if len(buf) < n: break
        fr = np.frombuffer(buf, np.uint8).reshape(ch, cw, 4).astype(np.float32)
        a = np.clip((fr[..., 3] - lo) / (hi - lo), 0, 1) * ramp
        canvas = bg.copy(); place(canvas, fr[..., :3], a, vx, vy)
        enc.stdin.write(np.clip(canvas, 0, 255).astype(np.uint8).tobytes()); i += 1
        if i % 60 == 0: print("frame", i, flush=True)
    enc.stdin.close(); enc.wait(); print("done", i, "frames, ffmpeg", enc.returncode)
if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    if len(sys.argv) > 2 and sys.argv[2] == "half":
        spec["size"] = [spec["size"][0] // 2, spec["size"][1] // 2]; spec["s"] = spec["s"] / 2; spec["offset"] = [spec["offset"][0] / 2, spec["offset"][1] / 2]
        spec["out"] = spec["out"].replace(".mp4", "_half.mp4")
    run(spec)
