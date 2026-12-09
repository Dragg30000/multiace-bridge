"""0.55.0 : « Descendre le plateau » (plateau.py), en simulation (fausse U1 : multiACE + Moonraker). Aucune vraie U1.
Vérifie : la hauteur visée (jamais vers le haut, jamais sous la course - 5 mm), le G-code envoyé (G90, G1 Z absolu
avec le décalage du G-code, F600, M400), « déjà tout en bas », jamais de homing automatique (même option cochée),
le homing proposé puis la reprise, le refus pendant une impression, Moonraker muet, une distance inconnue,
« Must home » renvoyé par la U1, les textes en anglais / allemand / chinois, la rangée du panneau et ses clics."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import sys, types, tempfile, importlib.util, json, http.server, threading, time, os, re
S = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object), slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object), base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S)))
sp = importlib.util.spec_from_file_location("mb", "/home/claude/prive/multiace_bridge_any.py"); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
FAILS = []


def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


# ---------------------------------------------------------------- 1. hauteur visée
P = lambda z, zmax=270.0: {"homed": "xyz", "z": z, "zmax": zmax, "off": 0.0}
check(mb.bed_down_target(P(20), 10) == 30 and mb.bed_down_target(P(20), 50) == 70, "10 mm et 50 mm sous la position")
check(mb.bed_down_target(P(20), "bottom") == 265, "tout en bas : course maximale - 5 mm")
check(mb.bed_down_target(P(240), 50) == 265, "50 mm demandés à 30 mm du bas : bornée")
check(mb.bed_down_target(P(264.8), "bottom") is None and mb.bed_down_target(P(264.6), 10) is None, "moins de 0,5 mm à faire : déjà en bas")
check(mb.bed_down_target(P(268), 10) is None and mb.bed_down_target(P(268), "bottom") is None, "plus bas que la borne : jamais vers le haut")
check(mb.action_label("MB_BED_DOWN", {"MM": 10}) == "Descente du plateau (10 mm)"
      and mb.action_label("MB_BED_DOWN", {"MM": "bottom"}) == "Descente du plateau (tout en bas)", "nom dans la file")

# ---------------------------------------------------------------- 2. fausse U1
ST = {"homed": "xyz", "z": 12.5, "zmax": 270.0, "off": 0.1, "ps": "ready", "g28": 0, "macros": [], "query": True, "fail": None, "queries": []}


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _j(self, code, obj):
        b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        if self.path.startswith("/multiace/api/state"):
            self._j(200, {"printer_state": ST["ps"], "toolheads": [{"filament_detected": False}] * 4, "aces": []})
        elif self.path.startswith("/printer/objects/query"):
            ST["queries"].append(self.path)
            if not ST["query"]:
                self._j(503, {"error": "klippy not ready"}); return
            z = ST["z"]
            self._j(200, {"result": {"status": {
                "toolhead": {"homed_axes": ST["homed"], "position": [135.0, 135.0, z, 0.0], "axis_maximum": [270.0, 270.0, ST["zmax"], 0.0]},
                "gcode_move": {"position": [135.0, 135.0, z, 0.0], "gcode_position": [135.0, 135.0, z - ST["off"], 0.0]}}}})
        else:
            self._j(404, {})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(n)
        if self.path.startswith("/printer/gcode/script"):
            raise SystemExit("port 7125 / gcode script must not be used")
        if self.path != "/multiace/api/macro":
            self._j(404, {}); return
        m = json.loads(body)
        if m["name"] == "G28":
            ST["g28"] += 1; ST["homed"] = "xyz"; self._j(200, {"result": "ok"}); return
        ST["macros"].append(m)
        if ST["fail"] or not ST["homed"]:
            self._j(400, {"detail": json.dumps({"error": {"code": 400, "message": ST["fail"] or "Must home Z axis first: 1 2 3", "traceback": "Traceback..."}})}); return
        g = re.search(r"G1 Z([\d.]+)", m["name"])
        if g:
            ST["z"] = float(g.group(1)) + ST["off"]
        self._j(200, {"ok": True})


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 7131), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
mb.effective_host = lambda: "127.0.0.1:7131"


class W:
    posts = []
    def post(self, d): self.posts.append(json.loads(json.dumps(d)))


pc = mb.AcePanelController(); win = W(); pc._post = win.post
st = mb.load_settings(); st["auto_home"] = True; mb.save_settings(st)          # l'option ne doit pas compter ici


def last():
    return [x for x in win.posts if x.get("command") == "done"][-1]


def settle():
    time.sleep(0.2); end = time.time() + 8
    while (pc._qrun or pc._action) and time.time() < end:
        time.sleep(0.05)
    time.sleep(0.2)


def scripts():
    return [m["name"] for m in ST["macros"]]


pc.on_message({"command": "bed_down", "mm": "50"}); settle()
check(scripts() == ["G90\nG1 Z62.40 F600\nM400"] and ST["macros"][0]["args"] == {}, "50 mm : G90, G1 Z absolu (décalage du G-code retiré), F600, M400 : %r" % scripts())
check(last()["ok"] and last()["text"] == "Terminé : Descente du plateau (50 mm)", "50 mm : « Terminé » : %r" % last()["text"])
check(any("gcode_move=position,gcode_position" in q and "axis_maximum" in q for q in ST["queries"]), "position, course et décalage lus sur Moonraker")
pc.on_message({"command": "bed_down", "mm": "bottom"}); settle()
check(scripts()[-1] == "G90\nG1 Z264.90 F600\nM400" and last()["text"] == "Terminé : Descente du plateau (tout en bas)", "tout en bas : 265 mm (course 270 - 5) : %r" % scripts()[-1])
n = len(ST["macros"])
pc.on_message({"command": "bed_down", "mm": "10"}); settle()
check(len(ST["macros"]) == n and last()["ok"] and last()["text"] == "Le plateau est déjà tout en bas.", "déjà en bas : rien d'envoyé : %r" % last()["text"])
ST["z"] = 240.0
pc.on_message({"command": "bed_down", "mm": "50"}); settle()
check(scripts()[-1] == "G90\nG1 Z264.90 F600\nM400" and last()["text"] == "Terminé : plateau descendu de 25 mm, il est tout en bas.",
      "50 mm à 25 mm du bas : bornée, et dit : %r" % last()["text"])
# Z non référencé : pas de homing tout seul, même avec l'option ; homing proposé
ST["homed"] = ""; ST["z"] = 30.0; n = len(ST["macros"])
pc.on_message({"command": "bed_down", "mm": "bottom"}); settle()
check(ST["g28"] == 0 and len(ST["macros"]) == n, "Z non référencé : ni homing ni mouvement (option « Homing automatique » cochée)")
check(not last()["ok"] and last().get("fix") == "home" and "ne connaît pas la hauteur du plateau" in last()["text"]
      and "remonter le plateau jusqu'au capteur" in last()["text"], "message : homing proposé, avec la mise en garde : %r" % last()["text"][:120])
pc.on_message({"command": "home", "retry": True}); settle()
check(ST["g28"] == 1 and scripts()[-1] == "G90\nG1 Z264.90 F600\nM400" and last()["ok"], "« Faire le homing puis reprendre » : homing, puis le plateau descend")
# pendant une impression : refusé, rien n'est envoyé
ST["ps"] = "printing"; ST["z"] = 30.0; n = len(ST["macros"])
pc.on_message({"command": "bed_down", "mm": "10"}); settle()
check(len(ST["macros"]) == n and not last()["ok"] and "en impression" in last()["text"], "en impression : refusé : %r" % last()["text"][:90])
pc.on_message({"command": "queue_clear"}); settle()
ST["ps"] = "paused"
pc.on_message({"command": "bed_down", "mm": "10"}); settle()
check(len(ST["macros"]) == n and not last()["ok"] and "en pause" in last()["text"], "en pause : refusé")
pc.on_message({"command": "queue_clear"}); settle(); ST["ps"] = "ready"
# Moonraker muet
ST["query"] = False
pc.on_message({"command": "bed_down", "mm": "10"}); settle()
check(len(ST["macros"]) == n and not last()["ok"] and "n'a pas donné la hauteur du plateau" in last()["text"] and "Rien n'a bougé" in last()["text"], "Moonraker muet : rien ne bouge")
pc.on_message({"command": "queue_clear"}); settle(); ST["query"] = True
# distance inconnue : rien en file
k = len(win.posts)
for bad in ("7", "", None, "100", "-10", "bottomx", 10.5):
    pc.on_message({"command": "bed_down", "mm": bad})
pc.on_message({"command": "bed_down"})
settle()
check(not pc._queue and len(ST["macros"]) == n and len(win.posts) == k, "distance inconnue, vide ou absente : rien en file, rien d'envoyé")
# la U1 répond « Must home » : homing proposé
ST["z"] = 30.0; ST["fail"] = "Must home Z axis first: 1 2 3"
pc.on_message({"command": "bed_down", "mm": "10"}); settle()
check(not last()["ok"] and last().get("fix") == "home" and "Traceback" not in last()["text"] and ST["g28"] == 1, "« Must home » de la U1 : homing proposé, pas fait : %r" % last()["text"][:100])
pc.on_message({"command": "queue_clear"}); settle(); ST["fail"] = None
# autre erreur
ST["fail"] = "Move out of range: 135.000 135.000 300.000 [0.000]"
pc.on_message({"command": "bed_down", "mm": "10"}); settle()
check(not last()["ok"] and last().get("fix") is None and last()["text"].startswith("Echec de Descente du plateau (10 mm)"), "autre erreur : « Echec de » : %r" % last()["text"][:100])
pc.on_message({"command": "queue_clear"}); settle(); ST["fail"] = None

# ---------------------------------------------------------------- 3. textes
EXP = {
    "en": [("Terminé : Descente du plateau (50 mm)", "Done: Lowering the bed (50 mm)"),
           ("Terminé : Descente du plateau (tout en bas)", "Done: Lowering the bed (to the bottom)"),
           ("Terminé : plateau descendu de 25 mm, il est tout en bas.", "Done: bed lowered by 25 mm, it is now at the bottom."),
           ("Le plateau est déjà tout en bas.", "The bed is already at the bottom.")],
    "de": [("Terminé : Descente du plateau (50 mm)", "Fertig: Druckbett absenken (50 mm)"),
           ("Terminé : plateau descendu de 25 mm, il est tout en bas.", "Fertig: Druckbett um 25 mm abgesenkt, es ist jetzt ganz unten."),
           ("Le plateau est déjà tout en bas.", "Das Druckbett ist schon ganz unten.")],
    "zh": [("Terminé : Descente du plateau (50 mm)", "完成：降低热床（50 mm）"),
           ("Terminé : plateau descendu de 25 mm, il est tout en bas.", "完成：热床已下降 25 mm，已到最低位置。"),
           ("Le plateau est déjà tout en bas.", "热床已经在最低位置。")],
}
NOTHOME = [x for x in win.posts if x.get("command") == "done" and x.get("fix") == "home" and "hauteur du plateau" in x["text"]][0]["text"]
for lang, pairs in EXP.items():
    mb._LANG["v"] = lang
    for fr, want in pairs:
        got = mb.tr(fr)
        check(got == want, "%s : %r -> %r" % (lang, fr, got))
    got = mb.tr(NOTHOME)
    check(not re.search(r"plateau|homing puis|enlève|Descente", got), "%s : message « pas de homing » traduit : %s" % (lang, got[:110]))
mb._LANG["v"] = "fr"

# ---------------------------------------------------------------- 4. le panneau
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
FIX["printer_state"] = "ready"
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
WORDS = {"fr": ("Descendre le plateau", "Descendre", ["de 10 mm", "de 50 mm", "tout en bas"]),
         "en": ("Lower the bed", "Lower", ["by 10 mm", "by 50 mm", "to the bottom"]),
         "de": ("Druckbett absenken", "Absenken", ["um 10 mm", "um 50 mm", "bis unten"]),
         "zh": ("降低热床", "降低", ["10 mm", "50 mm", "降到最低"])}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/plateau_%s.html" % lang, "w").write(mb.i18n_page(h))
        for width in (340, 300, 280):
            pg = br.new_page(viewport={"width": width, "height": 1000}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto("file:///home/claude/testdata/plateau_%s.html" % lang); pg.wait_for_timeout(150)
            send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
            send({"command": "prefs", "host": "127.0.0.1:7131", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
            send({"command": "state", "state": FIX, "host": "127.0.0.1:7131"}); pg.wait_for_timeout(200)
            lab, btn, opts = WORDS[lang]
            row = pg.evaluate("""()=>{var r=document.getElementById('bedDown'),p=document.getElementById('bedRow');
              return {after:p&&(p.nextElementSibling===r||(!!p.nextElementSibling&&p.nextElementSibling.id==='bedAsk'&&p.nextElementSibling.hidden&&p.nextElementSibling.nextElementSibling===r)), span:r.querySelector('span').textContent, btn:r.querySelector('button').textContent,
                opts:[].map.call(r.querySelectorAll('option'),o=>o.textContent), val:r.querySelector('select').value,
                over:r.scrollWidth>r.clientWidth+1, h:r.getBoundingClientRect().height, bh:p.getBoundingClientRect().height,
                vis:getComputedStyle(r).display!=='none'}}""")
            check(row["after"] and row["vis"], "%s %d px : rangée sous « Calibration du plateau » (0.58.0 : la photo « Plateau vide ? », cachée, peut être entre les deux)" % (lang, width))
            check(row["span"] == lab and row["btn"] == btn and row["opts"] == opts and row["val"] == "bottom",
                  "%s %d px : textes %s / %s / %s, « tout en bas » par défaut" % (lang, width, row["span"], row["btn"], row["opts"]))
            check(not row["over"] and row["h"] <= row["bh"] + 2, "%s %d px : tient sur une ligne, sans déborder (%.0f px, calibration %.0f px)" % (lang, width, row["h"], row["bh"]))
            if width == 340:
                pg.evaluate("window.__p.length=0"); pg.click("#bedDown button"); pg.wait_for_timeout(60)
                armed = pg.inner_text("#bedDown button")
                check(pg.evaluate("window.__p.filter(m=>m.command==='bed_down')") == [] and armed != btn, "%s : un premier clic arme (%s)" % (lang, armed))
                pg.click("#bedDown button"); pg.wait_for_timeout(60)
                check(pg.evaluate("window.__p.filter(m=>m.command==='bed_down')") == [{"command": "bed_down", "mm": "bottom"}], "%s : deuxième clic : tout en bas" % lang)
                pg.select_option("#bd", "10"); pg.evaluate("window.__p.length=0")
                pg.click("#bedDown button"); pg.wait_for_timeout(60); pg.click("#bedDown button"); pg.wait_for_timeout(60)
                check(pg.evaluate("window.__p.filter(m=>m.command==='bed_down')") == [{"command": "bed_down", "mm": "10"}], "%s : « de 10 mm » envoyé" % lang)
                msg = pg.evaluate("()=>{var m=document.getElementById('msg');return m?m.innerText:''}")
                check(lang != "fr" or "Ajouté à la file" in msg, "%s : « Ajouté à la file d’attente » : %r" % (lang, msg[:60]))
                pg.select_option("#bd", "bottom")
                box = pg.evaluate("()=>{var a=document.getElementById('sheet').getBoundingClientRect(),b=document.getElementById('bedDown').getBoundingClientRect(),f=document.getElementById('foot').getBoundingClientRect();return [0,Math.max(0,b.top-150),innerWidth,f.bottom+8]}")
                pg.evaluate("y=>window.scrollTo(0,y)", box[1]); pg.wait_for_timeout(80)
                top = pg.evaluate("()=>document.getElementById('bedRow').getBoundingClientRect().top")
                pg.screenshot(path="/home/claude/prive/test/shots/v0550_plateau_%s.png" % lang, clip={"x": 0, "y": max(0, top - 70), "width": width, "height": 260})
            check(not errs, "%s %d px : aucune erreur JS %s" % (lang, width, errs[:1]))
            pg.close()
    br.close()
mb._LANG["v"] = "fr"
print("PLATEAU", "FAIL" if FAILS else "OK", len(FAILS))
sys.exit(1 if FAILS else 0)
