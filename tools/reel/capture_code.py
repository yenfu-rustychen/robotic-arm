# Re-shoots only the landscape code card (www/code_land.html) at 1920x1080 into frames/codeL.png.
import subprocess, json, time, base64, urllib.request, shutil, os, http.server, threading, functools
import websocket
CH = "C:/Program Files/Google/Chrome/Application/chrome.exe"
HERE = os.path.dirname(os.path.abspath(__file__)); PROF = os.path.join(HERE, "prof_code"); shutil.rmtree(PROF, ignore_errors=True)
FR = os.path.join(HERE, "frames")
class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8083), functools.partial(QuietHandler, directory=os.path.join(HERE, "www")))
threading.Thread(target=srv.serve_forever, daemon=True).start()
port = 9349
p = subprocess.Popen([CH, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--remote-debugging-port=%d" % port,
    "--remote-allow-origins=*", "--user-data-dir=" + PROF, "--window-size=1920,1080", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(40):
        try: tabs = json.load(urllib.request.urlopen("http://127.0.0.1:%d/json" % port)); break
        except Exception: time.sleep(0.25)
    ws = websocket.create_connection([t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"], suppress_origin=True); n = [0]
    def call(method, **params):
        n[0] += 1; ws.send(json.dumps({"id": n[0], "method": method, "params": params}))
        while True:
            m = json.loads(ws.recv())
            if m.get("id") == n[0]: return m.get("result", m)
    call("Page.enable")
    call("Emulation.setDeviceMetricsOverride", width=1920, height=1080, deviceScaleFactor=1, mobile=False)
    call("Page.navigate", url="http://127.0.0.1:8083/code_land.html"); time.sleep(2.0)
    shot = call("Page.captureScreenshot", format="png"); open(os.path.join(FR, "codeL.png"), "wb").write(base64.b64decode(shot["data"])); print("code card shot")
finally:
    p.kill(); srv.shutdown()
