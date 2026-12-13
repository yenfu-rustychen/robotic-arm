Robotic Arm project site
========================

A small website about the Leonardo -> sender D1 mini -> servo board project.

To open it:  double-click "Start Robotic Arm site.cmd". It starts a tiny web
server in this folder and opens http://localhost:8080 in your browser. Keep
the black window open while you read; close it to stop the server.

By hand:     open a terminal in this folder and run   python serve.py 8080
             then browse to http://localhost:8080

Pages, in reading order:
             index.html       1. Introduction
             components.html  2. Components (parts list, photos, power)
             process.html     3. Process (timeline, wiring, software, using it, troubleshooting)
             tryit.html       4. Try it (every simulation: the live chain, servo, stepper, divider, LEDs)
             conclusion.html  5. Conclusion
             Styles in style.css, theme toggle in site.js, photos in photos\, the summary videos and the hero loops in video\,
             the typefaces in fonts\ (local copies; the text uses Outfit, the code and labels use Plex Mono),
             smaller copies of the photos in photos\small\ (for phones) and photos\social.jpg (the link preview).

Written 5 December 2026 from the code in the leonardo-xbox and d1-servo
PlatformIO projects. If the code changes, double-click "Update code on site.cmd"
to copy the four programs into Components again (it runs update-code.py). The
numbers in the pages (pins, angles, limits) are typed into the HTML, so check
those by hand.

Added 8 December 2026: prices in the parts list (typical US prices, change them to what you
paid), a smoothing simulation in Try it, a "By the numbers" table in the Conclusion (three rows
still say "not yet": measure them and type the results in), a footer with the licence on every
page, link-preview tags (og:image points at photos\social.jpg; make it a full address once the
site has one), and a print stylesheet: Ctrl+P on Process gives a build guide on paper.

Changed 8 December 2026, later: a new look (Outfit type, one cobalt accent, flat cards with a
hairline, the arm mark in the nav and as favicon.svg) and an opening film on the front page.
video\arm-film.mp4 (arm-film-720.mp4 for phones, arm-film.jpg for the still) is a 15-second
shot of the arm generated with Higgsfield from photos of the real arm; the scroll position
plays it (the ".film" block in site.js, encoded with a keyframe every 8 frames so seeking is
instant). Under reduced motion, or without JavaScript, the front page shows the still with the
title on it and fetches no video. The summary videos were re-rendered against this look.

Changed 8 December 2026, evening: the front page now shows the two parts the way a product
page would. Under the film come a big centred headline, three large studio pictures in rounded
tiles (the controller, the arm and the claw, in art\ with phone copies in art\small\) and two
number tiles, then the two real bench loops. The studio pictures are renders made with
Higgsfield from photos of the real parts, and the page says so; the footage is real. With a
mouse the tiles tilt and a soft light follows the pointer, the film drifts a little, and the
buttons lean towards the cursor (the "pointer" block in site.js; it does nothing on touch
screens or under reduced motion). The build photos on Process are a side-scrolling rail with
arrow buttons (the "rail" block in site.js); on paper they print as a grid.

Changed 8 December 2026, late: the Conclusion now opens on the creators. The title sits beside
a big tilting photo tile of Mike and Marc, with a card for each of them underneath; the photo
still opens in the lightbox. The old "The creators" section at the bottom is gone.

Changed 9 December 2026: the arm and claw pictures on the front page are now real photos from
the phone (IMG_1107 for the arm, IMG_1104 for the claw, taken the evening before), cut out with Higgsfield's background
remover and set on the same dark backdrop as before; the files keep their names, art\arm.jpg and
art\claw.jpg, with the phone copies in art\small\. Only the controller picture is still a render,
and the credit line under the tiles says so.

Changed 9 December 2026, evening: the opening film on the front page was made again with
Higgsfield (Seedance 2.5, 15 seconds, 1080p), this time with five of the new phone photos
(IMG_1100, 1104, 1106, 1107 and 1109) as references, so the arm in the film is the real one: the
ROBOT ARM label, the taped elbow, the blue servo and its looping cable, the metal claw, the blue
stepper on the cardboard plate, even the glue stain on the plate. Same files as before
(video\arm-film.mp4, arm-film-720.mp4, arm-film.jpg) and the same encoding, so nothing in the
pages changed. A second take that started on a real photo frame grew a second elbow halfway
through and was dropped. The summary videos were re-rendered because the still behind the title
changed.

Changed 9 December 2026, late: the opening film is no longer generated. It is now three real
photos of the arm from the phone (IMG_1109 from the side, IMG_1105 from behind, IMG_1108 from
the other side), cut out and set on the same dark backdrop as the picture tiles, each with a
slow push or drift and a short dissolve into the next; the scroll still plays it the same way.
video\arm-film.mp4 and arm-film.jpg keep their names; phones (720 px wide or less) now get a
portrait version instead, arm-film-small.mp4 with its own still arm-film-small.jpg, the arm
centred and the title below it (site.js swaps the still when it picks the small file);
arm-film-720.mp4 is gone. The credit line under the tiles says the film is real photos. The
summary videos were re-rendered against the new still.

Changed 9 December 2026, night: the opening film is now the real video. The arm in it is cut out
of the phone walk-around clip (IMG_1112.MOV, the first 4.3 seconds, steadied, background removed
by Magnific) and set on the same dark backdrop as before, with a soft floor shadow; the clip is
slowed to about a third of its speed with interpolated frames, so the scroll moves the camera
slowly round the arm from the side towards the back. Same files and encoding as before
(video\arm-film.mp4 and arm-film.jpg for the landscape film, arm-film-small.mp4 and
arm-film-small.jpg for the portrait one on phones; index.html now asks for them with ?v=3 so a
browser that cached the photo film fetches the new ones). The video aria-label and the credit
line under the tiles now say the film is real video. The summary videos were re-rendered against
the new still.

Changed 10 December 2026: the site is served by serve.py instead of python -m http.server. The
old server could not answer byte-range requests, and a browser will not seek inside a video
without them, so the scroll-driven film at the top of the front page sat on its first frame (the
summary videos could not be scrubbed either). serve.py is the same simple server with range
support added; the start file runs it. Nothing in the pages changed.

Changed 10 December 2026, evening: the opening film now shows the arm working, not a walk round
it. It is the clip of the arm picking up a Jolly Rancher off a stack of books, lifting it and
turning (IMG_0933.MOV, the same take the small loop lower down the page comes from). The arm,
with its turning base and the candy, is cut out of the video by Magnific; the stack of books it
picks from is cut out of one still of the same clip and sits under the arm as a fixed layer,
since it never moves; both are set on the dark backdrop with a soft shadow under the base, at the
clip's real speed, 19.9 seconds; the wires fade out at the left and the books run off the right
and bottom edges. Same four files as before (video\arm-film.mp4, arm-film.jpg,
arm-film-small.mp4, arm-film-small.jpg), now asked for with ?v=5. The video aria-label describes
the action. The summary videos were re-rendered against the new still.

Changed 10 December 2026, late evening: the opening film is cropped out more completely. The
video cutout had dropped the arm's cardboard base box for about a second three times (whenever
the box rocks forward and shows its white side) and dropped the candy for a few frames right
after the claw closes on it; before the grab the candy was not in the cutout at all. Now a
second cutout of the same clip fills in the base box wherever the first one lost it, the candy
on the books is a cut-out still that stays until the claw takes it, and the few frames where
the held candy vanished are filled from the neighbouring frames. Same four files, now asked for
with ?v=6. The summary videos were re-rendered against the new still.

Changed 10 December 2026, night: the stack of books in the opening film is cut from a wider
part of the frame, so the lower books end where they really end instead of at a straight cut,
and the arm's base box stands behind the stack as it does in the clip; the bits of table
clutter beside the stack are left out. The cut-out edges of the stack are hardened the same way
as the tiles further down. Same four files, now asked for with ?v=7. The summary videos were
re-rendered against the new still.

Changed 10 December 2026, late at night: a new 4.2 Wiring on the Try it page, modelled on the
X-ray wiring view in the newest phone video. Every wire of the arm is drawn pin to pin from the
wiring notes at the top of the three programs, in colour over faded drawings of the real parts:
the controls, LEDs and resistors into the Leonardo, the divider to the sender, WiFi to the
servo board, the servos, the ULN2003, the motor and the BreadVolt, with the breadboard rails
drawn as strips. Point at a wire or a part to read what it does and why; click to keep it;
filter by 5 V, ground or signals; draw the parts solid; or follow a path (the button, knob 1,
the joystick, the power, the grounds) and watch it light up in order. The sections after it are
now 4.3 to 4.7. The drawing comes from gen_xray.py in this folder: a wiring change is one line
in its wire table, then "python gen_xray.py --update" redraws it on the page.

Also that night: the five pages now ask for style.css?v=2 and site.js?v=2. The browser had kept
an older copy of the stylesheet, which drew the new wiring figure as black shapes with big
labels; the ?v= on the links makes every browser fetch the new files, as it already does for
the films. Bump the number whenever style.css or site.js changes.

Changed 10 December 2026, later that night: 4.2 Wiring is now in 3D, as in the phone video. The
parts stand on two breadboards in a dark scene that turns slowly by itself; drag to turn it,
double-click to glide back to the first view, hold Ctrl and roll the wheel to zoom. Click a
part, or pick one from the list, and the camera glides in until it fills the view; click it
again, or press Esc, and the camera backs out. The parts are drawn as glass (X-ray) or solid,
and every wire runs in colour from pin to pin: red is 5 V, grey is ground, amber is a signal,
blue is the WiFi hop. Point at a wire or a part to read about it, click to keep it, and the
paths light up along the real route. The flat drawing from earlier is still there under View:
Flat; both views share the one explanation panel, the filters, the pick list and the paths. The
3D scene is drawn by xray.js in this folder on a plain canvas, no library; the page asks for it
as xray.js?v=2, so bump that number when it changes. The parts and wires come from gen_xray.py
as before: "python gen_xray.py --update" refills the wire and part tables in both tryit.html
and xray.js and rewrites the section's text. The stylesheet is now asked for as style.css?v=3
(the phone layout of the figure changed).

Changed 10 December 2026, later still: a new 4.3 The arm in 3D on the Try it page, so the
sections after it are now 4.4 to 4.8. It is the chain simulation of 4.1 on the 3D parts of 4.2,
moving: hold the button, turn knob 1 or push the joystick, and the message runs along the real
wires (the same paths 4.2 follows) while the servos and the stepper move at the speeds the
servo board allows, 3 degrees every 10 ms and 2 % every 10 ms. The column turns on the stepper,
the arm tilts on servo 2's horn degree for degree (level at 90, higher is up; the build photos
show the servo taped to the side of the column with the arm on its horn), the claw's moving jaw
swings on servo 1, and the servo leads bend with them; the LEDs on the controller and the four
coil lights on the driver follow along. Let the joystick go and the motor stops, as the real
one does. Look at (Everything, The arm, The controller) glides the camera, Parts draws them
solid or as glass, Motion turns the scene or holds it, and a click on a part zooms in as in
4.2. It lives in xray.js together with 4.2: one scene, two views; the page asks for
xray.js?v=3. The section's markup is plain HTML in tryit.html ("python gen_xray.py --update"
redraws 4.2 only). The stylesheet is asked for as style.css?v=4.

Changed 11 December 2026: a reel under the summary videos on index.html, From scratch
(video/from-scratch.mp4, 31 s, silent, 810x1440, with its still from-scratch.jpg): the cut-out
film as the hook, the build photos in order with a slow zoom under "How it all started..." and
"How it's going", the arm on the carpet (9 December), the wiring X-ray of 4.2 orbiting, the
servo board's loop(), the arm in 3D of 4.3 tilting, the pickup, and an end card. It plays by
itself, muted and looping, while it is on screen; the chapter list beside it follows the time
and a tap on a chapter jumps there; under reduced motion it shows the player's controls
instead. Made by tools/reel/build.py (captions in the site's own Outfit and Plex Mono, ffmpeg
from a Python venv with imageio-ffmpeg and Pillow) from the photos folder, the portrait cut-out
film and the carpet clip (their paths are at the top of build.py; those two clips are not in
the site) and headless shots of 4.2 and 4.3 (tools/reel/capture.py, which needs the site
running on port 8080 and the 4.2 pick list). With sound since the same evening: a 32 s
instrumental bed made with Magnific's ElevenLabs music model (tools/reel/mix.py lays it under
the picture, ducked a little beneath the arm's own faint noises taken from the phone footage
under the hook, the carpet clip and the pickup); the page starts it muted, as browsers insist,
and a Sound button on the reel turns it on. The pages ask for style.css?v=5 and site.js?v=3.

Tried and undone on 11 December 2026, late: for an hour the opening film was the reel's build
montage followed by the pickup film, 39 seconds. The decision was to keep the hero as only the
arm picking things up, so the opening film is the 20-second pickup film again (video\arm-
film.mp4 and the three files beside it, ?v=7, chapters at 0, 0.3, 0.58 and 0.84, the film
section 420vh), exactly as before. The build montage lives on in the reel under the summary
videos. The merged film's builder stays in tools/reel (build_film.py land or port,
capture_land.py, capture_code.py, code_land.html) in case it is wanted later.

Changed 12 December 2026: the hero film's claw. In the last four seconds, after the arm let go
of the Jolly Rancher, a pale patch showed inside the open claw: the Magnific matte had kept a
piece of the wall between the claw's fingers, where the candy had been. The fix is in
tools/reel/hero/vidfilm5.py (the compositor behind the hero film, a copy of vidfilm4.py with
two more steps; the scratchpad still holds the matte and cutout clips it reads): video.mask_cut
cuts the matte's alpha wherever the second cutout (the Higgsfield one that already repairs the
base box) says background AND the source colour looks like the wall (red minus blue under 55,
green over 140), inside a box round the claw and only from 16 s on; video.erase_t wipes a box
for a moment, for one-frame flashes the matte should not have. Specs land6.json and port6.json
and the build script build6.sh are copied beside it; the four video files keep their names, now
asked for with ?v=10.

Changed 12 December 2026: the WiFi in the 4.2 X-ray is no longer drawn as a wire. The blue
dashed arc between the sender and the servo board looked like one more cable, which is the one
thing the WiFi is not. In the 3D view the usual WiFi fan (a dot and three arcs) now stands over
each board's antenna, lighting up arc by arc, faster while a message is on its way, and dimming
like the wires do when another wire is in hand; in the flat view the same fan sits between the
two boards under the WiFi label. The pick list still lists it as "WiFi · no wire" and hovering
the fan names it. xray.js?v=4, style.css?v=6.

Changed 12 December 2026: the reel uses the phone videos shot that morning. "How it all
started..." now opens on them: the parts spread on the carpet (IMG_1117), a board pressed into
the breadboard and the wires going in (two pieces of IMG_1118; the middle of that clip, where a
second arm reaches in and someone says a line, is left out). The build photos follow at 0.85 s
each instead of 1.2 s, and the photo of the board wired as a gamepad is dropped to make room.
In "How it's going" the laptop (IMG_1120, seconds 8 to 10.4, the window placed over the code
pane so the chat panel stays out of frame) replaces the code card, with its keyboard sound
under the music. The X-ray and 3D-arm shots were taken again after the WiFi change, so the reel
shows the WiFi fan, not a wire. Same length (30.7 s), same music; the chapters sit at 0, 3,
13.25 and 22.5 s; video\from-scratch.mp4 and .jpg are asked for with ?v=2. tools/reel/build.py
and mix.py are the updated builders (mix.py now reads the clip times from the timeline.json
build.py writes).

Changed 12 December 2026: One summary video instead of two. The front page no longer shows the
phone version beside the wide one. A single video picks its file by screen width: 720 px or
narrower gets video\servobot-summary-phone.mp4 (9:16, shown up to 360 px wide), anything wider
gets servobot-summary.mp4 (16:9). The choice is made by the browser from two <source media>
entries; site.js swaps the poster to match and picks again if the window crosses 720 px while
the video is paused. style.css?v=7, site.js?v=4.

Changed 12 December 2026: Marc's two clips are in the summary video, both versions, right after
Mike's intro: IMG_1122 ("Hello, my name is Marc, and I made the robotic arm", beside the build
photos on the Process page) and DQOY8311 (a robot arm kit costs about $200, ours about $50,
beside the Components parts list scrolling down to its total; then the arm at work under his
last line). The videos are now 1:35 (were 1:14). Built in the session scratchpad by build2.py
(wide) and build3.py (phone), which now give each speaker's clip its own gain so Marc and Mike
play at the same loudness. The four summary files on index.html carry ?v=2.

Changed 12 December 2026: buttons no longer follow the pointer. The magnetic pull on the
Next/Back buttons, the 'On this page' links, the film's buttons, the tile + buttons and the
photo-rail arrows is gone from site.js, and the film's text block (with its buttons) no longer
drifts with the pointer; only the film behind it still does. On hover a button grows in place
(scale 1.05, the rail arrows 1.1) with a stronger shadow, and the blue Next button gets a soft
blue glow. With reduced motion the growth is off. style.css?v=8, site.js?v=5.

Changed 12 December 2026: the eight phone photos in the Components parts list (D1 mini, stepper
and driver, potentiometer, joystick, push button, LED, resistor, breadboard) were recut from
the full-resolution phone originals (IMG_1085-1093, 3024x4032) and sharpened by deconvolution:
Richardson-Lucy with a defocus blur model on the brightness channel, strongest on the four that
were out of focus (LED 10 px, button and knob 8, resistor 6, the others 3-4). It is ordinary
image maths, not AI: nothing is invented, the blur the camera recorded is partly undone. Same
sizes as before (1400 and 700 px); the page asks for them with ?v=2. The previous files are in
the session scratchpad's before-sharpen folder.

Changed 12 December 2026: the arm mark in the nav moves. Its shapes are nested at the joints on
all five pages (.mk-shoulder holds the lower arm, the elbow ring and .mk-elbow; .mk-elbow holds
the upper arm and .mk-wrist; .mk-wrist holds the wrist circle and the claw, which is split into
.mk-jaw-top and .mk-jaw-bot along its middle, the seam hidden inside the wrist circle). site.js
turns each joint about its own pivot with the SVG transform attribute in a 6 s pick-up loop:
rest, reach down, close the claw, lift, let go, back. Nothing moves under reduced motion. The
favicon stays still. style.css?v=9 (the mark may draw past its box), site.js?v=6.

Changed 12 December 2026: the controller and arm tiles on the front page play the real phone
loops (video/controller-loop.mp4, video/arm-loop.mp4) instead of the controller render and the
cut-out arm photo, and the separate 'On the bench, for real.' section that held those loops is
gone, so each clip appears once. The claw tile is unchanged. art/controller.jpg and art/arm.jpg
left the site (copies in the session scratchpad's before-bench-tiles folder). The clips hold
still under reduced motion. style.css?v=10, site.js?v=7.

Changed 12 December 2026: the wide claw tile on the front page plays a real landscape loop
(video/claw-loop.mp4, 13.5 s, 1280x640, poster video/claw-loop.jpg) instead of the cut-out claw
photo. It is a close-up crop of the pickup video IMG_0933 from 4 s to 18 s: the claw comes down
open, closes on the Jolly Rancher, lifts and turns it, then opens and drops it; the last half
second fades into the first so the loop has no jump. art/claw.jpg and art/small/claw.jpg left the
site with the now empty art folder (copies in the session scratchpad's before-claw-video folder).
The credit line under the tiles now says all three tiles are real phone video. On a phone
(720 px or narrower) the claw tile is 560 px tall and the clip fills its top two thirds, fading
into the dark tile, so the text sits under the claw instead of over it. style.css?v=11.

Changed 12 December 2026: Try it moved up to part 2, right after the Introduction. The order is
now 1 Introduction, 2 Try it, 3 Components, 4 Process, 5 Conclusion: the nav on every page, the
part and section numbers (Try it 2.1 to 2.8, Components 3.1 to 3.3, Process 4.1 to 4.5) and the
Next and Back buttons all follow it. The Wiring X-ray's pointers to the sections below it (servo
2.4, stepper 2.5, divider 2.6, smoothing 2.7) are fixed too, in gen_xray.py as well as xray.js.
xray.js?v=5.

Changed 12 December 2026, later: 'The arm in 3D' (Move the arm) is now the first section of Try
it, so the page opens on the moving 3D arm: 2.1 The arm in 3D, 2.2 The whole chain, 2.3 Wiring,
then 2.4 Servo to 2.8 LED decoder as before. gen_xray.py writes the Wiring heading as 2.3.

Changed 12 December 2026, evening: the Wiring section ('Every wire, pin to pin') is folded into
2.1 The arm in 3D, so Try it has one 3D view. The arm moves with the button, knob 1 and the
joystick, and every wire can be pointed at or picked to read its note; Show narrows to 5 V,
ground or signals, and View: Flat swaps in the schematic. The sections are now 2.1 The arm in 3D,
2.2 The whole chain, 2.3 Servo, 2.4 Stepper, 2.5 Divider, 2.6 Smoothing, 2.7 LED decoder. The
page repeats itself less: each section says its instructions once, the chain's sliders only
show on a phone (its drawing has its own button, dials and joystick), and Servo and Stepper no
longer point to the wiring in Process. gen_xray.py --update now replaces only the flat drawing
inside 2.1 (and draws the WiFi as the fan, as the page does). tools\reel\capture*.py still
look for the old X-ray canvas and need updating before the From-scratch reel is rebuilt.
style.css?v=12, xray.js?v=6.

Changed 12 December 2026, late: every photo in the Components parts list opens in the lightbox
again. The 8 re-sharpened photos carry ?v=2 so browsers fetch the new files, and the lightbox
only took links ending in .jpg, so those 8 left the page instead. Its caption now keeps the
part's pieces apart as on the page (name, price and count, what it does, photo credit), and on
a phone the arrows sit at the bottom corners instead of over the photo. style.css?v=14,
site.js?v=8.

Changed 12 December 2026, late: the Components page's opening line now names all three parts of
the page (twelve parts at about $80, the power rules, the four programs) and points to the wiring
in Process and in 3D in Try it. The summary video (wide and phone) was rebuilt from fresh page
captures: its labels follow the new order (2 Try it, 3 Components, 4 Process) and the Try it
shot shows the 3D arm. index.html asks for the video files as ?v=3. The capture script is
rerender/capture_pages.py in the session scratchpad, with build2.py (wide) and build3.py (phone).

Changed 12 December 2026, late: the content is wider. Nav, pages, the film's text and the footer
share one width, --wrap in style.css (1440px, was 1100px), with side margins (--gutter) that grow
from 16px on a phone to 48px on a wide screen. Paragraphs run to about 76 characters and the
opening lines to about 50. The parts list never goes 5 across, so the 12 parts stay in even rows.
The controller, arm and claw tiles on the front page are plain pictures now: no link, no + button,
no tilt or zoom under the pointer (their videos still play). style.css?v=16.

Changed 12 December 2026, late: the opening film's words sit centre left beside the arm on a
computer (on a phone they stay at the bottom, under the arm). The summary video moved from the
front page to the Conclusion page, as its own section "Mike and Marc show it" (#video) under the
creators photo; the front page's "What it looks like" now holds only the From-scratch reel.
style.css?v=17.

Changed 12 December 2026, late: the wide tile on the front page plays the build reel, a silent
landscape cut of the From-scratch reel (video/build-reel.mp4, 1920x800, and build-reel-sq.mp4,
1080x1080, which phones get). Portrait clips and photos stand full height on a blurred copy of
themselves, so nothing is squashed. It has no captions, dates or chapter list. Built by
tools\reel\build_land.py. The old reel section ("What it looks like", with its chapter list and
sound button) is gone, and the claw close-up loop is retired. The film's "See it work" button
now goes to the tiles.

Changed 12 December 2026, late: the 3D view in Try it 2.1 is white in the light theme (the dark
theme keeps its night backdrop). xray.js has two palettes (PAL.light and PAL.dark): background,
grid, outlines, X-ray lines, labels, and slightly deeper wire colours on white. The view redraws
when the theme button is pressed. xray.js?v=7, style.css?v=18.

Changed 12 December 2026, late: in the summary video (both versions) the side panel next to
Mike, and the bottom half of the phone version, now shows the real photos and clips instead of
website pages: the arm picking up the candy, the build photos while Marc says he made it, the
parts as he lists the cost, the Leonardo and the controller, the knob, button and joystick each
as Mike names it, then the taped servo, the arm working, and Mike and Marc. Each has a small
label. Mike (or Marc, or the controller clip) stays on the left. The montages are made by
rightside/make_right.py in the session scratchpad; the four summary files carry ?v=4.

Changed 12 December 2026, late: the site is made for phones (720 px wide or narrower).
- The nav is one slim bar: the name, the theme button and a Menu button that drops down the five
  parts as large rows (site.js builds the button; without script the links show as before).
- Every tap target is at least 44 px: switches, chips, buttons, sliders (the slider's whole height
  takes a touch), the photo-strip arrows, the theme button. Lists use 16 px text so iPhones do not
  zoom in when one is opened.
- Wide tables (Programs, Settings, Troubleshooting, By the numbers) become one card per row, each
  value under its column's name (site.js copies the names into data-label).
- The Process wiring drawings stay 700 px wide and scroll sideways, and the chain drawing in Try it
  960 px, each with a "Swipe sideways" line, so their labels stay readable.
- The 3D view is square, looks down from a little higher, and names only the main parts (the rest
  while in hand), so the names no longer pile up.
- On touch screens nothing grows or lifts after a tap (hover effects only where there is a mouse).
style.css?v=19, site.js?v=9, xray.js?v=8. The computer layout is unchanged.

Changed 12 December 2026, late: the arm's cut-out in the opening film is cleaner. Its edge is now
worked out from the real video pixels: in a thin strip along the old mask's edge, the wall colour
just outside and the arm colour just inside are measured, and each pixel's share of arm is solved
from them. The wall's tint is taken out of the edge, loose specks are dropped and pinholes closed,
and the base's bottom fades into its shadow instead of stopping at a straight line. Thin parts (the
servo cable, the claw tips) keep their shape. Nothing is generated. tools\reel\hero\cleanmatte.py
and vidfilm6.py (specs land7.json, port7.json, build7.sh); the four film files carry ?v=11.

Changed 12 December 2026, late: two fixes to the arm in 3D at the top of Try it (xray.js?v=10).
- The joystick now turns the base the right way: right swings the arm to the right on screen, left
  to the left. Only the drawing's turn was flipped (pose: col is minus the motor's angle); the
  numbers, the coils and the LEDs are unchanged.
- The arm no longer hangs down the column. Knob 1 still sets servo 2 anywhere from 5 to 175 degrees,
  but the drawn arm goes no lower than 20 degrees below level (ARM_LOW), the lowest the real arm
  goes in the video, where its claw reaches the books. The caption says so.

Changed 12 December 2026, late: the opening film no longer blinks. At about 11.4 s, as the arm lifts
the candy, the phone jolted and two frames are badly blurred, so the cut-out fell apart (most of the
arm vanished for a frame); at 8.1 s the same happened as the claw drops onto the candy. Those four
frames now show the nearest good frame instead. The candy on the book flickered out for single
frames at 2.0, 2.7 and 7.4 s, and a light streak flashed left of the arm at 18.1 s; there each frame's
cut-out is checked against the frames before and after (the median of the three for the candy, only
what all three share for the streak). Only the real footage is used. tools\reel\hero\vidfilm7.py
(dup_frames, flicker_fix), specs land8.json and port8.json, build9.sh; the four film files carry
?v=12.

Changed 12 December 2026, late: the site is on the web at
https://yenfu-rustychen.github.io/robotic-arm/ (GitHub Pages, from the main branch of the public
repository github.com/yenfu-rustychen/robotic-arm). Every push to main updates it within a minute or
two. .nojekyll makes GitHub serve the files as they are. The link-preview image (og:image) now uses
its full address on that site.
