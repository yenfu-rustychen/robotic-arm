# Installs the "from scratch" reel under the summary videos on index.html: markup, styles, behaviour,
# cache-busters on every page, a README paragraph. Idempotent. The video files are copied separately.
import io, os, re, textwrap, sys
SITE = r"C:\Users\marcc\servobot-site"
def rd(p): return io.open(p, encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def sub1(s, old, new):
    assert s.count(old) == 1, (s.count(old), old[:70]); return s.replace(old, new)
CH = [(0, "0:00", "Today", "The arm lifts a Jolly Rancher off a stack of books."),
      (3, "0:03", "How it all started\u2026", "7 November: parts on a sheet of cardboard. Then the first servo, the board wired as a gamepad, the stepper and its driver, and a cardboard tower."),
      (11.4, "0:11", "How it\u2019s going", "The claw goes on, the lift servo is taped to the column, the arm is done. Every wire drawn, the servo board\u2019s code, the arm in 3D."),
      (22.5, "0:22", "The pickup", "The real arm reaches down, closes on the candy and lifts it.")]
li = "\n".join('<li data-t="%s"><time>%s</time><span><b>%s</b> %s</span></li>' % (("%g" % t), m, h, d) for t, m, h, d in CH)
FIG = '''<figure class="reel" id="reel">
<div class="reel-stage"><video class="reel-video" muted loop playsinline preload="none" poster="video/from-scratch.jpg" data-src="video/from-scratch.mp4" aria-label="Half a minute from a pile of parts to the arm picking up a Jolly Rancher: the build photos in order, the wiring drawn, the code, the arm in 3D, and the real arm at work"></video><button class="reel-sound" type="button" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path class="spk" d="M4 9v6h4l5 4V5L8 9H4z"/><path class="wave" d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12"/><path class="off" d="M16.5 9.5l5 5M21.5 9.5l-5 5"/></svg><span>Sound</span></button></div>
<div class="reel-side">
<p class="eyebrow">From scratch \u00b7 31 s</p>
<h3>Five weeks, in half a minute</h3>
<ol class="reel-chapters">
%s
</ol>
<figcaption>Cut from the build photos and the phone footage, in the order it happened. Tap a chapter to jump to it. The reel plays on its own, muted, while it is on screen; tap Sound for the music and the arm\u2019s own noises.</figcaption>
</div>
</figure>
''' % li
p = os.path.join(SITE, "index.html"); s = rd(p)
if 'id="reel"' in s:
    s = re.sub(r'<figure class="reel" id="reel">.*?</figure>\n', FIG, s, flags=re.S)
else:
    s = sub1(s, '<figcaption>The same video for a phone.</figcaption></figure>\n</div>\n</section>', '<figcaption>The same video for a phone.</figcaption></figure>\n</div>\n' + FIG + '</section>')
wr(p, s); print("index.html: reel figure")
CSS = '''
/* The "from scratch" reel under the summary videos: a phone-shaped clip beside its chapters. */
.reel { margin: 1.6rem 0 0; display: grid; grid-template-columns: minmax(0, 330px) minmax(0, 1fr); gap: 1.6rem 2.2rem; align-items: center; }
.reel-stage { position: relative; }
.reel-video { width: 100%; aspect-ratio: 9 / 16; display: block; border-radius: var(--r-l); background: #0b0e14; box-shadow: var(--shadow); object-fit: cover; }
.reel-side { display: grid; gap: .9rem; min-width: 0; }
.reel-side h3 { font-size: 1.45rem; }
.reel-chapters { list-style: none; margin: 0; padding: 0; display: grid; gap: .3rem; }
.reel-chapters li { display: grid; grid-template-columns: 3rem minmax(0, 1fr); gap: .7rem; padding: .6rem .8rem .6rem .7rem; border-radius: var(--r); border-left: 3px solid transparent; cursor: pointer; transition: background .25s ease, border-color .25s ease; }
.reel-chapters li:hover { background: var(--surface-2); }
.reel-chapters li.on { background: var(--surface-2); border-left-color: var(--accent); }
.reel-chapters time { font-family: var(--font-mono); font-size: .8rem; color: var(--fg-muted); padding-top: .2rem; }
.reel-chapters span { font-size: .95rem; line-height: 1.45; }
.reel-chapters b { display: block; font-family: var(--font-display); font-weight: 600; }
.reel figcaption { font-size: .86rem; color: var(--fg-muted); }
@media (max-width: 720px) { .reel { grid-template-columns: 1fr; } .reel-stage { max-width: 300px; } }
.reel-sound { position: absolute; right: .7rem; bottom: .7rem; display: inline-flex; align-items: center; gap: .4rem; padding: .45rem .8rem .45rem .6rem; border: 0; border-radius: 999px; background: rgba(8, 10, 16, .62); color: #fff; font: 500 .74rem var(--font-mono); letter-spacing: .1em; text-transform: uppercase; cursor: pointer; backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); transition: background .2s ease, transform .1s ease-out; }
.reel-sound:hover { background: rgba(8, 10, 16, .8); }
.reel-sound:active { transform: scale(.96); }
.reel-sound svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.reel-sound .spk { fill: currentColor; }
.reel-sound .wave { display: none; }
.reel-sound[aria-pressed="true"] .wave { display: block; }
.reel-sound[aria-pressed="true"] .off { display: none; }
'''
p = os.path.join(SITE, "style.css"); s = rd(p)
if ".reel {" in s: s = re.sub(r"\n/\* The \"from scratch\" reel under the summary videos.*?(?=\n/\*|\Z)", "", s, flags=re.S)
s = s.rstrip("\n") + "\n" + CSS; wr(p, s); print("style.css: reel rules")
JS = '''
// The "from scratch" reel under the summary videos: it loads when it comes near, plays (silently, looping)
// while on screen, and its chapter list follows the time; a tap on a chapter jumps there. Under reduced
// motion it waits for a tap and shows the player's controls instead.
(function () {
  var fig = document.getElementById("reel"), video = fig && fig.querySelector("video");
  if (!video) return;
  var items = fig.querySelectorAll(".reel-chapters li"), loaded = false;
  function load() { if (loaded) return; loaded = true; video.src = video.getAttribute("data-src"); video.load(); }
  function mark() {
    var t = video.currentTime, cur = 0, i;
    for (i = 0; i < items.length; i++) if (t >= parseFloat(items[i].getAttribute("data-t") || "0") - .05) cur = i;
    for (i = 0; i < items.length; i++) items[i].classList.toggle("on", i === cur);
  }
  video.addEventListener("timeupdate", mark);
  var snd = fig.querySelector(".reel-sound");
  function sound(on) {
    video.muted = !on;
    if (snd) { snd.setAttribute("aria-pressed", on ? "true" : "false"); snd.querySelector("span").textContent = on ? "Mute" : "Sound"; }
    if (on) { load(); var p = video.play(); if (p && p.catch) p.catch(function () {}); }
  }
  if (snd) snd.addEventListener("click", function () { sound(video.muted); });
  Array.prototype.forEach.call(items, function (li) {
    li.addEventListener("click", function () {
      load();
      var go = function () { video.currentTime = parseFloat(li.getAttribute("data-t") || "0"); var p = video.play(); if (p && p.catch) p.catch(function () {}); mark(); };
      if (video.readyState >= 1) go(); else video.addEventListener("loadedmetadata", go, { once: true });
    });
  });
  mark();
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) { video.controls = true; video.preload = "metadata"; if (snd) snd.hidden = true; load(); return; }
  if (!("IntersectionObserver" in window)) { load(); video.play(); return; }
  new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.intersectionRatio >= .4) { load(); var p = video.play(); if (p && p.catch) p.catch(function () {}); }
      else if (!e.isIntersecting) video.pause();
    });
  }, { threshold: [0, .4] }).observe(video);
  var near = new IntersectionObserver(function (entries) { entries.forEach(function (e) { if (e.isIntersecting) { load(); near.disconnect(); } }); }, { rootMargin: "600px 0px" });
  near.observe(video);
})();
'''
p = os.path.join(SITE, "site.js"); s = rd(p)
if 'getElementById("reel")' in s: s = re.sub(r'\n// The "from scratch" reel under the summary videos.*?\n\}\)\(\);\n', "\n", s, flags=re.S)
s = s.rstrip("\n") + "\n" + JS
s = s.replace(".videos figure, .steps > li", ".videos figure, .reel, .steps > li")
wr(p, s); print("site.js: reel behaviour")
for page in ("index.html", "components.html", "process.html", "tryit.html", "conclusion.html"):
    p = os.path.join(SITE, page); s = rd(p)
    s = s.replace("style.css?v=4", "style.css?v=5").replace("site.js?v=2", "site.js?v=3"); wr(p, s)
print("cache-busters: style.css?v=5, site.js?v=3")
p = os.path.join(SITE, "README.txt"); s = rd(p)
if "from-scratch.mp4" not in s:
    para = ("Changed 11 December 2026: a reel under the summary videos on index.html, From scratch "
            "(video/from-scratch.mp4, 31 s, silent, 810x1440, with its still from-scratch.jpg): the cut-out film as "
            "the hook, the build photos in order with a slow zoom under \"How it all started...\" and \"How it's "
            "going\", the arm on the carpet (9 December), the wiring X-ray of 4.2 orbiting, the servo board's "
            "loop(), the arm in 3D of 4.3 tilting, the pickup, and an end card. It plays by itself, muted and "
            "looping, while it is on screen; the chapter list beside it follows the time and a tap on a chapter "
            "jumps there; under reduced motion it shows the player's controls instead. Made by tools/reel/build.py "
            "(captions in the site's own Outfit and Plex Mono, ffmpeg from a Python venv with imageio-ffmpeg and "
            "Pillow) from the photos folder, the portrait cut-out film and the carpet clip (their paths are at the "
            "top of build.py; those two clips are not in the site) and headless shots of 4.2 and 4.3 "
            "(tools/reel/capture.py, which needs the site running on port 8080 and the 4.2 pick list). With sound since the same evening: a 32 s instrumental bed made with Magnific's ElevenLabs music model "
            "(tools/reel/mix.py lays it under the picture, ducked a little beneath the arm's own faint noises taken from the phone footage under "
            "the hook, the carpet clip and the pickup); the page starts it muted, as browsers insist, and a Sound button on the reel turns it on. "
            "The pages ask for style.css?v=5 and site.js?v=3.")
    s = s.rstrip() + "\r\n\r\n" + "\r\n".join(textwrap.wrap(para, 95)) + "\r\n"; wr(p, s); print("README: paragraph")
elif "With sound since" not in s:
    CRLF = chr(13) + chr(10)
    a = s.index("Changed 11 December 2026: a reel"); b = len(s.rstrip())
    para = " ".join(s[a:b].split(CRLF)).replace("The pages ask for style.css?v=5 and site.js?v=3.", "").rstrip()
    para += " With sound since the same evening: a 32 s instrumental bed made with Magnific's ElevenLabs music model (tools/reel/mix.py lays it under the picture, ducked a little beneath the arm's own faint noises taken from the phone footage under the hook, the carpet clip and the pickup); the page starts it muted, as browsers insist, and a Sound button on the reel turns it on. The pages ask for style.css?v=5 and site.js?v=3."
    s = s[:a] + CRLF.join(textwrap.wrap(para, 95)) + CRLF; wr(p, s); print("README: sound sentence")
