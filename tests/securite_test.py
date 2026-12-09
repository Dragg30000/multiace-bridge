"""0.65.0 (securite.py) : arrêt d'urgence + redémarrage du firmware, erreurs de la U1, suppression d'un G-code.
1. Python avec un faux Moonraker (HTTP) : les bonnes routes, refus (chemins, impression en cours), erreurs « !! » lues.
2. Panneau (Chrome) : arrêt d'urgence en deux clics, encadré « Redémarrer le firmware », écran « Erreurs de la U1 »,
   mode simple, anglais sans français. 3. Fenêtre « Tout voir » : « Supprimer » en deux clics."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, json, os, re, sys, tempfile, time, types, threading, http.server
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
# ---------------------------------------------------------------- 1. Python, faux Moonraker
calls = []; STORE = [{"message": "// ok", "time": 1796300000, "type": "response"}, {"message": "!! Heater extruder not heating at expected rate", "time": 1796300100.5, "type": "response"},
                     {"message": "G28", "time": 1796300200, "type": "command"}, {"message": "!! Move out of range: 300 10 5", "time": 1796300300, "type": "response"}]
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _go(self, method):
        calls.append((method, self.path)); body = {"result": "ok"}; code = 200
        if self.path.startswith("/printer/info"): body = {"result": {"state": "shutdown", "state_message": "Emergency stop\nFirmware restart needed"}}
        elif self.path.startswith("/server/gcode_store"): body = {"result": {"gcode_store": STORE}}
        elif method == "DELETE" and "absent" in self.path: code = 404; body = {"error": {"code": 404, "message": "File 'absent.gcode' not found"}}
        raw = json.dumps(body).encode(); self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_GET(self): self._go("GET")
    def do_DELETE(self): self._go("DELETE")
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); self.rfile.read(n) if n else None; self._go("POST")
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
HOST = "127.0.0.1:%d" % srv.server_address[1]
mb.effective_host = lambda: HOST
ps = {"v": "standby"}
class FakeU1:
    def __init__(self, host): pass
    def state(self, timeout=None): return {"printer_state": ps["v"]}
mb.MultiAce = FakeU1
kicks = []; mb._HISTWIN.kick = lambda force=False: kicks.append(force)
pc = mb.AcePanelController(); posts = []; pc._post = posts.append
def run(m, wait=0.5):
    calls.clear(); posts.clear(); kicks.clear(); pc.on_message(m); time.sleep(wait); return list(posts)
p = run({"command": "estop"})
check(calls == [("POST", "/printer/emergency_stop")] and p and p[-1].get("ok") and p[-1].get("estop") is True, "arrêt d'urgence : POST /printer/emergency_stop, réponse marquée « estop » %s" % calls)
p = run({"command": "fw_restart"})
check(calls == [("POST", "/printer/firmware_restart")] and p and p[-1].get("ok"), "redémarrage du firmware : POST /printer/firmware_restart")
p = run({"command": "errors"})
e = [x for x in p if x.get("command") == "errors"]
check(e and [i["msg"] for i in e[0]["items"]] == ["Move out of range: 300 10 5", "Heater extruder not heating at expected rate"] and e[0]["klippy"]["state"] == "shutdown" and "Firmware restart" in e[0]["klippy"]["message"],
      "erreurs : seules les lignes « !! », la plus récente d'abord, et l'état de Klipper %s" % (e and e[0]["items"]))
p = run({"command": "gdel", "file": "dossier/Mon cube.gcode"})
check(calls == [("DELETE", "/server/files/gcodes/dossier/Mon%20cube.gcode")] and p[-1].get("ok") and "Mon cube.gcode" in p[-1]["text"] and kicks == [True], "suppression : DELETE du bon fichier, liste rafraîchie %s" % calls)
ps["v"] = "printing"; p = run({"command": "gdel", "file": "a.gcode"})
check(not calls and p and p[-1].get("ok") is False and "imprime" in p[-1]["text"], "suppression refusée pendant une impression")
ps["v"] = "standby"; p = run({"command": "gdel", "file": "absent.gcode"})
check(p and p[-1].get("ok") is False and "not found" in p[-1]["text"] and not kicks, "fichier absent : l'erreur de la U1 est affichée")
for bad in ("../secret.gcode", "/etc/passwd", "a.txt", "multiace_queue/x.gcode", ".cache/x.gcode", "a\\b.gcode", "", None, 5):
    p = run({"command": "gdel", "file": bad}, 0.15)
    check(not calls, "suppression : chemin refusé sans rien envoyer : %r" % (bad,))
mb.effective_host = lambda: ""; p = run({"command": "estop"}, 0.2)
check(not calls and p and p[-1].get("ok") is False, "pas de U1 choisie : rien envoyé")
mb.effective_host = lambda: "127.0.0.1:9"; p = run({"command": "estop"}, 1.5)
check(p and p[-1].get("ok") is False and not p[-1].get("estop"), "U1 injoignable : l'arrêt d'urgence dit qu'il a échoué")
mb.effective_host = lambda: HOST
# ---------------------------------------------------------------- 2. panneau
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).display!=='none'}", s)
PREFS = {"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/sec_%s.html" % lang, "w").write(h if lang == "fr" else mb.i18n_page(h))
        hw = mb.i18n_page(mb.HIST_PAGE.replace("__VERSION__", mb.VERSION)).replace("<head>", "<head>" + FAKE, 1) if lang != "fr" else mb.HIST_PAGE.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/sec_hw_%s.html" % lang, "w").write(hw); mb._LANG["v"] = "fr"
        pg = br.new_page(viewport={"width": 360, "height": 1300}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/sec_%s.html" % lang); pg.wait_for_timeout(150)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        sent = lambda k: [m for m in pg.evaluate("window.__p") if m.get("command") == k]
        txt = lambda s: pg.evaluate("s=>{var e=document.querySelector(s);return e?e.innerText:''}", s)
        send(PREFS); send({"command": "state", "state": FIX, "host": "127.0.0.1:1"}); pg.wait_for_timeout(250)
        check(vis(pg, "#es") and (vis(pg, "#erb") or vis(pg, '[data-tile="err"]')) and not vis(pg, "#esbox") and not vis(pg, "#errs"), lang + " : boutons « Arrêt d'urgence » et « Erreurs de la U1 » visibles")
        if lang == "fr":
            pg.click("#es"); pg.wait_for_timeout(100)
            check(not sent("estop") and "Confirmer" in txt("#es"), "fr : premier clic : rien envoyé, demande de confirmation")
            pg.wait_for_timeout(4300)
            check("Confirmer" not in txt("#es"), "fr : sans second clic, le bouton se désarme en 4 s")
            pg.click("#es"); pg.click("#es"); pg.wait_for_timeout(100)
            check(len(sent("estop")) == 1, "fr : second clic : arrêt d'urgence envoyé une fois")
            send({"command": "done", "ok": True, "estop": True, "text": "Arrêt d'urgence envoyé : la U1 est arrêtée, moteurs et chauffe coupés."}); pg.wait_for_timeout(100)
            check(vis(pg, "#esbox") and vis(pg, "#fwr"), "fr : encadré avec « Redémarrer le firmware »")
            pg.screenshot(path="/home/claude/prive/test/shots/arret_urgence.png")
            pg.click("#fwr"); pg.wait_for_timeout(100)
            check(len(sent("fw_restart")) == 1 and not vis(pg, "#esbox"), "fr : redémarrage du firmware demandé")
            pg.click("#erb"); pg.wait_for_timeout(100)
            check(vis(pg, "#errs") and len(sent("errors")) == 1 and "Lecture" in txt("#errl"), "fr : « Erreurs de la U1 » s'ouvre et interroge la U1")
            send({"command": "errors", "items": [{"t": 1796300300, "msg": "Move out of range: <b>300</b>"}, {"t": 1796300100, "msg": "Heater extruder not heating"}], "klippy": {"state": "shutdown", "message": "Emergency stop"}}); pg.wait_for_timeout(100)
            check(pg.evaluate("document.querySelectorAll('#errl .erri').length") == 2 and "Klipper : shutdown" in txt("#errl") and "<b>300</b>" in txt("#errl") and "2026" in txt("#errl"), "fr : erreurs listées avec leur date, texte échappé, état de Klipper")
            pg.screenshot(path="/home/claude/prive/test/shots/erreurs_u1.png")
            send({"command": "errors", "items": [], "klippy": {"state": "ready"}}); pg.wait_for_timeout(100)
            check("Aucune erreur récente" in txt("#errl"), "fr : aucune erreur : message clair")
            pg.click("#errr"); check(len(sent("errors")) == 2, "fr : « Actualiser » relit")
            pg.keyboard.press("Escape"); pg.wait_for_timeout(100)
            check(not vis(pg, "#errs"), "fr : Échap ferme l'écran")
            send(dict(PREFS, ui_light=True)); pg.wait_for_timeout(200)
            check(vis(pg, "#es") and (vis(pg, "#erb") or vis(pg, '[data-tile="err"]')), "fr : arrêt d'urgence et erreurs toujours à portée (0.69.0 : tuile Erreurs)")
        else:
            pg.click("#es"); pg.click("#erb"); send({"command": "errors", "items": [], "klippy": {}}); send({"command": "done", "ok": True, "estop": True, "text": "x"}); pg.wait_for_timeout(150)
            body = txt("#secb") + txt("#errs") + txt("#esbox")
            fr = [w for w in ("Arrêt", "urgence", "Erreurs", "Aucune", "Actualiser", "Redémarrer", "Fermer", "Lues", "Confirmer") if w in body]
            check(not fr and "Emergency stop" in body and "Restart the firmware" in body, "en : pas de français %s" % fr)
        check(not errs, lang + " : panneau sans erreur JS %s" % errs); pg.close()
        # ---- 3. fenêtre « Tout voir »
        pg = br.new_page(viewport={"width": 780, "height": 700}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/sec_hw_%s.html" % lang); pg.wait_for_timeout(150)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        rows = [{"file": "cube.gcode", "name": "cube", "runs": 0, "exists": True, "thumb": False}, {"file": "dossier/vase.gcode", "name": "vase", "runs": 2, "exists": True, "thumb": False},
                {"file": "parti.gcode", "name": "parti", "runs": 1, "exists": False, "thumb": False}]
        send({"command": "hist", "rows": rows, "host": "127.0.0.1:1", "base": 1, "printer": "", "busy": False}); pg.wait_for_timeout(300)
        nb = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('[data-gdel]'),function(b){return b.dataset.gdel})")
        check(nb == ["cube.gcode", "dossier/vase.gcode"], lang + " : « Supprimer » sur les fichiers présents seulement %s" % nb)
        if lang == "fr" and nb:
            b = '[data-gdel="dossier/vase.gcode"]'
            pg.click(b); pg.wait_for_timeout(100)
            check(not [m for m in pg.evaluate("window.__p") if m.get("command") == "gdel"] and "définitivement" in pg.inner_text(b), "fr : premier clic : confirmation demandée")
            pg.screenshot(path="/home/claude/prive/test/shots/supprimer_gcode.png")
            pg.click(b); pg.wait_for_timeout(100)
            check([m for m in pg.evaluate("window.__p") if m.get("command") == "gdel"] == [{"command": "gdel", "file": "dossier/vase.gcode"}], "fr : second clic : suppression demandée")
            send({"command": "hist", "rows": rows, "host": "127.0.0.1:1", "base": 1, "printer": "", "busy": True}); pg.wait_for_timeout(200)
            check(pg.evaluate("()=>Array.prototype.every.call(document.querySelectorAll('[data-gdel]'),function(b){return b.disabled})"), "fr : U1 en impression : « Supprimer » grisé")
        elif nb:
            t0 = pg.inner_text('[data-gdel="cube.gcode"]'); pg.click('[data-gdel="cube.gcode"]'); t1 = pg.inner_text('[data-gdel="cube.gcode"]')
            check(t0 == "Delete" and t1 == "Delete permanently?", "en : bouton en anglais (%r, %r)" % (t0, t1))
        check(not errs, lang + " : fenêtre sans erreur JS %s" % errs); pg.close()
    br.close()
print("ÉCHECS : %d" % fails); sys.exit(1 if fails else 0)
