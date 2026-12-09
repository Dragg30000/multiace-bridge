"""0.68.0 (u1_seule.py) : Bridge sur une U1 sans multiACE.
1. Python avec une fausse U1 sans multiACE (Moonraker seul) : reconnaissance (404, page HTML, rien), Options et
   « Modifier l'adresse » acceptent l'adresse, panneau en vue « U1 sans multiACE » (têtes, avancement, historique de
   Moonraker), Réimprimer par Moonraker (refusé pendant une impression), onglet multiACE, étape d'export laissée à
   OrcaSlicer ; avec multiACE, rien ne change.
2. Panneau (Chrome) : vue « U1 sans multiACE » (têtes, phrase, ACE cachés), retour à la vue normale, anglais."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, json, os, re, sys, tempfile, time, types, threading, http.server, base64, urllib.parse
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

JPG = base64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////wgALCAABAAEBAREA/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPxA=")
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
MO = {"toolhead": {"extruder": "extruder"}, "extruder": {"temperature": 210.0, "target": 210}, "extruder1": {"temperature": 30.0, "target": 0},
      "extruder2": {"temperature": 31.0, "target": 0}, "extruder3": {"temperature": 29.0, "target": 0}, "heater_bed": {"temperature": 60.0, "target": 60},
      "print_stats": {"state": "printing", "filename": "Vase.gcode", "print_duration": 600, "info": {"current_layer": 5, "total_layer": 50}},
      "display_status": {"progress": 0.1}, "virtual_sdcard": {"progress": 0.1}, "webhooks": {"state": "ready"},
      "print_task_config": {"filament_vendor": ["Snapmaker", "NONE", "Elegoo", "NONE"], "filament_type": ["PLA", "NONE", "PETG", "NONE"],
                            "filament_sub_type": ["Matte", "NONE", "Basic", "NONE"], "filament_color_rgba": ["F5A524FF", "FFFFFFFF", "1E50C8FF", "FFFFFFFF"],
                            "filament_exist": [True, False, True, False], "extruders_used": [True, False, False, False]}}
HIST = {"count": 3, "jobs": [
    {"job_id": "0003", "filename": "Vase.gcode", "status": "in_progress", "start_time": time.time() - 600, "print_duration": 600, "metadata": {"thumbnails": [{}]}},
    {"job_id": "0002", "filename": "Clip.gcode", "status": "completed", "start_time": time.time() - 86400, "print_duration": 1800, "metadata": {}},
    {"job_id": "0001", "filename": "Clip.gcode", "status": "cancelled", "start_time": time.time() - 2 * 86400, "print_duration": 60, "metadata": {}}]}
FILES = [{"path": "Vase.gcode", "modified": time.time() - 700, "size": 1000}, {"path": "Clip.gcode", "modified": time.time() - 90000, "size": 500},
         {"path": "Nouveau.gcode", "modified": time.time() - 100, "size": 400}]
W = {"ma": False, "html": False, "down": False}
calls = []
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body, ctype="application/json"):
        raw = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(raw)))
        self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        calls.append(("GET", self.path))
        if W["down"]: return self._send(502, b"<html>bad gateway</html>", "text/html")
        if self.path.startswith("/multiace/"):
            if W["ma"]:
                if self.path.startswith("/multiace/api/version"): return self._send(200, {"web": "1.99", "printer": {"device_name": "Atelier"}})
                if self.path.startswith("/multiace/api/state"): return self._send(200, FIX)
                return self._send(404, {"detail": "Not Found"})
            if W["html"]: return self._send(200, b"<!doctype html><html><body>Fluidd</body></html>", "text/html")
            return self._send(404, b"<html>404 Not Found</html>", "text/html")
        if self.path.startswith("/server/info"): return self._send(200, {"result": {"klippy_state": "ready"}})
        if self.path.startswith("/machine/system_info"): return self._send(200, {"result": {"system_info": {"product_info": {"device_name": "U1 du garage"}}}})
        if self.path.startswith("/server/history/list"): return self._send(200, {"result": HIST})
        if self.path.startswith("/server/files/list"): return self._send(200, {"result": FILES})
        if self.path.startswith("/server/files/metadata"): return self._send(200, {"result": {"estimated_time": 6000}})
        if self.path.startswith("/webcam/snapshot.jpg"): return self._send(200, JPG, "image/jpeg")
        if self.path.startswith("/printer/objects/query"):
            q = self.path.split("?", 1)[1] if "?" in self.path else ""
            out = {}
            for part in q.split("&"):
                name, _, attrs = part.partition("=")
                if name in MO:
                    out[name] = {k: v for k, v in MO[name].items() if not attrs or k in attrs.split(",")}
            return self._send(200, {"result": {"status": out}})
        return self._send(404, {"detail": "Not Found"})
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); self.rfile.read(n)
        calls.append(("POST", self.path))
        if self.path.startswith("/multiace/"):
            return self._send(404, b"<html>404</html>", "text/html") if not W["ma"] else self._send(200, {"ok": True})
        if self.path.startswith("/printer/print/start"): return self._send(200, {"result": "ok"})
        return self._send(404, {"detail": "Not Found"})
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
HOST = "127.0.0.1:%d" % srv.server_address[1]
mb.effective_host = lambda explicit="": HOST

# ---------------------------------------------------------------- 1. Python
v = mb.u1_version(HOST)
check(v == {"noma": True, "printer": {"device_name": "U1 du garage"}} and mb.u1_kind(HOST) == "u1", "U1 sans multiACE (404) reconnue, nom lu sur Moonraker %s" % v)
mb._KIND.clear(); W["html"] = True
check(mb.u1_kind(HOST) == "u1", "U1 sans multiACE (page HTML de Fluidd à la place) reconnue")
W["html"] = False; mb._KIND.clear(); W["ma"] = True
check(mb.u1_kind(HOST) == "multiace" and mb.u1_version(HOST)["web"] == "1.99", "U1 avec multiACE : « multiace », /version de multiACE")
W["ma"] = False; mb._KIND.clear(); W["down"] = True
check(mb.u1_kind(HOST) is None, "U1 qui ne répond pas (502) : None, pas « sans multiACE »")
W["down"] = False; mb._KIND.clear()
# Options : sonde
SW = mb.SetupWindow(); got = []; SW._post = got.append
SW.on_message({"a": "probe", "i": 0, "host": HOST})
check(got and got[-1]["ok"] is True and got[-1]["noma"] is True and got[-1]["name"] == "U1 du garage", "Options : adresse acceptée, « U1 sans multiACE » %s" % got[-1:])
# panneau : adresse, vue sans multiACE
pc = mb.AcePanelController(); posts = []; pc._post = posts.append
pc.on_message({"command": "set_host", "host": HOST}); time.sleep(1.5)
check(any(p.get("command") == "host_result" and p.get("ok") for p in posts), "panneau : « Modifier l'adresse » accepte une U1 sans multiACE")
posts.clear(); pc._refresh(); time.sleep(1.5)
st = [p for p in posts if p.get("command") == "state"]
check(st and st[-1].get("noma") is True and not st[-1].get("error") and len(st[-1]["heads"]) == 4 and st[-1]["heads"][0]["brand"] == "Snapmaker"
      and st[-1]["heads"][0]["src"] == "u1" and st[-1]["printer"] == "U1 du garage" and st[-1]["prog"]["state"] == "printing" and st[-1]["printer_tip"] == "U1 sans multiACE",
      "panneau : vue sans multiACE (têtes lues sur la U1, nom, avancement) %s" % {k: st[-1].get(k) for k in ("noma", "printer", "error")} if st else "rien")
time.sleep(1.2); posts.clear(); pc._refresh(); time.sleep(1.5)
st = [p for p in posts if p.get("command") == "state"]
rows = (st[-1].get("hist") or {}).get("rows") or [] if st else []
names = [r["file"] for r in rows]
check(st and rows and names[0] == "Nouveau.gcode" and "Vase.gcode" in names and "Clip.gcode" in names and next(r for r in rows if r["file"] == "Clip.gcode")["runs"] == 2
      and (st[-1]["hist"]["busy"] is True) and st[-1]["hist"]["err"] is None,
      "panneau : historique de Moonraker (fichiers, impressions, impression en cours) %s" % names)
# réimprimer
posts.clear(); calls.clear()
pc.on_message({"command": "reprint", "file": "Clip.gcode"}); time.sleep(1.0)
d = [p for p in posts if p.get("command") == "done"]
check(d and d[-1]["ok"] is False and "La U1 imprime" in d[-1]["text"] and not [c for c in calls if c[0] == "POST"], "réimprimer pendant une impression : refusé")
MO["print_stats"]["state"] = "complete"
posts.clear(); calls.clear()
pc.on_message({"command": "reprint", "file": "Clip.gcode"}); time.sleep(1.0)
d = [p for p in posts if p.get("command") == "done"]
check(d and d[-1]["ok"] is True and ("POST", "/printer/print/start?filename=Clip.gcode") in calls, "réimprimer : par Moonraker (/printer/print/start) %s" % [c for c in calls if c[0] == "POST"])
posts.clear(); calls.clear()
pc.on_message({"command": "reprint", "file": "Parti.gcode"}); time.sleep(1.0)
d = [p for p in posts if p.get("command") == "done"]
check(d and d[-1]["ok"] is False and "n'est plus sur la U1" in d[-1]["text"] and not [c for c in calls if c[0] == "POST"], "réimprimer un fichier parti : refusé")
# onglet multiACE
class P(mb.MultiAcePage):
    pass
mp = P(); mp_posts = []; mp.post_message = mp_posts.append
mp.on_message({"type": "open", "host": HOST})
check(mp_posts and mp_posts[-1]["type"] == "ask" and ("Ouvre l’onglet « U1 »" if getattr(mb, "_TAB", {"on": True})["on"] else "affiche l’onglet « U1 »") in mp_posts[-1]["error"],
      "onglet multiACE : « pas de multiACE sur cette U1 » %s" % mp_posts[-1:])   # 0.68.1 : onglet en option
# étape d'export
orca_ns = sys.modules["orca"]
orca_ns.ExecutionResult = types.SimpleNamespace(success=lambda *a: ("success",) + a, failure=lambda *a: ("failure",) + a, skipped=lambda *a: ("skipped",) + a)
orca_ns.PluginResult = types.SimpleNamespace(RecoverableError="R", FatalError="F")
orca_ns.slicing.Step = types.SimpleNamespace(psGCodePostProcess="pp")
mb.target_host = lambda ctx: HOST
started = []; real = mb._U1PF.start; mb._U1PF.start = lambda *a, **k: started.append(a)
g = os.path.join(S0, "Export.gcode"); open(g, "w").write("; generated by OrcaSlicer\n; filament used [g] = 3\nG1 X1\n")
pipe = mb.SendToPreflight(); pipe.get_config = lambda: "{}"
mb._recent_sends.clear()
if hasattr(mb, "_NOMAW"):          # 0.69.0 : fenêtre de Bridge sans multiACE (unifie_test) ; l'option décochée garde l'envoi normal
    _st = mb.load_settings(); _st["noma_window"] = False; mb.save_settings(_st)
r = pipe.execute(types.SimpleNamespace(step="pp", gcode_path=g, host="File", output_name="Export.gcode", config_value=lambda k: ""))
check(r[0] == "skipped" and "envoi normal" in r[1] and not started, "étape d'export sans multiACE : laissée à OrcaSlicer %s" % (r,))
if hasattr(mb, "_NOMAW"):
    _st = mb.load_settings(); _st["noma_window"] = True; mb.save_settings(_st)
W["ma"] = True; mb._KIND.clear(); mb._recent_sends.clear()
r = pipe.execute(types.SimpleNamespace(step="pp", gcode_path=g, host="File", output_name="Export.gcode", config_value=lambda k: ""))
check(r[0] == "success" and started, "étape d'export avec multiACE : fenêtre d'impression comme avant %s" % (r,))
mb._U1PF.start = real
posts.clear(); pc._refresh(); time.sleep(1.5)
st = [p for p in posts if p.get("command") == "state"]
check(st and not st[-1].get("noma") and st[-1].get("state") and mb._KIND[HOST][1] == "multiace", "avec multiACE : panneau normal")
W["ma"] = False

# ---------------------------------------------------------------- 2. panneau (Chrome)
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).display!=='none'&&!e.closest('[hidden]')}", s)
disp = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);return e?getComputedStyle(e).display:'absent'}", s)
send = lambda pg, m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
MO["print_stats"]["state"] = "printing"
posts.clear(); mb._KIND.clear(); pc._refresh(); time.sleep(1.5)
NOMA = [p for p in posts if p.get("command") == "state"][-1]
PREFS = {"command": "prefs", "host": HOST, "screen": "off", "camera": "off", "compact": False, "auto_home": False, "folds": {}, "progress": True}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en"):
        mb._LANG["v"] = lang
        h = mb.i18n_page(mb.PANEL.replace("__VERSION__", mb.VERSION)).replace("<head>", "<head>" + FAKE, 1)
        mb._LANG["v"] = "fr"
        open("/home/claude/testdata/noma_panel_%s.html" % lang, "w").write(h)
        pg = br.new_page(viewport={"width": 460, "height": 1100}); pg.goto("file:///home/claude/testdata/noma_panel_%s.html" % lang)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        send(pg, PREFS); send(pg, NOMA); time.sleep(0.8)
        txt = pg.inner_text("body")
        if lang == "fr":
            check(vis(pg, "#noma") and "Pas de multiACE sur cette U1" in pg.inner_text("#noma") and pg.locator("#noma .nmh").count() == 4
                  and "Orange · PLA Matte · Snapmaker" in pg.inner_text("#noma") and "vide" in pg.inner_text("#noma .nmh >> nth=1")
                  and "210 / 210 °C" in pg.inner_text("#noma .nmh >> nth=0"), "fr : vue sans multiACE : phrase et 4 têtes (%s)" % pg.inner_text("#noma").replace("\n", " | "))
            check(pg.inner_text("#st") == "U1 sans multiACE" and pg.inner_text("#pname") == "U1 du garage", "fr : état « U1 sans multiACE », nom de la U1")
            check(disp(pg, "#map") == "none" and disp(pg, "#bobb") == "none" and disp(pg, "#lrBob") == "none" and disp(pg, "#queue") == "none",
                  "fr : carte des ACE, bobines, file cachées")
            check("Impression en cours" in txt and "Clip.gcode" in pg.inner_text("#hist") or "Clip" in pg.inner_text("#hist"), "fr : avancement et historique affichés")
            check(vis(pg, "#es") and (vis(pg, "#erb") or vis(pg, '[data-tile="err"]')), "fr : arrêt d'urgence et erreurs de la U1 gardés (0.69.0 : tuile Erreurs)")
            check(("v" + mb.VERSION) in pg.inner_text("#foot") and pg.evaluate("document.getElementById('foot').getBoundingClientRect().height") < 24 and disp(pg, "#hist .hnt") in ("none", "absent"),
                  "fr : version gardée en bas, aide des bobines et « Répartition non notée » cachées")
            pg.screenshot(path="/home/claude/prive/test/shots/noma_panel_fr.png", full_page=True)
            send(pg, {"command": "state", "state": FIX, "dry": {}, "host": HOST, "printer": "U1"}); time.sleep(0.6)
            check(not vis(pg, "#noma") and disp(pg, "#map") != "none" and pg.inner_text("#st") != "U1 sans multiACE", "fr : multiACE revenu : vue normale")
        else:
            french = [w for w in ("Pas de multiACE", "sans multiACE", "Bridge montre", "vide", "onglet") if w in txt]
            check(not french and "No multiACE on this U1" in txt and "U1 without multiACE" in txt, "en : aucun texte français (%s)" % french)
            pg.screenshot(path="/home/claude/prive/test/shots/noma_panel_en.png", full_page=True)
        check(not errs, "%s : aucune erreur JavaScript %s" % (lang, errs))
        pg.close()
    br.close()
print("\nÉCHECS : %d" % fails)
