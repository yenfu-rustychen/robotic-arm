# Matte clean-up for the hero film (no generation): the cut-out's edge is re-derived from the real pixels.
#  1. specks: pieces of the mask smaller than min_area are dropped; pinholes smaller than hole_area are closed.
#  2. edge band: a strip `band` px either side of the mask edge is treated as unknown. In it, the local wall colour B
#     (normalised blur of the pixels just outside) and the local arm colour F (pixels just inside) are estimated, and
#     alpha is the projection of the real pixel onto the line from B to F. Where F and B are too alike to tell apart
#     (beige tape on a beige wall), it falls back to the old mask, anti-aliased.
#  3. colour: in the band the wall's share is taken out of the pixel, C = (I - (1 - a) B) / a, so no light rim is left
#     when the arm is put on the dark backdrop.
import numpy as np
from scipy import ndimage as ndi

f32 = np.float32


def _g(x, sig):
    if x.ndim == 3:
        return ndi.gaussian_filter(x, sigma=(sig, sig, 0))
    return ndi.gaussian_filter(x, sigma=sig)


def refine(a, I, s, rf, skip=None):
    """a: alpha 0..1 (h, w); I: the real pixels (h, w, 3) float; s: scale; rf: settings; skip: bool mask to leave alone.
    Returns (alpha, colour, band)."""
    r = max(1, int(round(rf.get("band", 3) * s)))
    hard = a > 0.5
    # 1. specks
    lab, n = ndi.label(hard)
    if n > 1:
        sizes = ndi.sum(hard, lab, np.arange(1, n + 1))
        small = np.zeros(n + 1, bool); small[1:] = sizes < rf.get("min_area", 150) * s * s
        drop = small[lab]
        if drop.any():
            kept = hard & ~drop
            zone = ndi.binary_dilation(drop, iterations=3) & ~ndi.binary_dilation(kept, iterations=3)
            a = np.where(zone, 0, a).astype(f32); hard = kept
    holes = ~hard
    lab, n = ndi.label(holes)
    if n > 1:
        sizes = ndi.sum(holes, lab, np.arange(1, n + 1))
        edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        fill = np.zeros(n + 1, bool); fill[1:] = sizes < rf.get("hole_area", 30) * s * s; fill[edge] = False; fill[0] = False
        fm = fill[lab]
        if fm.any():
            a = np.where(fm, 1, a).astype(f32); hard = hard | fm
    # 2. edge band
    fgm = ndi.binary_erosion(hard, iterations=r)
    bgm = ~ndi.binary_dilation(hard, iterations=r)
    band = ~fgm & ~bgm
    if skip is not None:
        band &= ~skip
    # thin parts (the servo cable, claw tips) keep their old edge: only the edge of solid parts is re-derived
    thick = ndi.binary_opening(hard, iterations=r + rf.get("thin", 1))
    bref = band & ndi.binary_dilation(thick, iterations=r + 1)
    sig = rf.get("sigma", 1.6) * r
    wb = _g(bgm.astype(f32), sig); wf = _g(fgm.astype(f32), sig)
    B = _g(I * bgm[..., None], sig) / np.maximum(wb, 1e-4)[..., None]
    F = _g(I * fgm[..., None], sig) / np.maximum(wf, 1e-4)[..., None]
    d = F - B; dd = (d * d).sum(-1)
    ap = np.clip(((I - B) * d).sum(-1) / np.maximum(dd, 1.0), 0, 1)
    ap = _g(ap.astype(f32), rf.get("smooth", 0.5) * s)
    c0, c1 = rf.get("conf", [18, 45])
    conf = np.clip((np.sqrt(dd) - c0) / (c1 - c0), 0, 1) * np.clip(wf / 0.04, 0, 1) * np.clip(wb / 0.04, 0, 1)
    asm = _g(hard.astype(f32), rf.get("aa", 0.7) * s)
    an = np.where(bref, conf * ap + (1 - conf) * asm, a).astype(f32)
    # 3. colour without the wall in it
    C = np.clip((I - (1 - an)[..., None] * B) / np.maximum(an, 0.05)[..., None], 0, 255)
    low = np.clip(an / 0.3, 0, 1)[..., None]
    Fok = np.where((wf > 0.01)[..., None], F, I)
    C = C * low + Fok * (1 - low)
    return an, C.astype(f32), band
