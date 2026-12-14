# vidfilm9 (13 December 2026): vidfilm8 with both edge passes in keyplate.py (OpenCV, about 50x faster than the scipy
# versions) and an audit of every frame: with AUDIT=<dir> it writes <dir>/audit.csv (per frame: pixels of wall still in
# the cut-out, pixels of arm missing, both measured against the relit clean plate, fades and the candy still left out)
# and <dir>/f0000.jpg... (the film's pixels around the arm, red = wall kept, cyan = arm missing).
# vidfilm8 (13 December 2026): vidfilm7 + two changes for a cleaner cut-out (no generation, real pixels only):
#  * video.plate {npy, n, ...}: after the cleanmatte pass, cleanplate.refine re-derives the edge against the clean
#    plate of the wall (plate.py), relit for each frame; it cuts wall left inside the matte near its edge and takes
#    the wall's tint out of the edge colour.
#  * video.fade_boxes entries may be objects {box:[x0,y0,x1,y1], soft_right: px, ease: "smooth"}: the fade eases in
#    and out, and its right side blends back to full over soft_right px, so a fade can cover one part (the servo
#    cable) without a hard line where it stops. The cable now fades out low down, where it nears the floor, instead
#    of the whole left 200 px fading (that left a half-see-through, blurry cable on the backdrop).
# vidfilm7: vidfilm6 + two repairs for frames the matte loses (no generation, real pixels only):
#  * video.dup_frames {"274": 273, ...}: a frame whose cut-out falls apart (camera jolt, motion blur) shows a
#    neighbouring good frame instead, as a held frame.
#  * video.flicker_fix [{box:[x0,y0,x1,y1] video px, t0, t1}]: inside the box and time window the alpha is the
#    median of the previous, current and next frame, which removes one-frame dropouts and one-frame flashes;
#    where it raises the alpha the colour comes from the original footage (rgb_src). mode "min" keeps only what the three
#    frames share: for a flash that comes and goes on alternate frames, where the median would move it instead.
# vidfilm5 + video.refine (cleanmatte.refine: edge re-derived from the real pixels, specks dropped, wall tint taken out)
# and video.fade_boxes ([x0,y0,x1,y1] video px: alpha fades 1 -> 0 from y0 to y1 inside x0..x1, and is 0 below).
# vidfilm4 + video.erase_t (boxes wiped for a time window) + video.mask_cut: where the second cutout (the mask_union clip) says background AND the source colour looks
# like the wall, the matte's alpha is cut, inside a region and a time window. Repairs the wall left between the claw's fingers.
# vidfilm3 + two repairs for the arm matte:
#  * video.mask_union: a tracked black/white mask clip (SAM) of the arm's base box, OR-ed into the matte's alpha
#    (erode + feather first); where only the mask says "arm", the colour comes from the original crop (rgb_src).
#  * stills[i].until_alpha: a still (the candy on the books) shown only until the matte itself starts to contain
#    it: {box:[x0,y0,x1,y1] in video px, thresh, after (s)}.
import sys, os, json, subprocess, numpy as np, imageio_ffmpeg
from PIL import Image, ImageFilter, ImageDraw
import compose
from keyplate import refine_local as refine
import keyplate
import csv
# DBG_FRAME: one frame or a comma list ("99,343"); DBG_OUT a path, or a pattern with %d for a list
DBG = {int(q) for q in os.environ["DBG_FRAME"].split(",")} if os.environ.get("DBG_FRAME") else None
AUDIT = os.environ.get("AUDIT")
DUMP = [] if os.environ.get("DUMP_ALPHA") else None
from vidfilm3 import place, ramp_for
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
    def put_still(canvas, st):
        im = Image.open(st["png"]).convert("RGBA"); w, h = round(im.width * s), round(im.height * s)
        im = im.resize((w, h), Image.LANCZOS); arr = np.asarray(im).astype(np.float32)
        a = arr[..., 3] / 255.0 * ramp_for(h, w, bottom=int(st.get("fade_bottom", 0) * s), right=int(st.get("fade_right", 0) * s), left=int(st.get("fade_left", 0) * s))
        place(canvas, arr[..., :3], a, round(ox + st["src_pos"][0] * s), round(oy + st["src_pos"][1] * s))
    cond = []
    for st in spec.get("stills", []):
        if st.get("until_alpha"): cond.append(st)
        else: put_still(bg, st)
    bg_c = bg.copy()
    for st in cond: put_still(bg_c, st)
    v = spec["video"]; vw, vh = v["src_size"]; cw, ch = round(vw * s), round(vh * s); vx, vy = round(ox + v["src_pos"][0] * s), round(oy + v["src_pos"][1] * s)
    ramp = ramp_for(ch, cw, left=int(v.get("fade_left", 0) * s), bottom=int(v.get("fade_bottom", 0) * s), right=int(v.get("fade_right", 0) * s))
    for (ex0, ey0, ex1, ey1) in v.get("erase", []): ramp[int(ey0 * s):int(ey1 * s), int(ex0 * s):int(ex1 * s)] = 0
    for fb in v.get("fade_boxes", []):
        if isinstance(fb, dict):
            (fx0, fy0, fx1, fy1), soft, ease = fb["box"], fb.get("soft_right", 0), fb.get("ease", "")
        else:
            (fx0, fy0, fx1, fy1), soft, ease = fb, 0, ""
        x0, y0, x1, y1 = int(fx0 * s), int(fy0 * s), int(fx1 * s), int(fy1 * s)
        u = np.linspace(0, 1, y1 - y0, dtype=np.float32)
        col = np.ones(ch, np.float32); col[y0:y1] = (1 - u * u * (3 - 2 * u)) if ease == "smooth" else (1 - u) ** 1.3; col[y1:] = 0
        f = np.repeat(col[:, None], x1 - x0, 1)
        sr = int(soft * s)
        if sr:   # the right side blends back to 1, so nothing crossing x1 shows a seam
            k = np.clip((np.arange(x0, x1) - (x1 - sr)) / sr, 0, 1).astype(np.float32); k = k * k * (3 - 2 * k)
            f = f * (1 - k)[None, :] + k[None, :]
        ramp[:, x0:x1] *= f
    pl = v.get("plate")
    if pl:
        P_, n_ = keyplate.load(pl["npy"], pl["n"], cw, ch, pl.get("thin_fill")); pstat = {"band": 0, "wallbits": 0, "missed": 0, "recovered": 0, "soft": 0, "kept": 0, "filled": 0, "frames": 0}
    lo, hi = v.get("alpha_curve", [50, 200]); ss, t = spec["range"]; fps = spec.get("fps", 24)
    sc = "scale=%d:%d:flags=lanczos" % (cw, ch)
    dec = subprocess.Popen([ff, "-loglevel", "error", "-c:v", "libvpx-vp9", "-ss", str(ss), "-i", v["src"], "-t", str(t), "-vf", sc, "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=subprocess.PIPE)
    mu = v.get("mask_union"); mdec = sdec = None
    if mu:
        mdec = subprocess.Popen([ff, "-loglevel", "error", "-ss", str(ss), "-i", mu["src"], "-t", str(t), "-vf", sc, "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
        sdec = subprocess.Popen([ff, "-loglevel", "error", "-ss", str(ss), "-i", mu["rgb_src"], "-t", str(t), "-vf", sc, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        erode = int(mu.get("erode", 1)); feather = float(mu.get("feather", 1.5)) * s; key = mu.get("key"); close = int(round(mu.get("close", 0) * s))
        mreg = mu.get("region")  # [x0,y0,x1,y1] video px: only this part of the mask is trusted
        mramp = np.zeros((ch, cw), np.float32)
        if mreg: mramp[int(mreg[1] * s):int(mreg[3] * s), int(mreg[0] * s):int(mreg[2] * s)] = 1
        else: mramp[:] = 1
    holds = []
    for hd in v.get("holds", []):   # {box:[x0,y0,x1,y1] video px, thresh, t0, t1}
        x0, y0, x1, y1 = [int(q * s) for q in hd["box"]]; f0, f1 = int(round(hd["t0"] * fps)), int(round(hd["t1"] * fps))
        pre = subprocess.Popen([ff, "-loglevel", "error", "-c:v", "libvpx-vp9", "-ss", str(ss), "-i", v["src"], "-t", str(t), "-vf", sc, "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=subprocess.PIPE)
        good = {}; j = 0
        while True:
            b = pre.stdout.read(cw * ch * 4)
            if len(b) < cw * ch * 4 or j > f1: break
            if j >= f0:
                crop = np.frombuffer(b, np.uint8).reshape(ch, cw, 4)[y0:y1, x0:x1].astype(np.float32)
                if crop[..., 3].mean() >= hd.get("thresh", 100): good[j] = crop
            j += 1
        pre.stdout.close(); pre.kill()
        print("hold window", f0, f1, "good frames:", sorted(good)[:3], "...", len(good), flush=True)
        holds.append((x0, y0, x1, y1, f0, f1, hd.get("thresh", 100), good))
    enc = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(fps), "-i", "-",
                            "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", spec["out"]], stdin=subprocess.PIPE)
    n = cw * ch * 4; handed = [None] * len(cond)
    dup = {int(k): int(q) for k, q in v.get("dup_frames", {}).items()}; keep = set(dup.values())
    flick = [([int(q * s) for q in fx["box"]], fx["t0"], fx["t1"], fx.get("mode", "median")) for fx in v.get("flicker_fix", [])]
    def frames():
        i = 0
        while True:
            buf = dec.stdout.read(n)
            if len(buf) < n: break
            fr = np.frombuffer(buf, np.uint8).reshape(ch, cw, 4).astype(np.float32); skipm = None
            for (x0, y0, x1, y1, f0, f1, th, good) in holds:
                if f0 <= i <= f1 and good and fr[y0:y1, x0:x1, 3].mean() < th:
                    k = min(good, key=lambda g: abs(g - i)); cur = fr[y0:y1, x0:x1]; fill = good[k]
                    take = (fill[..., 3] > cur[..., 3])[..., None]
                    fr[y0:y1, x0:x1] = np.where(take, fill, cur); print("hold fill frame", i, "from", k, flush=True)
                    if skipm is None: skipm = np.zeros((ch, cw), bool)
                    skipm[y0:y1, x0:x1] = True
            a_m = np.clip((fr[..., 3] - lo) / (hi - lo), 0, 1)
            rgb = fr[..., :3]; a = a_m; graw = None; src = None
            if mu:
                mb = mdec.stdout.read(cw * ch); sb = sdec.stdout.read(cw * ch * 3)
                if len(mb) == cw * ch and len(sb) == cw * ch * 3:
                    m = Image.frombuffer("L", (cw, ch), mb, "raw", "L", 0, 1); graw = np.asarray(m).astype(np.float32)
                    if key:   # the clip is the thing on black: map luminance to a mask
                        g = np.asarray(m).astype(np.float32); m = Image.fromarray((np.clip((g - key[0]) / (key[1] - key[0]), 0, 1) * 255).astype(np.uint8))
                    if close: m = m.filter(ImageFilter.MaxFilter(2 * close + 1)).filter(ImageFilter.MinFilter(2 * close + 1))
                    if erode: m = m.filter(ImageFilter.MinFilter(2 * erode + 1))
                    if feather: m = m.filter(ImageFilter.GaussianBlur(feather))
                    mk = np.asarray(m).astype(np.float32) / 255.0 * mramp
                    src = np.frombuffer(sb, np.uint8).reshape(ch, cw, 3).astype(np.float32)
                    a = np.maximum(a_m, mk); wgt = (a_m / np.maximum(a, 1e-3))[..., None]
                    rgb = rgb * wgt + src * (1 - wgt)
            mc = v.get("mask_cut")
            if mc and graw is not None and src is not None and mc["t0"] <= i / fps <= mc["t1"]:
                x0, y0, x1, y1 = [int(q * s) for q in mc["region"]]
                sub = src[y0:y1, x0:x1]; wall = ((sub[..., 0] - sub[..., 2]) < mc.get("rb_max", 55)) & (sub[..., 1] > mc.get("g_min", 140))
                bgm = graw[y0:y1, x0:x1] < mc.get("bg_below", 12)
                cut = Image.fromarray(((wall & bgm) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(mc.get("feather", 1.5) * s))
                cutf = np.asarray(cut).astype(np.float32) / 255.0
                if i % 12 == 0: print("mask_cut frame", i, "t=%.2f" % (i / fps), "pixels", int((cutf > 0.5).sum()), flush=True)
                a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - cutf)
            for (ex0, ey0, ex1, ey1, et0, et1) in v.get("erase_t", []):   # a box wiped for a moment: a flash the matte should not have
                if et0 <= i / fps <= et1: a[int(ey0 * s):int(ey1 * s), int(ex0 * s):int(ex1 * s)] = 0
            if DBG is not None and i not in DBG:   # DBG_FRAME: only those frames get the edge passes, then the run stops
                if i > max(DBG): break
                i += 1; continue
            if v.get("refine") and src is not None:
                a, C, band = refine(a, src, s, v["refine"], skipm)
                rgb = np.where(band[..., None], C, rgb)
            if pl and src is not None:
                B_, ok_ = keyplate.relight(P_, n_, src, a, s, pl)
                if skipm is not None: ok_ = ok_ & ~skipm
                a0_ = a
                a, rgb, st = keyplate.refine_plate(a, rgb, src, B_, ok_, s, pl, n_, i / fps)
                if DBG is not None:
                    o_ = os.environ.get("DBG_OUT", "dbg_%04d.npz")
                    np.savez_compressed(o_ % i if "%" in o_ else o_, a0=a0_, a=a, rgb=rgb, src=src, B=B_, ok=ok_, n=n_, s=s)
                    print("debug frame", i, st, flush=True); i += 1; continue
                for k_ in ("band", "wallbits", "missed", "recovered", "soft", "kept", "filled"): pstat[k_] += st[k_]
                pstat["frames"] += 1; aud = (B_, ok_)
                if i % 48 == 0: print("plate frame", i, st, flush=True)
            a = a * ramp
            show = False
            for k, st in enumerate(cond):
                ua = st["until_alpha"]; x0, y0, x1, y1 = [int(q * s) for q in ua["box"]]
                vis = i / fps < ua.get("after", 0) or (i / fps < ua.get("until", 1e9) and fr[y0:y1, x0:x1, 3].mean() < ua.get("thresh", 120))
                if vis != handed[k]: print("still", k, "visible" if vis else "hidden", "at frame", i, "t=%.3f" % (i / fps), flush=True); handed[k] = vis
                show = show or vis
            yield i, rgb, a, src, show, (aud if pl and src is not None else None)
            i += 1
    store = {}; ready = {}; st_ = {"next": 0, "fixed": 0}
    def flush(final=False):
        while st_["next"] in ready:
            j = st_["next"]; sj = dup.get(j, j)
            if sj != j and sj in store: data = store[sj]; print("frame", j, "shows frame", sj, flush=True)
            elif sj != j and sj > j and not final: break
            else: data = ready[j]
            enc.stdin.write(data); del ready[j]; st_["next"] += 1
            if st_["next"] % 60 == 0: print("frame", st_["next"], flush=True)
    def finish(i, rgb, a, src, show, aud, pa, na):
        if pa is not None and na is not None and src is not None:
            for (x0, y0, x1, y1), t0, t1, mode in flick:
                if t0 <= i / fps <= t1:
                    c = a[y0:y1, x0:x1]; p = pa[y0:y1, x0:x1]; q = na[y0:y1, x0:x1]
                    med = np.minimum(c, np.minimum(p, q)) if mode == "min" else np.maximum(np.minimum(p, q), np.minimum(np.maximum(p, q), c))
                    up = med > c + 0.02; down = med < c - 0.02
                    if up.sum() + down.sum() > 40:
                        rgb = np.array(rgb, copy=True); a = np.array(a, copy=True)
                        rgb[y0:y1, x0:x1] = np.where(up[..., None], src[y0:y1, x0:x1], rgb[y0:y1, x0:x1]); a[y0:y1, x0:x1] = med
                        st_["fixed"] += 1; print("flicker fix frame", i, "t=%.3f" % (i / fps), "up", int(up.sum()), "down", int(down.sum()), flush=True)
        if DUMP is not None: DUMP.append((a[::2, ::2] * 255).astype(np.uint8))
        canvas = (bg_c if show else bg).copy(); place(canvas, rgb, a, vx, vy)
        if AUDIT and aud is not None:
            excl = ramp < 0.98
            if show:
                for st in cond:   # the still's own footprint (it stands in for the candy the matte does not have)
                    sw, sh = Image.open(st["png"]).size; pad = int(12 * s)
                    x0 = int((st["src_pos"][0] - v["src_pos"][0]) * s); y0 = int((st["src_pos"][1] - v["src_pos"][1]) * s)
                    excl[max(0, y0 - pad):y0 + int(sh * s) + pad, max(0, x0 - pad):x0 + int(sw * s) + pad] = True
            res, wk, am = keyplate.audit(a, src, aud[0], aud[1], n_, s, excl, pl)
            res = dict(frame=i, t=round(i / fps, 3), shown_as=dup.get(i, i), **res)
            if aw[0] is None:
                aw[0] = csv.DictWriter(open(os.path.join(AUDIT, "audit.csv"), "w", newline=""), fieldnames=list(res)); aw[0].writeheader()
            aw[0].writerow(res)
            y0, x0 = max(vy, 0), max(vx, 0); y1, x1 = min(vy + ch, H), min(vx + cw, W)
            ov = keyplate.overlay(canvas[y0:y1, x0:x1], wk[y0 - vy:y1 - vy, x0 - vx:x1 - vx], am[y0 - vy:y1 - vy, x0 - vx:x1 - vx])
            Image.fromarray(ov).save(os.path.join(AUDIT, "f%04d.jpg" % i), quality=86)
        data = np.clip(canvas, 0, 255).astype(np.uint8).tobytes()
        if i in keep: store[i] = data
        ready[i] = data; flush()
    aw = [None]
    if AUDIT: os.makedirs(AUDIT, exist_ok=True)
    prev = cur = None
    for stt in frames():
        if cur is not None: finish(*cur, prev[2] if prev is not None else None, stt[2])
        prev, cur = cur, stt
    if cur is not None: finish(*cur, prev[2] if prev is not None else None, None)
    flush(final=True)
    enc.stdin.close(); enc.wait(); print("done", st_["next"], "frames, ffmpeg", enc.returncode, "flicker-fixed frames", st_["fixed"])
    if pl: print("plate pass", pstat)
    if DUMP is not None: np.save(os.environ["DUMP_ALPHA"], np.stack(DUMP)); print("alpha saved", len(DUMP))
if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    if len(sys.argv) > 2 and sys.argv[2] == "half":
        spec["size"] = [spec["size"][0] // 2, spec["size"][1] // 2]; spec["s"] = spec["s"] / 2; spec["offset"] = [spec["offset"][0] / 2, spec["offset"][1] / 2]
        spec["out"] = spec["out"].replace(".mp4", "_half.mp4")
    run(spec)
