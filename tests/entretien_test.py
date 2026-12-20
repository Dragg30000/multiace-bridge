"""0.71.0 (entretien.py) : entretien des têtes. Fausse U1 (Moonraker) : compteurs, seuils, ancien firmware, veille
(90 %, 100 %, une seule fois, remise à zéro), changements de tête d'une impression (PrintWatch), panneau (maint,
maint_reset refusé pendant une impression, maint_watch), réglages gardés, textes traduits."""
import importlib.util, json, os, sys, tempfile, threading, time, types, http.server, urllib.parse
SRC = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/prive/multiace_bridge_any.py"
S0 = tempfile.mkdtemp()
NOTES = []
ui = types.SimpleNamespace(NotificationLevel=types.SimpleNamespace(RegularNotificationLevel="R", WarningNotificationLevel="W"),
                           push_notification=lambda lv, text, *a: NOTES.append((lv, text)))
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0), ui=ui))
sp = importlib.util.spec_from_file_location("mb", SRC); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1

U = {"sw": [100, 200, 300, 400], "last": [0, 0, 0, 0], "state": "standby", "fw": True, "cfg": {}, "scripts": [], "file": "cube.gcode"}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def j(self, o, code=200):
        b = json.dumps(o).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/printer/objects/query":
            st = {}
            for part in u.query.split("&"):
                name = urllib.parse.unquote(part).split("=")[0]
                if name.startswith("extruder"):
                    i = int(name[8:] or 0)
                    st[name] = {"temperature": 25.0}
                    if U["fw"]:
                        st[name].update(switch_count=U["sw"][i], retry_count=i, error_count=0, last_maintenance_count=U["last"][i])
                elif name == "print_stats":
                    st[name] = {"state": U["state"], "filename": U["file"], "print_duration": 600.0, "filament_used": 1000.0,
                                "message": "", "info": {}}
                elif name == "configfile":
                    st[name] = {"settings": {"extruder": dict(U["cfg"])}}
                elif name == "webhooks":
                    st[name] = {"state": "ready", "state_message": ""}
                else:
                    st[name] = {}
            return self.j({"result": {"status": st}})
        return self.j({"error": "no"}, 404)
    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/printer/gcode/script":
            U["scripts"].append(urllib.parse.parse_qs(u.query)["script"][0])
            if U["scripts"][-1] == "RESET_EXTRUDER_MAINTENANCE_COUNT":
                U["last"] = list(U["sw"])
            return self.j({"result": "ok"})
        return self.j({"error": "no"}, 404)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
HOST = "127.0.0.1:%d" % srv.server_port
mb.origin_of = lambda h: "http://" + h
st = mb.load_settings(); st["host"] = HOST; mb.save_settings(st)

# 1. lecture
m = mb.maint_read(HOST)
check(m and [h["since"] for h in m["heads"]] == [100, 200, 300, 400] and m["total"] == 1000 and m["since_total"] == 1000, "compteurs lus : %s" % (m and m["heads"]))
check(m["thr"] == 25100 and m["thr_total"] == 100000, "seuils du firmware par défaut")
mb._MAINT_THR.clear(); U["cfg"] = {"individual_maintenance_threshold": 1000, "total_maintenance_threshold": 3000}
m = mb.maint_read(HOST)
check(m["thr"] == 1000 and m["thr_total"] == 3000, "seuils réglés sur la U1 lus dans la config")
check(mb.maint_level(m)[0] == 0, "niveau 0 sous 90 %")
U["sw"][3] = 905
lv, why = mb.maint_level(mb.maint_read(HOST))
check(lv == 1 and why.startswith("T4 : 905"), "90 %% : bientôt, tête la plus avancée : %r" % why)
U["sw"][3] = 1000
check(mb.maint_level(mb.maint_read(HOST))[0] == 2, "100 % : conseillé")
U["sw"][3] = 400
U["last"][0] = 50
check(mb.maint_read(HOST)["heads"][0]["since"] == 50, "depuis l'entretien = compteur - dernier entretien")
U["last"][0] = 0
U["fw"] = False
check(mb.maint_read(HOST) is None and mb.maint_payload(HOST).get("fw") is False and mb.maint_switches(HOST) is None, "ancien firmware : rien à lire, fenêtre le dit")
U["fw"] = True

# 2. veille
w = mb.PrintWatch()
NOTES.clear()
w._maint_watch(HOST, True)
check(not NOTES and mb.load_settings()["maint_seen"].get(HOST, 0) == 0, "veille : rien à dire sous 90 %")
U["sw"][1] = 950
w._maint_watch(HOST, True)
check(not NOTES, "veille : une lecture toutes les 10 min seulement")
w.mt[HOST] = 0; w._maint_watch(HOST, True)
check(len(NOTES) == 1 and "Entretien des têtes bientôt" in NOTES[0][1] and NOTES[0][0] == "R", "veille 90 %% : notification « bientôt » %r" % NOTES)
w.mt[HOST] = 0; w._maint_watch(HOST, True)
check(len(NOTES) == 1, "veille : pas répétée au même niveau")
U["sw"][1] = 1001
w.mt[HOST] = 0; w._maint_watch(HOST, True)
check(len(NOTES) == 2 and "Entretien des têtes conseillé" in NOTES[1][1] and NOTES[1][0] == "W", "veille 100 % : « conseillé » en avertissement")
st = mb.load_settings(); st["maint_watch"] = False; mb.save_settings(st)
U["sw"][1] = 1500
w.mt[HOST] = 0; w._maint_watch(HOST, True)
check(len(NOTES) == 2 and mb.load_settings()["maint_watch"] is False, "option décochée : plus de veille, réglage gardé")
st = mb.load_settings(); st["maint_watch"] = True; mb.save_settings(st)
w.mt[HOST] = 0; w._maint_watch(HOST, False)
check(len(NOTES) == 2, "U1 pas surveillée : pas de notification")

# 3. panneau
posts = []
P = mb._PANEL
P._post = lambda d: posts.append(json.loads(json.dumps(d)))
mb.effective_host = lambda: HOST
def wait_for(pred, t=5):
    end = time.time() + t
    while time.time() < end:
        if pred(): return True
        time.sleep(0.05)
    return False
P.on_message({"command": "maint"}) if hasattr(P, "on_message") else P._maint({"command": "maint"})
check(wait_for(lambda: any(p.get("command") == "maint" for p in posts)), "panneau : « maint » répond")
pm = [p for p in posts if p.get("command") == "maint"][-1]
check(pm.get("level") == 2 and len(pm.get("heads")) == 4 and pm.get("watch") is True and pm.get("thr") == 1000, "panneau : niveau, têtes, seuil, option")
U["state"] = "printing"; posts.clear()
P._maint({"command": "maint_reset"})
check(wait_for(lambda: any(p.get("command") == "done" for p in posts)) and not U["scripts"], "« Entretien fait » refusé pendant une impression")
check(any("Pas pendant une impression" in (p.get("text") or "") for p in posts), "message : pas pendant une impression")
U["state"] = "standby"; posts.clear()
P._maint({"command": "maint_reset"})
check(wait_for(lambda: any(p.get("command") == "maint" for p in posts)) and U["scripts"] == ["RESET_EXTRUDER_MAINTENANCE_COUNT"], "« Entretien fait » : RESET_EXTRUDER_MAINTENANCE_COUNT envoyé")
pm = [p for p in posts if p.get("command") == "maint"][-1]
check(pm.get("level") == 0 and all(h["since"] == 0 for h in pm["heads"]) and mb.load_settings()["maint_seen"][HOST] == 0, "après l'entretien : compteurs à zéro, niveau oublié")
P._maint({"command": "maint_watch", "on": False})
check(mb.load_settings()["maint_watch"] is False, "case de la fenêtre : veille coupée")
P._maint({"command": "maint_watch", "on": True})

# 4. une impression
w = mb.PrintWatch()
mb.snapshot_jpeg = lambda h: None
U["state"] = "standby"; w.step(HOST)
U["state"] = "printing"; w.step(HOST)
check(w.begin[HOST].get("sw0") == sum(U["sw"]), "départ : compteur de la U1 gardé")
U["sw"][0] += 7; U["sw"][2] += 5
U["state"] = "complete"; w.step(HOST)
last = mb.last_print()
check(last and last.get("changes") == 12, "fin : 12 changements de tête dans le résumé (%s)" % (last and last.get("changes")))
rows = mb.maint_log_rows(HOST)
check(rows and rows[-1]["n"] == 12 and rows[-1]["file"] == "cube.gcode", "journal head_changes.json")
check(mb.maint_payload(HOST)["prints"][0]["n"] == 12, "fenêtre : dernières impressions")
w2 = mb.PrintWatch()
U["state"] = "printing"; w2.step(HOST)              # OrcaSlicer ouvert pendant une impression
U["state"] = "complete"; w2.step(HOST)
check(mb.last_print().get("changes") is None, "impression déjà commencée à l'ouverture : pas de compte faux")
U["fw"] = False
w3 = mb.PrintWatch(); U["state"] = "standby"; w3.step(HOST); U["state"] = "printing"; w3.step(HOST); U["state"] = "complete"; w3.step(HOST)
check(mb.last_print().get("changes") is None, "ancien firmware : impression sans compte, sans erreur")
U["fw"] = True

# 5. textes
mb._LANG["v"] = "en"
check(mb.tr("Entretien des têtes bientôt") == "Head maintenance soon", "anglais")
for L, want in (("de", "Wartung der Köpfe bald fällig"), ("zh", "即将需要维护工具头"), ("es", "Mantenimiento de los cabezales pronto"),
                ("it", "Manutenzione delle testine presto"), ("ja", "まもなくヘッドのメンテナンス")):
    mb._LANG["v"] = L
    check(mb.tr("Entretien des têtes bientôt") == want, "texte en " + L)
mb._LANG["v"] = "fr"
check(tuple(map(int, mb.VERSION.split("."))) >= (0, 71, 0), "version 0.71.0 ou plus")
print("ECHECS", fails)
sys.exit(1 if fails else 0)
