# Headless shots of the 4.2 X-ray after the WiFi change: the 3D view at rest, with the WiFi picked, and the flat view.
import subprocess, json, time, base64, urllib.request, shutil, os
import websocket
CH = "C:/Program Files/Google/Chrome/Application/chrome.exe"
HERE = os.path.dirname(os.path.abspath(__file__)); PROF = os.path.join(HERE, "prof_wifi"); shutil.rmtree(PROF, ignore_errors=True)
OUT = os.path.join(HERE, "..", "fix")
port = 9350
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
        d = js("document.getElementById('%s').toDataURL('image/png')" % cid); open(os.path.join(OUT, name), "wb").write(base64.b64decode(d.split(",", 1)[1]))
    call("Runtime.enable"); call("Page.enable")
    call("Emulation.setDeviceMetricsOverride", width=1100, height=1000, deviceScaleFactor=2, mobile=False)
    call("Page.navigate", url="http://localhost:8080/tryit.html?v=4")
    for _ in range(60):
        time.sleep(.5)
        if js("!!(document.getElementById('xr-3d') && document.readyState === 'complete')") is True: break
    time.sleep(1.5)
    js("document.getElementById('xr-3d').scrollIntoView({block:'start'}); window.scrollBy(0,-16)"); time.sleep(2.0)
    grab("xr-3d", "xray_wifi.png"); print("rest shot"); time.sleep(0.9); grab("xr-3d", "xray_wifi_b.png")
    print("pick", js("(function(){var s=document.getElementById('xr-pick');s.value='wifi';s.dispatchEvent(new Event('change',{bubbles:true}));return document.getElementById('xr-name').textContent;})()")); time.sleep(1.2)
    grab("xr-3d", "xray_wifi_on.png"); print("picked shot")
    js("document.querySelector('#xr-view [data-view=\"flat\"]').click()"); time.sleep(1.0)
    js("window.scrollTo(0, document.getElementById('xr-svg').getBoundingClientRect().top + window.scrollY - 40)"); time.sleep(1.0)
    r = json.loads(js("JSON.stringify(document.getElementById('xr-svg').getBoundingClientRect())"))
    shot = call("Page.captureScreenshot", format="png"); open(os.path.join(OUT, "flat_full.png"), "wb").write(base64.b64decode(shot["data"]))
    from PIL import Image
    im = Image.open(os.path.join(OUT, "flat_full.png")); sx = im.width / 1100.0
    x0 = int((r["x"] + r["width"] * 0.50) * sx); y0 = int((r["y"] + r["height"] * 0.30) * sx); x1 = int((r["x"] + r["width"] * 0.76) * sx); y1 = int((r["y"] + r["height"] * 0.66) * sx)
    im.crop((x0, y0, x1, y1)).save(os.path.join(OUT, "xray_flat_wifi.png")); print("flat shot", r)
    print("errors", errors)
finally:
    p.kill()
