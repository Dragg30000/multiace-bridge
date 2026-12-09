"""0.58.1 : « Plateau vide ? » (plateau_vide.py), en simulation (fausse U1 : multiACE + Moonraker). Aucune vraie U1.
Vérifie : la calibration n'envoie rien de plus qu'avant (pas de contrôle de la caméra de la U1, pas de G28 X Y, pas de
prise de tête : retirés après la 0.58.0, « trop risqué ») ; « (homing automatique fait avant) » traduit ; le panneau
dans Chrome : « Plateau vide ? », photo de la caméra rafraîchie, consigne, 20 s pour confirmer, boutons fixes qui
reprennent leur nom, bouton armé lisible sous la souris, caméra indisponible."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import sys, types, tempfile, importlib.util, json, http.server, threading, time, os, re
S = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object), slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object), base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S)))
sp = importlib.util.spec_from_file_location("mb", os.environ.get("MB_FILE", "/home/claude/prive/multiace_bridge_any.py")); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
FAILS = []


def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


SRC = open(sp.origin, encoding="utf-8").read()
check(not hasattr(mb, "bed_check") and "DEFECT_DETECTION_DETECT_BED" not in SRC and '"G28 X Y"' not in SRC,
      "plus de contrôle de la caméra de la U1 dans le code (retiré après la 0.58.0)")

# ---------------------------------------------------------------- 1. fausse U1 : la calibration comme avant
ST = {}


def reset(**kw):
    ST.clear(); ST.update({"homed": "", "ps": "ready", "macros": []}); ST.update(kw)


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _j(self, code, obj):
        b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        if self.path.startswith("/multiace/api/state"):
            self._j(200, {"printer_state": ST["ps"], "toolheads": [{"filament_detected": False}] * 4, "aces": []})
        elif self.path.startswith("/printer/objects/query"):
            self._j(200, {"result": {"status": {"toolhead": {"homed_axes": ST["homed"]},
                                                "defect_detection": {"main_enable": True, "clean_bed": {"enable": True, "sensitivity": "low"}}}}})
        else:
            self._j(404, {})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(n)
        if self.path.startswith("/printer/gcode/script"):
            raise SystemExit("port 7125 / gcode script must not be used")
        if self.path != "/multiace/api/macro":
            self._j(404, {}); return
        m = json.loads(body); ST["macros"].append(m["name"])
        if m["name"] == "G28":
            ST["homed"] = "xyz"; self._j(200, {"result": "ok"}); return
        if "z" not in ST["homed"]:
            self._j(400, {"detail": json.dumps({"error": {"code": 400, "message": "Must home Z axis first: 1 2 3", "traceback": "Traceback..."}})}); return
        self._j(200, {"ok": True})


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 7132), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
mb.effective_host = lambda: "127.0.0.1:7132"


class W:
    posts = []
    def post(self, d): self.posts.append(json.loads(json.dumps(d)))


pc = mb.AcePanelController(); win = W(); pc._post = win.post


def auto_home(on):
    st = mb.load_settings(); st["auto_home"] = on; mb.save_settings(st)


def last():
    return [x for x in win.posts if x.get("command") == "done"][-1]


def settle():
    time.sleep(0.2); end = time.time() + 10
    while (pc._qrun or pc._action) and time.time() < end:
        time.sleep(0.05)
    time.sleep(0.2)


def calib():
    pc.on_message({"command": "calib_bed", "temp": 55}); settle()


CAL = "AUTO_BED_MESH_CALIBRATE"
reset(homed="xyz")
calib()
check(ST["macros"] == [CAL] and last()["ok"] and last()["text"] == "Terminé : Calibration du plateau (55 °C)",
      "U1 référencée : la calibration seule, comme avant : %r" % ST["macros"])
reset(); auto_home(True)
calib()
check(ST["macros"] == ["G28", CAL] and last()["text"] == "Terminé : Calibration du plateau (55 °C) (homing automatique fait avant)",
      "homing automatique coché : G28 puis la calibration, comme avant : %r" % ST["macros"])
DONE_HOME = last()["text"]
reset(); auto_home(False)
calib()
check(ST["macros"] == [] and last().get("fix") == "home", "homing automatique décoché : homing proposé, rien d'envoyé, comme avant")
pc.on_message({"command": "home", "retry": True}); settle()
check(ST["macros"] == ["G28", CAL] and last()["ok"], "« Faire le homing puis reprendre » : G28 puis la calibration : %r" % ST["macros"])

# ---------------------------------------------------------------- 2. textes
EXP = {"en": "Done: Bed calibration (55 °C) (auto homing done first)",
       "de": "Fertig: Bettkalibrierung (55 °C) (automatisches Homing vorher ausgeführt)",
       "zh": None}
for lang, want in EXP.items():
    mb._LANG["v"] = lang
    got = mb.tr(DONE_HOME)
    check((want is None or got == want) and not re.search(r"homing automatique|fait avant|Terminé", got), "%s : %s" % (lang, got))
mb._LANG["v"] = "fr"

# ---------------------------------------------------------------- 3. le panneau
from playwright.sync_api import sync_playwright
from PIL import Image
import io
_b = io.BytesIO(); Image.new("RGB", (64, 36), (70, 74, 80)).save(_b, "JPEG", quality=70); JPG = _b.getvalue()
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
FIX["printer_state"] = "ready"
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
WORDS = {"fr": ("Lancer", "Plateau vide ?", "Confirmer ?", "Descendre", "Regarde la photo : rien ne doit rester sur le plateau"),
         "en": ("Start", "Bed clear?", "Confirm?", "Lower", "Look at the photo: nothing must be left on the bed"),
         "de": (None, "Druckbett leer?", "Bestätigen?", "Absenken", "Sieh dir das Foto an: Auf dem Druckbett darf nichts liegen bleiben"),
         "zh": (None, "热床已清空？", None, "降低", "请看照片：热床上不能留有任何物品")}
SNAP = re.compile(r"http://127\.0\.0\.1:7132/webcam/snapshot\.jpg.*")
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/plateau_vide_%s.html" % lang, "w").write(mb.i18n_page(h))
        for width in (340, 280):
            pg = br.new_page(viewport={"width": width, "height": 1000}); errs = []; shots = []
            pg.on("pageerror", lambda e: errs.append(str(e)))

            def snap(route):
                shots.append(route.request.url); route.fulfill(status=200, content_type="image/jpeg", body=JPG)
            pg.route(SNAP, snap)
            pg.clock.install()
            pg.goto("file:///home/claude/testdata/plateau_vide_%s.html" % lang); pg.clock.run_for(150)
            send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
            send({"command": "prefs", "host": "127.0.0.1:7132", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
            send({"command": "state", "state": FIX, "host": "127.0.0.1:7132"}); pg.clock.run_for(200)
            lancer, ask, conf, lower, consigne = WORDS[lang]
            cal = "button[data-act=calbed]"
            name0 = pg.inner_text(cal)
            check(lancer is None or name0 == lancer, "%s %d px : bouton « %s »" % (lang, width, name0))
            check(pg.evaluate("document.getElementById('bedAsk').hidden"), "%s %d px : photo cachée au départ" % (lang, width))
            pg.evaluate("window.__p.length=0"); pg.click(cal); pg.wait_for_timeout(30); pg.clock.run_for(100)
            box = pg.evaluate("""()=>{var b=document.getElementById('bedAsk'),i=document.getElementById('bedImg'),r=document.getElementById('bedRow');
              return {hidden:b.hidden, prev:b.previousElementSibling===r, next:b.nextElementSibling&&b.nextElementSibling.id,
                img:!!i, src:i?i.getAttribute('src')||'':'', alt:i?i.alt:'', text:b.querySelector('p').textContent,
                over:b.scrollWidth>b.clientWidth+1, h:b.getBoundingClientRect().height}}""")
            check(pg.inner_text(cal) == ask, "%s %d px : premier clic : « %s »" % (lang, width, pg.inner_text(cal)))
            bg = pg.evaluate("()=>{var b=document.querySelector('button[data-act=calbed]');return [b.matches(':hover'),getComputedStyle(b).backgroundColor]}")
            check(bg == [True, "rgb(240, 167, 60)"], "%s %d px : armé sous la souris : fond ambre, lisible (%s)" % (lang, width, bg))
            check(not box["hidden"] and box["prev"] and box["next"] == "bedDown", "%s %d px : photo et consigne sous la calibration" % (lang, width))
            check(box["text"].startswith(consigne) and (lang == "fr" or not re.search(r"plateau|buse|Regarde|rester", box["text"])),
                  "%s %d px : consigne : %s" % (lang, width, box["text"]))
            check(box["img"] and box["src"].startswith("http://127.0.0.1:7132/webcam/snapshot.jpg?t=") and shots, "%s %d px : photo de la caméra de la U1 (%d demandée(s))" % (lang, width, len(shots)))
            check(lang == "fr" or "caméra" not in box["alt"], "%s : texte de l'image traduit : %s" % (lang, box["alt"]))
            check(not box["over"], "%s %d px : ne déborde pas (%.0f px de haut)" % (lang, width, box["h"]))
            check(pg.evaluate("window.__p.filter(m=>m.command==='calib_bed')") == [], "%s %d px : le premier clic ne lance rien" % (lang, width))
            n0 = len(shots); pg.clock.run_for(3200); pg.wait_for_timeout(50)
            check(len(shots) > n0, "%s %d px : photo rafraîchie (%d → %d)" % (lang, width, n0, len(shots)))
            if width == 340:
                top = pg.evaluate("()=>document.getElementById('bedRow').getBoundingClientRect().top+scrollY")
                pg.evaluate("y=>window.scrollTo(0,y)", max(0, top - 90)); pg.clock.run_for(60)
                t2 = pg.evaluate("()=>document.getElementById('bedRow').getBoundingClientRect().top")
                pg.screenshot(path="/home/claude/prive/test/shots/v0581_plateau_vide_%s.png" % lang, clip={"x": 0, "y": max(0, t2 - 60), "width": width, "height": 400})
            # le deuxième clic lance, la photo se cache, le bouton reprend son nom
            pg.click(cal); pg.wait_for_timeout(30); pg.clock.run_for(100)
            check(pg.evaluate("window.__p.filter(m=>m.command==='calib_bed')") == [{"command": "calib_bed", "temp": 55}], "%s %d px : deuxième clic : calibration (la même commande qu'avant)" % (lang, width))
            check(pg.evaluate("document.getElementById('bedAsk').hidden") and pg.inner_text(cal) == name0, "%s %d px : photo cachée, « %s » revenu" % (lang, width, pg.inner_text(cal)))
            n1 = len(shots); pg.clock.run_for(4000)
            check(len(shots) == n1, "%s %d px : plus de photo demandée une fois caché" % (lang, width))
            # délai : 20 s pour la calibration (photo à regarder), puis le bouton reprend son nom
            pg.evaluate("window.__p.length=0"); pg.click(cal); pg.wait_for_timeout(30); pg.clock.run_for(15000)
            check(pg.inner_text(cal) == ask and not pg.evaluate("document.getElementById('bedAsk').hidden"), "%s %d px : encore armé après 15 s" % (lang, width))
            pg.clock.run_for(6000); pg.wait_for_timeout(30)
            check(pg.inner_text(cal) == name0 and pg.evaluate("document.getElementById('bedAsk').hidden")
                  and not pg.evaluate("document.querySelector('button[data-act=calbed]').classList.contains('arm')"),
                  "%s %d px : après 20 s : désarmé, « %s », photo cachée" % (lang, width, pg.inner_text(cal)))
            pg.click(cal); pg.wait_for_timeout(30); pg.clock.run_for(100)
            check(pg.evaluate("window.__p.filter(m=>m.command==='calib_bed')") == [] and pg.inner_text(cal) == ask, "%s %d px : après le délai, un clic arme de nouveau" % (lang, width))
            # armer un autre bouton : la photo se cache ; « Descendre le plateau » garde « Confirmer ? » et 6 s
            bd = "#bedDown button"; pg.click(bd); pg.wait_for_timeout(30); pg.clock.run_for(100)
            check(pg.evaluate("document.getElementById('bedAsk').hidden") and pg.inner_text(cal) == name0, "%s %d px : un autre bouton armé : photo cachée, calibration désarmée" % (lang, width))
            check(conf is None or pg.inner_text(bd) == conf, "%s %d px : « Descendre » demande « %s »" % (lang, width, pg.inner_text(bd)))
            send({"command": "state", "state": FIX, "host": "127.0.0.1:7132"}); pg.clock.run_for(100)       # rendu pendant l'armement
            pg.clock.run_for(6500); pg.wait_for_timeout(30)
            check(pg.inner_text(bd) == lower and not pg.evaluate("document.querySelector('#bedDown button').classList.contains('arm')"),
                  "%s %d px : « Descendre » reprend son nom après 6 s, même rendu entre-temps (%s)" % (lang, width, pg.inner_text(bd)))
            # caméra indisponible : message à la place de la photo
            pg.unroute(SNAP); pg.route(SNAP, lambda r: r.fulfill(status=503, body="no"))
            pg.click(cal); pg.wait_for_timeout(80); pg.clock.run_for(200); pg.wait_for_timeout(80)
            err_txt = pg.evaluate("()=>{var e=document.querySelector('#bedAsk .err');return e?e.textContent:''}")
            check(err_txt != "" and not pg.evaluate("!!document.getElementById('bedImg')"), "%s %d px : caméra indisponible : %s" % (lang, width, err_txt))
            check(not errs, "%s %d px : aucune erreur JS %s" % (lang, width, errs[:1]))
            pg.close()
    br.close()
mb._LANG["v"] = "fr"
print("PLATEAU_VIDE", "FAIL" if FAILS else "OK", len(FAILS))
sys.exit(1 if FAILS else 0)
