# Puts the merged opening film on index.html: the four chapters of copy, the video's label and version,
# a longer scroll, a README paragraph. The four video files are copied from film/ into the site.
import io, os, re, shutil, textwrap
SITE = r"C:\Users\marcc\servobot-site"
def rd(p): return io.open(p, encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def sub1(s, old, new):
    assert s.count(old) == 1, (s.count(old), old[:70]); return s.replace(old, new)
for f in ("arm-film.mp4", "arm-film.jpg", "arm-film-small.mp4", "arm-film-small.jpg"):
    shutil.copyfile(os.path.join("film", f), os.path.join(SITE, "video", f))
print("video files copied")
p = os.path.join(SITE, "index.html"); s = rd(p)
s = re.sub(r'<video class="film-video"[^>]*></video>', '<video class="film-video" muted playsinline preload="auto" poster="video/arm-film.jpg?v=8" data-src="video/arm-film.mp4?v=8" data-src-small="video/arm-film-small.mp4?v=8" data-poster-small="video/arm-film-small.jpg?v=8" tabindex="-1" aria-label="The arm on film, as the page scrolls: five weeks of build photos in order, the wiring drawn, the code, the arm in 3D, then the real arm reaching down to a stack of books, picking up a Jolly Rancher and lifting it"></video>', s)
COPY = '''<div class="film-copy">
<div class="film-chapter on" data-at="0">
<p class="eyebrow">1 \u00b7 Introduction</p>
<h1>Robotic Arm</h1>
<p class="lede">A homemade controller that turns two servos and a stepper motor over WiFi, built from a pile of parts in five weeks. This is how it started.</p>
<a class="film-cta" href="#look">See it work</a>
</div>
<div class="film-chapter" data-at="0.21">
<h2>How it\u2019s going.</h2>
<p class="lede">The claw goes on, the lift servo is taped to the column, the arm is done. Then every wire drawn, the code, and the arm in 3D.</p>
</div>
<div class="film-chapter" data-at="0.5">
<h2>And today it picks things up.</h2>
<p class="lede">A knob lifts the arm, a button closes the claw, a joystick turns the base. Nothing between the two boards but WiFi.</p>
</div>
<div class="film-chapter" data-at="0.84">
<h2>Cardboard, tape and three boards.</h2>
<p class="lede">The parts, the wiring, the code and a set of simulations follow.</p>
<a class="film-cta" href="components.html">Start with the parts</a>
</div>
</div>'''
s = re.sub(r'<div class="film-copy">.*?</div>\n</div>\n(?=<p class="film-hint")', COPY, s, count=1, flags=re.S)
assert s.count('data-at="0.21"') == 1 and s.count('data-at="0.84"') == 1
wr(p, s); print("index.html: film copy and video tag")
p = os.path.join(SITE, "style.css"); s = rd(p)
s = s.replace("html.scrub .film { height: 420vh; height: 420dvh; }", "html.scrub .film { height: 600vh; height: 600dvh; }"); wr(p, s); print("style.css: 600vh scroll")
p = os.path.join(SITE, "README.txt"); s = rd(p)
if "work in progress" not in s:
    para = ("Changed 11 December 2026, late: the opening film is now the work in progress. The scroll-driven film "
            "at the top of index.html merges the build montage of the reel with the cut-out pickup film: the build "
            "photos in date order with a slow zoom, the arm on the carpet, the 4.2 X-ray orbiting the servo board, "
            "the servo board's loop(), the 4.3 arm tilting, and then the whole 20-second pickup, 39 seconds in all, "
            "no captions burned in (the chapter copy on the page tells the story; only a small date or name sits "
            "at the top of each clip). Landscape 1920x1080 for the desktop, the photos as a rounded panel on the "
            "film's dark backdrop; portrait 720x1280 for phones. Same four file names as before (video\\arm-film.mp4, "
            "arm-film.jpg, arm-film-small.mp4, arm-film-small.jpg), asked for with ?v=8; the stills are taken from "
            "the pickup part so the no-motion view still shows the arm. The chapters now sit at 0, 0.21, 0.5 and "
            "0.84 of the scroll and the film section is 600vh tall instead of 420vh so each clip gets about the "
            "same scroll as before. Built by tools/reel/build_film.py (land or port) from the photos folder, the "
            "cut-out films and headless shots of 4.2 and 4.3 (tools/reel/capture_land.py at two device pixels per "
            "CSS pixel for the landscape version). The reel under the summary videos stays as it was.")
    s = s.rstrip() + "\r\n\r\n" + "\r\n".join(textwrap.wrap(para, 95)) + "\r\n"; wr(p, s); print("README: paragraph")
