import sys
from PIL import Image, ImageFilter, ImageChops
def backdrop(w, h, spot=(0.5, 0.45), spot_r=0.75, base=(10, 11, 15), lit=(58, 58, 66)):
    # near-black studio backdrop with one soft pool of light behind the subject
    small = Image.new("RGB", (w // 8, h // 8), base)
    px = small.load(); sw, sh = small.size
    cx, cy = spot[0] * sw, spot[1] * sh; r = spot_r * max(sw, sh)
    for y in range(sh):
        for x in range(sw):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5 / r
            t = max(0.0, 1.0 - d) ** 2
            px[x, y] = tuple(int(b + (l - b) * t) for b, l in zip(base, lit))
    return small.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(w // 60))
def compose(cut_path, out_path, size, height, pos, spot, floor_shadow=True, alpha_gain=1.0, fade=None):
    w, h = size
    cut = Image.open(cut_path).convert("RGBA")
    if alpha_gain != 1.0:
        # harden the mask: drop the faint haze the remover leaves around the subject, keep solid pixels
        lo, hi = 110, 215
        a = cut.getchannel("A").point(lambda v: 0 if v < lo else 255 if v > hi else int((v - lo) * 255 / (hi - lo))); cut.putalpha(a)
    s = height / cut.height; cut = cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS)
    bg = backdrop(w, h, spot=spot).convert("RGBA")
    if floor_shadow:
        # a soft dark pool under the subject so it sits on the floor instead of floating
        a = cut.getchannel("A")
        sh = Image.new("RGBA", cut.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: int(v * 0.85)))
        sh = sh.resize((cut.width, max(1, int(cut.height * 0.18))), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
        bg.alpha_composite(sh, (pos[0], pos[1] + cut.height - sh.height // 2))
    if fade:
        # dissolve the bottom of the subject into the backdrop between two canvas heights (y0 solid, y1 gone)
        y0, y1 = fade; ach = cut.getchannel("A"); a = ach.load(); cw, chh = cut.size
        for y in range(chh):
            cy = y + pos[1]
            if cy <= y0: continue
            f = 0.0 if cy >= y1 else 1.0 - (cy - y0) / (y1 - y0)
            for x in range(cw): a[x, y] = int(a[x, y] * f)
        cut.putalpha(ach)
    bg.alpha_composite(cut, pos)
    bg.convert("RGB").save(out_path, quality=92); print("wrote", out_path, size)
if __name__ == "__main__":
    # the wide claw tile: the claw fills the right half, the weak base region falls below the frame
    compose("phone/cut/claw.png", "phone/cut/claw_tile.jpg", (1800, 1018), 1800, (505, -253), (0.64, 0.5), floor_shadow=False, alpha_gain=2, fade=(860, 1000))
    # the arm tile: the whole arm with its label and base, right of centre, base plate on the floor
    compose("phone/cut/arm1107.png", "phone/cut/arm_tile.jpg", (1600, 1062), 1150, (560, -118), (0.6, 0.5), alpha_gain=2)
    from PIL import Image
    sheet = Image.new("RGB", (1800, 1018 + 20 + 1062), (40, 40, 40))
    sheet.paste(Image.open("phone/cut/claw_tile.jpg"), (0, 0)); sheet.paste(Image.open("phone/cut/arm_tile.jpg"), (100, 1038))
    sheet.thumbnail((1100, 1300)); sheet.save("phone/cut/tiles_prev.jpg", quality=82); print("sheet ok")
