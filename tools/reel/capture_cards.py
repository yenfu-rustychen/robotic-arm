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
