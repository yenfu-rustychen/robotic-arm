# Headless check of the reel on index.html over the real server: the figure is there, the video loads when
# scrolled near, plays on screen, the chapter list follows, a tap on a chapter seeks; screenshots.
import subprocess, json, time, base64, urllib.request, shutil, os, sys
import websocket
CH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
HERE = os.path.dirname(os.path.abspath(__file__)); PROF = os.path.join(HERE, "prof_check"); shutil.rmtree(PROF, ignore_errors=True)
width = int(sys.argv[1]) if len(sys.argv) > 1 else 1280; tag = sys.argv[2] if len(sys.argv) > 2 else "desk"; port = 9346
p = subprocess.Popen([CH, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--autoplay-policy=no-user-gesture-required",
    "--remote-debugging-port=%d" % port, "--remote-allow-origins=*", "--user-data-dir=" + PROF, "--window-size=%d,1000" % width, "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(40):
        try: tabs = json.load(urllib.request.urlopen("http://127.0.0.1:%d/json" % port)); break
        except Exception: time.sleep(0.25)
    tab = [t for t in tabs if t["type"] == "page"][0]
    ws = websocket.create_connection(tab["webSocketDebuggerUrl"], suppress_origin=True); n = [0]; errors = []
    def call(method, **params):
        n[0] += 1; ws.send(json.dumps({"id": n[0], "method": method, "params": params}))
        while True:
            m = json.loads(ws.recv())
            if m.get("method") == "Runtime.exceptionThrown": errors.append(json.dumps(m["params"]["exceptionDetails"])[:300])
            if m.get("method") == "Log.entryAdded" and m["params"]["entry"]["level"] == "error": errors.append(m["params"]["entry"]["text"][:200])
            if m.get("id") == n[0]: return m.get("result", m)
    def js(expr):
        r = call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True); return r.get("result", {}).get("value", r)
    def shoot(name):
        d = call("Page.captureScreenshot", format="png"); open(os.path.join(HERE, "shots", "%s_%s.png" % (name, tag)), "wb").write(base64.b64decode(d["data"]))
    os.makedirs(os.path.join(HERE, "shots"), exist_ok=True)
    call("Runtime.enable"); call("Log.enable"); call("Page.enable")
    call("Page.navigate", url="http://localhost:8080/index.html"); time.sleep(3)
    print("present", js("JSON.stringify({fig: !!document.getElementById('reel'), items: document.querySelectorAll('.reel-chapters li').length, src: document.querySelector('.reel-video').getAttribute('src'), css: !!getComputedStyle(document.querySelector('.reel')).gridTemplateColumns})"))
    js("document.getElementById('reel').scrollIntoView({block:'center'})"); time.sleep(3.5)
    print("on screen", js("JSON.stringify({src: (document.querySelector('.reel-video').currentSrc||'').split('/').pop(), paused: document.querySelector('.reel-video').paused, t: document.querySelector('.reel-video').currentTime.toFixed(2), ready: document.querySelector('.reel-video').readyState, on: Array.prototype.map.call(document.querySelectorAll('.reel-chapters li'), function(l){return l.classList.contains('on')})})"))
    shoot("reel")
    js("document.querySelectorAll('.reel-chapters li')[2].click()"); time.sleep(1.5)
    print("after tap", js("JSON.stringify({t: document.querySelector('.reel-video').currentTime.toFixed(2), paused: document.querySelector('.reel-video').paused, on: Array.prototype.map.call(document.querySelectorAll('.reel-chapters li'), function(l){return l.classList.contains('on')})})"))
    shoot("reel_tap")
    js("document.querySelector('.reel-sound').click()"); time.sleep(1.5)
    print("sound on", js("JSON.stringify({muted: document.querySelector('.reel-video').muted, pressed: document.querySelector('.reel-sound').getAttribute('aria-pressed'), label: document.querySelector('.reel-sound span').textContent, paused: document.querySelector('.reel-video').paused, audioBytes: document.querySelector('.reel-video').webkitAudioDecodedByteCount})"))
    shoot("reel_sound")
    js("document.querySelector('.reel-sound').click()"); time.sleep(.5)
    print("sound off", js("JSON.stringify({muted: document.querySelector('.reel-video').muted, label: document.querySelector('.reel-sound span').textContent})"))
    js("window.scrollTo(0, 0)"); time.sleep(1.0)
    print("off screen", js("JSON.stringify({paused: document.querySelector('.reel-video').paused})"))
    print("errors", errors)
finally:
    p.kill()
