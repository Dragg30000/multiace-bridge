"""0.59.0 : barre de progression du panneau : temps écoulé, temps restant dès le début, heure de fin (temps.py). Fausse
U1 (Moonraker) : aucune vraie U1.
1. la bande envoyée avec l'impression garde la durée estimée par la U1 (t) ; nettoyage ;
2. print_progress : durée estimée de la bande, sinon celle du trancheur (métadonnées de Moonraker, lues une fois) ;
3. panneau dans Chrome (horloge fixée), en quatre langues : « reste environ » dès 0 %, « écoulé », « fin vers »,
   « fin demain vers », « fin dans N jours », mélange estimation / avancement réel, sans estimation comme avant,
   carte étroite sans débordement."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import importlib.util, json, os, re, sys, tempfile, threading, time, types, http.server

S = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object), slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object), base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S)))
sp = importlib.util.spec_from_file_location("mb", os.environ.get("MB_FILE", "/home/claude/prive/multiace_bridge_any.py")); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
fails = 0
def check(c_, m):
    global fails
    print(("PASS " if c_ else "FAIL ") + m, flush=True)
    fails += 0 if c_ else 1

# ---------------------------------------------------------------- fausse U1 (Moonraker)
U = {"status": {"print_stats": {"state": "standby"}}, "meta": {}, "metaq": []}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _j(self, code, obj):
        b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith("/printer/objects/query"):
            return self._j(200, {"result": {"eventtime": 1.0, "status": U["status"]}})
        if self.path.startswith("/server/files/metadata"):
            fn = self.path.split("filename=", 1)[1]
            U["metaq"].append(fn)
            m = U["meta"].get(fn)
            return self._j(200, {"result": m}) if m is not None else self._j(404, {"error": {"message": "not found"}})
        self._j(404, {})
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
host = "127.0.0.1:%d" % srv.server_address[1]; c = mb.MultiAce(host)

# ---------------------------------------------------------------- 1. la bande garde la durée estimée par la U1
SEG = {"seg": [[0, "#ffffff", 0]], "sw": []}
check(mb.strip_clean(dict(SEG, t=5340.4)) == {"seg": [[0.0, "#ffffff", 0]], "sw": [], "t": 5340}
      and all("t" not in mb.strip_clean(dict(SEG, t=v)) for v in ("x", -5, 30, 10 ** 9, True, None)),
      "bande : durée estimée gardée (s), valeurs illisibles jetées")
mb.remember_strip("bande.gcode", mb.strip_clean(dict(SEG, t=6000)))
check(mb.strip_for("bande.gcode") == {"seg": [[0.0, "#ffffff", 0]], "sw": [], "t": 6000}, "bande relue avec sa durée")
mb.remember_strip("vieille.gcode", mb.strip_clean(SEG))
check(mb.strip_for("vieille.gcode") == {"seg": [[0.0, "#ffffff", 0]], "sw": []}, "bande d'avant la 0.59.0 : comme avant")

# ---------------------------------------------------------------- 2. print_progress
def printing(fn, p=0.0, el=60):
    U["status"] = {"print_stats": {"state": "printing", "filename": fn, "print_duration": el, "info": {"current_layer": 0, "total_layer": 70}},
                   "display_status": {"progress": p}, "virtual_sdcard": {"progress": p}}
printing("bande.gcode")
r = mb.print_progress(c)
check(r.get("est") == 6000 and U["metaq"] == [], "envoyé par le plugin : durée de la U1 (6000 s), Moonraker pas interrogé")
U["meta"]["pikachu.gcode"] = {"estimated_time": 5340.2, "filename": "pikachu.gcode"}
printing("pikachu.gcode")
r1 = mb.print_progress(c); r2 = mb.print_progress(c)
check(r1.get("est") == 5340 and r2.get("est") == 5340 and U["metaq"] == ["pikachu.gcode"],
      "autre envoi : durée du trancheur (métadonnées de Moonraker), lue une fois : %s" % U["metaq"])
U["metaq"].clear(); printing("sous dossier/é.gcode")
r = mb.print_progress(c); mb.print_progress(c)
check("est" not in r and U["metaq"] == ["sous%20dossier/%C3%A9.gcode"],
      "pas de durée chez Moonraker : rien (nom encodé), pas de nouvel essai tout de suite : %s" % U["metaq"])
k = (c.host, "sous dossier/é.gcode"); mb._EST[k] = (None, time.time() - 200)
U["meta"]["sous%20dossier/%C3%A9.gcode"] = {"estimated_time": 7200}
check(mb.print_progress(c).get("est") == 7200 and len(U["metaq"]) == 2, "nouvel essai après 2 min : trouvée")
U["status"] = {"print_stats": {"state": "standby"}}
check(mb.print_progress(c) == {"state": "standby"}, "hors impression : comme avant")

# ---------------------------------------------------------------- 3. panneau dans Chrome
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json")); FIX["printer_state"] = "printing"
STRIP = {"seg": [[0, "#f7d959", 0], [0.4, "#d4af37", 1], [0.7, "#e02020", 2]], "sw": [[0.4, 1, "#d4af37"], [0.7, 2, "#e02020"]]}
EXP = {"fr": {"rem": "reste environ %s", "el": "écoulé %s", "end": "fin vers %s", "tom": "fin demain vers %s", "days": "fin dans 3 jours"},
       "en": {"rem": "about %s left", "el": "%s elapsed", "end": "ends around %s", "tom": "ends tomorrow around %s", "days": "ends in 3 days"},
       "de": {"rem": "noch etwa %s", "el": "%s vergangen", "end": "Ende gegen %s", "tom": "Ende morgen gegen %s", "days": "Ende in 3 Tagen"},
       "zh": {"rem": "剩余约 %s", "el": "已用 %s", "end": "预计 %s 完成", "tom": "预计明天 %s 完成", "days": "预计 3 天后完成"}}
HM = {"fr": ("19:58", "19:14", "01:30"), "en": ("07:58 PM", "07:14 PM", "01:30 AM"), "de": ("19:58", "19:14", "01:30"), "zh": ("19:58", "19:14", "01:30")}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/temps_%s.html" % lang, "w").write(h if lang == "fr" else mb.i18n_page(h))
        E, (t1, t2, t3) = EXP[lang], HM[lang]
        for width in (340, 280):
            ctx = br.new_context(viewport={"width": width, "height": 900}, timezone_id="Europe/Paris", locale="fr-FR")
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.clock.install(time="2026-11-30T18:30:00+01:00")
            pg.goto("file:///home/claude/testdata/temps_%s.html" % lang); pg.clock.run_for(150)
            send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
            send({"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
            def card(prog):
                send({"command": "state", "state": FIX, "host": "127.0.0.1:1", "prog": prog}); pg.clock.run_for(120)
                return pg.evaluate("""()=>{var e=document.getElementById('progTop');var q=function(s){return [].map.call(e.querySelectorAll(s),function(x){return x.textContent.replace(/\\u00a0/g,' ')})};
                  var el=((e.querySelector('.pgm .rem')||{}).title)||((e.querySelector('.pgh')||{}).title)||'',en=q('.pgm .end');
                  return {m:q('.pgm span:not(.end)'),t:e.querySelector('.pgt')?q('.pgt span'):[el.replace(/\u00a0/g,' ')].filter(Boolean).concat(en),
                    title:(e.querySelector('.pgm .rem')||{}).title||'',over:e.scrollWidth>e.clientWidth+1}}""")   # 0.69.0 : écoulé en info-bulle, fin dans la ligne du temps restant
            base = {"state": "printing", "file": "pikachu+more+resistant - U1-by-Dragg_PLA_1h29.gcode", "layer": 0, "layers": 70, "strip": STRIP}
            a = card(dict(base, p=0, elapsed=60, est=5340))
            check(a["m"][1:] == [E["rem"] % "1 h 28"] and a["t"] == [E["el"] % "1 min", E["end"] % t1] and not a["over"],
                  "%s %d px : 0 %% : %s / %s" % (lang, width, a["m"], a["t"]))
            b = card(dict(base, p=0.5, elapsed=3000, est=5340, layer=35))
            check(b["m"][1:] == [E["rem"] % "45 min"] and b["t"] == [E["el"] % "50 min", E["end"] % t2],
                  "%s %d px : 50 %% : estimation et avancement réel mélangés : %s / %s" % (lang, width, b["m"], b["t"]))
            cc = card(dict(base, p=0.42, elapsed=7800, layer=120, layers=650))
            check(cc["m"][1:] == [E["rem"] % "3 h 00"] and cc["title"] == E["el"] % "2 h 10" and cc["t"][0] == E["el"] % "2 h 10",
                  "%s %d px : sans durée estimée : comme avant (%s)" % (lang, width, cc["m"]))
            d = card(dict(base, p=0.01, elapsed=60))
            check(len(d["m"]) == 1 and d["t"] == [E["el"] % "1 min"], "%s %d px : début, sans durée estimée : temps écoulé seul : %s" % (lang, width, d["t"]))
            pa = card(dict(base, state="paused", p=0, elapsed=60, est=5340))
            check(pa["t"] == [E["el"] % "1 min", E["end"] % t1], "%s %d px : en pause : %s" % (lang, width, pa["t"]))
            if lang in ("fr", "en") and width == 340:
                card(dict(base, p=0.12, elapsed=640, est=5340, layer=8))
                top = pg.evaluate("()=>document.getElementById('progTop').getBoundingClientRect()")
                pg.screenshot(path="/home/claude/prive/test/shots/v0590_temps_%s.png" % lang,
                              clip={"x": 0, "y": max(0, top["y"] - 8), "width": width, "height": top["height"] + 16})
            pg.clock.set_fixed_time("2026-11-30T23:30:00+01:00")
            n = card(dict(base, p=0, elapsed=0, est=7200))
            check(n["t"] == [E["el"] % "0 min", E["tom"] % t3], "%s %d px : passe minuit : %s" % (lang, width, n["t"]))
            far = card(dict(base, p=0, elapsed=0, est=3 * 86400))
            check(far["t"] == [E["el"] % "0 min", E["days"]], "%s %d px : dans 3 jours : %s" % (lang, width, far["t"]))
            check(not errs, "%s %d px : pas d'erreur JS %s" % (lang, width, errs[:1]))
            ctx.close()
    br.close()

mb._LANG["v"] = "fr"
srv.shutdown()
print("ÉCHECS :", fails)
sys.exit(1 if fails else 0)
