# Shoots the reel's digital clips in headless Chrome over the real local server: the 4.2 wiring X-ray
# orbiting (canvas frames), the 4.3 arm tilting on knob 1 (canvas frames), the code card and the end card.
import subprocess, json, time, base64, urllib.request, shutil, os, sys, http.server, threading, functools
import websocket
CH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
HERE = os.path.dirname(os.path.abspath(__file__))
PROF = os.path.join(HERE, "prof"); shutil.rmtree(PROF, ignore_errors=True)
FR = os.path.join(HERE, "frames"); os.makedirs(FR, exist_ok=True)
N = 48
# a second little server for the two cards, so their fonts load same-origin
class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
Quiet = functools.partial(QuietHandler, directory=os.path.join(HERE, "www"))
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8081), Quiet); threading.Thread(target=srv.serve_forever, daemon=True).start()
port = 9345
p = subprocess.Popen([CH, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-dark-mode",
    "--remote-debugging-port=%d" % port, "--remote-allow-origins=*", "--user-data-dir=" + PROF,
    "--window-size=1100,2100", "http://localhost:8080/tryit.html"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(40):
        try: tabs = json.load(urllib.request.urlopen("http://127.0.0.1:%d/json" % port)); break
        except Exception: time.sleep(0.25)
    tab = [t for t in tabs if t["type"] == "page"][0]
    ws = websocket.create_connection(tab["webSocketDebuggerUrl"], suppress_origin=True)
    n = [0]; errors = []
    def call(method, **params):
        n[0] += 1; ws.send(json.dumps({"id": n[0], "method": method, "params": params}))
        while True:
            m = json.loads(ws.recv())
            if m.get("method") == "Runtime.exceptionThrown": errors.append(json.dumps(m["params"]["exceptionDetails"])[:300])
            if m.get("id") == n[0]: return m.get("result", m)
    def js(expr):
        r = call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
        return r.get("result", {}).get("value", r)
    def grab(cid, name):
        d = js("document.getElementById('%s').toDataURL('image/jpeg', 0.93)" % cid)
        open(os.path.join(FR, name), "wb").write(base64.b64decode(d.split(",", 1)[1]))
    call("Runtime.enable"); call("Page.enable")
    call("Emulation.setDeviceMetricsOverride", width=1100, height=2100, deviceScaleFactor=1, mobile=False)
    call("Page.navigate", url="http://localhost:8080/tryit.html")
    for _ in range(60):
        time.sleep(.5)
        if js("!!(document.getElementById('xr-3d') && document.getElementById('arm-3d') && document.readyState === 'complete')") is True: break
    print("page", js("location.href + ' ' + document.readyState"))
    time.sleep(1.5)
    js("(function(){var s=document.createElement('style');s.textContent='#xr-3d,#arm-3d{aspect-ratio:9/16 !important}';document.head.appendChild(s);window.dispatchEvent(new Event('resize'));})()")
    time.sleep(.6)
    print("sizes", js("JSON.stringify({xr:[document.getElementById('xr-3d').width,document.getElementById('xr-3d').height],arm:[document.getElementById('arm-3d').width,document.getElementById('arm-3d').height],theme:document.documentElement.className})"))
    # ---- 4.2: zoom onto a part from the pick list (its value is the part id), then orbit by dragging
    js("document.getElementById('xr-3d').scrollIntoView({block:'start'}); window.scrollBy(0,-16)"); time.sleep(.4)
    def orbit(prefix):
        r = json.loads(js("JSON.stringify(document.getElementById('xr-3d').getBoundingClientRect())"))
        X = r["x"] + r["width"] * .5; Y = r["y"] + r["height"] * .5
        call("Input.dispatchMouseEvent", type="mouseMoved", x=X, y=Y); time.sleep(.1)
        call("Input.dispatchMouseEvent", type="mousePressed", x=X, y=Y, button="left", clickCount=1, buttons=1)
        for i in range(N):
            call("Input.dispatchMouseEvent", type="mouseMoved", x=X + 5 * (i + 1), y=Y - 0.6 * (i + 1), button="left", buttons=1)
            time.sleep(.03); grab("xr-3d", "%s_%03d.jpg" % (prefix, i))
        call("Input.dispatchMouseEvent", type="mouseReleased", x=X + 5 * N, y=Y - 0.6 * N, button="left", clickCount=1)
        call("Input.dispatchMouseEvent", type="mouseMoved", x=5, y=5)
    for part, prefix in (("vb", "xrayA"), ("sv2", "xrayB"), ("mot", "xrayC")):
        print("pick", part, js("(function(){var s=document.getElementById('xr-pick');s.value='%s';s.dispatchEvent(new Event('change',{bubbles:true}));return document.getElementById('xr-name').textContent;})()" % part))
        time.sleep(1.5); orbit(prefix)
        call("Input.dispatchKeyEvent", type="keyDown", key="Escape", code="Escape", windowsVirtualKeyCode=27)
        call("Input.dispatchKeyEvent", type="keyUp", key="Escape", code="Escape", windowsVirtualKeyCode=27); time.sleep(1.2)
    print("xray frames done")
    # ---- 4.3: look at the arm, spin on, knob 1 climbs so the arm tilts up
    js("document.getElementById('arm-3d').scrollIntoView({block:'start'}); window.scrollBy(0,-16)"); time.sleep(.4)
    js("var b=document.querySelector('#a3-look [data-look=\"arm\"]'); if(b) b.click();"); time.sleep(1.2)
    r = json.loads(js("JSON.stringify(document.getElementById('arm-3d').getBoundingClientRect())"))
    X = r["x"] + r["width"] * .5; Y = r["y"] + r["height"] * .5
    call("Input.dispatchMouseEvent", type="mouseMoved", x=X, y=Y); time.sleep(.1)
    for _ in range(3):
        call("Input.dispatchMouseEvent", type="mouseWheel", x=X, y=Y, deltaX=0, deltaY=-120, modifiers=2); time.sleep(.15)
    call("Input.dispatchMouseEvent", type="mouseMoved", x=5, y=5); time.sleep(1.0)
    for i in range(N):
        js("(function(){var k=document.getElementById('a3-knob');k.value=%d;k.dispatchEvent(new Event('input',{bubbles:true}));})()" % (512 + i * 8))
        time.sleep(.03); grab("arm-3d", "arm_%03d.jpg" % i)
    print("arm frames done", js("document.getElementById('a3-name').textContent"))
    # ---- the two cards
    call("Emulation.setDeviceMetricsOverride", width=1080, height=1920, deviceScaleFactor=1, mobile=False)
    for name in ("code", "end"):
        call("Page.navigate", url="http://127.0.0.1:8081/%s.html" % name); time.sleep(1.2)
        js("document.fonts.ready.then(function(){return 1})"); time.sleep(.4)
        shot = call("Page.captureScreenshot", format="png")
        open(os.path.join(FR, name + ".png"), "wb").write(base64.b64decode(shot["data"]))
        print(name, "card shot")
    print("errors", errors)
finally:
    p.kill(); srv.shutdown()
