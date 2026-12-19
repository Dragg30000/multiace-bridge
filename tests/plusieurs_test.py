"""0.52.0 : plusieurs U1 et réglages de départ. Deux fausses U1 (HTTP, vrai code multiACE pour l'analyse),
faux OrcaSlicer, pages dans Chrome (français et anglais).
1. réglages : ancien réglage (une U1) repris, liste, noms, U1 visée par un export, adresse changée, buses par U1 ;
2. panneau : puces, avancement des autres U1, pause/arrêt sur la bonne U1, changement de U1, file qui garde sa U1 ;
3. garde-fou et séchage long : chacun sa U1, messages nommés ;
4. fenêtre d'impression : « Imprimer sur », analyse refaite avec les bobines de l'autre U1, choix gardé pour le profil ;
5. réglages de départ : premier lancement, Tester, Enregistrer, fermer, nouvelle option après une mise à jour, langue ;
6. Chrome : panneau à deux U1 (cartes, caméra de l'autre U1), fenêtre d'impression, fenêtre de réglages, une seule U1."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import http.server, importlib.util, io, json, os, shutil, sys, tempfile, threading, time, types

fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1
def wait(f, t=20.0):
    end = time.time() + t
    while time.time() < end:
        if f(): return True
        time.sleep(0.05)
    return False

ROOT = "/home/claude/src/multiACE/multiace"
SRC = {"postprocess": open(ROOT + "/tools/post_process_virtual_toolheads.py").read(),
       "core": open(ROOT + "/web/backend/preflight_core.py").read(),
       "swap_cost": open(ROOT + "/tools/swap_cost.py").read()}
try:
    from PIL import Image
    _b = io.BytesIO(); Image.new("RGB", (64, 36), (40, 170, 160)).save(_b, "JPEG"); JPEG = _b.getvalue()
except Exception:
    JPEG = b""

def make_u1(dev, colours, printing=None):
    """Fausse U1 : multiACE (état, version, Preflight, macros, pause/arrêt), Moonraker (avancement, envoi), caméra."""
    D = {"live": {"live_slots": [{"ace": 0, "slot": i, "material": "PLA", "color": c} for i, c in enumerate(colours)],
                  "head_ctx": {"mode": "multi", "head_nozzle_types": {str(i): "standard" for i in range(4)}}, "cost_params": {}},
         "state": {"printer_state": "printing" if printing else "ready", "mode": "multi", "display_index_base": 1,
                   "aces": [{"idx": 0, "connected": True, "dryer": {"status": "stop"}, "feed_assist": -1,
                             "slots": [{"idx": i, "status": "ready", "color": c, "material": "PLA"} for i, c in enumerate(colours)]}],
                   "toolheads": [{"idx": h, "ace": 0, "slot": h, "filament_detected": True} for h in range(4)]},
         "prog": {"print_stats": {"state": "printing", "filename": "Bear.gcode", "print_duration": 3000,
                                  "info": {"current_layer": 42, "total_layer": 400}}, "display_status": {"progress": printing}}
                 if printing else {"print_stats": {"state": "standby"}},
         "macros": [], "pc": [], "uploads": [], "snaps": 0}

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def _j(self, code, obj):
            b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            p = self.path
            if p.endswith("/multiace/api/state"): return self._j(200, D["state"])
            if p.endswith("/multiace/api/version"): return self._j(200, {"web": "1.94-test", "printer": {"device_name": dev}})
            if p.endswith("/preflight/pysrc"): return self._j(200, SRC)
            if p.endswith("/preflight/livedata"): return self._j(200, D["live"])
            if p.startswith("/printer/objects/query"): return self._j(200, {"result": {"eventtime": 1.0, "status": D["prog"]}})
            if p.startswith("/webcam/snapshot.jpg"):
                D["snaps"] += 1; self.send_response(200); self.send_header("Content-Type", "image/jpeg")
                self.send_header("Content-Length", str(len(JPEG))); self.end_headers(); self.wfile.write(JPEG); return
            return self._j(404, {"detail": "Not Found"})
        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(n); p = self.path
            if p.endswith("/multiace/api/macro"):
                D["macros"].append(json.loads(body)); time.sleep(0.05); return self._j(200, {"script": "x", "result": "ok"})
            if p.endswith("/multiace/api/print-control"):
                D["pc"].append(json.loads(body).get("verb")); return self._j(200, {"ok": True})
            if p == "/server/files/upload":
                D["uploads"].append(len(body)); return self._j(201, {"item": {"path": "x.gcode"}, "print_started": True, "action": "create_file"})
            return self._j(200, {"ok": True})

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    D["host"] = "127.0.0.1:%d" % srv.server_address[1]
    return D

A = make_u1("U1-A", ["#ffffff", "#000000", "#e53935", "#1e88e5"], printing=0.37)
B = make_u1("U1-B", ["#43a047", "#fdd835", "#8d6e63", "#f48fb1"], printing=0.12)
HA, HB = A["host"], B["host"]

# ---------------------------------------------------------------- faux OrcaSlicer
TMP = tempfile.mkdtemp(); DATA = os.path.join(TMP, "OrcaSlicer")
STORE = os.path.join(DATA, "orca_plugins", "storage", "multiace"); os.makedirs(STORE)
orca = types.ModuleType("orca")
class ER:
    def __init__(s, kind, status=None, msg=""): s.kind, s.status, s.msg = kind, status, msg
orca.ExecutionResult = types.SimpleNamespace(success=lambda m="", d="": ER("success", None, m), skipped=lambda m="": ER("skipped", None, m),
                                             failure=lambda st, m, d="": ER("failure", st, m))
orca.PluginResult = types.SimpleNamespace(RecoverableError="Recoverable", FatalError="Fatal")
orca.LifecycleEvent = types.SimpleNamespace(PresetSelected="PresetSelected")
class CapBase:
    def __init__(s): s.posted = []; s._cfg = "{}"
    def post_message(s, m): s.posted.append(json.loads(json.dumps(m)))
    def get_config(s): return s._cfg
orca.pages = types.SimpleNamespace(PagesPluginCapabilityBase=CapBase)
orca.slicing = types.SimpleNamespace(SlicingPipelineCapabilityBase=CapBase, Step=types.SimpleNamespace(psGCodePostProcess="pp"))
orca.script = types.SimpleNamespace(ScriptPluginCapabilityBase=CapBase)
orca.base = object; orca.plugin = lambda c: c
REG = {}
orca.register_capability = lambda c: REG.setdefault("caps", []).append(c)
orca.request_permissions = lambda **k: REG.__setitem__("perm", k)
class Preset:
    def __init__(s, name, cfg): s.name, s.cfg, s.file, s.is_system = name, cfg, os.path.join(DATA, "system", "u1.json"), True
    def config_value(s, k): return s.cfg.get(k, "")
PRINTER = Preset("Snapmaker U1 (0.4 nozzle)", {"printer_model": "Snapmaker U1", "print_host": ""})
class Coll:
    def __init__(s, items): s.items = items
    def size(s): return len(s.items)
    def preset(s, i): return s.items[i]
    def find_preset(s, n): return next((p for p in s.items if p.name == n), None)
bundle = types.SimpleNamespace(printers=Coll([PRINTER]), prints=Coll([]), filaments=Coll([]),
                               current_printer_preset=lambda: PRINTER, full_config_value=lambda k: "")
class Win:
    def __init__(s, **k): s.k = k; s.posts = []; s.open = True; s.closed = 0; WINS.append(s)
    def post(s, d): s.posts.append(json.loads(json.dumps(d)))
    def is_open(s): return s.open
    def close(s):
        if s.open:
            s.open = False; s.closed += 1
            if s.k.get("on_close"): s.k["on_close"]()
    def show(s): pass
    def hide(s): pass
WINS, PANELS, NOTES = [], [], []
def _panel(**k):
    w = Win(**k); WINS.remove(w); PANELS.append(w); return w
orca.host = types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: STORE), preset_bundle=lambda: bundle,
    ui=types.SimpleNamespace(create_dock_panel=_panel, create_window=lambda **k: Win(**k),
                             NotificationLevel=types.SimpleNamespace(WarningNotificationLevel="Warn", ImportantNotificationLevel="Imp"),
                             ImportantNotificationLevel="Imp",
                             push_notification=lambda lvl, txt, hyper="", cb=None: NOTES.append((lvl, txt, hyper, cb))))
sys.modules["orca"] = orca
plugdir = os.path.join(DATA, "orca_plugins", "multiace"); os.makedirs(plugdir)
shutil.copy("/home/claude/prive/multiace_bridge_any.py", plugdir)
sp = importlib.util.spec_from_file_location("mb", os.path.join(plugdir, "multiace_bridge_any.py"))
mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
SET = mb._settings_path()
def write(d): os.makedirs(os.path.dirname(SET), exist_ok=True); json.dump(d, open(SET, "w"))

# ---------------------------------------------------------------- 1. réglages
write({"host": HA, "real_nozzles": ["Haut débit", "", "", ""], "lang": "fr"})
st = mb.load_settings()
check(st["printers"] == [{"host": HA, "name": "", "nozzles": ["Haut débit", "", "", ""]}] and st["host"] == HA
      and st["links"] == {} and st["setup"] == {"seen": [], "version": ""},
      "réglage d'avant 0.52 (une seule adresse) : liste d'une U1, ses buses, rien d'autre")
check(not mb.multi_u1() and mb.u1_name(HA) == "U1" and mb.u1_list() == [{"host": HA, "name": "U1"}], "une U1 : nommée « U1 »")
ctx = lambda ph="": types.SimpleNamespace(config_value=lambda k: ph if k == "print_host" else "")
check(mb.target_host(ctx(HB)) == HA and mb.target_host() == HA, "une seule U1 : export comme avant (l'adresse du plugin)")
mb.save_settings(st)
check(json.load(open(SET))["printers"][0]["host"] == HA, "la liste est enregistrée au premier enregistrement")
st = mb.load_settings(); st["printers"].append({"host": HB, "name": "", "nozzles": ["", "", "", "Haut débit"]}); mb.save_settings(st)
check(mb.multi_u1() and mb.u1_name(HA) == "U1 1" and mb.u1_name(HB) == "U1 2", "deux U1 sans nom : « U1 1 », « U1 2 »")
st = mb.load_settings(); st["printers"][0]["name"] = "Atelier"; st["printers"][1]["name"] = "Bureau"; mb.save_settings(st)
check(mb.u1_list() == [{"host": HA, "name": "Atelier"}, {"host": HB, "name": "Bureau"}], "noms donnés par l'utilisateur")
# U1 visée par un export
check(mb.target_host(ctx(HB)) == HB, "plusieurs U1 : l'adresse du profil d'OrcaSlicer décide (Bureau)")
PRINTER.cfg["print_host"] = HB
check(mb.target_host(ctx("")) == HB and mb.target_host() == HB, "sans adresse dans l'export : celle du profil sélectionné")
PRINTER.cfg["print_host"] = ""
check(mb.target_host() == HA, "profil sans adresse, sans lien : la U1 affichée (Atelier)")
st = mb.load_settings(); st["links"] = {"Snapmaker U1 (0.4 nozzle)": HB, "x": "pas une adresse !!"}; mb.save_settings(st)
check(mb.load_settings()["links"] == {"Snapmaker U1 (0.4 nozzle)": HB} and mb.target_host() == HB,
      "lien gardé pour ce profil d'OrcaSlicer : Bureau (lien illisible ignoré)")
PRINTER.cfg["print_host"] = HA
check(mb.target_host() == HA, "l'adresse du profil passe avant le lien")
PRINTER.cfg["print_host"] = ""
st = mb.load_settings(); st["links"] = {}; mb.save_settings(st)
# buses par U1
check(mb.load_settings()["real_nozzles"] == ["Haut débit", "", "", ""], "buses de la U1 affichée (Atelier)")
st = mb.load_settings(); st["host"] = HB; mb.save_settings(st)
check(mb.load_settings()["real_nozzles"] == ["", "", "", "Haut débit"], "autre U1 affichée : ses buses (Bureau)")
st = mb.load_settings(); st["host"] = HA; mb.save_settings(st)
check(mb.known_host(HB) == HB and mb.known_host("10.9.9.9") is None and mb.known_host("") is None, "adresses reçues des pages : seulement la liste")
# adresse changée : la même U1
st = mb.set_current_host(dict(mb.load_settings(), links={"P": HA}), "10.0.0.7")
check([p["host"] for p in st["printers"]] == ["10.0.0.7", HB] and st["printers"][0]["name"] == "Atelier" and st["links"] == {"P": "10.0.0.7"},
      "adresse de la U1 affichée changée : même U1 (nom, buses), ses liens suivent")
st = mb.set_current_host(mb.load_settings(), HB)
check([p["host"] for p in st["printers"]] == [HA, HB] and st["host"] == HB, "adresse d'une U1 déjà dans la liste : on l'affiche, rien n'est perdu")
# autorisation réseau au chargement : toutes les U1
mb.MultiAceBridge().register_capabilities()
check(set(REG["perm"]["network"]) == {"http://" + HA, "http://" + HB}, "autorisation réseau demandée pour les deux U1 au chargement")

# ---------------------------------------------------------------- 2. panneau
st = mb.load_settings(); st["host"] = HA; st["setup"] = {"seen": list(mb.SETUP_KEYS), "version": "x"}; mb.save_settings(st)
mb._PANEL.open(force=True); P = PANELS[-1]; ap = mb._PANEL
ap.on_message({"command": "prefs_get"})
pf = [x for x in P.posts if x.get("command") == "prefs"][-1]
check(pf["host"] == HA and pf["u1s"] == [{"host": HA, "name": "Atelier"}, {"host": HB, "name": "Bureau"}], "préférences : la liste des U1")
P.posts.clear(); ap._refresh()
check(wait(lambda: any(x.get("command") == "fleet" for x in P.posts) and any(x.get("command") == "state" for x in P.posts), 10),
      "actualiser : état de la U1 affichée et des autres")
s1 = [x for x in P.posts if x.get("command") == "state"][-1]
fl = [x for x in P.posts if x.get("command") == "fleet"][-1]
check(s1["host"] == HA and s1["printer"] == "Atelier" and s1["prog"]["p"] == 0.37 and len(s1["u1s"]) == 2,
      "état : U1 affichée nommée, son avancement (37 %)")
check(fl["cur"] == HA and [x["host"] for x in fl["items"]] == [HB] and fl["items"][0]["prog"]["p"] == 0.12
      and fl["items"][0]["prog"]["file"] == "Bear.gcode" and fl["items"][0]["name"] == "Bureau", "autres U1 : Bureau à 12 %")
P.posts.clear(); ap._refresh(); time.sleep(0.6)
check(not any(x.get("command") == "fleet" for x in P.posts), "autres U1 relues au plus toutes les 3,5 s")
# pause / arrêt sur la bonne U1
ap.on_message({"command": "print_ctl", "verb": "pause", "host": HB})
check(wait(lambda: B["pc"] == ["pause"]) and A["pc"] == [], "Pause sur la carte de Bureau : seulement Bureau")
dn = [x for x in P.posts if x.get("command") == "done"]
check(dn and dn[-1]["text"].startswith("Bureau : Pause demandée"), "message nommé : %s" % (dn[-1]["text"] if dn else None))
ap.on_message({"command": "print_ctl", "verb": "cancel"})
check(wait(lambda: A["pc"] == ["cancel"]) and B["pc"] == ["pause"], "sans U1 : la U1 affichée (Atelier)")
ap.on_message({"command": "print_ctl", "verb": "cancel", "host": "10.1.1.1"}); time.sleep(0.5)
check(A["pc"] == ["cancel"] and B["pc"] == ["pause"], "U1 inconnue : rien n'est envoyé (jamais la U1 affichée à sa place)")
# file d'attente : chaque action garde sa U1
A["state"]["printer_state"] = "ready"           # (pas de mouvement de tête pendant une impression)
ap._paused = True
ap._enqueue("ACE_UNLOAD_HEAD", {"HEAD": 1})
ap.on_message({"command": "use_u1", "host": HB})
check(mb.load_settings()["host"] == HB and mb.load_settings()["real_nozzles"] == ["", "", "", "Haut débit"], "changer de U1 : Bureau affichée (et ses buses)")
pf = [x for x in P.posts if x.get("command") == "prefs"][-1]
check(pf["host"] == HB, "préférences renvoyées pour Bureau")
q = [x for x in P.posts if x.get("command") == "queue"][-1]
check(q["items"][-1]["u1"] == "Atelier", "file : l'action garde le nom de sa U1")
A["macros"].clear(); B["macros"].clear(); ap._paused = False; ap._kick()
check(wait(lambda: any(m["name"] == "ACE_UNLOAD_HEAD" for m in A["macros"]), 10) and not B["macros"],
      "l'action part sur sa U1 (Atelier), pas sur la U1 affichée")
dn = [x for x in P.posts if x.get("command") == "done"]
check(wait(lambda: any(x.get("command") == "done" and x["text"].startswith("Atelier : ") for x in P.posts), 5), "fin d'action nommée")
ap.on_message({"command": "use_u1", "host": "10.1.1.1"})
check(mb.load_settings()["host"] == HB, "changer pour une U1 inconnue : refusé")
ap.on_message({"command": "use_u1", "host": HA})

# ---------------------------------------------------------------- 3. garde-fou et séchage long : chacun sa U1
r1, r2 = mb._dry_for(HA), mb._dry_for(HB)
check(r1 is not r2 and r1 is mb._dry_for(HA) and mb._DRY.of() is r1, "un jeu de plans de séchage par U1 (sans U1 : celle du panneau)")
r2.start(0, 50, 600)
pa, pb = mb._dry_plan_path_for(HA), mb._dry_plan_path_for(HB)
check(pa != pb and os.path.exists(pb) and not os.path.exists(pa) and r1.active() == set() and r2.active() == {0},
      "plan de Bureau dans son fichier, rien chez Atelier")
check(mb._dry_any_active(), "un plan actif quelque part : le garde-fou tourne")
r2.clear(0)
# fichier d'avant 0.52 : repris par la seule U1
ST2 = tempfile.mkdtemp()
old_path = mb._dry_plan_path()
json.dump({"1": {"temp": 50, "start": time.time(), "end": time.time() + 3600}}, open(old_path, "w"))
st = mb.load_settings(); saved = json.dumps(st); st["printers"] = st["printers"][:1]; st["host"] = HA; mb.save_settings(st)
mb._DRY._by.clear()
check(mb._dry_for(HA).active() == {1} and not os.path.exists(old_path), "plan d'avant 0.52 repris par la U1 (une seule U1)")
mb._dry_for(HA).clear(1)
mb.save_settings(json.loads(saved)); mb._DRY._by.clear()
# garde-fou : ACE de Bureau coupé pendant son séchage -> relancé sur Bureau seulement
st = mb.load_settings(); st["ace_guard"] = True; mb.save_settings(st)
B["state"]["aces"][0]["dryer"] = {"status": "drying", "target_temp": 55, "remain_time": 5400}
B["state"]["printer_state"] = "ready"; A["state"]["printer_state"] = "ready"
mb.GUARD_POLL, mb.GUARD_SETTLE = 0.15, 0.4
if hasattr(mb, "GUARD_REDO_WAIT"):
    mb.GUARD_REDO_WAIT, mb.GUARD_REDO_EVERY = 0.6, 0.6
P.posts.clear(); A["macros"].clear(); B["macros"].clear()
mb._GUARD.ensure(); time.sleep(0.8)
B["state"]["aces"][0]["connected"] = False; time.sleep(0.5)
B["state"]["aces"][0].update(connected=True, dryer={"status": "stop"});
check(wait(lambda: any(m["name"] == "ACE_DRY" for m in B["macros"]), 8) and not any(m["name"] == "ACE_DRY" for m in A["macros"]),
      "ACE de Bureau revenu : séchage relancé sur Bureau, rien sur Atelier")
gm = [x for x in P.posts if x.get("command") == "guard"]
if hasattr(mb, "GUARD_REDO_WAIT"):              # 0.70.0 : relance vérifiée avant d'être annoncée
    check(wait(lambda: any(x.get("command") == "guard" and x["text"].startswith("Bureau : ACE 1 : relance du séchage envoyée") and x.get("host") == HB
                           for x in P.posts), 3), "message du garde-fou nommé (relance envoyée)")
    check(not any("Bureau : ACE 1" in n[1] and "relancé" in n[1] for n in NOTES), "pas encore de notification « relancé » : l'ACE ne sèche pas")
    B["state"]["aces"][0]["dryer"] = {"status": "drying", "target_temp": 55, "remain_time": 5300}
    check(wait(lambda: any("Bureau : ACE 1 : séchage relancé, l’ACE sèche" in n[1] for n in NOTES), 4), "notification nommée une fois que l'ACE sèche")
else:
    check(gm and gm[-1]["text"].startswith("Bureau : ACE 1 revenu") and gm[-1]["host"] == HB, "message du garde-fou nommé : %s" % (gm[-1]["text"] if gm else None))
    check(wait(lambda: any("Bureau : ACE 1 revenu" in n[1] for n in NOTES), 3), "notification nommée")
st = mb.load_settings(); st["ace_guard"] = False; mb.save_settings(st); time.sleep(0.4)
# « Relancer le séchage » demandé pour Bureau : sur Bureau
mb._GUARD._asks[(HB, 0)] = (50, 60, time.monotonic()); B["macros"].clear(); A["macros"].clear()
ap.on_message({"command": "guard_dry", "ace": 0, "host": HB})
check(wait(lambda: any(m["name"] == "ACE_DRY" for m in B["macros"]), 5) and not A["macros"], "« Relancer le séchage » de Bureau : sur Bureau")

# ---------------------------------------------------------------- 4. fenêtre d'impression : « Imprimer sur »
def make4(path, layers=16):
    cols = ["#FFFFFF", "#000000", "#E53935", "#1E88E5"]
    L = ["; HEADER_BLOCK_START", "; generated by OrcaSlicer 2.5.0", "; HEADER_BLOCK_END", "PRINT_START", "T0", "G1 X10 Y10 E5 F600"]
    cur = 0
    for layer in range(layers):
        L += [";LAYER_CHANGE", ";Z:%.2f" % (0.2 * (layer + 1)), "G1 Z%.2f" % (0.2 * (layer + 1))]
        for t in ((0, 1, 2, 3) if layer < 8 else (0, 2)):
            if t != cur:
                L += ["; Change Tool%d -> Tool%d (layer %d)" % (cur, t, layer), "M109 S210 T%d" % t, "T%d" % t]; cur = t
            L += ["G1 X%d Y%d E1.2 F3000" % (20 + t, 30 + layer) for _ in range(3)]
    L += ["PRINT_END", "; filament used [mm] = 500.0,300.0,200.0,100.0", "; CONFIG_BLOCK_START",
          "; filament_colour = " + ";".join(cols), "; filament_type = PLA;PLA;PLA;PLA", "; nozzle_diameter = 0.4,0.4,0.4,0.4",
          "; CONFIG_BLOCK_END"]
    open(path, "w").write("\n".join(L) + "\n")
g = os.path.join(TMP, "four.gcode"); make4(g)
W = mb._U1PF; sent = []; W._send = lambda d: sent.append(d)
def last_data(t=40):
    wait(lambda: sent and (sent[-1].get("report") or sent[-1].get("error") or sent[-1].get("banner")), t)
    return sent[-1] if sent else {}
W.start(g, "four.gcode", HA, delay=0); d = last_data()
check(bool(d.get("report")) and d["u1h"] == HA and d["u1n"] == "Atelier"
      and d["u1s"] == [{"host": HA, "name": "Atelier"}, {"host": HB, "name": "Bureau"}], "fenêtre : rapport d'Atelier, « Imprimer sur » Atelier / Bureau")
liveA = sorted((x["color"] or "").lower() for x in d["report"].get("live_slots") or [])
sent.clear(); W.on_message({"a": "target", "host": HB}); d2 = last_data()
liveB = sorted((x["color"] or "").lower() for x in d2.get("report", {}).get("live_slots") or [])
check(bool(d2.get("report")) and d2["u1h"] == HB and liveB != liveA and "#43a047" in liveB, "Bureau choisie : analyse refaite avec les bobines de Bureau")
check(mb.load_settings()["links"] == {"Snapmaker U1 (0.4 nozzle)": HB} and mb.target_host() == HB, "choix gardé pour ce profil d'OrcaSlicer")
n = len(sent); W.on_message({"a": "target", "host": "10.2.2.2"}); time.sleep(0.4)
check(len(sent) == n and W.job["host"] == HB, "U1 inconnue : ignorée")
W._busy = True; W.on_message({"a": "target", "host": HA}); time.sleep(0.3); W._busy = False
check(W.job["host"] == HB, "pendant l'envoi : on ne change pas de U1")
st = mb.load_settings(); st["links"] = {}; mb.save_settings(st)
one = dict(mb.load_settings());

# ---------------------------------------------------------------- 5. réglages de départ
write({"lang": "fr"})
PRINTER.cfg["print_host"] = HA
check(mb.setup_missing() == list(mb.SETUP_KEYS), "premier lancement : toutes les options sont à montrer")
WINS.clear(); mb.maybe_open_setup()
check(len(WINS) == 1 and "Réglages de départ" in WINS[0].k["title"] and "Tes U1" in WINS[0].k["html"], "la fenêtre s'ouvre au premier lancement")
SW = WINS[0]; dd = json.loads(SW.k["html"].split("var D=", 1)[1].split(",$=function", 1)[0])
check(dd["u1s"] == [{"host": HA, "name": ""}] and dd["fresh"] == [] and dd["seen"] is False and dd["opts"]["progress"] is True
      and dd["opts"]["auto_home"] is False and dd["camera"] == "off", "pré-remplie : adresse du profil d'OrcaSlicer, réglages par défaut, rien de « Nouveau »")
mb.maybe_open_setup(); check(len(WINS) == 1, "déjà ouverte : pas une deuxième")
S_ = mb._SETUP
S_.on_message({"a": "probe", "i": 0, "host": HA})
check(SW.posts[-1] == {"type": "probe", "i": 0, "ok": True, "host": HA, "web": "1.94-test", "name": "U1-A", "noma": False}, "Tester : multiACE 1.94-test répond")   # 0.68.0 : noma (U1 sans multiACE)
S_.on_message({"a": "probe", "i": 1, "host": "pas une ip !!"})
check(SW.posts[-1]["ok"] is False and "Adresse invalide" in SW.posts[-1]["text"], "Tester : adresse invalide")
S_.on_message({"a": "probe", "i": 1, "host": "127.0.0.1:1"})
check(SW.posts[-1]["ok"] is False and "Pas de multiACE" in SW.posts[-1]["text"], "Tester : rien à cette adresse")
S_.on_message({"a": "save", "u1s": [{"host": HA, "name": "Atelier"}, {"host": "", "name": "Bureau"}], "opts": {}})
check(SW.posts[-1]["ok"] is False and SW.posts[-1]["i"] == 1 and mb.setup_missing(), "nom sans adresse : pas enregistré, la ligne est signalée")
S_.on_message({"a": "save", "u1s": [{"host": HA, "name": "Atelier <b>"}, {"host": " http://%s/ " % HB, "name": "Bureau"}, {"host": "", "name": ""}],
               "opts": {"progress": False, "auto_home": True, "ace_guard": "oui"}, "camera": "bottom", "screen": "zz", "lang": "en"})
st = mb.load_settings()
check({k: v for k, v in SW.posts[-1].items() if k != "restart"} == {"type": "saved", "ok": True} and not SW.posts[-1].get("restart")   # 0.68.1 : restart (onglet U1)
      and [p["host"] for p in st["printers"]] == [HA, HB]
      and [p["name"] for p in st["printers"]] == ["Atelier b", "Bureau"] and st["host"] == HA,
      "Enregistrer : deux U1 (adresse nettoyée, nom sans balise, ligne vide ignorée)")
check(st["progress"] is False and st["auto_home"] is True and st["ace_guard"] is True and st["camera"] == "bottom"
      and st["screen"] == "off" and st["lang"] == "en", "options enregistrées (valeurs invalides ignorées)")
check(st["setup"]["seen"] == list(mb.SETUP_KEYS) and not mb.setup_missing(), "options marquées vues")
S_.on_message({"a": "close"})
check(not SW.open and S_.window is None, "fermée après l'enregistrement")
WINS.clear(); mb.maybe_open_setup(); check(not WINS, "relancement : elle ne revient pas")
# mise à jour qui apporte une option
st = mb.load_settings(); st["setup"]["seen"].remove("screen"); mb.save_settings(st)
mb.maybe_open_setup(); dd = json.loads(WINS[-1].k["html"].split("var D=", 1)[1].split(",$=function", 1)[0])
check(len(WINS) == 1 and dd["fresh"] == ["screen"] and dd["seen"] is True, "mise à jour avec une nouvelle option : la fenêtre revient, l'option est « Nouveau »")
check('lang="en"' in WINS[-1].k["html"] and "multiACE Bridge - Setup" == WINS[-1].k["title"], "fenêtre en anglais (langue enregistrée)")
mb._LANG["v"] = "fr"
WINS[-1].close()
check(not mb.setup_missing(), "fermée sans enregistrer : vue quand même (rouvrable depuis le panneau)")
# langue changée dans la fenêtre : rouverte dans cette langue, saisie gardée
WINS.clear(); S_.open(); first = WINS[-1]
S_.on_message({"a": "lang", "lang": "fr", "draft": {"u1s": [{"host": "10.0.0.9", "name": "Garage", "was": ""}], "opts": {"auto_home": False}}})
check(len(WINS) == 2 and not first.open and WINS[1].open and S_.window is WINS[1], "langue changée : la fenêtre est rouverte")
dd = json.loads(WINS[1].k["html"].split("var D=", 1)[1].split(",$=function", 1)[0])
check(dd["draft"]["u1s"][0]["name"] == "Garage" and mb.load_settings()["lang"] == "fr", "la saisie est gardée")
# adresse de la U1 affichée changée dans la fenêtre : la même U1, ses liens suivent
st = mb.load_settings(); st["links"] = {"P": HA}; mb.save_settings(st)
S_.on_message({"a": "save", "u1s": [{"host": "10.0.0.8", "name": "Atelier", "was": HA}, {"host": HB, "name": "Bureau", "was": HB}], "opts": {}})
st = mb.load_settings()
check(st["host"] == "10.0.0.8" and st["links"] == {"P": "10.0.0.8"} and st["printers"][0]["name"] == "Atelier", "adresse changée : U1 affichée et liens suivent")
S_.on_message({"a": "save", "u1s": [{"host": HB, "name": "Bureau", "was": HB}], "opts": {}})
st = mb.load_settings()
check(st["host"] == HB and st["links"] == {} and len(st["printers"]) == 1, "U1 affichée retirée : la suivante est affichée, ses liens partent")
S_.on_message({"a": "close"})
# panneau : bouton « Réglages de départ… »
WINS.clear(); ap.on_message({"command": "setup_open"})
check(len(WINS) == 1 and "Réglages de départ" in WINS[0].k["title"], "options du panneau : « Réglages de départ… » ouvre la fenêtre")
S_.on_message({"a": "close"})

# ---------------------------------------------------------------- 6. Chrome
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True)
def page(html, nm, data=None):
    h = html.replace("<head>", "<head>" + FAKE, 1)
    if data is not None:
        h = h.replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(mb.i18n_page(h))
    return "file:///home/claude/testdata/%s.html" % nm
PROG_A = {"state": "printing", "file": "ChristmasBear_multiACE.gcode", "p": 0.37, "elapsed": 7800, "layer": 241, "layers": 650,
          "strip": {"seg": [[0.0, "#ffffff", 0], [0.5, "#e53935", 2]], "sw": [[0.5, 2, "#e53935"]]}}
PROG_B = {"state": "paused", "file": "Dragon.gcode", "p": 0.12, "elapsed": 900, "layer": 12, "layers": 300}
U1S = [{"host": HA, "name": "Atelier"}, {"host": HB, "name": "Bureau"}]
ST0 = {"display_index_base": 1, "mode": "multi", "printer_state": "printing", "aces": [], "toolheads": []}
os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en"):
        fr = lang == "fr"; mb._LANG["v"] = lang
        pg = br.new_page(viewport={"width": 340, "height": 900}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(page(mb.PANEL.replace("__VERSION__", mb.VERSION), "plus_panel_" + lang)); pg.wait_for_timeout(150)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        send({"command": "prefs", "host": HA, "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {},
              "progress": True, "u1s": U1S})
        send({"command": "state", "state": ST0, "prog": PROG_A, "host": HA, "u1s": U1S, "printer": "Atelier"})
        send({"command": "fleet", "cur": HA, "items": [{"host": HB, "name": "Bureau", "prog": PROG_B}]}); pg.wait_for_timeout(150)
        chips = pg.evaluate("()=>[].map.call(document.querySelectorAll('#fleet .u1c'),b=>[b.dataset.u1,b.innerText.replace(/\\s+/g,' ').trim(),b.parentNode.className])")
        check(len(chips) == 2 and chips[0][0] == HA and "cur" in chips[0][2] and "Atelier" in chips[0][1] and "37 %" in chips[0][1]
              and ("Bureau" in chips[1][1] and (("en pause" if fr else "paused") in chips[1][1])), lang + " : puces : %s" % chips)
        top = pg.evaluate("()=>document.querySelector('#progTop .pgh').innerText.replace(/\\s+/g,' ')")
        more = pg.evaluate("()=>[].map.call(document.querySelectorAll('#progMore .fu'),c=>[c.getAttribute('data-ph'),c.querySelector('.pgh').innerText.replace(/\\s+/g,' '),c.className])")
        check("Atelier" in top and ("Impression en cours" if fr else "Printing") in top, lang + " : carte de la U1 affichée nommée : " + top)
        check(len(more) == 1 and more[0][0] == HB and "Bureau" in more[0][1] and "12 %" in more[0][1] and "paused" in more[0][2],
              lang + " : carte de Bureau (en pause, 12 %%) : %s" % more)
        pg.evaluate("window.__p.length=0"); pg.click("#progMore [data-pg=resume]"); pg.wait_for_timeout(80)
        check(pg.evaluate("window.__p.filter(m=>m.command!=='refresh')") == [{"command": "print_ctl", "verb": "resume", "host": HB}], lang + " : Reprendre sur la carte de Bureau : pour Bureau")
        pg.evaluate("window.__p.length=0"); pg.click("#progMore [data-pg=cancel]"); pg.wait_for_timeout(80)
        check(pg.evaluate("window.__p.filter(m=>m.command!=='refresh')") == [] and pg.inner_text("#progMore [data-pg=cancel]") == ("Confirmer l’arrêt" if fr else "Confirm stop"),
              lang + " : Arrêter : un premier clic arme")
        pg.click("#progMore [data-pg=cancel]"); pg.wait_for_timeout(80)
        check(pg.evaluate("window.__p.filter(m=>m.command!=='refresh')") == [{"command": "print_ctl", "verb": "cancel", "host": HB}], lang + " : deuxième clic : arrêt de Bureau")
        # caméra de Bureau depuis sa puce
        B["snaps"] = 0; pg.click("#fleet [data-fcam]"); pg.wait_for_timeout(2600)
        cam = pg.evaluate("()=>{var i=document.querySelector('#progMore .fu .fci');return i?[i.naturalWidth,i.src]:null}")
        check(cam and cam[0] == 64 and HB in cam[1] and B["snaps"] >= 2, lang + " : caméra de Bureau dans sa carte, sans changer de U1 (%s images)" % B["snaps"])
        pg.screenshot(path="/home/claude/prive/test/shots/v052_panel_%s.png" % lang, full_page=True)
        check(pg.evaluate("document.querySelector('#fleet [data-fcam]').getAttribute('aria-pressed')") == "true", lang + " : bouton caméra enfoncé")
        send({"command": "fleet", "cur": HA, "items": [{"host": HB, "name": "Bureau", "prog": PROG_B}]}); pg.wait_for_timeout(200)
        same = pg.evaluate("()=>{var i=document.querySelector('#progMore .fu .fci');return !!(i&&i.naturalWidth)}")
        check(same, lang + " : la caméra reste affichée quand l'avancement se met à jour")
        pg.click("#progMore [data-fcam]"); pg.wait_for_timeout(100)
        check(pg.query_selector("#progMore .fci") is None, lang + " : caméra masquée")
        send({"command": "fleet", "cur": HA, "items": [{"host": HB, "name": "Bureau", "err": "off"}]}); pg.wait_for_timeout(100)
        chips = pg.evaluate("()=>[].map.call(document.querySelectorAll('#fleet .u1c'),b=>b.innerText.replace(/\\s+/g,' ').trim()+'|'+b.querySelector('.led').className)")
        check(("hors ligne" if fr else "offline") in chips[1] and "bad" in chips[1] and pg.evaluate("document.querySelectorAll('#progMore .fu').length") == 0,
              lang + " : Bureau injoignable : puce rouge, pas de carte : %s" % chips)
        # changer de U1
        pg.evaluate("window.__p.length=0"); pg.click("#fleet [data-u1='%s']" % HB); pg.wait_for_timeout(80)
        check(pg.evaluate("window.__p.filter(m=>m.command!=='refresh')") == [{"command": "use_u1", "host": HB}] and pg.inner_text("#pname") == "Bureau", lang + " : clic sur Bureau : U1 affichée changée")
        send({"command": "state", "state": ST0, "prog": PROG_A, "host": HA, "u1s": U1S, "printer": "Atelier"}); pg.wait_for_timeout(80)
        check(pg.inner_text("#pname") == "Bureau", lang + " : un état d'Atelier arrivé en retard est ignoré")
        check(not errs, lang + " : aucune erreur JS : %s" % errs)
        # une seule U1 : comme avant
        pg2 = br.new_page(viewport={"width": 340, "height": 700}); e2 = []; pg2.on("pageerror", lambda e: e2.append(str(e)))
        pg2.goto(page(mb.PANEL.replace("__VERSION__", mb.VERSION), "plus_panel1_" + lang)); pg2.wait_for_timeout(120)
        send2 = lambda m: pg2.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        send2({"command": "prefs", "host": HA, "progress": True, "u1s": [{"host": HA, "name": "U1"}], "folds": {}})
        send2({"command": "state", "state": ST0, "prog": PROG_A, "host": HA, "u1s": [{"host": HA, "name": "U1"}], "printer": "U1"}); pg2.wait_for_timeout(100)
        check(pg2.evaluate("document.getElementById('fleet').hidden") and pg2.evaluate("document.getElementById('progMore').children.length") == 0
              and pg2.evaluate("document.querySelector('#progTop .pgh').innerText.replace(/\\s+/g,' ')").startswith("Impression en cours" if fr else "Printing")
              and not e2, lang + " : une seule U1 : pas de puces, carte comme avant")
        # fenêtre d'impression : « Imprimer sur »
        d["u1s"] = U1S; d["u1h"] = HA; d["u1n"] = "Atelier"; d["view"] = "pro"     # fenêtre avancée (0.54.0)
        pg3 = br.new_page(viewport={"width": 1220, "height": 900}); e3 = []; pg3.on("pageerror", lambda e: e3.append(str(e)))
        pg3.goto(page(mb.U1_PAGE, "plus_u1_" + lang, d)); pg3.wait_for_timeout(300)
        tg = pg3.evaluate("()=>[].map.call(document.querySelectorAll('.tgt [data-tgt]'),b=>[b.getAttribute('data-tgt'),b.innerText,b.getAttribute('aria-checked')])")
        lab = pg3.evaluate("()=>{var t=document.querySelector('.tgt span');return t?t.innerText:''}")
        check(tg == [[HA, "Atelier", "true"], [HB, "Bureau", "false"]] and lab == ("Imprimer sur" if fr else "Print on"), lang + " : « Imprimer sur » : %s %s" % (lab, tg))
        pg3.evaluate("window.__p.length=0"); pg3.click(".tgt [data-tgt='%s']" % HB); pg3.wait_for_timeout(80)
        check(pg3.evaluate("window.__p") == [{"a": "target", "host": HB}], lang + " : clic sur Bureau : nouvelle analyse demandée")
        pg3.evaluate("window.__p.length=0"); pg3.click(".tgt [data-tgt='%s']" % HA); pg3.wait_for_timeout(80)
        check(pg3.evaluate("window.__p") == [], lang + " : clic sur la U1 déjà choisie : rien")
        pg3.screenshot(path="/home/claude/prive/test/shots/v052_u1_%s.png" % lang, clip={"x": 0, "y": 0, "width": 1220, "height": 220})
        pg3.set_viewport_size({"width": 1220, "height": 420}); pg3.wait_for_timeout(150)
        pg3.mouse.move(600, 300); pg3.mouse.wheel(0, 500); pg3.wait_for_timeout(500)
        check(pg3.evaluate("document.querySelector('.hd').classList.contains('mini')") and pg3.is_visible(".tgt .seg"), lang + " : en-tête réduit : le choix reste visible")
        pg3.screenshot(path="/home/claude/prive/test/shots/v052_u1_mini_%s.png" % lang, clip={"x": 0, "y": 0, "width": 1220, "height": 160})
        check(not e3, lang + " : fenêtre d'impression sans erreur JS : %s" % e3)
        d1 = dict(d, u1s=[]); pg4 = br.new_page(viewport={"width": 1220, "height": 700}); pg4.goto(page(mb.U1_PAGE, "plus_u1b_" + lang, d1)); pg4.wait_for_timeout(200)
        check(pg4.query_selector(".tgt") is None, lang + " : une seule U1 : pas de choix")
        # réglages de départ
        dd = {"lang": lang, "langs": ["auto", "fr", "en"], "u1s": [{"host": HA, "name": "Atelier"}], "opts": {"u1_code": True, "auto_pipeline": True,
              "progress": True, "ace_guard": True, "notify": True, "auto_home": False, "auto_panel": True, "restore_marks": True, "noma_window": True}, "camera": "off", "screen": "top", "seen": True, "fresh": ["screen", "u1s"]}
        A070 = 'id="o4"' in mb.DEPART_PAGE          # 0.70.0 : rubrique « Alertes » (notify y passe)
        NEWO = {"alert_win": True, "alert_end": False, "sound_on": True, "sound_repeat": True, "auto_open_err": False, "taskbar": True, "watch_all": True}
        if A070:
            dd["opts"].update(NEWO)
        Z072 = "zip_upload" in mb.SETUP_OPTS            # 0.70.2 : « Envoi compressé »
        if Z072:
            dd["opts"]["zip_upload"] = True
        S072 = "upload_stats" in mb.SETUP_OPTS          # 0.70.2 : « Temps et vitesse de l'envoi »
        if S072:
            dd["opts"]["upload_stats"] = True
        D074 = "delete_after_send" in mb.SETUP_OPTS     # 0.70.4 : « Effacer le G-code du PC après l'envoi » (décochée)
        if D074:
            dd["opts"]["delete_after_send"] = False
        pg5 = br.new_page(viewport={"width": 640, "height": 820}); e5 = []; pg5.on("pageerror", lambda e: e5.append(str(e)))
        html = mb.DEPART_PAGE.replace("__VERSION__", mb.VERSION)
        pg5.goto(page(html, "plus_depart_" + lang, dd)); pg5.wait_for_timeout(250)
        h2 = pg5.evaluate("()=>[].map.call(document.querySelectorAll('h2'),h=>h.firstChild.textContent.trim()+(h.querySelector('.new')?'+'+h.querySelector('.new').innerText:''))")
        check(h2 == (["Tes U1+Nouveau", "Préparation de l’impression", "Pendant l’impression"] + (["Alertes"] if A070 else []) + ["Panneau"] if fr else
                     ["Your U1s+New", "Print preparation", "During the print"] + (["Alerts"] if A070 else []) + ["Panel"]), lang + " : sections : %s" % h2)
        news = pg5.evaluate("()=>document.querySelectorAll('.new').length")
        check(news == 2, lang + " : deux options « Nouveau » (U1, écran)")
        opts = pg5.evaluate("()=>[].map.call(document.querySelectorAll('[data-o]'),i=>[i.dataset.o,i.checked])")
        _mid = ([["progress", True], ["ace_guard", True], ["auto_home", False], ["notify", True]] + [[k, NEWO[k]] for k in ("alert_win", "alert_end", "sound_on", "sound_repeat", "auto_open_err", "taskbar", "watch_all")]
                if A070 else [["progress", True], ["ace_guard", True], ["notify", True], ["auto_home", False]])
        check(opts == [["u1_code", True], ["restore_marks", True]] + ([["zip_upload", True]] if Z072 else []) + ([["upload_stats", True]] if S072 else []) + ([["delete_after_send", False]] if D074 else []) + ([["noma_window", True]] if "noma_window" in mb.SETUP_OPTS else []) + [["auto_pipeline", True]] + _mid + [["auto_panel", True]] + ([["u1_tab", False]] if "u1_tab" in mb.SETUP_OPTS else []),   # 0.68.0 : notify ; 0.68.1 : u1_tab ; 0.70.0 : Alertes
              lang + " : cases à leur valeur %s" % opts)
        check(pg5.evaluate("document.getElementById('scr').value") == "top" and pg5.evaluate("document.getElementById('cam').value") == "off", lang + " : caméra et écran")
        txt = pg5.inner_text("body")
        check(("Homing automatique si nécessaire" if fr else "Auto homing when needed") in txt and
              ("Barre de progression de l'impression" if fr else "Print progress bar") in txt, lang + " : libellés traduits")
        pg5.click("#add"); pg5.fill(".u1r[data-i='1'] .nm", "Bureau"); pg5.fill(".u1r[data-i='1'] .ad", HB)
        pg5.evaluate("window.__p.length=0"); pg5.click(".u1r[data-i='1'] [data-t]"); pg5.wait_for_timeout(80)
        check(pg5.evaluate("window.__p") == [{"a": "probe", "i": 1, "host": HB}], lang + " : Tester envoie l'adresse")
        pg5.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "probe", "i": 1, "ok": True, "host": HB, "web": "1.94", "name": "U1-B"}); pg5.wait_for_timeout(80)
        stt = pg5.inner_text(".u1r[data-i='1'] .st")
        check(stt == "multiACE 1.94 · U1-B" and "ok" in pg5.get_attribute(".u1r[data-i='1'] .led", "class"), lang + " : U1 testée : " + stt)
        hint = pg5.inner_text("#u1h")
        check(("imprimante choisie dans OrcaSlicer" if fr else "printer selected in OrcaSlicer") in hint, lang + " : deux U1 : la règle d'envoi expliquée")
        pg5.click("[data-o=auto_home]"); pg5.select_option("#cam", "bottom")
        pg5.evaluate("window.__p.length=0"); pg5.click("#save"); pg5.wait_for_timeout(80)
        sv = pg5.evaluate("window.__p")
        exp = {"a": "save", "u1s": [{"host": HA, "name": "Atelier", "was": HA}, {"host": HB, "name": "Bureau", "was": ""}],
               "opts": {"u1_code": True, "auto_pipeline": True, "progress": True, "ace_guard": True, "auto_home": True, "auto_panel": True},
               "camera": "bottom", "screen": "top", "lang": lang}
        if "restore_marks" in mb.SETUP_OPTS:       # 0.65.1 : option « Fichiers restaurables »
            exp["opts"]["restore_marks"] = True
        if "notify" in mb.SETUP_OPTS:              # 0.68.0 : « Me prévenir à la fin de l'impression »
            exp["opts"]["notify"] = True
        if "noma_window" in mb.SETUP_OPTS:         # 0.69.0 : fenêtre de Bridge aussi sans multiACE
            exp["opts"]["noma_window"] = True
        if A070:                                   # 0.70.0 : options des alertes, U1 surveillées
            exp["opts"].update(NEWO)
            exp["watch_skip"] = []
        if "zip_upload" in mb.SETUP_OPTS:          # 0.70.2 : « Envoi compressé »
            exp["opts"]["zip_upload"] = True
        if "upload_stats" in mb.SETUP_OPTS:        # 0.70.2 : « Temps et vitesse de l'envoi »
            exp["opts"]["upload_stats"] = True
        if "delete_after_send" in mb.SETUP_OPTS:   # 0.70.4 : « Effacer le G-code du PC après l'envoi »
            exp["opts"]["delete_after_send"] = False
        if "PV=F.print_view" in mb.DEPART_PAGE:     # 0.54.1 : « Fenêtre d'impression » (demander à chaque fois par défaut)
            exp["print_view"] = "pro" if "mode guidé désactivé" in mb.DEPART_PAGE else "ask"     # 0.62.3 : option « Mode guidé »
        check(sv == [exp], lang + " : Enregistrer : %s" % sv)
        pg5.screenshot(path="/home/claude/prive/test/shots/v052_depart_%s.png" % lang, full_page=True)
        pg5.evaluate("window.__p.length=0"); pg5.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "saved", "ok": True}); pg5.wait_for_timeout(900)
        check(pg5.evaluate("window.__p") == [{"a": "close"}] and pg5.inner_text("#note") == ("Enregistré." if fr else "Saved."), lang + " : enregistré, puis fermée")
        pg5.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "saved", "ok": False, "i": 1, "text": "Adresse invalide, par exemple 192.168.1.50"})
        check("bad" in pg5.get_attribute("#note", "class"), lang + " : erreur affichée")
        pg5.click(".u1r[data-i='1'] [data-x]"); pg5.wait_for_timeout(50)
        check(pg5.evaluate("document.querySelectorAll('.u1r').length") == 1 and pg5.query_selector("[data-x]") is None, lang + " : retirer une U1 (la dernière ne se retire pas)")
        pg5.evaluate("window.__p.length=0"); pg5.select_option("#lg", "en" if fr else "fr"); pg5.wait_for_timeout(50)
        lp = pg5.evaluate("window.__p")
        check(lp and lp[0]["a"] == "lang" and lp[0]["draft"]["u1s"][0]["name"] == "Atelier", lang + " : langue changée : saisie envoyée avec")
        check(not e5, lang + " : réglages de départ sans erreur JS : %s" % e5)
    br.close()
mb._LANG["v"] = "fr"
print("TOUT OK" if not fails else "%d ÉCHEC(S)" % fails)
