#!/usr/bin/env python3
"""The claw, frame by frame: the original video next to the cut-out film, cropped around the claw as it moves.

    claw_review.py <spec.json> <film.mp4> <outdir> [step] [first] [last]

CLAW_ZOOM=2 draws each pair twice as big (6 pairs a sheet, 2 across) to look at the edges closely.

The claw's centre (in arm_crop3 px) is keyed by hand every half second or so below and eased in between.
Each tile pair is drawn on the film's own dark backdrop for the original too, so the eye compares like with like
only on the cut-out side. Sheets of 12 pairs go to <outdir>/claw_NNN.jpg.
"""
import json
import os
import sys

import cv2
import numpy as np

# (time s, claw centre x, y in arm_crop3 px), read off source sheets taken every 0.5 s
KEYS = [(0, 690, 330), (2, 700, 330), (4, 750, 320), (7, 720, 330), (7.5, 660, 360), (8.5, 625, 375), (9, 600, 390),
        (10.5, 600, 390), (11.5, 665, 390), (12, 700, 320), (14.5, 690, 320), (15, 550, 300), (15.5, 490, 290),
        (16, 455, 300), (17.5, 450, 320), (19.92, 450, 320)]
BW, BH = 300, 340


def centre(t):
    for (t0, x0, y0), (t1, x1, y1) in zip(KEYS, KEYS[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u)
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    return KEYS[-1][1:]


def main():
    spec_p, film_p, out = sys.argv[1:4]
    step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    first = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    last = int(sys.argv[6]) if len(sys.argv) > 6 else 10 ** 9
    spec = json.load(open(spec_p))
    v, s = spec["video"], spec["s"]
    vx, vy = spec["offset"][0] + v["src_pos"][0] * s, spec["offset"][1] + v["src_pos"][1] * s
    fps = spec.get("fps", 24)
    os.makedirs(out, exist_ok=True)
    src = cv2.VideoCapture(os.path.join(os.path.dirname(os.path.abspath(spec_p)), "arm_crop3.mp4"))
    film = cv2.VideoCapture(film_p)
    pairs, i, sheet = [], 0, 0
    Z = float(os.environ.get("CLAW_ZOOM", 1))
    cols, per = (3, 12) if Z == 1 else (2, 6)
    TW, TH = int(BW * Z), int(BH * Z)

    def flush():
        nonlocal pairs, sheet
        if not pairs:
            return
        blank = np.zeros_like(pairs[0])
        pairs += [blank] * (-len(pairs) % cols)
        rows = [np.hstack(pairs[r:r + cols]) for r in range(0, len(pairs), cols)]
        cv2.imwrite(os.path.join(out, "claw_%03d.jpg" % sheet), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
        sheet += 1
        pairs = []

    while True:
        ok1, a = src.read()
        ok2, b = film.read()
        if not (ok1 and ok2) or i > last:
            break
        if i >= first and (i - first) % step == 0:
            cx, cy = centre(i / fps)
            x0 = int(np.clip(cx - BW / 2, 0, a.shape[1] - BW)); y0 = int(np.clip(cy - BH / 2, 0, a.shape[0] - BH))
            sa = a[y0:y0 + BH, x0:x0 + BW]
            fx0, fy0 = int(round(vx + x0 * s)), int(round(vy + y0 * s))
            fb = b[max(fy0, 0):fy0 + int(BH * s), max(fx0, 0):fx0 + int(BW * s)]
            fb = cv2.resize(fb, (TW, TH), interpolation=cv2.INTER_AREA if Z * BW < fb.shape[1] else cv2.INTER_CUBIC)
            sa = cv2.resize(sa, (TW, TH), interpolation=cv2.INTER_CUBIC) if Z != 1 else sa
            pair = np.hstack([sa, np.full((TH, 4, 3), 255, np.uint8), fb, np.zeros((TH, 10, 3), np.uint8)])
            cv2.putText(pair, "f%d %.2fs" % (i, i / fps), (6, 18), 0, .55, (0, 255, 255), 2)
            pairs.append(pair)
            if len(pairs) == per:
                flush()
        i += 1
    flush()
    print("sheets", sheet)


if __name__ == "__main__":
    main()
