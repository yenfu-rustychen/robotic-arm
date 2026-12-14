# Fast matte clean-up and audit for the hero film (13 December 2026), with OpenCV. No generation: real pixels only.
#  refine_local: cleanmatte.refine (specks, pinholes, edge re-derived from the wall just outside it) at OpenCV speed.
#  load / relight / refine_plate: the edge re-derived against the clean plate of the wall (plate.py), relit to the
#    frame's light; wall left inside the matte near its edge is cut; arm the matte missed next to its edge is taken
#    back; the wall's tint is taken out of the edge colour.
#  audit: per frame, how many pixels of wall are still in the cut-out and how many pixels of arm are missing,
#    measured against the relit plate, plus an overlay picture marking them (red = wall kept, cyan = arm missing).
import numpy as np, cv2

f32 = np.float32


def g(x, sig):
    return cv2.GaussianBlur(x, (0, 0), float(sig)) if sig > 0 else x


def _k(r):
    r = max(1, int(r)); return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def dil(m, r):
    return cv2.dilate(m.astype(np.uint8), _k(r)) > 0 if r > 0 else m


def ero(m, r):
    return cv2.erode(m.astype(np.uint8), _k(r), borderType=cv2.BORDER_REPLICATE) > 0 if r > 0 else m


def comps(m):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    return n, lab, st


# ---------------------------------------------------------------- cleanmatte.refine, OpenCV port
def refine_local(a, I, s, rf, skip=None):
    r = max(1, int(round(rf.get("band", 3) * s)))
    hard = a > 0.5
    n, lab, st = comps(hard)
    if n > 2:
        small = np.zeros(n, bool); small[1:] = st[1:, cv2.CC_STAT_AREA] < rf.get("min_area", 150) * s * s
        drop = small[lab]
        if drop.any():
            kept = hard & ~drop
            zone = dil(drop, 3) & ~dil(kept, 3)
            a = np.where(zone, 0, a).astype(f32); hard = kept
    holes = ~hard
    n, lab, st = comps(holes)
    if n > 2:
        h, w = a.shape
        x0, y0, ww, hh = st[:, 0], st[:, 1], st[:, 2], st[:, 3]
        border = (x0 == 0) | (y0 == 0) | (x0 + ww >= w) | (y0 + hh >= h)
        fill = (st[:, cv2.CC_STAT_AREA] < rf.get("hole_area", 30) * s * s) & ~border; fill[0] = False
        fm = fill[lab]
        if fm.any(): a = np.where(fm, 1, a).astype(f32); hard = hard | fm
    fgm = ero(hard, r); bgm = ~dil(hard, r)
    band = ~fgm & ~bgm
    if skip is not None: band &= ~skip
    thick = cv2.morphologyEx(hard.astype(np.uint8), cv2.MORPH_OPEN, _k(r + rf.get("thin", 1))) > 0
    bref = band & dil(thick, r + 1)
    sig = rf.get("sigma", 1.6) * r
    wb = g(bgm.astype(f32), sig); wf = g(fgm.astype(f32), sig)
    B = g(I * bgm[..., None], sig) / np.maximum(wb, 1e-4)[..., None]
    F = g(I * fgm[..., None], sig) / np.maximum(wf, 1e-4)[..., None]
    d = F - B; dd = (d * d).sum(-1)
    ap = np.clip(((I - B) * d).sum(-1) / np.maximum(dd, 1.0), 0, 1).astype(f32)
    ap = g(ap, rf.get("smooth", 0.5) * s)
    c0, c1 = rf.get("conf", [18, 45])
    conf = np.clip((np.sqrt(dd) - c0) / (c1 - c0), 0, 1) * np.clip(wf / 0.04, 0, 1) * np.clip(wb / 0.04, 0, 1)
    asm = g(hard.astype(f32), rf.get("aa", 0.7) * s)
    an = np.where(bref, conf * ap + (1 - conf) * asm, a).astype(f32)
    C = np.clip((I - (1 - an)[..., None] * B) / np.maximum(an, 0.05)[..., None], 0, 255)
    low = np.clip(an / 0.3, 0, 1)[..., None]
    Fok = np.where((wf > 0.01)[..., None], F, I)
    C = C * low + Fok * (1 - low)
    return an, C.astype(f32), band


# ---------------------------------------------------------------- the clean plate
def thin_fill(P, n, valid, cfg):
    """Where the wall was seen in only a few frames (the claw's usual place) the median still carries ghosts of the
    claw and the cable. The wall itself is smooth, so there the plate leans on the well-seen wall around it, filled
    in mostly sideways so the shelf's edge stays straight."""
    lo, hi = cfg.get("n_lo", 10), cfg.get("n_hi", 40)
    good = (valid & (n >= hi)).astype(f32)
    fill = np.zeros_like(P); have = np.zeros(n.shape, f32)
    for sc in cfg.get("scales", (6, 12, 24, 48)):
        sx, sy = sc * cfg.get("x_stretch", 2.5), sc * cfg.get("y_squash", 0.6)
        w = cv2.GaussianBlur(good, (0, 0), sx, sigmaY=sy)
        f = cv2.GaussianBlur(P * good[..., None], (0, 0), sx, sigmaY=sy) / np.maximum(w, 1e-6)[..., None]
        take = (have < 0.5) & (w > 0.15)
        fill[take] = f[take]; have[take] = 1
    k = np.clip((n - lo) / float(hi - lo), 0, 1)[..., None]
    k = np.where(have[..., None] > 0, k, 1.0)
    return np.where(valid[..., None], P * k + fill * (1 - k), P).astype(f32)


def load(npy, n_npy, cw, ch, fill=None):
    P = np.load(npy); n = np.load(n_npy).astype(f32)
    valid = ~np.isnan(P).any(-1)
    P = np.where(valid[..., None], P, 0).astype(f32)
    if fill:
        P = thin_fill(P, n, valid, fill)
    Ps = cv2.resize(P, (cw, ch), interpolation=cv2.INTER_LINEAR)
    ns = cv2.resize(n, (cw, ch), interpolation=cv2.INTER_NEAREST)
    vs = cv2.resize(valid.astype(f32), (cw, ch), interpolation=cv2.INTER_LINEAR) > 0.999
    return Ps.astype(f32), np.where(vs, ns, 0).astype(f32)


def relight(P, n, I, a, s, cfg):
    """The plate scaled, per colour channel, by a smooth gain field measured on the wall visible in this frame."""
    wall = ~dil(a > 0.03, round(cfg.get("bg_margin", 4) * s)) & (n >= cfg.get("min_n", 15))
    sig = cfg.get("gain_sigma", 30) * s
    h, w = wall.shape; q = 4; sz = (max(1, w // q), max(1, h // q))
    dn = lambda x: cv2.resize(x, sz, interpolation=cv2.INTER_AREA)
    up = lambda x: cv2.resize(x, (w, h), interpolation=cv2.INTER_LINEAR)

    far = cfg.get("far_sigma", 3.0)

    def fit(m):
        """Gain at the normal width, and where little wall is close (inside the claw, behind the forearm) the gain
        measured over a width `far` times wider: the wall's light changes slowly, so that is still a fair guess."""
        m = m.astype(f32); md = dn(m); res = []
        for sg in (sig, sig * far):
            num = g(dn(I * m[..., None]), sg / q); den = g(dn(P * m[..., None]), sg / q)
            res.append((np.clip((num + 1e-3) / (den + 1e-3), 0.5, 2.0), g(md, sg / q)))
        (g1, w1), (g2, w2) = res
        k = np.clip(w1 / cfg.get("near_support", 0.25), 0, 1)[..., None]
        return up((g1 * k + g2 * (1 - k)).astype(f32)), up(w1), up(w2)
    gain, wm, wf = fit(wall)
    # Second fit without what is clearly not wall. Something the matte missed (the candy at 8.9 s) would otherwise
    # pull the gain toward its own colour, tint the plate there and hide itself from the recovery below.
    rob = cfg.get("robust_d", 30)
    if rob:
        d1, _ = dists(I, P * gain)
        gain, wm, wf = fit(wall & ~dil(d1 > rob, round(cfg.get("robust_pad", 3) * s)))
    ok = (n >= cfg.get("min_n", 15)) & ((wm > cfg.get("min_support", 0.08)) | (wf > cfg.get("far_support", 0.03)))
    return (P * gain).astype(f32), ok


def dists(I, B):
    """(hue-weighted distance, plain RGB distance) between the frame and the relit wall, lightly smoothed."""
    D = g(I - B, 0.8)
    Y = D.mean(-1, keepdims=True)
    d = np.sqrt(((D - Y) ** 2).sum(-1) + 0.35 * Y[..., 0] ** 2)
    return d.astype(f32), np.sqrt((D * D).sum(-1)).astype(f32)


def track_at(keys, t):
    """A point eased between hand-set keys [(t, x, y), ...] (crop px): where the claw is at time t."""
    if t <= keys[0][0]:
        return keys[0][1], keys[0][2]
    for (t0, x0, y0), (t1, x1, y1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6); u = u * u * (3 - 2 * u)
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    return keys[-1][1], keys[-1][2]


def track_box(shape, s, keys, box, t):
    """The box [dx0, dy0, dx1, dy1] (crop px) around the tracked point at time t, as a mask at scale s."""
    m = np.zeros(shape, bool)
    cx, cy = track_at(keys, t)
    bx0, by0, bx1, by1 = box
    m[max(0, int((cy + by0) * s)):max(0, int((cy + by1) * s)), max(0, int((cx + bx0) * s)):max(0, int((cx + bx1) * s))] = True
    return m


def refine_plate(a, rgb, I, B, ok, s, cfg, nplate=None, t=None):
    hard = a > 0.5
    d, drgb = dists(I, B)
    wall_rgb = cfg.get("wall_rgb", 11)
    # 1. wall still inside the matte near its edge: pieces that match the relit wall, touch the outside and are big
    #    enough to be real wall (white plastic in front of the grey rail differs in brightness, so it stays).
    reach = round(cfg.get("cut_reach", 10) * s)
    outside = ~hard
    edgezone = hard & dil(outside, reach)
    cand = edgezone & ok & (drgb < wall_rgb)
    cand = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_OPEN, _k(1)) > 0
    wallbit = np.zeros_like(cand)
    n, lab, st = comps(cand)
    if n > 1:
        touch = dil(outside, 2) & cand
        tc = np.bincount(lab[touch], minlength=n)
        good = (st[:, cv2.CC_STAT_AREA] >= cfg.get("wall_min_area", 20) * s * s) & (tc > 0); good[0] = False
        wallbit = good[lab]
    #    wall seen through a closed ring of the arm (the claw's jaw): not touching the outside, so stricter: a place
    #    where the wall shows often (min_n frames) and a close colour match, in a piece big enough to be real wall
    enc = cfg.get("enclosed"); encm = np.zeros_like(hard)
    if enc:
        cand = hard & ok & (drgb < enc.get("rgb", 9))
        if nplate is not None: cand &= nplate >= enc.get("min_n", 40)
        cand = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_OPEN, _k(1)) > 0
        k, lab, st = comps(cand)
        if k > 1:
            good = st[:, cv2.CC_STAT_AREA] >= enc.get("min_area", 40) * s * s; good[0] = False
            encm = good[lab]; wallbit = wallbit | encm
    #    the claw: wall between its fingers and rods that is a little off the plate (out of focus, a smear of the
    #    finger's reflection) yet plainly wall: smooth, close in colour, and joined to the open background through
    #    more such pixels. Only around the claw (followed through the clip by `track`), so the beige tape on the
    #    forearm, which black tape walls off anyway, is never reached. Alpha there falls off with the colour distance.
    soft = np.zeros_like(hard); asoft = None; sgz = np.zeros_like(hard)
    # soft_grow is one setting or a list of them, each with its own time windows, track and box (the loop over the
    # box at the end; the open jaw as it reaches for the candy; the wall behind the wrist as it carries the candy)
    sgl = cfg.get("soft_grow") or []
    if isinstance(sgl, dict): sgl = [sgl]
    for sgc in sgl:
        if t is None or not any(t0 <= t <= t1 for t0, t1 in sgc.get("t", [[0, 1e9]])): continue
        zone = track_box(hard.shape, s, sgc["track"], sgc.get("box", [-150, -60, 150, 170]), t); sgz |= zone
        Y = I.mean(-1); mu = g(Y, 1.5 * s); tex = np.sqrt(np.maximum(g(Y * Y, 1.5 * s) - mu * mu, 0))
        lo_, hi_ = sgc.get("rgb", [10, 26])
        # "d": the hue-weighted distance, for wall lit brighter than the plate (light thrown off the polished ring)
        dd = d if sgc.get("dist") == "d" else drgb
        okk = ok
        if sgc.get("local"):
            # where the plate never saw the wall (inside the claw's loop over the box) a local wall from this frame:
            # the wall visible round about, spread smoothly into the gap
            outm = ero(a < 0.03, max(1, round(2 * s))).astype(f32)
            Bl = np.zeros_like(I); have = np.zeros(hard.shape, bool)
            for k_, wmin in ((1, 0.15), (2, 0.06), (4, 0.015)):   # the nearest wall there is: finer first, wider where little is close
                sl = sgc["local"] * k_ * s
                wl = g(outm, sl)
                take = ~have & (wl > wmin)
                Bl[take] = (g(I * outm[..., None], sl) / np.maximum(wl, 1e-4)[..., None])[take]; have |= take
            use = zone & ~ok & have
            dl, drl = dists(I, Bl)
            dd = np.where(use, dl if sgc.get("dist") == "d" else drl, dd)
            B = np.where(use[..., None], Bl, B).astype(f32)
            okk = ok | use
        cand = zone & okk & (dd < sgc.get("max_rgb", hi_)) & (tex < sgc.get("tex", 6))
        seeds = ((~hard) | wallbit) & okk
        ss = sgc.get("self_seed")
        if ss:   # a big smooth patch plainly the wall starts itself (15.5-15.9 s: the matte left no hole in that loop)
            k0, lab0, st0 = comps(cand)
            if k0 > 1:
                ar = st0[:, cv2.CC_STAT_AREA]
                mdd = np.bincount(lab0.ravel(), weights=dd.ravel(), minlength=k0) / np.maximum(ar, 1)
                big = (ar >= ss.get("area", 300) * s * s) & (mdd < ss.get("dd", 12)); big[0] = False
                seeds = seeds | big[lab0]
        k, lab, st = comps(cand | seeds)
        hs = np.bincount(lab[seeds], minlength=k) > 0; hs[0] = False
        soft_i = cand & hs[lab] & (a > 0.02) & ~wallbit   # the matte's own soft rim too, or a seam of wall stays
        rim = sgc.get("rim", 0)
        if rim:   # wall right against the ring is not smooth (the ring's edge is in its window) yet still wall-coloured
            soft_i |= dil(soft_i, max(1, round(rim * s))) & zone & okk & (dd < sgc.get("max_rgb", hi_)) & (a > 0.02) & ~wallbit
        a_i = np.clip((dd - lo_) / float(hi_ - lo_), 0, 1).astype(f32)
        asoft = a_i if asoft is None else np.where(soft_i, np.minimum(asoft, a_i), asoft).astype(f32)
        soft = soft | soft_i
        if sgc.get("local"):   # the steps below see the local wall too (the edge pass refines the loop's rim)
            d, drgb = dists(I, B); ok = okk
    # 2. arm the matte missed next to it: clearly not wall. Just outside the edge (within `grow` px), and whole
    #    pieces that touch the matte (the base box's flap, the candy in the claw when the matte drops them), inside
    #    the recover boxes only (above the book's top, so shadows on the book are never taken).
    grow = round(cfg.get("grow", 2) * s)
    near_out = dil(hard, grow) & ~hard
    missed = near_out & ok & (d > cfg.get("arm_d", 40))
    rec = cfg.get("recover")
    recovered = np.zeros_like(hard)
    if rec:
        zone = np.zeros_like(hard)
        for (x0, y0, x1, y1) in rec["boxes"]: zone[int(y0 * s):int(y1 * s), int(x0 * s):int(x1 * s)] = True
        cand = ~hard & ok & zone & (d > rec.get("d", 45))
        if nplate is not None: cand &= nplate >= rec.get("min_n", 25)
        # where the wall was seldom seen (behind the claw's usual path) the plate is thin, so only take what is far
        # from it: the candy's dark wrapper inside the claw ring at 8.9 s
        sd = rec.get("strong_d")
        if sd and nplate is not None: cand |= ~hard & zone & (d > sd) & (nplate >= rec.get("strong_min_n", 3))
        cand = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_OPEN, _k(1)) > 0
        k, lab, st = comps(cand)
        if k > 1:
            tc = np.bincount(lab[dil(a > 0.15, 3) & cand], minlength=k)   # touching any visible part of the matte
            area = st[:, cv2.CC_STAT_AREA]
            # a big piece a few px short of the matte counts too: the candy's motion-blurred twist at 16.7 s
            tn = np.bincount(lab[dil(a > 0.15, max(3, round(rec.get("near", 12) * s))) & cand], minlength=k)
            touch = (tc > 0) | ((tn > 0) & (area >= rec.get("near_area", 150) * s * s))
            good = touch & (area >= rec.get("min_area", 12) * s * s) & (area <= rec.get("max_area", 8000) * s * s); good[0] = False
            recovered = good[lab]
            # its soft rim: the pixels around it that are still clearly not wall
            recovered = recovered | (dil(recovered, max(1, round(s))) & ~hard & (d > rec.get("d", 45) * 0.6))
        missed = missed | recovered
    # the soft cut is a hole like the others: its rim gets the edge pass too, or a line of bright wall stays round it
    hard2 = (hard & ~wallbit & ~soft) | missed
    # 3. edge band: alpha from where the pixel lies between the wall B and the arm colour F next to it
    r = max(1, round(cfg.get("band", 3) * s))
    band = dil(hard2, r) & ~ero(hard2, r) & ok
    fgm = ero(hard2, 1) & ~(ok & (d < cfg.get("wall_d", 7))) & ~soft
    sf = cfg.get("f_sigma", 2.0) * s
    wf = g(fgm.astype(f32), sf)
    F = g(I * fgm[..., None], sf) / np.maximum(wf, 1e-4)[..., None]
    FB = F - B; fb2 = (FB * FB).sum(-1)
    proj = ((I - B) * FB).sum(-1) / np.maximum(fb2, 1.0)
    lo = cfg.get("proj_floor", 0.06)
    ap = np.clip((proj - lo) / (1 - 2 * lo), 0, 1)
    c0, c1 = cfg.get("conf", [22, 50])
    conf = np.clip((np.sqrt(fb2) - c0) / (c1 - c0), 0, 1) * np.clip(wf / 0.05, 0, 1)
    base = np.where(missed, 1.0, np.where(wallbit, 0.0, a)).astype(f32)
    an = np.where(band, conf * ap + (1 - conf) * base, base).astype(f32)
    # pinholes the cut left inside the arm are filled again
    hole = ~(an > 0.5)
    n, lab, st = comps(hole)
    if n > 2:
        h, w = an.shape
        x0, y0, ww, hh = st[:, 0], st[:, 1], st[:, 2], st[:, 3]
        border = (x0 == 0) | (y0 == 0) | (x0 + ww >= w) | (y0 + hh >= h)
        big = st[:, cv2.CC_STAT_AREA] >= cfg.get("hole_area", 40) * s * s
        fill = ~border & ~big; fill[0] = False
        if fill.any(): an = np.where(fill[lab], np.maximum(an, a), an).astype(f32)
    if asoft is not None:
        an = np.where(soft, np.minimum(an, asoft), an).astype(f32)
    # the claw: its polished fingers and the white servo horn mirror the wall so closely that no colour test tells
    # them from it, so inside the matte nothing is cut there and only the outline is refined. In the `allow` windows
    # (the claw seen from the front, its finger loops open to the wall) the wall cut inside and round the loops still
    # goes, with a margin round it for the edge pass.
    keep = np.zeros_like(hard)
    pc = cfg.get("protect")
    if pc and t is not None and any(t0 <= t <= t1 for t0, t1 in pc.get("t", [[0, 1e9]])):
        keep = track_box(hard.shape, s, pc["track"], pc.get("box", [-180, -200, 180, 190]), t) & ero(hard, max(1, round(pc.get("inset", 1.5) * s)))
        win_all = any(t0 <= t <= t1 for t0, t1 in pc.get("allow", []))
        # `allow_linked` windows (the open jaw before 5 s, the carry at 11.7-15.4 s): only the soft cut and the
        # enclosed wall pieces it joins or that lie in its box go, so a wall-coloured speck on the white servo horn
        # (above that box) is kept
        win_linked = not win_all and any(t0 <= t <= t1 for t0, t1 in pc.get("allow_linked", []))
        if win_all or win_linked:
            # wall bits cut at the outline go too, but only next to the loop's own cut (the seam between the
            # matte's hole and the soft cut); elsewhere they would nick the polished parts, as outside the windows
            m_ = max(1, round(pc.get("margin", 3) * s))
            if win_all:
                loop = encm | soft
            else:
                k_, lab_, _ = comps(encm)
                joined = np.bincount(lab_[(dil(soft, 1) | sgz) & encm], minlength=k_) > 0; joined[0] = False
                loop = soft | joined[lab_]
            keep &= ~dil(loop | (wallbit & dil(loop, round(pc.get("seam", 2) * m_))), m_)
        an = np.where(keep, np.maximum(an, a), an).astype(f32)
    # never further than `grow` px from where the matte was
    an = np.where(dil(a > 0.02, grow) | dil(recovered, 1), an, 0).astype(f32)
    # (after the limit above, which would otherwise zero specks inside such a filled hole)
    # holes still inside the arm round the claw whose colour is far from the wall's are arm, not wall: the beige tape
    # on the wrist the matte took for wall (8.7 s), the candy's red wrapper inside the ring (8.9 s). A gap with wall
    # in it matches the plate (or is in its shadow, a little off); these are 50+ away.
    filled = np.zeros_like(hard)
    fh = pc.get("fill_holes") if pc else None
    if fh and t is not None:
        hole = ~(an > fh.get("solid", 0.9))   # the partly cut hairlines round such a hole are part of it
        k, lab, st = comps(hole)
        if k > 2:
            h, w = an.shape
            x0, y0, ww, hh = st[:, 0], st[:, 1], st[:, 2], st[:, 3]
            border = (x0 == 0) | (y0 == 0) | (x0 + ww >= w) | (y0 + hh >= h)
            ar = st[:, cv2.CC_STAT_AREA]
            zf = track_box(hard.shape, s, pc["track"], pc.get("box", [-180, -200, 180, 190]), t)
            inz = np.bincount(lab[zf], minlength=k) > 0
            okf = np.bincount(lab[ok], minlength=k) / np.maximum(ar, 1)
            sel = ~border & inz & (ar <= fh.get("max_area", 600) * s * s) & (okf >= fh.get("ok", 0.9)); sel[0] = False
            for i in np.nonzero(sel)[0]:
                m = lab == i
                if np.median(drgb[m]) >= fh.get("rgb", 50): filled |= m
            if filled.any():
                filled = dil(filled, 1) & ~(an > fh.get("solid", 0.9)) | filled
                an = np.where(filled, 1.0, an).astype(f32)
    # thin gaps of wall between two arm edges (the line of wall under the claw's ring, just above the box's top edge,
    # 17.8 s on): too thin to be smooth or to keep the wall's colour, so they show as a light line. Each pixel's share
    # of wall is how far it rises above the darker arm just above and below it (a vertical opening takes the line
    # out), against the brightness of the wall visible round about. Only inside the given box near the track.
    gap = np.zeros_like(hard)
    for tg in (cfg.get("thin_gap") or []):
        if t is None or not any(t0 <= t <= t1 for t0, t1 in tg.get("t", [[0, 1e9]])): continue
        zone = track_box(hard.shape, s, tg["track"], tg["box"], t)
        Y = I.mean(-1)
        L = max(3, int(round(tg.get("line", 11) * s)) | 1)
        Yo = cv2.morphologyEx(Y, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, L)))
        top = Y - Yo
        outm = ero(a < 0.03, max(1, round(2 * s))).astype(f32)
        sl_ = tg.get("local", 20) * s
        wl = g(outm, sl_); Yw = g(Y * outm, sl_) / np.maximum(wl, 1e-4)
        frac = np.clip(top / np.maximum(Yw - Yo, 8.0), 0, 1)
        m = zone & (top > tg.get("min", 12)) & (wl > 0.01)
        if m.any():
            gap |= m
            an = np.where(m, np.minimum(an, 1 - frac), an).astype(f32)
    changed = dil(band | wallbit | missed | soft | filled | gap, 2) & ~keep | dil(gap, 1)
    sm = cfg.get("smooth", 0.4) * s
    if sm > 0: an = np.where(changed, g(an, sm), an).astype(f32)
    # colour without the wall in it
    C = np.clip(B + (I - B) / np.maximum(an, 0.05)[..., None], 0, 255)
    low = np.clip(an / 0.35, 0, 1)[..., None]
    Fok = np.where((wf > 0.01)[..., None], F, I)
    C = C * low + Fok * (1 - low)
    out = np.where((changed & (an > 0.003))[..., None], C, rgb).astype(f32)
    return an, out, {"band": int(band.sum()), "wallbits": int(wallbit.sum()), "missed": int(missed.sum()), "recovered": int(recovered.sum()), "soft": int(soft.sum()), "kept": int(keep.sum()), "filled": int(filled.sum()), "gap": int(gap.sum())}


# ---------------------------------------------------------------- audit
def audit(a, I, B, ok, n, s, excl, cfg):
    """a: the final alpha (after every fade); excl: bool mask of places not to judge (fades, the candy still).
    Returns (stats, wall_kept mask, arm_missing mask). Blobs smaller than min_blob px are ignored (noise)."""
    d, drgb = dists(I, B)
    trust = ok & (n >= cfg.get("audit_min_n", 25)) & ~excl
    wk = trust & (a > 0.5) & (drgb < cfg.get("audit_wall", 9))
    am = trust & (a < 0.15) & (d > cfg.get("audit_arm", 45))
    out = {"halo": int((trust & (a > 0.08) & (a <= 0.5) & (drgb < cfg.get("audit_wall", 9))).sum())}
    mb = cfg.get("audit_min_blob", 12) * s * s
    for name, m in (("wall_kept", wk), ("arm_missing", am)):
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, _k(1)) > 0
        k, lab, st = comps(m)
        keep = st[:, cv2.CC_STAT_AREA] >= mb; keep[0] = False
        m = keep[lab]
        out[name] = int(m.sum()); out[name + "_blobs"] = int(keep.sum())
        out[name + "_max"] = int(st[keep, cv2.CC_STAT_AREA].max()) if keep.any() else 0
        if name == "wall_kept": wk = m
        else: am = m
    return out, wk, am


def overlay(canvas_crop, wk, am):
    """The film's own pixels with the audit's findings painted on (red: wall kept, cyan: arm missing)."""
    o = canvas_crop.astype(f32).copy()
    o[wk] = o[wk] * 0.3 + np.array([255, 40, 40], f32) * 0.7
    o[am] = o[am] * 0.3 + np.array([40, 230, 255], f32) * 0.7
    return np.clip(o, 0, 255).astype(np.uint8)
