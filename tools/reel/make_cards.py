# Writes the two HTML cards the reel's digital clips are shot from: the servo board's loop() in the
# site's dark style, and the end card with the arm mark.
import html, re, io
SRC = r"C:\Users\marcc\OneDrive\Documents\PlatformIO\Projects\d1-servo\src\main.cpp"
lines = io.open(SRC, encoding="utf-8").read().split("\n")
start = next(i for i, l in enumerate(lines) if l.startswith("void loop()"))
depth = 0; end = start
for i in range(start, len(lines)):
    depth += lines[i].count("{") - lines[i].count("}")
    if depth == 0 and i > start: end = i; break
code = lines[start:end + 1]
def hl(l):
    s = html.escape(l)
    s = re.sub(r'(&quot;.*?&quot;)', r'<i>\1</i>', s)                     # strings
    s = re.sub(r'(//.*)$', r'<u>\1</u>', s)                               # comments
    s = re.sub(r'\b(void|int|char|if|else|static|unsigned|long|return|while|for|const|bool)\b', r'<b>\1</b>', s)
    return s
rows = "\n".join('<span class="n">%d</span>%s' % (start + 1 + k, hl(l)) for k, l in enumerate(code))
head = """<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="fonts/fonts.css"><style>
html,body{margin:0;background:#0b0e14;color:#d6dbe3;width:1080px;height:1920px;overflow:hidden}
body{font-family:"IBM Plex Mono",monospace;font-size:23px;line-height:1.5}
.bar{display:flex;align-items:center;gap:14px;padding:330px 64px 22px;font-size:22px;letter-spacing:.14em;text-transform:uppercase;color:#7c9ff0}
.bar i{display:inline-block;width:12px;height:12px;border-radius:50%%;background:#7c9ff0}
pre{margin:0;padding:10px 0 0 40px;font:inherit;white-space:pre;tab-size:2}
pre span.n{display:inline-block;width:72px;color:#4a5262;text-align:right;margin-right:28px;user-select:none}
pre u{text-decoration:none;color:#6b7482}pre i{font-style:normal;color:#9ad0a0}pre b{font-weight:500;color:#7c9ff0}
.foot{position:absolute;left:64px;bottom:70px;font-size:22px;color:#6b7482;letter-spacing:.04em}
</style></head><body>
<div class="bar"><i></i>src/main.cpp &middot; the servo board</div>
<pre>%s</pre>
</body></html>"""
io.open("www/code.html", "w", encoding="utf-8").write(head % rows)
MARK = open("mark.svg", encoding="utf-8").read() if __import__("os").path.exists("mark.svg") else ""
end_html = """<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="fonts/fonts.css"><style>
html,body{margin:0;background:#0b0e14;color:#f2f4f7;width:1080px;height:1920px;overflow:hidden}
body{font-family:Outfit,sans-serif;display:grid;place-items:center}
.c{display:grid;justify-items:center;gap:34px;text-align:center}
.c svg{width:170px;height:170px;color:#7c9ff0}
h1{font-size:128px;font-weight:600;letter-spacing:-.02em;margin:0;line-height:1}
p{font-family:"IBM Plex Mono",monospace;font-size:26px;letter-spacing:.14em;text-transform:uppercase;color:#7c9ff0;margin:0}
p.s{color:#8b93a1;letter-spacing:.06em;text-transform:none;font-size:30px;margin-top:-6px}
</style></head><body><div class="c">%s<h1>Robotic Arm</h1><p>From scratch</p><p class="s">built by Marc &middot; presented by Mike</p></div></body></html>""" % MARK
io.open("www/end.html", "w", encoding="utf-8").write(end_html)
print("cards written; code lines", start + 1, "to", end + 1, "(%d lines)" % len(code))
