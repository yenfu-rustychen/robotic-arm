# The landscape code card (1920x1080) for the opening film: the first part of the servo board's loop().
import html, re, io
SRC = r"C:\Users\marcc\OneDrive\Documents\PlatformIO\Projects\d1-servo\src\main.cpp"
lines = io.open(SRC, encoding="utf-8").read().split("\n")
start = next(i for i, l in enumerate(lines) if l.startswith("void loop()"))
code = lines[start:start + 27]
def hl(l):
    s = html.escape(l)
    s = re.sub(r'(&quot;.*?&quot;)', r'<i>\1</i>', s); s = re.sub(r'(//.*)$', r'<u>\1</u>', s)
    return re.sub(r'\b(void|int|char|if|else|static|unsigned|long|return|while|for|const|bool)\b', r'<b>\1</b>', s)
rows = "\n".join('<span class="n">%d</span>%s' % (start + 1 + k, hl(l)) for k, l in enumerate(code))
page = """<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="fonts/fonts.css"><style>
html,body{margin:0;background:#0b0e14;color:#d6dbe3;width:1920px;height:1080px;overflow:hidden}
body{font-family:"IBM Plex Mono",monospace;font-size:22px;line-height:1.5}
.bar{display:flex;align-items:center;gap:14px;padding:64px 0 18px 180px;font-size:20px;letter-spacing:.14em;text-transform:uppercase;color:#7c9ff0}
.bar i{display:inline-block;width:11px;height:11px;border-radius:50%%;background:#7c9ff0}
pre{margin:0;padding:0 0 0 150px;font:inherit;white-space:pre}
pre span.n{display:inline-block;width:64px;color:#4a5262;text-align:right;margin-right:26px}
pre u{text-decoration:none;color:#6b7482}pre i{font-style:normal;color:#9ad0a0}pre b{font-weight:500;color:#7c9ff0}
</style></head><body><div class="bar"><i></i>src/main.cpp &middot; the servo board</div><pre>%s</pre></body></html>""" % rows
io.open("www/code_land.html", "w", encoding="utf-8").write(page); print("landscape code card: lines", start + 1, "to", start + 27)
