# Puts the 20-second pickup film back as the opening film: its video tag, its four chapters, the 420vh scroll, a README note.
import io, os, re, textwrap
SITE = r"C:\Users\marcc\servobot-site"
def rd(p): return io.open(p, encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
p = os.path.join(SITE, "index.html"); s = rd(p)
TAG = '<video class="film-video" muted playsinline preload="auto" poster="video/arm-film.jpg?v=7" data-src="video/arm-film.mp4?v=7" data-src-small="video/arm-film-small.mp4?v=7" data-poster-small="video/arm-film-small.jpg?v=7" tabindex="-1" aria-label="The real arm at work on video: it reaches down to a stack of books, picks up a Jolly Rancher, lifts it and turns, as the page scrolls"></video>'
s, n = re.subn(r'<video class="film-video"[^>]*></video>', TAG, s); assert n == 1
COPY = '''<div class="film-copy">
<div class="film-chapter on" data-at="0">
<p class="eyebrow">1 · Introduction</p>
<h1>Robotic Arm</h1>
<p class="lede">A homemade controller that turns two servos and a stepper motor over WiFi. No laptop in between.</p>
<a class="film-cta" href="#look">See it work</a>
</div>
<div class="film-chapter" data-at="0.3">
<h2>Two servos and a stepper.</h2>
<p class="lede">A knob lifts the arm, a button closes the claw, a joystick turns the base.</p>
</div>
<div class="film-chapter" data-at="0.58">
<h2>Nothing between them but WiFi.</h2>
<p class="lede">The board in the controller sends what your hands did. The board in the arm moves the motors.</p>
</div>
<div class="film-chapter" data-at="0.84">
<h2>Cardboard, tape and three boards.</h2>
<p class="lede">The parts, the wiring, the code and a set of simulations follow.</p>
<a class="film-cta" href="components.html">Start with the parts</a>
</div>
</div>
'''
s, n = re.subn(r'<div class="film-copy">.*?(?=<p class="film-hint")', COPY, s, count=1, flags=re.S); assert n == 1
assert s.count('data-at="0.3"') == 1 and s.count('data-at="0.58"') == 1 and s.count("1 · Introduction") == 1
wr(p, s); print("index.html: pickup film tag and chapters back")
p = os.path.join(SITE, "style.css"); s = rd(p)
assert s.count("html.scrub .film { height: 600vh; height: 600dvh; }") == 1
wr(p, s.replace("html.scrub .film { height: 600vh; height: 600dvh; }", "html.scrub .film { height: 420vh; height: 420dvh; }")); print("style.css: 420vh")
p = os.path.join(SITE, "README.txt"); s = rd(p)
i = s.index("Changed 11 December 2026, late: the opening film is now the work in progress.")
j = re.compile(r"The reel under the summary\s+videos stays as it\s+was\.").search(s, i).end()
para = ("Tried and undone on 11 December 2026, late: for an hour the opening film was the reel's build montage "
        "followed by the pickup film, 39 seconds. The decision was to keep the hero as only the arm picking things "
        "up, so the opening film is the 20-second pickup film again (video\arm-film.mp4 and the three files beside "
        "it, ?v=7, chapters at 0, 0.3, 0.58 and 0.84, the film section 420vh), exactly as before. The build "
        "montage lives on in the reel under the summary videos. The merged film's builder stays in tools/reel "
        "(build_film.py land or port, capture_land.py, capture_code.py, code_land.html) in case it is wanted later.")
s = s[:i] + "\r\n".join(textwrap.wrap(para, 95)) + s[j:]; wr(p, s); print("README: note")
