// Theme switch: the site is light until the button is pressed,
// then the choice is remembered in this browser.
(function () {
  var root = document.documentElement;
  var btn = document.getElementById("theme-btn");
  function effective() {
    return root.getAttribute("data-theme") || "light";
  }
  function label() {
    if (!btn) return;
    var dark = effective() === "dark";
    btn.innerHTML = '<span class="ico" aria-hidden="true">' + (dark ? "☀" : "☽") + '</span><span class="word">' + (dark ? "Light mode" : "Dark mode") + "</span>";
    btn.setAttribute("aria-label", dark ? "Switch to light mode" : "Switch to dark mode");   // the words hide on a phone, the name stays
  }
  if (btn) {
    btn.addEventListener("click", function () {
      var next = effective() === "dark" ? "light" : "dark";
      function apply() { root.setAttribute("data-theme", next); label(); }
      // The whole page cross-fades between the two looks where the browser can do it.
      if (document.startViewTransition && !matchMedia("(prefers-reduced-motion: reduce)").matches) document.startViewTransition(apply); else apply();
      try { localStorage.setItem("servobot-theme-2", next); } catch (e) {}
    });
  }
  label();
})();

// Reading progress: a thin bar along the top that fills as you scroll.
(function () {
  var bar = document.createElement("div");
  bar.className = "progress";
  bar.setAttribute("aria-hidden", "true");
  document.body.appendChild(bar);
  function update() {
    var h = document.documentElement;
    var max = h.scrollHeight - h.clientHeight;
    bar.style.width = (max > 0 ? Math.min(100, 100 * h.scrollTop / max) : 0) + "%";
  }
  addEventListener("scroll", update, { passive: true });
  addEventListener("resize", update);
  update();
})();

// Cards, photos and timeline entries fade in as they scroll into view.
// Without JavaScript nothing is hidden, because the class is added here.
(function () {
  if (!("IntersectionObserver" in window)) return;
  var els = document.querySelectorAll(".page > section > h2, .page > section > p, .page > section > .prose, .toc, .tbl, .card, .timeline > li, .gallery figure, .stat, .figure, .sim, .calc, .note, .code details, .videos figure, .reel, .steps > li, .tiles > .tile, .creators-photo");
  if (!els.length) return;
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
    });
  }, { rootMargin: "0px 0px -6% 0px", threshold: 0.05 });
  var seen = [], counts = [];                           // siblings in one group arrive one after another
  Array.prototype.forEach.call(els, function (el) {
    var p = el.parentNode, k = seen.indexOf(p);
    if (k < 0) { k = seen.push(p) - 1; counts.push(0); }
    el.classList.add("reveal");
    el.style.setProperty("--d", (Math.min(counts[k]++, 7) * 70) + "ms");
    io.observe(el);
  });
})();

// Photos open in a lightbox instead of leaving the page. Esc or a click closes it;
// arrows, the two round buttons or a swipe step to the next photo on the page.
(function () {
  // A photo link may carry a version (photo.jpg?v=2) so browsers fetch a re-saved file; it still opens here.
  var links = Array.prototype.slice.call(document.querySelectorAll(".gallery figure > a[href*='.jpg'], .creators-photo > a[href*='.jpg']"));
  if (!links.length) return;
  var box = document.createElement("div");
  box.className = "lightbox";
  box.hidden = true;
  box.setAttribute("role", "dialog");
  box.setAttribute("aria-label", "Photo");
  box.innerHTML = '<figure><img alt=""><div class="bp"></div><figcaption></figcaption></figure>' +
    '<button type="button" class="step prev" aria-label="Previous photo">\u2039</button>' +
    '<button type="button" class="step next" aria-label="Next photo">\u203a</button>' +
    '<button type="button" class="close" aria-label="Close">\u00d7</button>';
  document.body.appendChild(box);
  box.classList.toggle("single", links.length < 2);
  var img = box.querySelector("img"), cap = box.querySelector("figcaption"), closeBtn = box.querySelector(".close"), figEl = box.querySelector("figure");
  var bpEl = box.querySelector(".bp"), bpCache = {};
  var opener = null, closing = 0, cur = -1, sliding = 0;
  // A part's figure names its blueprint (data-blueprint): it opens on the right of the photo. The drawing goes in
  // as inline SVG so its labels use the page's own fonts; each file is fetched once.
  function bpUrl(a) { var f = a && a.closest("figure"); return f ? f.getAttribute("data-blueprint") : null; }
  function getBp(url, done) {
    if (bpCache[url]) return done(bpCache[url]);
    fetch(url).then(function (r) { return r.ok ? r.text() : Promise.reject(r.status); })
      .then(function (t) { bpCache[url] = t; done(t); }, function () { done('<img src="' + url + '" alt="">'); });
  }
  function blueprint(a) {
    var url = bpUrl(a);
    figEl.classList.toggle("has-bp", !!url);
    bpEl.innerHTML = url && bpCache[url] ? bpCache[url] : "";
    if (url && !bpCache[url]) getBp(url, function (t) { if (opener === a) bpEl.innerHTML = t; });
    [links[(cur + 1) % links.length], links[(cur - 1 + links.length) % links.length]].forEach(function (n) {   // the neighbours, ready for a step
      var u = bpUrl(n);
      if (u && !bpCache[u]) getBp(u, function () {});
    });
  }
  function fill(a) {
    var fig = a.closest("figure"), c = fig && fig.querySelector("figcaption"), thumb = a.querySelector("img");
    img.src = a.href;
    img.alt = thumb ? thumb.alt : "";
    var body = c && c.querySelector(".eyebrow") ? c.querySelector("p:not(.eyebrow)") : c;   // a tile caption: the sentence, not the eyebrow
    cap.innerHTML = body ? body.innerHTML : "";   // the page's own caption, parts and all: name, price, count, what it does, credit
    opener = a; cur = links.indexOf(a);
    blueprint(a);
    // The photo grows out of (and shrinks back into) the thumbnail it belongs to.
    var tr = a.getBoundingClientRect(), fr = figEl.getBoundingClientRect();
    figEl.style.transformOrigin = (tr.left + tr.width / 2 - fr.left) + "px " + (tr.top + tr.height / 2 - fr.top) + "px";
  }
  function close() {
    if (box.hidden) return;
    box.classList.remove("in");                       // leaves the way it came
    document.body.style.overflow = "";
    if (opener) opener.focus();
    clearTimeout(closing);
    closing = setTimeout(function () { if (!box.classList.contains("in")) box.hidden = true; }, 320);
  }
  function step(d) {
    if (box.hidden || links.length < 2 || sliding) return;
    sliding = 1;
    var next = links[(cur + d + links.length) % links.length];
    figEl.classList.add(d > 0 ? "out-l" : "out-r");    // the current photo slides off in the direction of travel
    setTimeout(function () {
      fill(next);
      figEl.classList.add("jump");
      figEl.classList.remove("out-l", "out-r");
      figEl.classList.add(d > 0 ? "out-r" : "out-l");  // the next one waits on the side it comes from
      void figEl.offsetWidth;
      figEl.classList.remove("jump", "out-l", "out-r"); // and glides in
      sliding = 0;
    }, 170);
  }
  links.forEach(function (a) {
    a.addEventListener("click", function (e) {
      e.preventDefault();
      clearTimeout(closing);
      box.hidden = false;
      fill(a);
      void box.offsetWidth;                            // commit the shown-but-faded state first, so the fade has a start point
      box.classList.add("in");
      document.body.style.overflow = "hidden";
      closeBtn.focus();
    });
  });
  box.addEventListener("click", function (e) {
    var t = e.target;
    if (t === box || t === closeBtn) close();
    else if (t.classList.contains("prev")) step(-1);
    else if (t.classList.contains("next")) step(1);
  });
  addEventListener("keydown", function (e) {
    if (box.hidden) return;
    if (e.key === "Escape") close();
    else if (e.key === "ArrowRight") step(1);
    else if (e.key === "ArrowLeft") step(-1);
  });
  var x0 = null;
  box.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  box.addEventListener("touchend", function (e) {
    if (x0 === null) return;
    var dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) step(dx < 0 ? 1 : -1);
  });
})();

// The two tile clips on the front page hold still for people who asked for reduced motion.
(function () {
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  document.querySelectorAll(".tile-video").forEach(function (v) { v.removeAttribute("autoplay"); v.pause(); });
})();

// The nav is a translucent layer over the page; a soft edge appears only once content has scrolled under it.
(function () {
  var nav = document.querySelector(".nav");
  if (!nav) return;
  function edge() { nav.classList.toggle("scrolled", window.scrollY > 4); }
  edge();
  window.addEventListener("scroll", edge, { passive: true });
})();


// The nav's hover highlight is one pill that glides from link to link (pointer devices only).
(function () {
  var nav = document.querySelector(".nav nav");
  if (!nav || !matchMedia("(hover: hover)").matches) return;
  var pill = document.createElement("span");
  pill.className = "nav-pill"; pill.setAttribute("aria-hidden", "true");
  nav.appendChild(pill);
  nav.closest(".nav").classList.add("has-pill");
  function moveTo(a) {
    var fresh = !pill.classList.contains("show");     // arriving from nowhere: appear in place, do not slide in from the last spot
    var r = a.getBoundingClientRect(), n = nav.getBoundingClientRect();
    if (fresh) pill.style.transition = "none";
    pill.style.left = (r.left - n.left) + "px"; pill.style.top = (r.top - n.top) + "px";
    pill.style.width = r.width + "px"; pill.style.height = r.height + "px";
    if (fresh) { void pill.offsetWidth; pill.style.transition = ""; }
    pill.classList.add("show");
  }
  Array.prototype.forEach.call(nav.querySelectorAll(".link"), function (a) { a.addEventListener("mouseenter", function () { moveTo(a); }); });
  nav.addEventListener("mouseleave", function () { pill.classList.remove("show"); });
})();

// Segmented controls: the white thumb slides to whichever segment is chosen.
(function () {
  var segs = document.querySelectorAll(".seg");
  if (!segs.length) return;
  var all = [];
  Array.prototype.forEach.call(segs, function (seg) {
    var thumb = document.createElement("span");
    thumb.className = "seg-thumb"; thumb.setAttribute("aria-hidden", "true");
    seg.appendChild(thumb); seg.classList.add("has-thumb");
    function place() {
      var on = seg.querySelector('button[aria-pressed="true"]');
      if (!on) { thumb.classList.remove("show"); return; }
      thumb.style.left = on.offsetLeft + "px"; thumb.style.top = on.offsetTop + "px";
      thumb.style.width = on.offsetWidth + "px"; thumb.style.height = on.offsetHeight + "px";
      thumb.classList.add("show");
    }
    place(); all.push(place);
    new MutationObserver(place).observe(seg, { attributes: true, subtree: true, attributeFilter: ["aria-pressed"] });
  });
  function placeAll() { all.forEach(function (f) { f(); }); }
  addEventListener("resize", placeAll); addEventListener("load", placeAll);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(placeAll);
})();

// The opening film on the front page: the real arm at work, playing on its own on a loop, muted. It plays
// while it is on screen and rests when it is scrolled away or the tab is hidden. Under reduced motion no video
// is fetched: the still and the title stand. Phones get the portrait film and its still.
(function () {
  var film = document.querySelector(".film"), video = film && film.querySelector("video");
  if (!film || !video || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var small = matchMedia("(max-width: 720px)").matches;
  var src = video.getAttribute(small ? "data-src-small" : "data-src");
  if (small && video.getAttribute("data-poster-small")) video.poster = video.getAttribute("data-poster-small");
  if (!src) return;
  document.documentElement.classList.add("film-on");
  video.muted = true; video.loop = true;
  video.src = src;
  var seen = true;
  function play() { var pr = video.play(); if (pr && pr.catch) pr.catch(function () {}); }
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (es) {
      seen = es[0].isIntersecting;
      if (seen && !document.hidden) play(); else video.pause();
    }, { threshold: 0.1 }).observe(film);
  } else play();
  document.addEventListener("visibilitychange", function () { if (document.hidden) video.pause(); else if (seen) play(); });
})();

// Pointer play (mouse and trackpad only, never under reduced motion): the showcase tiles tilt toward the
// pointer and carry a soft spotlight, the opening film's picture and copy drift a little, and the buttons
// lean toward the pointer that is about to press them.
(function () {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches || !matchMedia("(hover: hover) and (pointer: fine)").matches) return;
  Array.prototype.forEach.call(document.querySelectorAll("[data-tilt]"), function (t) {
    var raf = 0, px = .5, py = .5;
    function paint() {
      raf = 0;
      t.style.setProperty("--rx", ((py - .5) * -7).toFixed(2) + "deg");
      t.style.setProperty("--ry", ((px - .5) * 9).toFixed(2) + "deg");
      t.style.setProperty("--mx", (px * 100).toFixed(1) + "%");
      t.style.setProperty("--my", (py * 100).toFixed(1) + "%");
    }
    t.addEventListener("pointermove", function (e) {
      var r = t.getBoundingClientRect();
      px = (e.clientX - r.left) / r.width; py = (e.clientY - r.top) / r.height;
      t.classList.add("tilting");
      if (!raf) raf = requestAnimationFrame(paint);
    });
    t.addEventListener("pointerleave", function () {
      t.classList.remove("tilting");
      t.style.setProperty("--rx", "0deg"); t.style.setProperty("--ry", "0deg");
    });
  });
  var stage = document.querySelector(".film-stage");
  if (stage) {
    // Only the film drifts with the pointer; the text and its buttons stay where they are.
    var vid = stage.querySelector(".film-video"), raf2 = 0, sx = 0, sy = 0;
    stage.addEventListener("pointermove", function (e) {
      var r = stage.getBoundingClientRect();
      sx = (e.clientX - r.left) / r.width - .5; sy = (e.clientY - r.top) / r.height - .5;
      if (!raf2) raf2 = requestAnimationFrame(function () {
        raf2 = 0;
        vid.style.transform = "scale(1.04) translate(" + (sx * 10).toFixed(1) + "px, " + (sy * 8).toFixed(1) + "px)";
      });
    });
    stage.addEventListener("pointerleave", function () { vid.style.transform = ""; });
  }
  // Buttons do not follow the pointer: their hover is a fixed pop in style.css (grow in place, shadow), nothing that moves.
})();

// The build photos on the Build page (process.html) ride a rail: the two round buttons slide it one card at a time.
(function () {
  Array.prototype.forEach.call(document.querySelectorAll(".gallery.build-pics"), function (rail) {
    var nav = document.createElement("div");
    nav.className = "rail-nav";
    nav.innerHTML = '<button type="button" aria-label="Previous photos">\u2039</button><button type="button" aria-label="Next photos">\u203a</button>';
    rail.parentNode.insertBefore(nav, rail.nextSibling);
    var prev = nav.children[0], next = nav.children[1];
    function step() { var f = rail.querySelector("figure"); return f ? f.getBoundingClientRect().width + 16 : 320; }
    prev.addEventListener("click", function () { rail.scrollBy({ left: -step(), behavior: "smooth" }); });
    next.addEventListener("click", function () { rail.scrollBy({ left: step(), behavior: "smooth" }); });
    function state() { prev.disabled = rail.scrollLeft < 4; next.disabled = rail.scrollLeft + rail.clientWidth > rail.scrollWidth - 4; }
    rail.addEventListener("scroll", state, { passive: true });
    addEventListener("resize", state);
    state();
  });
})();

// Moving between pages: this page fades out, the next one rises in (unless motion is reduced).
(function () {
  var root = document.documentElement;
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  root.classList.add("motion");
  addEventListener("pageshow", function () { root.classList.remove("leaving"); });   // back button restores a faded page
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if ((a.target && a.target !== "_self") || a.hasAttribute("download") || a.origin !== location.origin) return;
    if (a.pathname === location.pathname && a.hash) return;                           // in-page links scroll instead
    if (/\.(jpe?g|png|mp4|pdf|zip)$/i.test(a.pathname)) return;                        // files are files
    e.preventDefault();
    root.classList.add("leaving");
    setTimeout(function () { location.href = a.href; }, 200);
  });
})();

// The "from scratch" reel under the summary videos: it loads when it comes near, plays (silently, looping)
// while on screen, and its chapter list follows the time; a tap on a chapter jumps there. Under reduced
// motion it waits for a tap and shows the player's controls instead.
(function () {
  var fig = document.getElementById("reel"), video = fig && fig.querySelector("video");
  if (!video) return;
  var items = fig.querySelectorAll(".reel-chapters li"), loaded = false;
  function load() { if (loaded) return; loaded = true; video.src = video.getAttribute("data-src"); video.load(); }
  function mark() {
    var t = video.currentTime, cur = 0, i;
    for (i = 0; i < items.length; i++) if (t >= parseFloat(items[i].getAttribute("data-t") || "0") - .05) cur = i;
    for (i = 0; i < items.length; i++) items[i].classList.toggle("on", i === cur);
  }
  video.addEventListener("timeupdate", mark);
  var snd = fig.querySelector(".reel-sound");
  function sound(on) {
    video.muted = !on;
    if (snd) { snd.setAttribute("aria-pressed", on ? "true" : "false"); snd.querySelector("span").textContent = on ? "Mute" : "Sound"; }
    if (on) { load(); var p = video.play(); if (p && p.catch) p.catch(function () {}); }
  }
  if (snd) snd.addEventListener("click", function () { sound(video.muted); });
  Array.prototype.forEach.call(items, function (li) {
    li.addEventListener("click", function () {
      load();
      var go = function () { video.currentTime = parseFloat(li.getAttribute("data-t") || "0"); var p = video.play(); if (p && p.catch) p.catch(function () {}); mark(); };
      if (video.readyState >= 1) go(); else video.addEventListener("loadedmetadata", go, { once: true });
    });
  });
  mark();
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) { video.controls = true; video.preload = "metadata"; if (snd) snd.hidden = true; load(); return; }
  if (!("IntersectionObserver" in window)) { load(); video.play(); return; }
  new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.intersectionRatio >= .4) { load(); var p = video.play(); if (p && p.catch) p.catch(function () {}); }
      else if (!e.isIntersecting) video.pause();
    });
  }, { threshold: [0, .4] }).observe(video);
  var near = new IntersectionObserver(function (entries) { entries.forEach(function (e) { if (e.isIntersecting) { load(); near.disconnect(); } }); }, { rootMargin: "600px 0px" });
  near.observe(video);
})();

// The summary video: the browser picks the phone file (9:16) or the wide one from the <source media> list.
// Here the poster follows the same rule, and the file is picked again if the window crosses 720 px while paused.
(function () {
  var v = document.querySelector(".summary-video"); if (!v || !window.matchMedia) return;
  var mq = matchMedia("(max-width: 720px)"), big = v.getAttribute("poster"), small = v.getAttribute("data-poster-small"), was = mq.matches;
  function poster() { v.poster = mq.matches && small ? small : big; }
  poster();
  var onChange = function () { if (mq.matches === was) return; was = mq.matches; poster(); if (v.paused) v.load(); };
  if (mq.addEventListener) mq.addEventListener("change", onChange); else mq.addListener(onChange);
})();

// The arm mark in the nav picks something up, like the real arm: reach down, close the claw, lift, let go, rest.
// Each joint turns about its own pivot (in the mark's drawing units); the groups are nested, so the shoulder
// carries the elbow, the elbow the wrist, the wrist the jaws. Nothing moves under reduced motion.
(function () {
  var marks = document.querySelectorAll("svg.mark");
  if (!marks.length || !window.requestAnimationFrame || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var PIV = { sh: [462, 712], el: [308, 415], wr: [670, 281], jt: [715, 262], jb: [715, 300] };
  // [time 0..1, shoulder, elbow, wrist, jaw] in degrees, clockwise positive; jaw positive closes the claw
  var KEY = [[0, 0, 0, 0, 0], [.16, 7, 16, -14, -6], [.22, 7, 16, -14, -6], [.3, 7, 16, -14, 14], [.36, 7, 16, -14, 14],
             [.56, -5, -12, 10, 14], [.62, -5, -12, 10, 14], [.68, -5, -12, 10, -4], [.74, -5, -12, 10, -4], [.9, 0, 0, 0, 0], [1, 0, 0, 0, 0]];
  var CYCLE = 6000;
  function ease(x) { return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }
  function pose(t) {
    for (var i = 1; i < KEY.length; i++) if (t <= KEY[i][0]) {
      var a = KEY[i - 1], b = KEY[i], u = ease((t - a[0]) / (b[0] - a[0]));
      return a.map(function (v, j) { return v + (b[j] - v) * u; });
    }
    return KEY[0];
  }
  var arms = Array.prototype.map.call(marks, function (m) {
    return { sh: m.querySelector(".mk-shoulder"), el: m.querySelector(".mk-elbow"), wr: m.querySelector(".mk-wrist"),
             jt: m.querySelector(".mk-jaw-top"), jb: m.querySelector(".mk-jaw-bot") };
  }).filter(function (a) { return a.sh && a.el && a.wr && a.jt && a.jb; });
  if (!arms.length) return;
  function turn(el, deg, c) { el.setAttribute("transform", "rotate(" + deg.toFixed(2) + " " + c[0] + " " + c[1] + ")"); }
  function frame(now) {
    var p = pose((now % CYCLE) / CYCLE);
    arms.forEach(function (a) {
      turn(a.sh, p[1], PIV.sh); turn(a.el, p[2], PIV.el); turn(a.wr, p[3], PIV.wr);
      turn(a.jt, p[4], PIV.jt); turn(a.jb, -p[4], PIV.jb);
    });
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();

// Phones: the five parts fold into a Menu button, so the nav is one slim bar instead of three rows.
(function () {
  var head = document.querySelector(".nav"), nav = head && head.querySelector("nav"), theme = document.getElementById("theme-btn");
  if (!nav || !theme) return;
  var list = nav.querySelector("ul"); list.id = "site-menu";
  Array.prototype.forEach.call(nav.querySelectorAll(".link"), function (a, i) {
    var n = document.createElement("span"); n.className = "n"; n.setAttribute("aria-hidden", "true"); n.textContent = String(i + 1);
    a.insertBefore(n, a.firstChild);
  });
  var btn = document.createElement("button");
  btn.type = "button"; btn.className = "menu-btn"; btn.setAttribute("aria-expanded", "false"); btn.setAttribute("aria-controls", "site-menu");
  btn.innerHTML = '<span class="bars" aria-hidden="true"></span><span>Menu</span>';
  theme.insertAdjacentElement("afterend", btn);
  head.classList.add("has-menu");
  function set(open) {
    head.classList.toggle("open", open); btn.setAttribute("aria-expanded", open ? "true" : "false");
  }
  btn.addEventListener("click", function (e) { e.stopPropagation(); set(!head.classList.contains("open")); });
  document.addEventListener("click", function (e) { if (head.classList.contains("open") && !nav.contains(e.target)) set(false); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && head.classList.contains("open")) { set(false); btn.focus(); } });
  matchMedia("(min-width: 721px)").addEventListener("change", function (m) { if (m.matches) set(false); });
  addEventListener("pagehide", function () { set(false); });
})();

// Phones: wide tables turn into one card per row; each value gets its column's name to show above it.
(function () {
  Array.prototype.forEach.call(document.querySelectorAll("table.tbl.wide"), function (t) {
    var heads = Array.prototype.map.call(t.querySelectorAll("thead th"), function (th) { return th.textContent.trim(); });
    if (!heads.length) return;
    t.setAttribute("role", "table");
    Array.prototype.forEach.call(t.querySelectorAll("tr"), function (tr) { tr.setAttribute("role", "row"); });
    Array.prototype.forEach.call(t.querySelectorAll("thead th"), function (th) { th.setAttribute("role", "columnheader"); });
    Array.prototype.forEach.call(t.querySelectorAll("tbody tr"), function (tr) {
      Array.prototype.forEach.call(tr.children, function (td, i) { td.setAttribute("role", "cell"); if (heads[i]) td.setAttribute("data-label", heads[i]); });
    });
  });
})();

// Phones: wiring drawings keep a readable size and scroll sideways, with a line saying so.
(function () {
  function hint(before) {
    var p = document.createElement("p"); p.className = "swipe-hint"; p.textContent = "Swipe sideways for the whole drawing";
    before.parentNode.insertBefore(p, before);
  }
  Array.prototype.forEach.call(document.querySelectorAll(".wd-fig > svg"), function (svg) {
    var box = document.createElement("div"); box.className = "dia-scroll";
    svg.parentNode.insertBefore(box, svg); box.appendChild(svg); hint(box);
  });
})();

// Phones: the chain drawing in Try it (2.2) is four boards wide. Rather than sliding sideways, it is cut into
// three panels stacked top to bottom: the controls and the Leonardo; the wire, the sender and the WiFi; the
// servo board and the motors. The first panel stays exactly where it was, so its dials and button still work.
(function () {
  var svg = document.getElementById("sp-svg"); if (!svg) return;
  var NS = "http://www.w3.org/2000/svg", mq = matchMedia("(max-width: 720px)"), vb0 = svg.getAttribute("viewBox");
  var CUT = [365, 835], W = 0, GAP = 44, GAPS = ["\u2193 over the wire to the sender", "\u2193 over WiFi to the servo board"];
  var order = null, extra = [];
  function build() {
    svg.classList.add("stacked");  // phone label sizes first, so the panels are measured as they will look
    var r0 = svg.getBoundingClientRect(); if (!r0.width) { svg.classList.remove("stacked"); return; }
    var k = 1280 / r0.width, panels = [[], [], []], box = [null, null, null];
    order = Array.prototype.slice.call(svg.children);
    order.forEach(function (el) {
      if (el.tagName.toLowerCase() === "defs") return;
      var r = el.getBoundingClientRect(), x0 = (r.left - r0.left) * k, x1 = (r.right - r0.left) * k, y0 = (r.top - r0.top) * k, y1 = (r.bottom - r0.top) * k;
      var c = (x0 + x1) / 2, i = c < CUT[0] ? 0 : c < CUT[1] ? 1 : 2;
      if (el.id === "sp-p1" || el.id === "sp-p2") i = 1;  // the moving dots ride the wire and the WiFi
      panels[i].push(el);
      if (r.width || r.height) { var b = box[i]; box[i] = b ? [Math.min(b[0], x0), Math.min(b[1], y0), Math.max(b[2], x1), Math.max(b[3], y1)] : [x0, y0, x1, y1]; }
    });
    // the drawing is as wide as its widest panel; the first panel stays where it is, the view box moves to it
    var X0 = box[0][0] - 8, Y0 = box[0][1] - 8;
    W = Math.ceil(Math.max(box[0][2] - box[0][0], box[1][2] - box[1][0], box[2][2] - box[2][0]) + 16);
    var y = box[0][3];
    panels.forEach(function (els, i) {
      var g = document.createElementNS(NS, "g"); g.setAttribute("class", "sp-panel");
      if (i > 0) {  // later panels: centred, below the one before, with a line saying how the message gets there
        var b = box[i], top = y + GAP;
        var t = document.createElementNS(NS, "text"); t.setAttribute("class", "d-mono sp-gap"); t.setAttribute("x", X0 + W / 2); t.setAttribute("y", y + GAP / 2 + 5);
        t.setAttribute("text-anchor", "middle"); t.textContent = GAPS[i - 1]; svg.appendChild(t); extra.push(t);
        g.setAttribute("transform", "translate(" + (X0 + (W - (b[2] - b[0])) / 2 - b[0]).toFixed(1) + " " + (top - b[1]).toFixed(1) + ")");
        y = top + (b[3] - b[1]);
      }
      els.forEach(function (el) { g.appendChild(el); });
      svg.appendChild(g); extra.push(g);
    });
    svg.setAttribute("viewBox", X0.toFixed(1) + " " + Y0.toFixed(1) + " " + W + " " + Math.ceil(y + 8 - Y0));
  }
  function unbuild() {
    if (!order) return;
    order.forEach(function (el) { svg.appendChild(el); });
    extra.forEach(function (el) { if (el.parentNode) el.parentNode.removeChild(el); });
    order = null; extra = [];
    svg.setAttribute("viewBox", vb0); svg.classList.remove("stacked");
  }
  function apply() { if (mq.matches && !order) build(); else if (!mq.matches && order) unbuild(); }
  apply();
  if (mq.addEventListener) mq.addEventListener("change", apply); else mq.addListener(apply);
})();
