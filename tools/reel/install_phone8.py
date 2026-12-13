# Installs the reel re-cut with the 12 Dec 2026 phone clips: the two video files, the chapter times and copy,
# a cache-buster on the reel, a README paragraph.
import io, os, shutil, textwrap
BS = chr(92)
SITE = "C:/Users/marcc/servobot-site"
def rd(p): return io.open(p, encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
for f in ("from-scratch.mp4", "from-scratch.jpg"):
    shutil.copyfile(f, os.path.join(SITE, "video", f))
print("reel files copied")
p = os.path.join(SITE, "index.html"); s = rd(p)
def sub1(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80]); s = s.replace(old, new)
sub1('poster="video/from-scratch.jpg" data-src="video/from-scratch.mp4" aria-label="Half a minute from a pile of parts to the arm picking up a Jolly Rancher: the build photos in order, the wiring drawn, the code, the arm in 3D, and the real arm at work"',
     'poster="video/from-scratch.jpg?v=2" data-src="video/from-scratch.mp4?v=2" aria-label="Half a minute from a pile of parts to the arm picking up a Jolly Rancher: the parts on the carpet and the wiring going in, the build photos by date, the wiring drawn, the code being written on the laptop, the arm in 3D, and the real arm at work"')
sub1('<li data-t="3"><time>0:03</time><span><b>How it all started\u2026</b> 7 November: parts on a sheet of cardboard. Then the first servo, the board wired as a gamepad, the stepper and its driver, and a cardboard tower.</span></li>',
     '<li data-t="3"><time>0:03</time><span><b>How it all started\u2026</b> The parts spread on the carpet, a board pressed into the breadboard, the wires going in. Then the photos: parts on cardboard on 7 November, the first servo, the stepper and its driver, a cardboard tower.</span></li>')
sub1('<li data-t="11.4"><time>0:11</time><span><b>How it\u2019s going</b> The claw goes on, the lift servo is taped to the column, the arm is done. Every wire drawn, the servo board\u2019s code, the arm in 3D.</span></li>',
     '<li data-t="13.25"><time>0:13</time><span><b>How it\u2019s going</b> The claw goes on, the lift servo is taped to the column, the arm is done. Every wire drawn, the code on the laptop, the arm in 3D.</span></li>')
sub1('<figcaption>Cut from the build photos and the phone footage, in the order it happened. Tap a chapter to jump to it. The reel plays on its own, muted, while it is on screen; tap Sound for the music and the arm\u2019s own noises.</figcaption>',
     '<figcaption>Cut from the build photos and the phone footage. Tap a chapter to jump to it. The reel plays on its own, muted, while it is on screen; tap Sound for the music, the keyboard and the arm\u2019s own noises.</figcaption>')
wr(p, s); print("index.html: reel ?v=2, chapters and copy")
p = os.path.join(SITE, "README.txt"); s = rd(p)
if "IMG_1117" not in s:
    para = ("Changed 12 December 2026: the reel uses the phone videos shot that morning. \"How it all started...\" now "
            "opens on them: the parts spread on the carpet (IMG_1117), a board pressed into the breadboard and the "
            "wires going in (two pieces of IMG_1118; the middle of that clip, where a second arm reaches in and someone "
            "says a line, is left out). The build photos follow at 0.85 s each instead of 1.2 s, and the photo of the "
            "board wired as a gamepad is dropped to make room. In \"How it's going\" the laptop (IMG_1120, seconds 8 to "
            "10.4, the window placed over the code pane so the chat panel stays out of frame) replaces the code card, "
            "with its keyboard sound under the music. The X-ray and 3D-arm shots were taken again after the WiFi "
            "change, so the reel shows the WiFi fan, not a wire. Same length (30.7 s), same music; the chapters sit at "
            "0, 3, 13.25 and 22.5 s; video" + BS + "from-scratch.mp4 and .jpg are asked for with ?v=2. tools/reel/build.py and "
            "mix.py are the updated builders (mix.py now reads the clip times from the timeline.json build.py writes).")
    s = s.rstrip() + "\r\n\r\n" + "\r\n".join(textwrap.wrap(para, 95)) + "\r\n"; wr(p, s); print("README: paragraph")
for f in ("build.py", "mix.py", "capture.py", "patch_phone8.py", "install_phone8.py"):
    shutil.copyfile(f, os.path.join(SITE, "tools", "reel", f))
print("tools copied")
