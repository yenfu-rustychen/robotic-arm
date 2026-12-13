# Record the Try it 3D arm for the README (needs the site on localhost:8080 and Chrome): fly to the arm, press the button
# (claw closes), turn knob 1 (arm lifts and lowers), push the joystick (base turns). Frames + virtual timestamps -> ./cap3d/.
import subprocess, json, time, base64, urllib.request, shutil, os, sys, io
import websocket
CH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
HERE = os.path.dirname(os.path.abspath(__file__)); PROF = os.path.join(os.getcwd(), "prof_cap"); shutil.rmtree(PROF, ignore_errors=True)
OUT = os.path.join(os.getcwd(), "cap3d"); shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
W, H, port = 1280, 900, 9371
p = subprocess.Popen([CH, "--headless=new", "--no-sandbox", "--hide-scrollbars", "--remote-debugging-port=%d" % port, "--remote-allow-origins=*",
    "--user-data-dir=" + PROF, "--window-size=%d,%d" % (W, H), "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(120):
        try: tabs = json.load(urllib.request.urlopen("http://127.0.0.1:%d/json" % port)); break
        except Exception: time.sleep(0.25)
    tab = [t for t in tabs if t["type"] == "page"][0]
    ws = websocket.create_connection(tab["webSocketDebuggerUrl"], suppress_origin=True); n = [0]; errors = []
    def call(method, **params):
        n[0] += 1; ws.send(json.dumps({"id": n[0], "method": method, "params": params}))
        while True:
            m = json.loads(ws.recv())
            if m.get("method") == "Runtime.exceptionThrown": errors.append(json.dumps(m["params"]["exceptionDetails"])[:300])
            if m.get("id") == n[0]: return m.get("result", m)
    def js(expr):
        r = call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True); return r.get("result", {}).get("value", r)
    call("Runtime.enable"); call("Page.enable")
    call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=1, mobile=False)
    S = 0.25   # the page's clock runs at a quarter speed while recording, so a slow headless render still gives smooth motion
    call("Page.addScriptToEvaluateOnNewDocument", source="""(function(){ var S = %s, pn = performance.now.bind(performance), base = pn();
      performance.now = function(){ return base + (pn() - base) * S; };
      var raf = window.requestAnimationFrame.bind(window);
      window.requestAnimationFrame = function(cb){ return raf(function(t){ cb(base + (t - base) * S); }); };
      var st = window.setTimeout.bind(window);
      window.setTimeout = function(f, ms){ var a = [].slice.call(arguments, 2); return st.apply(window, [f, (ms || 0) / S].concat(a)); };
    })();""" % S)
    call("Page.navigate", url="http://localhost:8080/tryit.html"); time.sleep(6)
    js("document.getElementById('arm-3d').scrollIntoView({block:'center'})"); time.sleep(1.5)
    b = js("(function(){var r=document.getElementById('arm-3d').getBoundingClientRect(); return [r.left+scrollX, r.top+scrollY, r.width, r.height];})()")
    print("canvas", b)
    js(r"""(function(){
      var btn = document.getElementById('a3-btn'), knob = document.getElementById('a3-knob'), stick = document.getElementById('a3-stick');
      function ev(el, t){ el.dispatchEvent(new PointerEvent(t, {bubbles: true, pointerId: 7})); }
      function set(el, v){ el.value = v; el.dispatchEvent(new Event('input', {bubbles: true})); }
      function ramp(el, a, z, ms){ var t0 = performance.now(); (function step(){ var u = Math.min(1, (performance.now() - t0) / ms); set(el, Math.round(a + (z - a) * (u < .5 ? 2*u*u : 1 - Math.pow(-2*u + 2, 2) / 2))); if (u < 1) setTimeout(step, 40); })(); }
      var pick = document.getElementById('a3-pick'); pick.value = 'look:arm'; pick.dispatchEvent(new Event('change', {bubbles: true}));
      setTimeout(function(){ ev(btn, 'pointerdown'); }, 1500);
      setTimeout(function(){ ev(btn, 'pointerup'); }, 3700);
      setTimeout(function(){ ramp(knob, 512, 820, 1500); }, 4400);
      setTimeout(function(){ ramp(knob, 820, 120, 2000); }, 6600);
      setTimeout(function(){ ramp(knob, 120, 512, 1200); }, 9200);
      setTimeout(function(){ set(stick, 90); }, 10800);
      setTimeout(function(){ set(stick, 0); }, 13600);
      return 1; })()""")
    t0 = time.time(); k = 0; stamps = []
    while time.time() - t0 < 14.6 / S:
        r = js("(function(){ var c = document.getElementById('arm-3d'); return JSON.stringify([performance.now(), c.toDataURL('image/jpeg', 0.93)]); })()")
        tv, url = json.loads(r)
        open(os.path.join(OUT, "f%04d.jpg" % k), "wb").write(base64.b64decode(url.split(",", 1)[1])); stamps.append(tv / 1000.0); k += 1
    json.dump({"stamps": stamps, "rect": [0, 0, b[2], b[3]], "S": 1.0}, open(os.path.join(OUT, "stamps.json"), "w"))
    print("frames", k, "virtual fps %.1f" % (k / 14.6), "errors", errors)
finally:
    p.kill()
