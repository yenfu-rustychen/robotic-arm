# Headless check of the opening film over the real server: the scrub class, the small or large file,
# the frame and the chapter at several scroll positions, duration; screenshots.
import subprocess, json, time, base64, urllib.request, shutil, os, sys
import websocket
CH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
HERE = os.path.dirname(os.path.abspath(__file__)); PROF = os.path.join(HERE, "prof_film"); shutil.rmtree(PROF, ignore_errors=True)
width = int(sys.argv[1]) if len(sys.argv) > 1 else 1280; tag = sys.argv[2] if len(sys.argv) > 2 else "desk"; port = 9348
p = subprocess.Popen([CH, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--autoplay-policy=no-user-gesture-required",
    "--remote-debugging-port=%d" % port, "--remote-allow-origins=*", "--user-data-dir=" + PROF, "--window-size=%d,%d" % (width, 800 if width > 720 else 860), "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(40):
        try: tabs = json.load(urllib.request.urlopen("http://127.0.0.1:%d/json" % port)); break
        except Exception: time.sleep(0.25)
    ws = websocket.create_connection([t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"], suppress_origin=True); n = [0]; errors = []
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
    call("Page.navigate", url="http://localhost:8080/index.html"); time.sleep(4)
    print("film", js("JSON.stringify({scrub: document.documentElement.classList.contains('scrub'), src: (document.querySelector('.film-video').currentSrc||'').split('/').pop(), dur: (document.querySelector('.film-video').duration||0).toFixed(2), height: document.querySelector('.film').offsetHeight, chapters: document.querySelectorAll('.film-chapter').length})"))
    for frac, name in ((0, "film0"), (0.12, "film12"), (0.3, "film30"), (0.44, "film44"), (0.6, "film60"), (0.9, "film90")):
        js("(function(){var f=document.querySelector('.film'),s=document.querySelector('.film-stage');window.scrollTo(0,(f.offsetHeight-s.offsetHeight)*%s);})()" % frac); time.sleep(1.6)
        print(name, js("JSON.stringify({t: document.querySelector('.film-video').currentTime.toFixed(2), on: Array.prototype.map.call(document.querySelectorAll('.film-chapter'), function(c){return c.classList.contains('on')}).indexOf(true), p: document.querySelector('.film').style.getPropertyValue('--p')})"))
        if name in ("film0", "film12", "film44", "film60"): shoot(name)
    print("errors", errors)
finally:
    p.kill()
