# Edge clean-up for the hero film against the clean plate (since 13 December 2026; no generation, real pixels only).
# cleanmatte.refine guesses the wall colour behind an edge from a blur of the pixels just outside it. Here the wall is
# known exactly: plate.py took it from the frames where the arm was elsewhere (the phone did not move). The wall's
# light changes from second to second, so relight() first scales the plate, per colour channel, by a smooth gain field
# measured on the wall pixels visible around the arm in this frame.
# refine():
#  * in a band either side of the matte's edge, alpha = where the real pixel lies on the line from the wall colour B to
#    the arm colour F next to it (F from the pixels just inside). Thin parts (the cable, the claw's fingers) get this too,
#    so they come out crisp and opaque instead of soft.
#  * wall left inside the matte near its edge (between the claw's fingers, beside the cable) is cut: where the pixel
#    matches the relit wall to within the noise, alpha goes to 0.
#  * the wall's share is taken out of every edge pixel's colour, C = B + (I - B) / a, so no light rim is left on the
#    dark backdrop.
# Where the wall was never seen (the column stands there the whole time) or wall and arm are the same colour (beige
# tape on the beige wall), the old alpha is kept.
import numpy as np
from scipy import ndimage as ndi

f32 = np.float32


def _g(x, sig):
    return ndi.gaussian_filter(x, sigma=(sig, sig, 0) if x.ndim == 3 else sig)


def load(npy, n_npy, cw, ch):
    """Plate and its count, scaled to the film's video pixels (cw x ch)."""
    from PIL import Image
    P = np.load(npy); n = np.load(n_npy).astype(f32)
    valid = ~np.isnan(P).any(-1)
    P = np.where(valid[..., None], P, 0).astype(f32)
    Ps = np.stack([np.asarray(Image.fromarray(P[..., c]).resize((cw, ch), Image.BILINEAR)) for c in range(3)], -1).astype(f32)
    ns = np.asarray(Image.fromarray(n).resize((cw, ch), Image.NEAREST)).astype(f32)
    vs = np.asarray(Image.fromarray(valid.astype(f32)).resize((cw, ch), Image.BILINEAR)) > 0.999
    return Ps, np.where(vs, ns, 0).astype(f32)


def relight(P, n, I, a, s, cfg):
    """Scale the plate to this frame's light. a: the frame's alpha (0..1). Returns (B, ok)."""
    keep = int(round(cfg.get("bg_margin", 4) * s))
    wall = ~ndi.binary_dilation(a > 0.03, iterations=keep) & (n >= cfg.get("min_n", 15))
    sig = cfg.get("gain_sigma", 30) * s
    m = wall.astype(f32)
    # the light field is smooth, so it is measured at a quarter of the size and scaled back up
    q = 4; h, w = m.shape; hq, wq = -(-h // q), -(-w // q)

    def down(x):
        pad = [(0, hq * q - h), (0, wq * q - w)] + ([(0, 0)] if x.ndim == 3 else [])
        x = np.pad(x, pad, mode="edge")
        return x.reshape(hq, q, wq, q, *x.shape[2:]).mean((1, 3))

    def up(x):
        z = (h / x.shape[0], w / x.shape[1]) + ((1,) if x.ndim == 3 else ())
        return ndi.zoom(x, z, order=1)[:h, :w]

    mq = down(m); wm = up(_g(mq, sig / q))
    num = _g(down(I * m[..., None]), sig / q); den = _g(down(P * m[..., None]), sig / q)
    gain = up(np.clip((num + 1.0) / (den + 1.0), 0.5, 2.0))
    B = P * gain
    ok = (n >= cfg.get("min_n", 15)) & (wm > cfg.get("min_support", 0.08))
    return B.astype(f32), ok


def _dist(D):
    """Colour distance that counts a change of brightness (a shadow, the light changing) less than a change of hue."""
    Y = D.mean(-1, keepdims=True)
    return np.sqrt(((D - Y) ** 2).sum(-1) + 0.35 * (Y[..., 0] ** 2))


def refine(a, rgb, I, B, ok, s, cfg):
    """a: alpha 0..1; rgb: the colour the film would use; I: the real pixels; B, ok: relit plate and where it holds.
    Returns (alpha, colour, stats)."""
    hard = a > 0.5
    r = max(1, int(round(cfg.get("band", 3) * s)))
    near = ndi.binary_dilation(hard, iterations=r) & ~ndi.binary_erosion(hard, iterations=r)
    D = I - B; d = _dist(ndi.gaussian_filter(D, (0.7, 0.7, 0)))
    # arm colour next to each edge pixel: the pixels one step inside the matte, averaged nearby
    fgm = ndi.binary_erosion(hard, iterations=1) & ~(ok & (d < cfg.get("wall_d", 7)))
    sf = cfg.get("f_sigma", 2.0) * s
    wf = _g(fgm.astype(f32), sf)
    F = _g(I * fgm[..., None], sf) / np.maximum(wf, 1e-4)[..., None]
    FB = F - B; fb2 = (FB * FB).sum(-1)
    proj = ((I - B) * FB).sum(-1) / np.maximum(fb2, 1.0)
    lo = cfg.get("proj_floor", 0.06)
    ap = np.clip((proj - lo) / (1 - 2 * lo), 0, 1)
    c0, c1 = cfg.get("conf", [22, 50])
    conf = np.clip((np.sqrt(fb2) - c0) / (c1 - c0), 0, 1) * np.clip(wf / 0.05, 0, 1) * ok
    band = near & ok
    an = np.where(band, conf * ap + (1 - conf) * a, a)
    # wall kept inside the matte close to its edge: cut it. The test uses the full colour distance (brightness counts
    # fully), so a white part in front of a grey part of the wall is not mistaken for wall. Only pieces that touch the
    # outside of the matte and are big enough to be real wall are cut, and small holes the cut leaves are filled again.
    reach = int(round(cfg.get("cut_reach", 10) * s))
    edgezone = hard & ndi.binary_dilation(~hard, iterations=reach)
    drgb = np.sqrt((ndi.gaussian_filter(D, (1.0, 1.0, 0)) ** 2).sum(-1))
    cand = edgezone & ok & (drgb < cfg.get("wall_rgb", 11))
    cand = ndi.binary_opening(cand, iterations=1)
    lab, k = ndi.label(cand)
    wallbit = np.zeros_like(cand)
    if k:
        touch = ndi.binary_dilation(~hard, iterations=2)
        ids = np.arange(1, k + 1)
        area = ndi.sum(cand, lab, ids); tch = ndi.sum(touch & cand, lab, ids)
        good = np.zeros(k + 1, bool); good[1:] = (area >= cfg.get("wall_min_area", 20) * s * s) & (tch > 0)
        wallbit = good[lab]
    soft = ndi.gaussian_filter(wallbit.astype(f32), 0.8 * s)
    an = an * (1 - soft)
    hole = ndi.binary_fill_holes(an > 0.5) & ~(an > 0.5)
    lab, k = ndi.label(hole)
    if k:
        area = ndi.sum(hole, lab, np.arange(1, k + 1))
        small = np.zeros(k + 1, bool); small[1:] = area < cfg.get("hole_area", 40) * s * s
        an = np.where(small[lab], np.maximum(an, a), an)
    # do not let the matte grow more than `grow` px past where it was
    grow = int(round(cfg.get("grow", 2) * s))
    an = np.where(ndi.binary_dilation(a > 0.02, iterations=grow), an, 0).astype(f32)
    sm = cfg.get("smooth", 0.4) * s
    if sm > 0:   # soften only what was changed, so the rest of the matte stays as sharp as it was
        ch_ = ndi.binary_dilation(band | wallbit, iterations=2)
        an = np.where(ch_, ndi.gaussian_filter(an, sm), an).astype(f32)
    # colour without the wall in it, on the pixels that changed
    touched = (band | (soft > 0.01)) & (an > 0.003)
    C = np.clip(B + (I - B) / np.maximum(an, 0.05)[..., None], 0, 255)
    low = np.clip(an / 0.35, 0, 1)[..., None]
    Fok = np.where((wf > 0.01)[..., None], F, I)
    C = C * low + Fok * (1 - low)
    out = np.where(touched[..., None], C, rgb).astype(f32)
    stats = {"band": int(band.sum()), "wallbits": int(wallbit.sum())}
    return an, out, stats
