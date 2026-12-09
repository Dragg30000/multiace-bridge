"""0.66.0 (grande_cam.py) : « Caméra en grand ».
1. Python avec une fausse U1 (multiACE /api/print-control + Moonraker) : données de la fenêtre, verbes en liste blanche,
   valeurs vérifiées (babystep 0,05 mm au plus), refus de multiACE rendus, multiACE sans /print-control.
2. Panneau (Chrome) : bouton « Agrandir » sur la caméra et clic sur l'image -> bigcam_open ; le panneau Python ouvre la fenêtre.
3. Fenêtre (Chrome) : caméra, barre de progression du panneau, capot (mode, verrou hors impression), lumière gardée
   pendant la détection IA, curseurs, babystep, Arrêter en deux clics, Échap, sans capot, sans /print-control,
   écran étroit, anglais sans français."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, json, os, re, sys, tempfile, time, types, threading, http.server, base64
S0 = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0)))
sp = importlib.util.spec_from_file_location("mb", "/home/claude/prive/multiace_bridge_any.py"); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1

# 1x1 JPEG
JPG = base64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////wgALCAABAAEBAREA/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPxA=")
PC = {"speed_factor": 100.0, "extrude_factor": 100.0, "fan": 80.0, "z_offset": 0.0, "light": 100.0, "detection": True,
      "enclosure": {"temp": 38.4, "attached": True, "exhaust": 40.0, "inner": 0.0, "mode": 1, "desired_temp": 45},
      "nozzle": {"temp": 218.2, "target": 220}, "bed": {"temp": 60.1, "target": 60}, "progress": 49.0, "message": "",
      "state": "printing", "filename": "Kraftprotz Lid.gcode"}
LIM = {"ranges": {"speed": {"min": 25, "max": 300}, "flow": {"min": 75, "max": 125}, "fan": {"min": 0, "max": 100}},
       "nozzle": {"min": 0, "max": 300}, "bed": {"min": 0, "max": 120}, "babystep": {"step": 0.05, "total": 0.5, "used": 0.1}}
W = {"pc404": False, "refuse": None}
calls = []
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body, ctype="application/json"):
        raw = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*"); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        self.path = self.path.replace("/multiace/api/", "/api/", 1)
        calls.append(("GET", self.path, None))
        if self.path.startswith("/webcam/snapshot.jpg"): return self._send(200, JPG, "image/jpeg")
        if self.path.startswith("/api/print-control/limits"): return self._send(404 if W["pc404"] else 200, {"detail": "Not Found"} if W["pc404"] else LIM)
        if self.path.startswith("/api/print-control"): return self._send(404 if W["pc404"] else 200, {"detail": "Not Found"} if W["pc404"] else PC)
        if self.path.startswith("/printer/objects/query"):
            return self._send(200, {"result": {"status": {"print_stats": {"state": "printing", "filename": "Kraftprotz Lid.gcode", "print_duration": 1680,
                              "info": {"current_layer": 43, "total_layer": 192}}, "display_status": {"progress": 0.49}, "virtual_sdcard": {"progress": 0.49}}}})
        if self.path.startswith("/server/files/metadata"): return self._send(200, {"result": {"estimated_time": 3400}})
        return self._send(404, {"detail": "Not Found"})
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); body = json.loads(self.rfile.read(n) or b"{}") if n else {}
        self.path = self.path.replace("/multiace/api/", "/api/", 1)
        calls.append(("POST", self.path, body))
        if self.path == "/api/print-control":
            if W["refuse"]: return self._send(409, {"detail": W["refuse"]})
            v = body.get("verb")
            if v == "babystep": return self._send(200, {"ok": True, "verb": v, "applied": body["value"], "total_mm": 0.15, "script": "x"})
            return self._send(200, {"ok": True, "verb": v, "applied": body.get("value"), "script": "x"})
        return self._send(200, {"result": "ok"})
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
HOST = "127.0.0.1:%d" % srv.server_address[1]
mb.effective_host = lambda explicit="": HOST

# ---------------------------------------------------------------- 1. Python
got = []
class FakeWin:
    def is_open(self): return True
    def post(self, d): got.append(json.loads(json.dumps(d)))
    def show(self): pass
    def close(self): got.append({"command": "_closed"})
B = mb._BIGCAM; B.window = FakeWin()
def msg(m, wait=0.6):
    calls.clear(); got.clear(); B.on_message(m); time.sleep(wait); return list(got)
B.tick(); d = [x for x in got if x.get("command") == "data"]
check(d and d[-1]["origin"] == "http://" + HOST and d[-1]["prog"]["state"] == "printing" and abs(d[-1]["prog"]["p"] - 0.49) < 1e-6
      and d[-1]["pc"]["enclosure"]["attached"] is True and d[-1]["lim"]["babystep"]["used"] == 0.1 and not d[-1].get("nopc"),
      "données : origine, avancement, /print-control et ses limites %s" % (d and {k: d[-1].get(k) for k in ("origin", "nopc")}))
p = msg({"command": "pc", "verb": "exhaust", "value": 55})
post = [c for c in calls if c[0] == "POST"]
check(post == [("POST", "/api/print-control", {"verb": "exhaust", "value": 55.0})] and p and p[-1]["command"] == "pc_done" and p[-1]["ok"] and p[-1]["verb"] == "exhaust",
      "capot : POST /api/print-control {verb: exhaust, value: 55} %s" % post)
p = msg({"command": "pc", "verb": "babystep", "value": 0.3})
post = [c for c in calls if c[0] == "POST"]
check(post and post[0][2] == {"verb": "babystep", "value": 0.05} and p[-1].get("total_mm") == 0.15, "babystep : 0,05 mm au plus par envoi, total renvoyé par multiACE %s" % post)
p = msg({"command": "pc", "verb": "babystep", "value": -9})
post = [c for c in calls if c[0] == "POST"]
check(post and post[0][2] == {"verb": "babystep", "value": -0.05}, "babystep négatif : -0,05 mm au plus")
p = msg({"command": "pc", "verb": "enclosure_off"})
post = [c for c in calls if c[0] == "POST"]
check(post == [("POST", "/api/print-control", {"verb": "enclosure_off"})], "« Arrêter le capot » : enclosure_off, sans valeur")
for bad in ({"verb": "gcode", "value": 1}, {"verb": "nozzle", "value": 300}, {"verb": "cancel"}, {"verb": "speed", "value": "abc"},
            {"verb": "speed", "value": True}, {"verb": "fan", "value": float("nan")}, {"verb": "flow", "value": 1e9}, {"verb": "light"}):
    p = msg(dict(bad, command="pc"), 0.3)
    check(not [c for c in calls if c[0] == "POST"], "refusé sans rien envoyer : %r" % (bad,))
W["refuse"] = "the enclosure is running a mode and drives its fans itself; stop it first"
p = msg({"command": "pc", "verb": "inner", "value": 30})
check(p and p[-1]["ok"] is False and "stop it first" in p[-1]["error"], "refus de multiACE (409) rendu tel quel : %s" % (p and p[-1].get("error")))
W["refuse"] = None
p = msg({"command": "print_ctl", "verb": "cancel"})
post = [c for c in calls if c[0] == "POST"]
check(post and post[0][2] == {"verb": "cancel"} and p[-1]["command"] == "done" and p[-1]["ok"], "Arrêter depuis la fenêtre : print-control cancel")
p = msg({"command": "close"}, 0.1)
check(p and p[-1]["command"] == "_closed" and B.window is None, "Échap / ✕ : la fenêtre se ferme")
B.window = FakeWin(); W["pc404"] = True; got.clear(); B.tick(); W["pc404"] = False
d = [x for x in got if x.get("command") == "data"]
check(d and d[-1].get("nopc") is True and d[-1]["prog"]["state"] == "printing", "multiACE sans /print-control : « nopc », l'avancement reste")
B.window = None
opened = []; mb._BIGCAM.open = lambda: opened.append(1)
pc = mb.AcePanelController(); pc._post = lambda d: None
pc.on_message({"command": "bigcam_open"}); time.sleep(0.2)
check(opened == [1], "panneau : bigcam_open ouvre la fenêtre")

# ---------------------------------------------------------------- 2. panneau, 3. fenêtre
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).display!=='none'&&!e.closest('[hidden]')}", s)
send = lambda pg, m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
posts = lambda pg: pg.evaluate("window.__p")
PREFS = {"command": "prefs", "host": HOST, "screen": "off", "camera": "top", "compact": False, "auto_home": True, "folds": {}, "progress": True}
PROG = {"state": "printing", "file": "Kraftprotz Lid - V3 - U1-by-Dragg_PLA.gcode", "p": 0.49, "elapsed": 1680, "layer": 43, "layers": 192, "est": 3400,
        "strip": {"seg": [[0, "#D93A3A"]], "sw": []}}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    # panneau
    h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
    open("/home/claude/testdata/bigcam_panel.html", "w").write(h)
    pg = br.new_page(viewport={"width": 460, "height": 900}); pg.goto("file:///home/claude/testdata/bigcam_panel.html")
    send(pg, PREFS); send(pg, {"command": "state", "state": FIX, "dry": {}, "printer": "U1"}); time.sleep(1.5)
    check(vis(pg, ".cam .camx"), "panneau : bouton « Agrandir » sur la caméra")
    pg.evaluate("window.__p.length=0"); pg.click(".cam .camx"); time.sleep(0.2)
    check(any(x.get("command") == "bigcam_open" for x in posts(pg)), "panneau : clic sur « Agrandir » -> bigcam_open")
    pg.evaluate("window.__p.length=0"); pg.click("#camimg"); time.sleep(0.2)
    check(any(x.get("command") == "bigcam_open" for x in posts(pg)), "panneau : clic sur l'image -> bigcam_open")
    pg.screenshot(path="/home/claude/prive/test/shots/bigcam_panel.png")
    pg.close()
    for lang in ("fr", "en"):
        mb._LANG["v"] = lang
        page = mb.i18n_page(mb.BIGCAM_PAGE).replace("<head>", "<head>" + FAKE, 1)
        mb._LANG["v"] = "fr"
        open("/home/claude/testdata/bigcam_%s.html" % lang, "w").write(page)
        pg = br.new_page(viewport={"width": 1280, "height": 800}); pg.goto("file:///home/claude/testdata/bigcam_%s.html" % lang); time.sleep(0.3)
        check(any(x.get("command") == "ready" for x in posts(pg)), "%s : la fenêtre demande ses données (ready)" % lang)
        data = {"command": "data", "host": HOST, "origin": "http://" + HOST, "name": "", "prog": PROG, "pc": copy.deepcopy(PC), "lim": LIM}
        send(pg, data); time.sleep(1.6)
        check(pg.evaluate("document.getElementById('img').naturalWidth") == 1 and vis(pg, "#img"), "%s : image de la caméra affichée" % lang)
        txt = pg.inner_text("body")
        if lang == "fr":
            check("Impression en cours" in pg.inner_text("#progBox") and "49 %" in pg.inner_text("#progBox") and "couche 43 / 192" in txt and "reste environ" in txt,
                  "fr : barre de progression du panneau (état, %, couche, reste)")
            check(vis(pg, ".pgs") and pg.locator(".prog .pgb button").count() == 2, "fr : bande de couleurs et boutons Pause / Arrêter")
            check(vis(pg, "#enc") and "Refroidir la chambre · 45 °C" in pg.inner_text("#encMode") and pg.input_value('[data-v="exhaust"]') == "40",
                  "fr : capot branché : mode, extraction 40 %")
            check("Buse : 218 / 220 °C" in pg.inner_text("#temps") and "Chambre : 38 °C" in pg.inner_text("#temps"), "fr : températures en haut : %s" % pg.inner_text("#temps"))
            check(pg.is_disabled("#light") and "détection IA" in pg.get_attribute("#light", "title"), "fr : lumière gardée allumée (détection IA pendant l'impression)")
            check("+0,10" in pg.inner_text("#zt"), "fr : babystep : total déjà fait lu dans les limites de multiACE (%s)" % pg.inner_text("#zt"))
            pg.screenshot(path="/home/claude/prive/test/shots/bigcam_fr.png")
            pg.evaluate("window.__p.length=0")
            pg.fill('[data-v="exhaust"]', "65"); time.sleep(0.1)
            pp = [x for x in posts(pg) if x.get("command") == "pc"]
            check(pp and pp[-1] == {"command": "pc", "verb": "exhaust", "value": 65}, "fr : curseur extraction -> pc exhaust 65 %s" % pp)
            check(pg.is_disabled('[data-v="exhaust"]'), "fr : curseur bloqué tant que la U1 n'a pas répondu")
            send(pg, {"command": "pc_done", "verb": "exhaust", "ok": True, "applied": 65}); time.sleep(0.1)
            check(not pg.is_disabled('[data-v="exhaust"]') and "Envoyé à la U1" in pg.inner_text("#msg") and pg.input_value('[data-v="exhaust"]') == "65", "fr : réponse : curseur libéré, message, reste à 65")
            send(pg, data); time.sleep(0.1)
            check(pg.input_value('[data-v="exhaust"]') == "65", "fr : données pas encore à jour : le curseur ne revient pas en arrière")
            pg.evaluate("window.__p.length=0"); pg.click('[data-z="1"]'); time.sleep(0.1)
            pp = [x for x in posts(pg) if x.get("command") == "pc"]
            check(pp and pp[-1] == {"command": "pc", "verb": "babystep", "value": 0.05}, "fr : + 0,05 mm -> babystep 0.05")
            send(pg, {"command": "pc_done", "verb": "babystep", "ok": True, "applied": 0.05, "total_mm": 0.15}); time.sleep(0.1)
            check("+0,15" in pg.inner_text("#zt"), "fr : total mis à jour par la réponse de multiACE")
            send(pg, {"command": "pc_done", "verb": "inner", "ok": False, "error": "the enclosure is running a mode"}); time.sleep(0.1)
            check("Refusé par la U1" in pg.inner_text("#msg") and pg.get_attribute("#msg", "class") == "err", "fr : refus affiché en rouge")
            pg.evaluate("window.__p.length=0"); pg.click('.prog [data-pg="cancel"]'); time.sleep(0.1)
            check(not [x for x in posts(pg) if x.get("command") == "print_ctl"] and "Confirmer" in pg.inner_text(".prog"), "fr : Arrêter : 1er clic arme seulement")
            pg.click('.prog [data-pg="cancel"]'); time.sleep(0.1)
            check([x for x in posts(pg) if x.get("command") == "print_ctl"] == [{"command": "print_ctl", "verb": "cancel"}], "fr : 2e clic : print_ctl cancel")
            pg.click("#tog"); time.sleep(0.1)
            check(not vis(pg, "#side") and pg.inner_text("#tog") == "Commandes", "fr : « Masquer les commandes »")
            pg.click("#tog")
            # hors impression, capot dans un mode : curseurs bloqués avec la raison
            d2 = copy.deepcopy(data); d2["prog"] = {"state": "standby"}; d2["pc"]["state"] = "standby"; send(pg, d2); time.sleep(0.2)
            check(pg.is_disabled('[data-v="exhaust"]') and "arrête-le d’abord" in pg.inner_text("#encHint") and pg.inner_text("#progBox") == "" and not pg.is_disabled("#light"),
                  "fr : hors impression, mode du capot : curseurs bloqués, raison ; pas de barre ; lumière libre")
            d3 = copy.deepcopy(data); d3["pc"]["enclosure"]["attached"] = False; send(pg, d3); time.sleep(0.2)
            check(not vis(pg, "#enc") and vis(pg, "#live2"), "fr : sans capot branché : pas de bloc Capot, réglages en direct présents")
            check(pg.evaluate("getComputedStyle(document.getElementById('enc')).display") == "none", "fr : sans capot branché : bloc Capot vraiment caché (0.68.0)")
            d4 = {"command": "data", "host": HOST, "origin": "http://" + HOST, "prog": PROG, "pc": None, "nopc": True}; send(pg, d4); time.sleep(0.2)
            check(vis(pg, "#nopc") and not vis(pg, "#live2") and not vis(pg, "#enc") and not vis(pg, "#light") and vis(pg, "#progBox"),
                  "fr : multiACE sans /print-control : phrase, seulement caméra et avancement")
            send(pg, data); time.sleep(0.2)
            pg.evaluate("window.__p.length=0"); pg.keyboard.press("Escape"); time.sleep(0.1)
            check({"command": "close"} in posts(pg), "fr : Échap -> close")
            pg.set_viewport_size({"width": 700, "height": 900}); time.sleep(0.3)
            check(vis(pg, "#side") and vis(pg, "#enc") and pg.evaluate("document.getElementById('side').getBoundingClientRect().top") > pg.evaluate("document.getElementById('stage').getBoundingClientRect().bottom") - 1,
                  "fr : fenêtre étroite : les commandes passent sous la caméra")
            pg.screenshot(path="/home/claude/prive/test/shots/bigcam_fr_etroit.png", full_page=True)
        else:
            french = [w for w in ("Capot", "Extraction", "Réglages en direct", "Vitesse", "Débit", "Masquer les commandes", "Impression en cours", "reste environ", "couche ", "Buse", "Plateau", "Chambre", "Arrêter", "Lumière", "décalage total", "buse plus", "0,05") if w in txt]
            check(not french and "Top cover" in txt and "Live settings" in txt and "Exhaust" in txt, "en : aucun texte français (%s)" % french)
            pg.screenshot(path="/home/claude/prive/test/shots/bigcam_en.png")
        pg.close()
    br.close()
print("\nÉCHECS : %d" % fails)
