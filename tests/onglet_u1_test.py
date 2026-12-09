"""0.68.0 (onglet_u1.py) : onglet « U1 », résumé de fin d'impression, notifications.
1. Python avec une fausse U1 (Moonraker + multiACE) : têtes (multiACE, U1 seule), données de l'onglet (têtes, plateau,
   résumé, photo une fois), « Masquer », pas d'adresse, réglages par /print-control comme « Caméra en grand ».
2. PrintWatch : départ (poids des bobines), pause, fin (résumé : durée, filament, échanges prévus, grammes par bobine,
   photo), pas de notification au démarrage d'OrcaSlicer, Klipper en erreur, option coupée, lumière éteinte à la fin.
3. Notification Windows : structure NOTIFYICONDATAW (976 octets), appels Win32 (avec un faux ctypes), « Essayer ».
4. Enregistrement de l'onglet, option « Me prévenir à la fin de l'impression » (fenêtre Options, Chrome).
5. Page de l'onglet (Chrome) : étiquettes des têtes, tête active, tête pas utilisée, vide, résumé, photo en grand,
   « Masquer », « Têtes », sans adresse, anglais sans français, fenêtre étroite."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, json, os, re, sys, tempfile, time, types, threading, http.server, base64, ctypes
S0 = tempfile.mkdtemp()
NOTES = []
ui = types.SimpleNamespace(NotificationLevel=types.SimpleNamespace(RegularNotificationLevel="R", WarningNotificationLevel="W"),
                           push_notification=lambda lv, text, *a: NOTES.append((lv, text)))
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0), ui=ui))
sp = importlib.util.spec_from_file_location("mb", "/home/claude/prive/multiace_bridge_any.py"); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1

JPG = base64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////wgALCAABAAEBAREA/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPxA=")
JPG_DARK = JPG + b"\x00DARK"
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
MA = copy.deepcopy(FIX)
MA["toolheads"] = [
    {"idx": 0, "name": "T0", "ace": 0, "slot": 2, "filament_detected": True, "filament_at_extruder": True, "color": "#e6dec4", "material": "PLA",
     "subtype": "Basic", "brand": "Polymaker", "head_source_known": True, "manual": False, "feeder": False},
    {"idx": 1, "name": "T1", "ace": None, "slot": None, "filament_detected": True, "filament_at_extruder": True, "color": "#7A4A1E", "material": "PETG",
     "subtype": "HF", "brand": "", "head_source_known": True, "manual": False, "feeder": True},
    {"idx": 2, "name": "T2", "ace": 1, "slot": 0, "filament_detected": False, "filament_at_extruder": False, "color": "#000000", "material": "PLA",
     "subtype": "Basic", "brand": "", "head_source_known": True, "manual": False, "feeder": False},
    {"idx": 3, "name": "T3", "ace": 1, "slot": 1, "filament_detected": True, "filament_at_extruder": True, "color": "#22aa44", "material": "PLA",
     "subtype": "Basic", "brand": "", "head_source_known": False, "manual": False, "feeder": False}]
MA["spools"] = {"31": {"id": "31", "label": "PLA 10", "material": "PLA", "color": "E6DEC4", "vendor": "Polymaker", "weight_g": 472.0, "weight_initial_g": 750},
                "39": {"id": "39", "label": "PETG 3", "material": "PETG", "color": "7A4A1E", "vendor": "JAYO", "weight_g": 192.1, "weight_initial_g": 1000},
                "40": {"id": "40", "label": "", "material": "PLA", "color": "22AA44", "vendor": "", "weight_g": 300.0, "weight_initial_g": 1000}}
MA["spool_binding"] = {"0_2": "31", "h1": "39", "1_1": "40"}
MO = {"toolhead": {"extruder": "extruder1"},
      "extruder": {"temperature": 214.6, "target": 220}, "extruder1": {"temperature": 239.9, "target": 240},
      "extruder2": {"temperature": 25.0, "target": 0}, "extruder3": {"temperature": 150.2, "target": 160},
      "heater_bed": {"temperature": 70.2, "target": 70},
      "print_stats": {"state": "printing", "filename": "Boite.gcode", "print_duration": 4000, "filament_used": 12345.0, "message": "",
                      "info": {"current_layer": 10, "total_layer": 100}},
      "display_status": {"progress": 0.3}, "virtual_sdcard": {"progress": 0.3},
      "webhooks": {"state": "ready", "state_message": "Printer is ready"},
      "print_task_config": {"filament_vendor": ["Snapmaker", "NONE", "Generic", "NONE"], "filament_type": ["PLA", "NONE", "PETG", "NONE"],
                            "filament_sub_type": ["Matte", "NONE", "Basic", "NONE"],
                            "filament_color_rgba": ["F5A524FF", "FFFFFFFF", "1E50C8FF", "FFFFFFFF"],
                            "filament_exist": [True, False, True, True], "extruders_used": [True, True, False, False], "end_led_turn_off": False}}
PC = {"speed_factor": 100.0, "extrude_factor": 100.0, "fan": 80.0, "light": 100.0, "detection": False,
      "enclosure": {"temp": 38.4, "attached": False}, "nozzle": {"temp": 218.2, "target": 220}, "bed": {"temp": 60.1, "target": 60}, "state": "printing"}
LIM = {"ranges": {}, "babystep": {"step": 0.05, "total": 0.5, "used": 0.0}}
W = {"noma": False, "dark": False}
calls = []
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body, ctype="application/json"):
        raw = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*"); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        path = self.path.replace("/multiace/api/", "/api/", 1)
        calls.append(("GET", path))
        if path.startswith("/webcam/snapshot.jpg"): return self._send(200, JPG_DARK if W["dark"] else JPG, "image/jpeg")
        if path.startswith("/api/"):
            if W["noma"]: return self._send(404, {"detail": "Not Found"})
            if path.startswith("/api/state"): return self._send(200, MA)
            if path.startswith("/api/print-control/limits"): return self._send(200, LIM)
            if path.startswith("/api/print-control"): return self._send(200, PC)
            return self._send(404, {"detail": "Not Found"})
        if path.startswith("/printer/objects/query"):
            q = path.split("?", 1)[1] if "?" in path else ""
            out = {}
            for part in q.split("&"):
                name, _, attrs = part.partition("=")
                obj = MO.get(name)
                if obj is None: continue
                out[name] = {k: v for k, v in obj.items() if not attrs or k in attrs.split(",")}
            return self._send(200, {"result": {"status": out}})
        if path.startswith("/server/files/metadata"): return self._send(200, {"result": {"estimated_time": 9000}})
        return self._send(404, {"detail": "Not Found"})
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); body = json.loads(self.rfile.read(n) or b"{}") if n else {}
        calls.append(("POST", self.path.replace("/multiace/api/", "/api/", 1), body))
        return self._send(200, {"ok": True, "verb": body.get("verb"), "applied": body.get("value")})
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
HOST = "127.0.0.1:%d" % srv.server_address[1]
HOSTV = {"h": HOST}
mb.effective_host = lambda explicit="": HOSTV["h"]
WIN = []
mb.win_notify = lambda title, text: WIN.append((title, text)) or False

# ---------------------------------------------------------------- 1. têtes et données de l'onglet
st = mb.MultiAce(HOST).state()
heads = mb.tab_heads(mb.u1_query(HOST, mb.TAB_OBJS), st)
h0, h1, h2, h3 = heads
check(len(heads) == 4 and h0["src"] == "ace" and (h0["ace"], h0["slot"]) == (0, 2) and h0["color"] == "#E6DEC4" and h0["name"] == "Crème"
      and h0["mat"] == "PLA" and h0["brand"] == "Polymaker" and h0["spool"] == {"label": "PLA 10", "g": 472.0, "g0": 750.0}
      and h0["temp"] == 214.6 and h0["target"] == 220.0 and h0["active"] is False and h0["used"] is True,
      "multiACE : T1 sur ACE 1 voie 3, Crème PLA Polymaker, bobine PLA 10 (472 / 750 g), 214,6 / 220 °C %s" % h0)
check(h1["src"] == "feeder" and h1["spool"]["label"] == "PETG 3" and h1["brand"] == "JAYO" and h1["active"] is True and h1["sub"] == "HF",
      "multiACE : T2 chargeur latéral, bobine liée à la tête (h1), marque de la bobine, tête active %s" % h1)
check(h2["loaded"] is False and h2["used"] is False, "multiACE : T3 vide, pas utilisée par l'impression %s" % h2)
check(h3["loaded"] is True and h3["unknown"] is True, "multiACE : T4 filament que multiACE ne reconnaît plus -> « inconnu »")
u = mb.tab_heads(mb.u1_query(HOST, mb.TAB_OBJS), None)
check(u[0]["src"] == "u1" and u[0]["color"] == "#F5A524" and u[0]["mat"] == "PLA" and u[0]["sub"] == "Matte" and u[0]["brand"] == "Snapmaker"
      and u[1]["loaded"] is False and u[1]["brand"] == "" and u[2]["color"] == "#1E50C8" and u[2]["name"] == "Bleu" and "spool" not in u[0],
      "U1 seule : marque, matière, couleur lues par la U1 (print_task_config), « NONE » enlevé, tête vide %s" % u[:2])
MO["print_task_config"]["filament_vendor"][0] = 'Evil<script>"x'
u = mb.tab_heads(mb.u1_query(HOST, mb.TAB_OBJS), None)
check("<" not in u[0]["brand"] and '"' not in u[0]["brand"], "texte de la U1 nettoyé (%r)" % u[0]["brand"])
MO["print_task_config"]["filament_vendor"][0] = "Snapmaker"

class FakePage:
    def __init__(self): self.got = []
    def post_message(self, d): self.got.append(json.loads(json.dumps(d)))
PG = FakePage(); TAB = mb.U1TabPage(); TAB._mb_feed = mb.U1TabFeed(PG)
def tab(m, wait=0.8):
    PG.got.clear(); calls.clear(); TAB.on_message(m); time.sleep(wait); return list(PG.got)
d = [x for x in tab({"command": "ready"}) if x.get("command") == "data"]
check(d and d[-1]["ma"] is True and len(d[-1]["heads"]) == 4 and d[-1]["u1t"] == {"bed": [70.2, 70.0]} and d[-1]["prog"]["state"] == "printing"
      and d[-1]["pc"]["nozzle"]["temp"] == 218.2 and "last" not in d[-1], "onglet : données (têtes, plateau, avancement, /print-control), pas de résumé")
# résumé gardé : photo envoyée une fois
p, pj = mb._last_paths()
open(pj, "wb").write(JPG)
mb.write_json_atomic(p, {"id": "111", "host": HOST, "file": "Boite.gcode", "result": "completed", "end": 1, "dur": 3600, "fil_mm": 5000.0,
                         "swaps": 3, "spools": [], "photo": True, "msg": "", "name": ""})
MO["print_stats"]["state"] = "complete"
d = [x for x in tab({"command": "refresh"}) if x.get("command") == "data"]
check(d and d[-1]["last"]["id"] == "111" and d[-1]["photo"].startswith("data:image/jpeg;base64,") and base64.b64decode(d[-1]["photo"].split(",", 1)[1]) == JPG,
      "onglet : résumé de la dernière impression et sa photo")
d = [x for x in tab({"command": "refresh"}) if x.get("command") == "data"]
check(d and "photo" not in d[-1] and d[-1]["last"]["id"] == "111", "onglet : photo envoyée une seule fois")
d = [x for x in tab({"command": "ready"}) if x.get("command") == "data"]
check(d and d[-1].get("photo", "").startswith("data:"), "onglet rechargé (ready) : photo renvoyée")
tab({"command": "sum_hide", "id": "111"}, 0.1)
check(mb.last_print()["hidden"] is True, "« Masquer » : gardé sur le PC")
d = [x for x in tab({"command": "close"}, 0.2)]
check(not d, "onglet : « close » ignoré (un onglet ne se ferme pas)")
x = tab({"command": "pc", "verb": "fan", "value": 50})
check(("POST", "/api/print-control", {"verb": "fan", "value": 50.0}) in calls and any(m.get("command") == "pc_done" and m.get("ok") for m in x),
      "onglet : réglage en direct par /print-control, comme « Caméra en grand »")
W["noma"] = True; mb._MA_CACHE.clear()
d = [x for x in tab({"command": "refresh"}) if x.get("command") == "data"]
check(d and d[-1]["ma"] is False and d[-1]["heads"][0]["src"] == "u1" and d[-1].get("nopc"), "onglet sans multiACE : têtes lues sur la U1, pas de /print-control")
W["noma"] = False; mb._MA_CACHE.clear()
HOSTV["h"] = ""
d = tab({"command": "refresh"})
check(d == [{"command": "nohost"}], "onglet sans adresse de U1 : « nohost »")
HOSTV["h"] = HOST
check(mb.BigCamWindow().extra("h", None, {"a": 1}) == {"a": 1}, "« Caméra en grand » : crochet extra sans effet")

# ---------------------------------------------------------------- 2. PrintWatch
NOTES.clear(); WIN.clear()
os.remove(p)
w = mb.PrintWatch()
MO["print_stats"].update(state="printing", filename="Boite.gcode", print_duration=100, filament_used=100.0)
w.step(HOST)
check(not NOTES and not WIN and w.begin[HOST]["late"] is True, "1er passage pendant une impression : pas de notification, départ « en retard »")
MO["print_stats"]["state"] = "complete"; w.step(HOST)
check(mb.last_print()["spools"] == [] and len(WIN) == 1, "fin d'une impression commencée avant OrcaSlicer : résumé sans grammes par bobine")
NOTES.clear(); WIN.clear(); os.remove(p)
w = mb.PrintWatch()
MO["print_stats"].update(state="standby", filename="", print_duration=0, filament_used=0.0)
w.step(HOST)
mb.remember_strip("Benchy multi.gcode", {"seg": [[0, "#E6DEC4"], [0.3, "#7A4A1E"]], "sw": [[0.3, 1, "#7A4A1E"], [0.6, 0, "#E6DEC4"], [0.8, 1, "#7A4A1E"]], "t": 5000})
MO["print_stats"].update(state="printing", filename="Benchy multi.gcode", print_duration=5, filament_used=10.0)
w.step(HOST)
check(w.begin[HOST]["spools"] == {"31": 472.0, "39": 192.1, "40": 300.0} and not w.begin[HOST]["late"], "départ : poids des bobines de multiACE gardés")
MO["print_stats"]["state"] = "paused"; MO["print_stats"]["message"] = "Filament runout on T2"; w.step(HOST)
check(WIN and WIN[-1][0] == "Impression en pause" and "Benchy multi.gcode" in WIN[-1][1] and "runout" in WIN[-1][1]
      and NOTES and NOTES[-1][0] == "W", "pause : notification Windows et OrcaSlicer (avertissement) %s" % WIN[-1:])
MO["print_stats"].update(state="printing", message="")
w.step(HOST)
MA["spools"]["31"]["weight_g"] = 440.0; MA["spools"]["39"]["weight_g"] = 180.0
MO["print_stats"].update(state="complete", print_duration=7380, filament_used=24680.0)
n0 = len(WIN); w.step(HOST)
L = mb.last_print()
check(L and L["result"] == "completed" and L["file"] == "Benchy multi.gcode" and L["dur"] == 7380 and L["fil_mm"] == 24680.0 and L["swaps"] == 3
      and L["spools"] == [{"label": "PLA 10", "color": "#E6DEC4", "g": 32.0}, {"label": "PETG 3", "color": "#7A4A1E", "g": 12.1}] and L["photo"] is True
      and open(mb._last_paths()[1], "rb").read() == JPG,
      "fin : résumé (durée, filament, 3 échanges prévus, grammes par bobine, photo) %s" % {k: L.get(k) for k in ("result", "swaps", "spools")})
check(len(WIN) == n0 + 1 and WIN[-1][0] == "Impression terminée" and WIN[-1][1] == "Benchy multi.gcode · 2 h 03" and NOTES[-1] == ("R", "Impression terminée · Benchy multi.gcode · 2 h 03"),
      "fin : notification « Impression terminée · fichier · durée » %s %s" % (WIN[-1:], NOTES[-1:]))
# annulée, puis erreur, Klipper
MO["print_stats"].update(state="printing", filename="Clip.gcode"); w.step(HOST)
MO["print_stats"]["state"] = "cancelled"; w.step(HOST)
check(mb.last_print()["result"] == "cancelled" and WIN[-1][0] == "Impression annulée", "annulée : résumé et notification")
MO["print_stats"].update(state="printing", filename="Clip.gcode"); w.step(HOST)
MO["print_stats"].update(state="error", message="Heater extruder not heating at expected rate"); w.step(HOST)
check(mb.last_print()["result"] == "error" and "not heating" in mb.last_print()["msg"] and WIN[-1][0] == "Impression arrêtée par une erreur" and NOTES[-1][0] == "W",
      "erreur : résumé avec le message, notification d'avertissement")
MO["webhooks"].update(state="shutdown", state_message="MCU 'mcu' shutdown: Timer too close"); w.step(HOST)
check(WIN[-1][0] == "La U1 signale une erreur" and "Timer too close" in WIN[-1][1], "Klipper arrêté : notification")
n0 = len(WIN); w.step(HOST)
check(len(WIN) == n0, "Klipper toujours arrêté : pas de 2e notification")
MO["webhooks"].update(state="ready", state_message="Printer is ready"); MO["print_stats"].update(state="standby", message=""); w.step(HOST)
# option coupée
s = mb.load_settings(); check(s.get("notify") is True, "option « notify » cochée par défaut")
s["notify"] = False; mb.save_settings(s)
n0 = len(WIN); MO["print_stats"].update(state="printing", filename="Calme.gcode"); w.step(HOST); MO["print_stats"]["state"] = "complete"; w.step(HOST)
check(len(WIN) == n0 and mb.last_print()["file"] == "Calme.gcode", "option coupée : pas de notification, résumé gardé quand même")
s = mb.load_settings(); s["notify"] = True; mb.save_settings(s)
# lumière éteinte à la fin : la photo prise pendant l'impression
MO["print_task_config"]["end_led_turn_off"] = True
MO["print_stats"].update(state="printing", filename="Nuit.gcode"); w.step(HOST)
w.step(HOST)
check(w.shot.get(HOST) and w.shot[HOST][1] == JPG, "lumière éteinte à la fin : photo gardée pendant l'impression")
W["dark"] = True; MO["print_stats"]["state"] = "complete"; w.step(HOST)
check(open(mb._last_paths()[1], "rb").read() == JPG, "lumière éteinte à la fin : le résumé garde la photo prise pendant l'impression")
W["dark"] = False; MO["print_task_config"]["end_led_turn_off"] = False
# ensure() : un seul fil
mb._STOP.clear(); w2 = mb.PrintWatch(); w2.ensure(); t1 = w2._thread; w2.ensure()
check(t1 is w2._thread and t1.is_alive(), "PrintWatch.ensure : un seul fil")

# ---------------------------------------------------------------- 3. notification Windows
check(ctypes.sizeof(mb._nid_struct(ctypes.c_uint16)) == 976, "NOTIFYICONDATAW : 976 octets (Windows 64 bits)")
LOG = []
class Fn:
    def __init__(self, name, ret): self.name, self.ret, self.argtypes, self.restype = name, ret, None, None
    def __call__(self, *a):
        LOG.append((self.name, a)); return self.ret(*a) if callable(self.ret) else self.ret
class Dll:
    def __init__(self, name, rets): self._n = name; self._r = rets; self._f = {}
    def __getattr__(self, k):
        if k.startswith("_"): raise AttributeError(k)
        if k not in self._f: self._f[k] = Fn(k, self._r.get(k, 1))
        return self._f[k]
def buf_fill(h, b, n):
    b.value = "C:\\Program Files\\OrcaSlicer\\orca-slicer.exe"; return 40
SEEN = {}
def notify_call(op, ref):
    nid = ref._obj; SEEN.setdefault(op, []).append((nid.uFlags, nid.szInfoTitle, nid.szInfo, nid.dwInfoFlags, nid.cbSize, nid.hWnd)); return 1
DLLS = {"user32": Dll("user32", {"CreateWindowExW": 4242, "LoadIconW": 77}), "shell32": Dll("shell32", {"ExtractIconW": 9999, "Shell_NotifyIconW": notify_call}),
        "kernel32": Dll("kernel32", {"GetModuleHandleW": 5, "GetModuleFileNameW": buf_fill})}
FCT = types.SimpleNamespace(**{k: getattr(ctypes, k) for k in ("c_void_p", "c_wchar", "c_wchar_p", "c_uint32", "c_int", "POINTER", "byref", "sizeof", "create_unicode_buffer", "Structure")})
FCT.WinDLL = lambda name: DLLS[name]
ok = mb._win_balloon("Impression terminée", "Benchy · 2 h 03", wait=0.01, ctypes_mod=FCT)
names = [n for n, a in LOG]
check(ok and names[0] == "CreateWindowExW" and LOG[0][1][1] == "STATIC" and LOG[0][1][8].value == ctypes.c_void_p(-3).value
      and SEEN.get(0) and SEEN.get(2) and names[-1] == "DestroyWindow" and "DestroyIcon" in names,
      "Win32 : fenêtre message seulement, NIM_ADD puis NIM_DELETE, icône et fenêtre détruites %s" % names)
f0 = SEEN[0][0]
check(f0[0] == 0x16 and f0[1] == "Impression terminée" and f0[2] == "Benchy · 2 h 03" and f0[3] == 0x24 and f0[5] == 4242,
      "Win32 : titre, texte, icône d'OrcaSlicer (NIIF_USER | NIIF_LARGE_ICON) %s" % (f0[:4],))
LOG.clear(); SEEN.clear(); DLLS["shell32"]._r["ExtractIconW"] = 1; DLLS["shell32"]._f.clear()
mb._win_balloon("T", "x", wait=0.01, ctypes_mod=FCT)
check(SEEN[0][0][3] == 0x1 and "LoadIconW" in [n for n, a in LOG] and "DestroyIcon" not in [n for n, a in LOG],
      "Win32 : sans icône d'OrcaSlicer, icône « information » de Windows (pas détruite)")
LOG.clear(); DLLS["user32"]._r["CreateWindowExW"] = 0; DLLS["user32"]._f.clear()
check(mb._win_balloon("T", "x", wait=0.01, ctypes_mod=FCT) is False and not [n for n, a in LOG if n == "Shell_NotifyIconW"], "Win32 : pas de fenêtre -> rien")
win_real = mb.__dict__.get("win_notify")
mb.win_notify = lambda t, x: False
ok, text = mb.notify_test()
check(ok and "pas de notification Windows" in text and NOTES[-1][1].startswith("multiACE Bridge : notification d’essai"), "« Essayer » hors Windows : OrcaSlicer seulement (%s)" % text)
mb.win_notify = lambda t, x: True
ok, text = mb.notify_test()
check(ok and "en bas à droite" in text and "Ne pas déranger" in text, "« Essayer » sous Windows : texte d'aide (%s)" % text)

# ---------------------------------------------------------------- 4. enregistrement, option
src = open("/home/claude/prive/multiace_bridge_any.py", encoding="utf-8").read()
i, j = src.index("orca.register_capability(U1TabPage)"), src.index("orca.register_capability(MultiAcePage)")
check(i < j and "_WATCH.ensure()" in src[src.index("def start_soon():"):src.index("def auto_open_panel():")], "onglet U1 enregistré (avant multiACE), PrintWatch lancé au démarrage")
check(TAB.get_name() == "U1" and TAB.get_icon().endswith(".svg") and os.path.isfile(TAB.get_icon()) and "<svg" in open(TAB.get_icon()).read(), "onglet : nom « U1 », icône")
check("notify" in mb.SETUP_OPTS and 'opt("notify"' in mb.DEPART_PAGE, "option dans les réglages de départ / Options")
POSTED = []
SW = mb.SetupWindow(); SW._post = lambda d: POSTED.append(d)
SW.on_message({"a": "notify_test"})
check(POSTED and POSTED[-1]["type"] == "ntest" and POSTED[-1]["ok"] is True, "Options : « notify_test » -> réponse ntest")

# ---------------------------------------------------------------- 5. page de l'onglet (Chrome)
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).display!=='none'&&!e.closest('[hidden]')}", s)
send = lambda pg, m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
posts = lambda pg: pg.evaluate("window.__p")
MO["print_stats"].update(state="printing", filename="Benchy multi.gcode", print_duration=1680)
st = mb.MultiAce(HOST).state()
HEADS = mb.tab_heads(mb.u1_query(HOST, mb.TAB_OBJS), st)
PROG = {"state": "printing", "file": "Benchy multi.gcode", "p": 0.49, "elapsed": 1680, "layer": 43, "layers": 192, "est": 3400,
        "strip": {"seg": [[0, "#E6DEC4"], [0.3, "#7A4A1E"]], "sw": [[0.3, 1, "#7A4A1E"], [0.6, 0, "#E6DEC4"]]}}
DATA = {"command": "data", "host": HOST, "origin": "http://" + HOST, "name": "", "prog": PROG, "pc": copy.deepcopy(PC), "lim": LIM,
        "heads": HEADS, "ma": True, "u1t": {"bed": [70.2, 70.0]}}
LAST = {"id": "222", "name": "", "file": "Benchy multi.gcode", "result": "completed", "end": int(time.time()) - 600, "dur": 7380, "fil_mm": 24680.0,
        "msg": "", "swaps": 3, "spools": [{"label": "PLA 10", "color": "#E6DEC4", "g": 32.0}, {"label": "PETG 3", "color": "#7A4A1E", "g": 12.1}], "hidden": False}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    # Options : « Me prévenir à la fin de l'impression » et « Essayer »
    html = mb.DEPART_PAGE.replace("__VERSION__", mb.VERSION).replace("__DATA__", json.dumps(mb.SetupWindow().data()).replace("</", "<\\/"))
    open("/home/claude/testdata/u1tab_opts.html", "w").write(html.replace("<head>", "<head>" + FAKE, 1))
    pg = br.new_page(viewport={"width": 640, "height": 1400}); pg.goto("file:///home/claude/testdata/u1tab_opts.html"); time.sleep(0.4)
    box = pg.locator('[data-o="notify"]')
    check(box.count() == 1 and box.is_checked() and "Le PC doit rester allumé" in pg.locator('.opt:has([data-o="notify"])').inner_text(),
          "Options : case cochée, phrase « Le PC doit rester allumé »")
    pg.evaluate("window.__p.length=0"); pg.click("#ntest"); time.sleep(0.2)
    check({"a": "notify_test"} in posts(pg) and box.is_checked() and "Envoi de la notification" in pg.inner_text("#note"), "Options : « Essayer » -> notify_test, la case ne bouge pas")
    send(pg, {"type": "ntest", "ok": True, "text": "Notification envoyée : test"}); time.sleep(0.1)
    check("Notification envoyée : test" in pg.inner_text("#note"), "Options : réponse affichée")
    pg.locator('.opt:has([data-o="notify"])').screenshot(path="/home/claude/prive/test/shots/u1tab_option_fr.png")
    pg.close()
    for lang in ("fr", "en"):
        mb._LANG["v"] = lang
        page = mb.i18n_page(mb.U1TAB_PAGE).replace("<head>", "<head>" + FAKE, 1)
        mb._LANG["v"] = "fr"
        open("/home/claude/testdata/u1tab_%s.html" % lang, "w").write(page)
        pg = br.new_page(viewport={"width": 1600, "height": 900}); pg.goto("file:///home/claude/testdata/u1tab_%s.html" % lang); time.sleep(0.3)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        check(any(x.get("command") == "ready" for x in posts(pg)), "%s : la page demande ses données (ready)" % lang)
        send(pg, DATA); time.sleep(1.2)
        txt = pg.inner_text("body")
        cards = pg.locator("#heads .hd")
        if lang == "fr":
            check(cards.count() == 4 and "Crème · PLA" in cards.nth(0).inner_text() and "Polymaker · MMU 1 · slot 3" in cards.nth(0).inner_text()
                  and "PLA 10 · 440 g restants" in cards.nth(0).inner_text() and "215 / 220 °C" in cards.nth(0).inner_text(),
                  "fr : T1 : Crème · PLA, Polymaker · MMU 1 · slot 3, PLA 10 · 472 g restants, 215 / 220 °C (%s)" % cards.nth(0).inner_text().replace("\n", " | "))
            check("tête active" in cards.nth(1).inner_text() and "chargeur latéral" in cards.nth(1).inner_text() and "PETG HF" in cards.nth(1).inner_text()
                  and "act" in cards.nth(1).get_attribute("class"), "fr : T2 tête active, chargeur latéral, PETG HF")
            check("vide" in cards.nth(2).inner_text() and "pas utilisée" in cards.nth(2).inner_text() and "off" in cards.nth(2).get_attribute("class"),
                  "fr : T3 vide, pas utilisée (grisée)")
            check("filament inconnu" in cards.nth(3).inner_text() and "restants" not in cards.nth(3).inner_text(), "fr : T4 filament inconnu, sans bobine affichée")
            check(pg.evaluate("getComputedStyle(document.getElementById('enc')).display") == "none", "fr : pas de capot branché : bloc Capot vraiment caché")
            lv, sd = pg.evaluate("document.getElementById('live').getBoundingClientRect().top"), pg.evaluate("document.getElementById('heads').getBoundingClientRect().bottom")
            check(lv > sd, "fr : « LIVE » ne passe pas sous les étiquettes")
            check(vis(pg, "#progBox") and "49 %" in pg.inner_text("#progBox") and not vis(pg, "#sum"), "fr : pendant l'impression : barre de progression, pas de résumé")
            hb, pb = pg.evaluate("document.getElementById('heads').getBoundingClientRect().bottom"), pg.evaluate("document.getElementById('progBox').getBoundingClientRect().top")
            sl = pg.evaluate("document.getElementById('side').getBoundingClientRect().left"); hr = pg.evaluate("document.getElementById('heads').getBoundingClientRect().right")
            check(hb < pb and hr <= sl, "fr : étiquettes en haut, sans chevaucher la barre ni les commandes")
            pg.screenshot(path="/home/claude/prive/test/shots/u1tab_fr.png")
            pg.click("#hdt"); time.sleep(0.1)
            check(not vis(pg, "#heads") and pg.get_attribute("#hdt", "aria-pressed") == "false", "fr : « Têtes » masque les étiquettes")
            pg.click("#hdt"); time.sleep(0.1)
            # fin d'impression : résumé
            d2 = copy.deepcopy(DATA); d2["prog"] = {"state": "complete"}; d2["pc"]["state"] = "complete"; d2["last"] = LAST; d2["photo"] = "data:image/jpeg;base64," + base64.b64encode(JPG).decode()
            for hh in d2["heads"]: hh.pop("used", None)
            send(pg, d2); time.sleep(0.3)
            s_ = pg.inner_text("#sum")
            check(vis(pg, "#sum") and "Terminée" in s_ and "Benchy multi.gcode" in s_ and "fin à" in s_ and "durée d’impression 2 h 03" in s_
                  and "24,7 m de filament" in s_ and "3 échanges de bobine prévus" in s_ and "PLA 10 · 32 g" in s_ and "PETG 3 · 12,1 g" in s_ and vis(pg, "#sph"),
                  "fr : résumé : terminée, fichier, fin, durée, 24,7 m, 3 échanges prévus, grammes par bobine, photo (%s)" % s_.replace("\n", " | "))
            check(pg.locator("#heads .off").count() == 0, "fr : hors impression : aucune tête grisée")
            pg.screenshot(path="/home/claude/prive/test/shots/u1tab_fin_fr.png")
            pg.click("#sph"); time.sleep(0.1)
            check(vis(pg, "#big") and pg.get_attribute("#bigimg", "src").startswith("data:image/jpeg"), "fr : clic sur la photo : en grand")
            pg.keyboard.press("Escape"); time.sleep(0.1)
            check(not vis(pg, "#big"), "fr : Échap ferme la photo")
            d3 = copy.deepcopy(d2); d3.pop("photo"); d3["last"] = dict(LAST, result="error", msg="Heater extruder not heating", swaps=0, spools=[]); send(pg, d3); time.sleep(0.2)
            s_ = pg.inner_text("#sum")
            check("Arrêtée par une erreur" in s_ and "not heating" in s_ and "aucun échange de bobine prévu" in s_ and vis(pg, "#sph"),
                  "fr : erreur : message, aucun échange prévu, photo gardée (%s)" % s_.replace("\n", " | "))
            d4 = copy.deepcopy(d3); d4["last"]["end"] = int(time.time()) - 3 * 86400; send(pg, d4); time.sleep(0.2)
            check(re.search(r"fin le \d\d/\d\d à \d\d:\d\d", pg.inner_text("#sum")), "fr : fin un autre jour : « fin le 05/12 à 18:42 » (%s)" % pg.inner_text("#sum").replace("\n", " | "))
            pg.evaluate("window.__p.length=0"); pg.click("#shide"); time.sleep(0.1)
            check(not vis(pg, "#sum") and {"command": "sum_hide", "id": "222"} in posts(pg), "fr : « Masquer » -> sum_hide")
            send(pg, d4); time.sleep(0.1)
            check(not vis(pg, "#sum"), "fr : résumé masqué : reste masqué à la donnée suivante (même résumé)")
            send(pg, {"command": "nohost"}); time.sleep(0.2)
            check(vis(pg, "#nohost") and "adresse de ta U1" in pg.inner_text("#nohost") and pg.locator("#heads .hd").count() == 0, "fr : sans adresse : phrase, pas d'étiquettes")
            send(pg, DATA); time.sleep(0.2)
            check(not vis(pg, "#nohost") and pg.locator("#heads .hd").count() == 4, "fr : adresse revenue : la page revient")
            d5 = copy.deepcopy(DATA); d5["pc"] = None; d5["nopc"] = True; send(pg, d5); time.sleep(0.2)
            check("Plateau : 70 / 70 °C" in pg.inner_text("#temps"), "fr : sans /print-control : plateau lu sur la U1 (%s)" % pg.inner_text("#temps"))
            pg.evaluate("window.__p.length=0"); time.sleep(2.3)
            check(any(x.get("command") == "refresh" for x in posts(pg)), "fr : la page redemande ses données (refresh, 2 s)")
            pg.set_viewport_size({"width": 1100, "height": 900}); send(pg, DATA); time.sleep(0.3)
            check(pg.evaluate("getComputedStyle(document.getElementById('heads')).gridTemplateColumns.split(' ').length") == 2, "fr : 1100 px : étiquettes sur 2 colonnes")
            pg.set_viewport_size({"width": 760, "height": 900}); time.sleep(0.3)
            check(vis(pg, "#heads") and pg.evaluate("document.getElementById('heads').getBoundingClientRect().top") >= pg.evaluate("document.getElementById('stage').getBoundingClientRect().bottom") - 1,
                  "fr : fenêtre étroite : étiquettes sous la caméra")
            pg.screenshot(path="/home/claude/prive/test/shots/u1tab_fr_etroit.png", full_page=True)
        else:
            d2 = copy.deepcopy(DATA); d2["prog"] = {"state": "complete"}; d2["pc"]["state"] = "complete"; d2["last"] = LAST
            send(pg, d2); time.sleep(0.4)
            txt = pg.inner_text("body")
            french = [w_ for w_ in ("Crème", "voie", "restants", "tête active", "chargeur", "vide", "inconnu", "Dernière impression", "Terminée", "fin à", "durée", "de filament",
                                    "échanges", "Têtes", "Plateau", "Pris sur") if w_ in txt]
            check(not french and "Cream" in txt and "MMU 1 · slot 3" in txt and "440 g left" in txt and "Last print" in txt and "3 spool swaps planned" in txt
                  and "24.7 m of filament" in txt and "Heads" in txt,
                  "en : aucun texte français (%s) %s" % (french, [w_ for w_ in ("Cream", "MMU 1 · slot 3", "440 g left", "Last print", "3 spool swaps planned", "24.7 m of filament", "Heads") if w_ not in txt]))
            pg.screenshot(path="/home/claude/prive/test/shots/u1tab_en.png")
        check(not errs, "%s : aucune erreur JavaScript %s" % (lang, errs))
        pg.close()
    br.close()
print("\nÉCHECS : %d" % fails)
