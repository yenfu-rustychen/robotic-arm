# Review a vidfilm9 audit (13 December 2026).
#   python audit_review.py <auditdir> summary [wall_px] [miss_px]   -> totals, worst frames, flagged time spans
#   python audit_review.py <auditdir> sheets <outdir> [per] [y0]       -> contact sheets of EVERY frame (per sheet: per,
#                                                                       default 16), cropped from y0 down, frame + time on each
#   python audit_review.py <auditdir> frames <outdir> f1 f2 ...        -> those frames full size, side by side in pairs
import sys, os, csv, glob
from PIL import Image, ImageDraw

d = sys.argv[1]; mode = sys.argv[2]
rows = list(csv.DictReader(open(os.path.join(d, "audit.csv"))))
for r in rows:
    for k in r:
        r[k] = float(r[k]) if k == "t" else int(float(r[k]))

if mode == "summary":
    wpx = int(sys.argv[3]) if len(sys.argv) > 3 else 60; mpx = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    print("frames", len(rows))
    for k in ("wall_kept", "arm_missing"):
        v = sorted(r[k] for r in rows)
        print("%-12s median %5d  90th %5d  max %6d  frames > threshold: %d" % (k, v[len(v) // 2], v[int(len(v) * .9)], v[-1], sum(x > (wpx if k == "wall_kept" else mpx) for x in v)))
    for k in ("wall_kept", "arm_missing"):
        print("worst %s:" % k, [(r["frame"], r["t"], r[k], r[k + "_max"]) for r in sorted(rows, key=lambda r: -r[k])[:10]])
    if "halo" in rows[0]:
        v = sorted(r["halo"] for r in rows)
        print("halo (half-see-through wall-coloured px): median %d  90th %d  max %d" % (v[len(v) // 2], v[int(len(v) * .9)], v[-1]))
        print("worst halo:", [(r["frame"], r["t"], r["halo"]) for r in sorted(rows, key=lambda r: -r["halo"])[:8]])
    bad = [r for r in rows if r["wall_kept"] > wpx or r["arm_missing"] > mpx]
    spans = []
    for r in bad:
        if spans and r["frame"] - spans[-1][1] <= 2: spans[-1][1] = r["frame"]
        else: spans.append([r["frame"], r["frame"]])
    print("flagged spans (frames):", [(a, b, "%.2f-%.2f s" % (a / 24, b / 24)) for a, b in spans])
elif mode == "sheets":
    out = sys.argv[3]; per = int(sys.argv[4]) if len(sys.argv) > 4 else 16; y0 = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    os.makedirs(out, exist_ok=True)
    files = sorted(glob.glob(os.path.join(d, "f*.jpg")))
    cols = 4
    for si in range(0, len(files), per):
        chunk = files[si:si + per]
        tiles = []
        for f in chunk:
            im = Image.open(f); im = im.crop((0, y0, im.width, im.height))
            im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
            i = int(os.path.basename(f)[1:5]); r = rows[i] if i < len(rows) else None
            dr = ImageDraw.Draw(im)
            lab = "%d  %.2fs" % (i, i / 24) + ("  W%d M%d" % (r["wall_kept"], r["arm_missing"]) if r else "")
            dr.rectangle((0, 0, 200, 16), fill=(0, 0, 0)); dr.text((4, 2), lab, fill=(255, 255, 0))
            tiles.append(im)
        tw, th = tiles[0].size; rws = -(-len(tiles) // cols)
        sh = Image.new("RGB", (cols * tw + (cols - 1) * 4, rws * th + (rws - 1) * 4), (255, 255, 255))
        for k, im in enumerate(tiles): sh.paste(im, ((k % cols) * (tw + 4), (k // cols) * (th + 4)))
        sh.save(os.path.join(out, "sheet_%03d.jpg" % (si // per)), quality=88)
    print("sheets", -(-len(files) // per), "in", out)
elif mode == "frames":
    out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    fs = [int(x) for x in sys.argv[4:]]
    for k in range(0, len(fs), 2):
        ims = [Image.open(os.path.join(d, "f%04d.jpg" % f)) for f in fs[k:k + 2]]
        sh = Image.new("RGB", (sum(im.width for im in ims) + 6 * (len(ims) - 1), ims[0].height), (255, 255, 255))
        x = 0
        for f, im in zip(fs[k:k + 2], ims):
            ImageDraw.Draw(im).text((6, 6), "frame %d  %.2fs" % (f, f / 24), fill=(255, 255, 0)); sh.paste(im, (x, 0)); x += im.width + 6
        sh.save(os.path.join(out, "frames_%04d.jpg" % fs[k]), quality=90)
    print("done")
