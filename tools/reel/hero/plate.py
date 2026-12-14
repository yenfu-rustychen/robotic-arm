# Clean plate for the hero film (since 13 December 2026): the wall behind the arm, from the real footage.
# The phone did not move, so every wall pixel is seen in the frames where the arm is not in front of it.
# A pixel counts as wall in a frame only if BOTH cut-outs say so (the Magnific matte arm_cut3 and the Higgsfield
# clip hf_cut3, which keeps the base box when Magnific drops it), 6 px away from anything either calls arm.
# Output (in the crop's 852x710 pixels): plate.npy (median wall colour, float32, NaN where never seen) and
# plate_n.npy (how many sampled frames saw the wall there). The wall's light changes from second to second, so
# vidfilm8 relights this plate for each frame before using it (see cleanplate.relight).
# Time windows (optional 6th argument, a JSON file of [x0, y0, x1, y1, t0, t1] in crop px and seconds): inside a box,
# only frames between t0 and t1 count. Needed where something that is not wall sits still for seconds while neither
# cut-out has it, so the median would take it for wall: the candy waits on the book for 8 s and hangs in the claw by
# the book until about 10.6 s, so the wall around it is taken from 11.5 s on, after the arm has lifted it away.
# usage: python plate.py <arm_crop3.mp4> <arm_cut3.webm> <hf_cut3.mp4> <outdir> [step] [windows.json]
import sys, subprocess, numpy as np, imageio_ffmpeg
from PIL import Image, ImageFilter

ff = imageio_ffmpeg.get_ffmpeg_exe()
crop, cut, hf, out = sys.argv[1:5]
step = int(sys.argv[5]) if len(sys.argv) > 5 else 2
import json
wins = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else []
W, H = 852, 710


def frames(path, fmt, ch, extra=()):
    p = subprocess.Popen([ff, "-v", "error", *extra, "-i", path, "-f", "rawvideo", "-pix_fmt", fmt, "-"], stdout=subprocess.PIPE)
    n = W * H * ch
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, ch)


rgbs, masks, times = [], [], []
src = zip(frames(crop, "rgb24", 3), frames(cut, "rgba", 4, ("-c:v", "libvpx-vp9")), frames(hf, "gray", 1))
for i, (I, A, G) in enumerate(src):
    if i % step:
        continue
    fg = (A[..., 3] > 16) | (G[..., 0] > 8)
    fg = np.asarray(Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13))) > 0
    masks.append(~fg); rgbs.append(I.copy()); times.append(i / 24)
R = np.stack(rgbs); M = np.stack(masks); times = np.array(times)
print("frames sampled", len(rgbs))
plate = np.full((H, W, 3), np.nan, np.float32)
for y0 in range(0, H, 40):   # median in row strips to keep memory small
    r = R[:, y0:y0 + 40].astype(np.float32); m = M[:, y0:y0 + 40]
    plate[y0:y0 + 40] = np.nanmedian(np.where(m[..., None], r, np.nan), axis=0)
cnt = M.sum(0).astype(np.int32)
# windows: the box's own median from its time span only, matched in colour to the full plate on the box's rim (its
# light is the late frames' light, not the clip's average) and feathered in, so no seam shows
for (x0, y0, x1, y1, t0, t1) in wins:
    sel = (times >= t0) & (times <= t1)
    r = R[sel, y0:y1, x0:x1].astype(np.float32); m = M[sel, y0:y1, x0:x1]
    pw = np.nanmedian(np.where(m[..., None], r, np.nan), axis=0); cw_ = m.sum(0).astype(np.int32)
    h, w = y1 - y0, x1 - x0; rim = np.zeros((h, w), bool); e = 12
    rim[:e] = rim[-e:] = True; rim[:, :e] = rim[:, -e:] = True
    pa = plate[y0:y1, x0:x1]; okr = rim & ~np.isnan(pa).any(-1) & ~np.isnan(pw).any(-1)
    ratio = np.median(pa[okr] / np.maximum(pw[okr], 1), axis=0) if okr.sum() > 50 else np.ones(3)
    pw = pw * ratio
    yy = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]; xx = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
    wt = np.clip(np.minimum(yy, xx) / 16.0, 0, 1).astype(np.float32)
    wt = np.where(np.isnan(pw).any(-1), 0, wt); wt = np.where(np.isnan(pa).any(-1) & ~np.isnan(pw).any(-1), 1, wt)
    plate[y0:y1, x0:x1] = np.where(wt[..., None] > 0, wt[..., None] * np.nan_to_num(pw) + (1 - wt[..., None]) * np.nan_to_num(pa), pa)
    cnt[y0:y1, x0:x1] = np.where(wt > 0.5, cw_, cnt[y0:y1, x0:x1])
    print("window", (x0, y0, x1, y1, t0, t1), "frames", int(sel.sum()), "colour match", np.round(ratio, 3).tolist())
np.save(out + "/plate.npy", plate); np.save(out + "/plate_n.npy", cnt)
Image.fromarray(np.nan_to_num(plate, nan=0).clip(0, 255).astype(np.uint8)).save(out + "/plate.png")
Image.fromarray((np.clip(cnt / max(cnt.max(), 1), 0, 1) * 255).astype(np.uint8)).save(out + "/plate_n.png")
print("never seen:", int((cnt == 0).sum()), " seen in < 20 frames:", int((cnt < 20).sum()), "of", W * H)
