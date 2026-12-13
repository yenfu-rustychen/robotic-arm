# Landscape shots for the opening film: the 4.2 X-ray zoomed on the servo board and orbiting, the 4.3 arm
# tilting, both at two device pixels per CSS pixel, and the landscape code card.
import subprocess, json, time, base64, urllib.request, shutil, os, http.server, threading, functools
import websocket
CH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
HERE = os.path.dirname(os.path.abspath(__file__)); PROF = os.path.join(HERE, "prof_land"); shutil.rmtree(PROF, ignore_errors=True)
FR = os.path.join(HERE, "frames"); N = 48
class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8082), functools.partial(QuietHandler, directory=os.path.join(HERE, "www")))
threading.Thread(target=srv.serve_forever, daemon=True).start()
port = 9347
p = subprocess.Popen([CH, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--remote-debugging-port=%d" % port,
    "--remote-allow-origins=*", "--user-data-dir=" + PROF, "--window-size=1100,1000", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
            if m.get("id") == n[0]: return m.get("result", m)
    def js(expr):
        r = call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True); return r.get("result", {}).get("value", r)
    def grab(cid, name):
        d = js("document.getElementById('%s').toDataURL('image/jpeg', 0.93)" % cid); open(os.path.join(FR, name), "wb").write(base64.b64decode(d.split(",", 1)[1]))
    call("Runtime.enable"); call("Page.enable")
    call("Emulation.setDeviceMetricsOverride", width=1100, height=1000, deviceScaleFactor=2, mobile=False)
    call("Page.navigate", url="http://localhost:8080/tryit.html")
    for _ in range(60):
        time.sleep(.5)
        if js("!!(document.getElementById('xr-3d') && document.getElementById('arm-3d') && document.readyState === 'complete')") is True: break
    time.sleep(1.5)
    print("sizes", js("JSON.stringify({xr:[document.getElementById('xr-3d').width,document.getElementById('xr-3d').height],arm:[document.getElementById('arm-3d').width,document.getElementById('arm-3d').height]})"))
    js("document.getElementById('xr-3d').scrollIntoView({block:'start'}); window.scrollBy(0,-16)"); time.sleep(.4)
    print("pick", js("(function(){var s=document.getElementById('xr-pick');s.value='vb';s.dispatchEvent(new Event('change',{bubbles:true}));return document.getElementById('xr-name').textContent;})()")); time.sleep(1.5)
    r = json.loads(js("JSON.stringify(document.getElementById('xr-3d').getBoundingClientRect())")); X = r["x"] + r["width"] * .5; Y = r["y"] + r["height"] * .5
    call("Input.dispatchMouseEvent", type="mouseMoved", x=X, y=Y); time.sleep(.1)
    call("Input.dispatchMouseEvent", type="mousePressed", x=X, y=Y, button="left", clickCount=1, buttons=1)
    for i in range(N):
        call("Input.dispatchMouseEvent", type="mouseMoved", x=X + 5 * (i + 1), y=Y - 0.6 * (i + 1), button="left", buttons=1); time.sleep(.03); grab("xr-3d", "xrayL_%03d.jpg" % i)
    call("Input.dispatchMouseEvent", type="mouseReleased", x=X + 5 * N, y=Y - 0.6 * N, button="left", clickCount=1)
    call("Input.dispatchMouseEvent", type="mouseMoved", x=5, y=5)
    call("Input.dispatchKeyEvent", type="keyDown", key="Escape", code="Escape", windowsVirtualKeyCode=27); call("Input.dispatchKeyEvent", type="keyUp", key="Escape", code="Escape", windowsVirtualKeyCode=27)
    print("xray frames done")
    js("document.getElementById('arm-3d').scrollIntoView({block:'start'}); window.scrollBy(0,-16)"); time.sleep(.4)
    js("var b=document.querySelector('#a3-look [data-look=\"arm\"]'); if(b) b.click();"); time.sleep(1.4)
    for i in range(N):
        js("(function(){var k=document.getElementById('a3-knob');k.value=%d;k.dispatchEvent(new Event('input',{bubbles:true}));})()" % (512 + i * 8)); time.sleep(.03); grab("arm-3d", "armL_%03d.jpg" % i)
    print("arm frames done", js("document.getElementById('a3-name').textContent"))
    call("Emulation.setDeviceMetricsOverride", width=1920, height=1080, deviceScaleFactor=1, mobile=False)
    call("Page.navigate", url="http://127.0.0.1:8082/code_land.html"); time.sleep(1.5)
    shot = call("Page.captureScreenshot", format="png"); open(os.path.join(FR, "codeL.png"), "wb").write(base64.b64decode(shot["data"])); print("code card shot")
    print("errors", errors)
finally:
    p.kill(); srv.shutdown()
