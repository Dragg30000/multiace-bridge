"""0.70.0 (alertes.py) : alertes au premier plan, sons, barre des tâches, plusieurs U1 dans les onglets.
1. Réglages : valeurs par défaut, valeurs abîmées nettoyées.
2. Sons : contrôle du fichier (WAV, MP3), copie dans « sons », retour au son de Windows, lecteur (winsound / MCI avec un
   faux ctypes et un faux winsound).
3. PrintWatch sur deux U1 (deux fausses U1) : lecture des deux, pastilles, pause d'une U1 qui n'est pas affichée
   (fenêtre, photo, son, notification nommée), « Surveiller toutes mes U1 » coupée ou U1 décochée, reprise (réglée),
   erreur, Klipper, fin (avec ou sans « Aussi pour les fins »), U1 qui ne répond plus, barre des tâches.
4. Fenêtre d'alerte : Couper le son, Ouvrir le panneau de cette U1 (U1 changée partout, panneau ouvert), J'ai vu,
   fermeture, essais depuis Options, panneau ouvert tout seul (option), 12 alertes au plus.
5. Barre des tâches : ce qui est montré (rouge > jaune > vert, l'impression qui finit d'abord), ITaskbarList3 avec un
   faux objet COM en mémoire (vraie table de fonctions ctypes), fenêtres de Windows avec un faux user32.
6. U1 affichée partout : onglet « U1 » (pastilles, données), onglet « multiACE » (bande + cadre), panneau.
7. Pages dans Chrome : alerte (fr, en), Options › Alertes (sons, U1 surveillées, essais), onglet « U1 » (pastilles),
   onglet « multiACE » avec la vraie interface de multiACE dans le cadre ; 6 langues sans français."""
import base64, copy, ctypes, http.server, importlib.util, json, os, re, sys, tempfile, threading, time, types
S0 = tempfile.mkdtemp()
NOTES, WINS, DOCKS = [], [], []


class FakeWin:
    def __init__(self, **k):
        self.k, self.posts, self.open = k, [], True
        WINS.append(self)

    def post(self, d):
        self.posts.append(json.loads(json.dumps(d)))

    def is_open(self):
        return self.open

    def show(self):
        pass

    def close(self):
        if self.open:
            self.open = False
            cb = self.k.get("on_close")
            if cb:
                cb()


class FakeDock(FakeWin):
    def __init__(self, **k):
        FakeWin.__init__(self, **k)
        WINS.remove(self)
        DOCKS.append(self)

    def hide(self):
        pass


ui = types.SimpleNamespace(NotificationLevel=types.SimpleNamespace(RegularNotificationLevel="R", WarningNotificationLevel="W"),
                           push_notification=lambda lv, text, *a: NOTES.append((lv, text)),
                           create_window=lambda **k: FakeWin(**k), create_dock_panel=lambda **k: FakeDock(**k))


class Cap:
    def __init__(self):
        self.posted = []

    def post_message(self, m):
        self.posted.append(json.loads(json.dumps(m)))


sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=Cap),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0), ui=ui))
sp = importlib.util.spec_from_file_location("mb", "/home/claude/prive/multiace_bridge_any.py"); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
mb.win_notify = lambda title, text: False
fails = 0


def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1


JPG = base64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////wgALCAABAAEBAREA/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPxA=")
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))


def mo():
    return {"print_stats": {"state": "standby", "filename": "", "print_duration": 0, "filament_used": 0.0, "message": "",
                            "info": {"current_layer": None, "total_layer": None}},
            "display_status": {"progress": 0.0}, "virtual_sdcard": {"progress": 0.0},
            "webhooks": {"state": "ready", "state_message": "Printer is ready"},
            "print_task_config": {"end_led_turn_off": False}}


U = {}


def server(name):
    S = {"mo": mo(), "down": False, "calls": []}

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, ctype="application/json"):
            raw = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(raw)))
            self.end_headers(); self.wfile.write(raw)

        def do_GET(self):
            S["calls"].append(self.path)
            if S["down"]:
                return self._send(503, {"error": "down"})
            p = self.path.replace("/multiace/api/", "/api/", 1)
            if p.startswith("/webcam/snapshot.jpg"):
                return self._send(200, JPG, "image/jpeg")
            if p.startswith("/api/version"):
                return self._send(200, {"web": "2.00"})
            if p.startswith("/api/state"):
                return self._send(200, FIX)
            if p.startswith("/printer/objects/query"):
                q = p.split("?", 1)[1] if "?" in p else ""
                out = {}
                for part in q.split("&"):
                    nm, _, attrs = part.partition("=")
                    obj = S["mo"].get(nm)
                    if obj is not None:
                        out[nm] = {k: v for k, v in obj.items() if not attrs or k in attrs.split(",")}
                return self._send(200, {"result": {"status": out}})
            if p.startswith("/server/files/metadata"):
                return self._send(200, {"result": {"estimated_time": 9000}})
            return self._send(404, {"detail": "Not Found"})

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            self.rfile.read(n)
            return self._send(200, {"ok": True})
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    S["host"] = "127.0.0.1:%d" % srv.server_address[1]
    U[name] = S
    return S


A, B = server("A"), server("B")
HA, HB = A["host"], B["host"]

# ---------------------------------------------------------------- 1. réglages
st = mb.load_settings()
check(st["alert_win"] is True and st["alert_end"] is False and st["sound_on"] is True and st["sound_repeat"] is True
      and st["auto_open_err"] is False and st["taskbar"] is True and st["watch_all"] is True and st["watch_skip"] == []
      and st["sound_done"] == st["sound_err"] == st["sound_done_f"] == st["sound_err_f"] == "",
      "réglages par défaut : fenêtre oui, fins non, sons oui, répétition oui, panneau auto non, barre oui, toutes les U1 oui")
raw = dict(json.load(open(mb._settings_path())) if os.path.exists(mb._settings_path()) else {})
raw.update(alert_win="oui", sound_done_f="../../x.exe", sound_done="<b>x", sound_err_f="erreur.mp3", sound_err='a<"b>.mp3',
           watch_skip=["pas une ip !!", 12, "http://%s/x" % HB])
mb.write_json_atomic(mb._settings_path(), raw)
st = mb.load_settings()
check(st["alert_win"] is True and st["sound_done_f"] == "" and st["sound_done"] == "" and st["sound_err_f"] == "erreur.mp3"
      and st["sound_err"] == "ab.mp3" and st["watch_skip"] == [HB],
      "réglages abîmés nettoyés (fichier de son hors de « sons » refusé, nom sans balise, adresses nettoyées) %s" % {k: st[k] for k in ("sound_done_f", "sound_err", "watch_skip")})
st.update(printers=[{"host": HA, "name": "Atelier", "nozzles": ["", "", "", ""]}, {"host": HB, "name": "Bureau", "nozzles": ["", "", "", ""]}],
          host=HA, watch_skip=[], sound_err="", sound_err_f="")
mb.save_settings(st)
check(mb.multi_u1() and mb.u1_name(HB) == "Bureau", "deux U1 : Atelier (affichée) et Bureau")

# ---------------------------------------------------------------- 2. sons
WAV = b"RIFF" + (36).to_bytes(4, "little") + b"WAVEfmt " + b"\x00" * 24
MP3 = b"ID3\x04\x00\x00\x00\x00\x00\x00" + b"\x00" * 20
check(mb.sound_check("bip.wav", WAV) == ("wav", "") and mb.sound_check("bip.MP3", MP3) == ("mp3", "")
      and mb.sound_check("x.mp3", b"\xff\xfb\x90\x00" + b"\x00" * 9)[0] == "mp3",
      "contrôle : WAV (RIFF/WAVE), MP3 (ID3 ou trame)")
check(mb.sound_check("x.txt", WAV)[0] is None and mb.sound_check("faux.wav", b"hello world!")[0] is None
      and mb.sound_check("faux.mp3", b"hello")[0] is None and mb.sound_check("vide.wav", b"")[0] is None
      and mb.sound_check("gros.wav", b"RIFF0000WAVE" + b"\x00" * (2 << 20))[1] == "Fichier trop gros (2 Mo au plus).",
      "contrôle : autre extension, faux WAV / MP3, vide, plus de 2 Mo refusés")
ok, name = mb.sound_save("err", "C:\\Sons\\alarme <atelier>.mp3", MP3.hex())
p = mb.sound_file("err")
check(ok and name == "alarme atelier.mp3" and p.endswith(os.path.join("sons", "erreur.mp3")) and open(p, "rb").read() == MP3
      and os.path.dirname(os.path.dirname(p)) == os.path.dirname(mb._settings_path()),
      "MP3 choisi : copié en sons/erreur.mp3 à côté des réglages, nom affiché nettoyé (%s)" % name)
ok, name = mb.sound_save("done", "fin.wav", WAV.hex())
check(ok and mb.sound_file("done").endswith("fin.wav") and mb.load_settings()["sound_done"] == "fin.wav", "WAV choisi pour la fin")
check(mb.sound_save("err", "x.mp3", "pas de l'hexa !!")[0] is False and mb.sound_save("err", "x.mp3", "ab" * ((2 << 20) + 2))[0] is False and mb.sound_save("zz", "x.mp3", "")[0] is False
      and mb.sound_save("err", "faux.wav", b"bonjour tout le monde".hex()) == (False, "Ce fichier n’est pas un vrai WAV."),
      "refus : hexadécimal illisible ou trop long, sorte inconnue, faux WAV")
check(mb.sound_file("err").endswith("erreur.mp3"), "le son d'avant reste après un refus")
mb.sound_reset("done")
check(mb.sound_file("done") == "" and mb.load_settings()["sound_done"] == "", "remise à zéro : plus de fichier pour la fin (0.70.1 : fanfare)")
SP = mb.SoundPlayer()
check(SP.play("err") is False and SP.log[-1] == ("err", mb.sound_file("err")), "lecteur hors Windows : rien joué, demande notée (err, MP3)")
s = mb.load_settings(); s["sound_on"] = False; mb.save_settings(s)
n0 = len(SP.log); SP.play("done")
check(len(SP.log) == n0, "« Sons » décochée : aucun son")
SP.play("done", force=True)
check(SP.log[-1] == ("done", "fanfare"), "« ▶ Écouter » joue même décochée (0.70.1 : fanfare pour la fin)")
s = mb.load_settings(); s["sound_on"] = True; mb.save_settings(s)
# winsound / MCI avec des faux
LOGS = []


class Fn:
    def __init__(self, name, ret):
        self.name, self.ret, self.argtypes, self.restype = name, ret, None, None

    def __call__(self, *a):
        LOGS.append((self.name, a))
        return self.ret(*a) if callable(self.ret) else self.ret


class Dll:
    def __init__(self, name, rets):
        self._n, self._r, self._f = name, rets, {}

    def __getattr__(self, k):
        if k.startswith("_"):
            raise AttributeError(k)
        if k not in self._f:
            self._f[k] = Fn(k, self._r.get(k, 1))
        return self._f[k]


DLLS = {"winmm": Dll("winmm", {"mciSendStringW": 0})}
FCT = types.SimpleNamespace(**{k: getattr(ctypes, k) for k in ("c_void_p", "c_wchar", "c_wchar_p", "c_uint32", "c_int", "c_long", "c_ulong",
                                                               "c_ulonglong", "c_ubyte", "POINTER", "byref", "sizeof", "Structure", "cast",
                                                               "CFUNCTYPE", "addressof", "pointer")})
FCT.WinDLL = lambda name: DLLS[name]
WS = types.SimpleNamespace(SND_FILENAME=0x20000, SND_ASYNC=1, SND_NODEFAULT=2, SND_ALIAS=0x10000, calls=[])
WS.PlaySound = lambda *a: WS.calls.append(a)
r = mb.win_sound(("play", "err", "C:\\Users\\T\\sons\\erreur.mp3"), ws=WS, ctypes_mod=FCT)
mci = [a[0] for n, a in LOGS if n == "mciSendStringW"]
check(r == "mp3" and mci == ["close mbsnd", 'open "C:\\Users\\T\\sons\\erreur.mp3" type mpegvideo alias mbsnd', "play mbsnd"] and WS.calls == [(None, 0)],
      "MP3 : MCI close / open / play (alias mbsnd) %s" % mci)
LOGS.clear(); WS.calls.clear()
r = mb.win_sound(("play", "done", "C:\\sons\\fin.wav"), ws=WS, ctypes_mod=FCT)
check(r == "wav" and WS.calls[-1] == ("C:\\sons\\fin.wav", 0x20000 | 1 | 2), "WAV : PlaySound(fichier, SND_FILENAME | SND_ASYNC | SND_NODEFAULT)")
WS.calls.clear(); r = mb.win_sound(("play", "done", ""), ws=WS, ctypes_mod=FCT)
check(r == "system" and WS.calls[-1] == ("SystemAsterisk", 0x10001), "sans fichier, fin : son « SystemAsterisk » de Windows")
WS.calls.clear(); r = mb.win_sound(("play", "err", ""), ws=WS, ctypes_mod=FCT)
check(r == "system" and WS.calls[-1] == ("SystemHand", 0x10001), "sans fichier, erreur : son « SystemHand » de Windows")
DLLS["winmm"]._r["mciSendStringW"] = 263; DLLS["winmm"]._f.clear(); WS.calls.clear()
r = mb.win_sound(("play", "err", "C:\\sons\\erreur.mp3"), ws=WS, ctypes_mod=FCT)
check(r == "system" and WS.calls[-1][0] == "SystemHand", "MP3 illisible par MCI : son de Windows à la place")
DLLS["winmm"]._r["mciSendStringW"] = 0; DLLS["winmm"]._f.clear(); LOGS.clear(); WS.calls.clear()
r = mb.win_sound(("stop",), ws=WS, ctypes_mod=FCT)
check(r == "stop" and [a[0] for n, a in LOGS] == ["close mbsnd"] and WS.calls == [(None, 0)], "arrêt : MCI fermé, WAV coupé")

# ---------------------------------------------------------------- 3. PrintWatch sur deux U1
mb._SOUND.log.clear()
W = mb.PrintWatch()
mb._WATCH = W                                   # le code des alertes lit _WATCH (pastilles, barre)
mb._ALERTS = AL = mb.AlertCenter()
mb.effective_host = lambda explicit="": mb.load_settings()["host"]
d = W.cycle()
check(W.prev.get(HA, {}).get("state") == "standby" and W.prev.get(HB, {}).get("state") == "standby" and d == mb.WATCH_IDLE,
      "les deux U1 lues, rien en cours : prochain passage lent")
check(mb.fleet_items() == {HA: {"st": "standby", "p": 0.0, "off": False}, HB: {"st": "standby", "p": 0.0, "off": False}}, "pastilles : deux U1 prêtes")
check(mb._TASKBAR.want is None, "barre des tâches : rien")
B["mo"]["print_stats"].update(state="printing", filename="Dragon.gcode", print_duration=3000, info={"current_layer": 90, "total_layer": 300})
B["mo"]["display_status"]["progress"] = 0.3
d = W.cycle()
check(d == mb.WATCH_RUN and W.prev[HB]["p"] == 0.3 and W.prev[HB]["layer"] == 90 and abs(W.prev[HB]["rem"] - 7000) < 1, "Bureau imprime : 30 %, couche 90, reste 7000 s, passage rapide")
check(mb._TASKBAR.want == ("normal", 0.3, "Atelier · prête\nBureau · 30 %"), "barre : vert à 30 %%, bulle des deux U1 %s" % (mb._TASKBAR.want,))
check(not WINS and not NOTES, "départ : ni fenêtre ni notification")
B["mo"]["print_stats"].update(state="paused", message="ACE: NO FLOW on head 2")
W.cycle()
check(len(WINS) == 1 and WINS[0].k["title"] == "multiACE Bridge - Alerte" and WINS[0].open, "pause de Bureau (pas affichée) : fenêtre d'alerte ouverte")
it = AL.items[-1] if AL.items else {}
check(it.get("kind") == "pause" and it.get("host") == HB and it.get("name") == "Bureau" and it.get("msg") == "ACE: NO FLOW on head 2"
      and it.get("file") == "Dragon.gcode" and it.get("p") == 0.3 and it.get("layer") == 90 and it.get("layers") == 300
      and it.get("photo", "").startswith("data:image/jpeg;base64,") and base64.b64decode(it["photo"].split(",", 1)[1]) == JPG,
      "alerte : U1, message, fichier, avancement, couche, photo de la caméra %s" % {k: it.get(k) for k in ("kind", "name", "msg", "p")})
check(NOTES and NOTES[-1] == ("W", "Bureau : Impression en pause · Dragon.gcode · ACE: NO FLOW on head 2"), "notification nommée : %s" % NOTES[-1:])
check(mb._SOUND.log[-1] == ("err", mb.sound_file("err")), "son d'erreur (le MP3 choisi)")
check(mb._TASKBAR.want[0] == "paused" and mb._TASKBAR.want[1] == 0.3 and mb._TASKBAR.flash_req, "barre : jaune, bouton qui clignote")
check(AL.ringing() is True, "son répété tant que la fenêtre est ouverte")
pl = AL.payload()
check(pl["command"] == "alerts" and pl["multi"] is True and pl["ringing"] is True and pl["sel"] == it["id"] and len(pl["items"]) == 1, "données de la page")
B["mo"]["print_stats"].update(state="printing", message="")
W.cycle()
check(AL.items[-1]["resolved"] == "resume" and AL.ringing() is False and WINS[0].posts[-1]["items"][-1]["resolved"] == "resume",
      "reprise : l'alerte reste, réglée, plus de son")
# U1 pas surveillée
s = mb.load_settings(); s["watch_all"] = False; mb.save_settings(s)
n0, w0 = len(NOTES), len(AL.items)
B["mo"]["print_stats"].update(state="paused", message="runout"); W.cycle()
check(len(NOTES) == n0 and len(AL.items) == w0 and W.prev[HB]["state"] == "paused", "« Surveiller toutes mes U1 » coupée : Bureau lue (pastille) mais pas d'alerte")
B["mo"]["print_stats"].update(state="printing", message=""); W.cycle()
s = mb.load_settings(); s["watch_all"] = True; s["watch_skip"] = [HB]; mb.save_settings(s)
B["mo"]["print_stats"].update(state="paused", message="runout"); W.cycle()
check(len(NOTES) == n0 and len(AL.items) == w0, "Bureau décochée : pas d'alerte")
B["mo"]["print_stats"].update(state="printing", message=""); W.cycle()
s = mb.load_settings(); s["watch_skip"] = []; mb.save_settings(s)
# erreur
B["mo"]["display_status"]["progress"] = 0.55
W.cycle()
B["mo"]["print_stats"].update(state="error", message="Heater extruder not heating")
W.cycle()
it = AL.items[-1]
check(it["kind"] == "error" and it["title"] == "Impression arrêtée par une erreur" and it["msg"] == "Heater extruder not heating" and it["p"] == 0.55,
      "erreur : alerte rouge avec le message de la U1, avancement au moment de l'arrêt")
check(mb._TASKBAR.want[0] == "error" and mb._TASKBAR.want[1] == 0.55, "barre : rouge tant que l'erreur n'est pas vue %s" % (mb._TASKBAR.want,))
B["mo"]["print_stats"].update(state="standby", message="")
# Klipper sur Atelier (affichée)
A["mo"]["webhooks"].update(state="shutdown", state_message="MCU 'mcu' shutdown: Timer too close")
W.cycle()
it = AL.items[-1]
check(it["kind"] == "klippy" and it["host"] == HA and "Timer too close" in it["msg"], "Klipper arrêté sur Atelier : alerte rouge")
A["mo"]["webhooks"].update(state="ready", state_message="Printer is ready"); W.cycle()
check(AL.items[-1]["resolved"] == "klippy", "Klipper revenu : alerte réglée")
# fin
n0 = len(AL.items)
A["mo"]["print_stats"].update(state="printing", filename="Clip.gcode"); W.cycle()
A["mo"]["print_stats"].update(state="complete"); W.cycle()
check(len(AL.items) == n0 and mb._SOUND.log[-1][0] == "done", "fin, « Aussi pour les fins » décochée : son de fin, pas de fenêtre")
s = mb.load_settings(); s["alert_end"] = True; mb.save_settings(s)
A["mo"]["print_stats"].update(state="printing", filename="Clip2.gcode"); W.cycle()
A["mo"]["print_stats"].update(state="complete"); W.cycle()
check(len(AL.items) == n0 + 1 and AL.items[-1]["kind"] == "done" and AL.items[-1]["file"] == "Clip2.gcode", "fin avec l'option : alerte verte")
A["mo"]["print_stats"].update(state="printing", filename="Clip3.gcode"); W.cycle()
A["mo"]["print_stats"].update(state="cancelled"); W.cycle()
check(AL.items[-1]["kind"] == "cancelled", "annulée avec l'option : alerte grise")
A["mo"]["print_stats"].update(state="standby")
s = mb.load_settings(); s["alert_end"] = False; mb.save_settings(s)
# U1 qui ne répond plus
B["down"] = True; W.cycle()
check(HB in W.off and mb.fleet_items()[HB]["off"] is True and "Bureau · hors ligne" in (mb._TASKBAR.want or ("", 0, ""))[2],
      "Bureau ne répond plus : pastille « hors ligne », bulle de la barre %s" % (mb._TASKBAR.want,))
B["down"] = False; W.cycle()
check(HB not in W.off, "Bureau répond de nouveau")
# barre des tâches coupée
s = mb.load_settings(); s["taskbar"] = False; mb.save_settings(s)
check(W.taskbar() is None and mb._TASKBAR.want is None, "option « Avancement dans la barre des tâches » coupée : rien")
s = mb.load_settings(); s["taskbar"] = True; mb.save_settings(s)

# ---------------------------------------------------------------- 4. fenêtre d'alerte
win = WINS[-1]
check(win.open and len(WINS) == 1, "une seule fenêtre pour toutes les alertes (%d)" % len(WINS))
AL.on_message({"command": "ready"})
check(win.posts[-1]["command"] == "alerts" and len(win.posts[-1]["items"]) == len(AL.items), "« ready » : la page reçoit les alertes")
B["mo"]["print_stats"].update(state="printing", filename="Dragon.gcode"); W.cycle()
B["mo"]["print_stats"].update(state="paused", message="Filament runout"); W.cycle()
check(AL.ringing() and not AL.muted, "nouvelle pause : le son revient")
AL.on_message({"command": "mute"})
check(AL.muted and not AL.ringing() and win.posts[-1]["muted"] is True, "Couper le son")
AL._next = 0; AL.muted = False
check(AL.ringing(), "répétition prête")
s = mb.load_settings(); s["sound_repeat"] = False; mb.save_settings(s)
check(not AL.ringing(), "« Répéter le son d'erreur » décochée : pas de répétition")
s = mb.load_settings(); s["sound_repeat"] = True; mb.save_settings(s)
# Ouvrir le panneau de cette U1
pid = AL.items[-1]["id"]; nb = len(AL.items)
mb._PANEL.panel = None; mb._PANEL.closed_by_user = True
AL.on_message({"command": "panel", "id": pid}); time.sleep(0.6)
check(mb.load_settings()["host"] == HB, "Ouvrir le panneau de cette U1 : Bureau devient la U1 affichée")
check(DOCKS and DOCKS[-1].open and any(x.get("command") == "u1_switched" and x.get("host") == HB for x in DOCKS[-1].posts) or mb._PANEL.panel is not None,
      "panneau ouvert (même fermé à la main avant)")
check(len(AL.items) == nb - 1 and win.open, "cette alerte retirée, la fenêtre reste pour les autres")
AL.on_message({"command": "seen"})
check(not win.open and AL.items == [] and AL.window is None, "J'ai vu : fenêtre fermée, alertes vidées")
check(mb._TASKBAR.want and mb._TASKBAR.want[0] == "paused", "barre après « J'ai vu » : l'impression en pause reste jaune %s" % (mb._TASKBAR.want,))
# fermeture par la croix
AL.test("err")
w2 = WINS[-1]
check(w2 is not win and AL.items[-1]["test"] is True and AL.items[-1]["photo"] == "" and AL.items[-1]["msg"].startswith("Ceci est un essai"),
      "« Essayer une alerte d'erreur » : fenêtre d'essai (sans photo, marquée Essai)")
w2.close()
check(AL.items == [] and AL.window is None, "fermée par la croix : comme « J'ai vu »")
s = mb.load_settings(); s["alert_win"] = False; mb.save_settings(s)
AL.test("done")
check(AL.items and AL.items[-1]["kind"] == "done" and WINS[-1].open, "« Essayer une fin d'impression » : s'ouvre même si l'option est décochée")
AL.on_message({"command": "seen"})
n0 = len(WINS)
B["mo"]["print_stats"].update(state="printing", message=""); W.cycle()
B["mo"]["print_stats"].update(state="paused", message="runout"); W.cycle()
check(len(WINS) == n0 and not AL.items, "option « Fenêtre d'alerte » décochée : pas de fenêtre (notification et son seulement)")
s = mb.load_settings(); s["alert_win"] = True; mb.save_settings(s)
B["mo"]["print_stats"].update(state="printing", message=""); W.cycle()
# panneau ouvert tout seul
s = mb.load_settings(); s["auto_open_err"] = True; s["host"] = HA; mb.save_settings(s)
mb._PANEL.panel = None; mb._PANEL.closed_by_user = True; nd = len(DOCKS)
B["mo"]["print_stats"].update(state="paused", message="runout"); W.cycle(); time.sleep(0.6)
check(mb.load_settings()["host"] == HB and len(DOCKS) > nd, "« Ouvrir le panneau tout seul » : Bureau affichée, panneau ouvert")
s = mb.load_settings(); s["auto_open_err"] = False; mb.save_settings(s)
AL.on_message({"command": "seen"})
# 12 alertes au plus, photos des 6 dernières
for i in range(15):
    AL.event(HA, "pause", "Impression en pause", "x%d" % i, {"file": "f%d" % i})
check(len(AL.items) == 12 and AL.items[-1]["msg"] == "x14" and all(not x["photo"] for x in AL.items[:-6]),
      "12 alertes au plus, photo des 6 dernières seulement")
AL.on_message({"command": "sel", "id": AL.items[0]["id"]})
check(AL.sel == AL.items[0]["id"], "clic sur une autre alerte : choisie")
AL.on_message({"command": "seen"})

# ---------------------------------------------------------------- 5. barre des tâches
tw = mb.taskbar_want
rows = [{"name": "A", "state": "printing", "p": 0.8, "rem": 600}, {"name": "B", "state": "printing", "p": 0.2, "rem": 9000},
        {"name": "C", "state": "standby", "p": 0}, {"name": "D", "state": "", "off": True}]
check(tw(rows, {}) == ("normal", 0.8, "A · 80 %\nB · 20 %\nC · prête\nD · hors ligne"), "vert : l'impression qui finit d'abord (A, 80 %%) %s" % (tw(rows, {}),))
rows[1]["state"] = "paused"
check(tw(rows, {})[:2] == ("paused", 0.2), "jaune passe avant le vert")
check(tw(rows, {"B": 0.2})[:2] == ("error", 0.2) and tw([], {"A": None})[:2] == ("error", 1.0), "rouge passe avant tout ; sans avancement : barre pleine")
check(tw([{"name": "U1", "state": "standby"}], {}) is None and tw([], {}) is None, "rien en cours : rien")
check(tw([{"name": "U1", "state": "printing", "p": 0.0, "rem": None}], {})[1] == 0.01, "début d'impression : barre visible (1 %)")
# faux objet COM en mémoire : vraie table de fonctions
CALLS = []
PROTO = lambda *a: ctypes.CFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *a)
fns = {2: ctypes.CFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(lambda this: CALLS.append(("Release",)) or 0),
       3: PROTO()(lambda this: CALLS.append(("HrInit",)) or 0),
       9: PROTO(ctypes.c_void_p, ctypes.c_ulonglong, ctypes.c_ulonglong)(lambda this, h, a, b: CALLS.append(("SetProgressValue", h, a, b)) or 0),
       10: PROTO(ctypes.c_void_p, ctypes.c_int)(lambda this, h, f: CALLS.append(("SetProgressState", h, f)) or 0),
       19: PROTO(ctypes.c_void_p, ctypes.c_wchar_p)(lambda this, h, t: CALLS.append(("SetThumbnailTooltip", h, t)) or 0)}
VT = (ctypes.c_void_p * 21)()
for i, f in fns.items():
    VT[i] = ctypes.cast(f, ctypes.c_void_p).value
OBJ = (ctypes.c_void_p * 1)(ctypes.addressof(VT))
G = {}
def clsid(s, ref):
    G.setdefault("guids", []).append(s); return 0
def cocreate(c, outer, ctx, iid, ref):
    G["ctx"] = ctx; ref._obj.value = ctypes.addressof(OBJ); return 0
DLLS["ole32"] = Dll("ole32", {"CoInitializeEx": 0, "CLSIDFromString": clsid, "CoCreateInstance": cocreate})
com = mb.TaskbarCOM(ctypes_mod=FCT)
check(CALLS == [("HrInit",)] and G["guids"] == ["{56FDF344-FD6D-11d0-958A-006097C9A090}", "{EA1AFB91-9E28-4B86-90E9-9E9F8A5EEFAF}"] and G["ctx"] == 1,
      "ITaskbarList3 : CLSID / IID, CLSCTX_INPROC_SERVER, HrInit (place 3 de la table)")
CALLS.clear(); mb.taskbar_apply(com, 0x5150, ("paused", 0.42, "U1 · 42 %"))
check(CALLS == [("SetProgressState", 0x5150, 8), ("SetProgressValue", 0x5150, 420, 1000), ("SetThumbnailTooltip", 0x5150, "U1 · 42 %")],
      "jaune 42 %% : SetProgressState(8), SetProgressValue(420, 1000), bulle (places 10, 9, 19) %s" % CALLS)
CALLS.clear(); mb.taskbar_apply(com, 0x5150, ("error", 1.0, None))
check(CALLS[0] == ("SetProgressState", 0x5150, 4) and CALLS[1] == ("SetProgressValue", 0x5150, 1000, 1000), "rouge : TBPF_ERROR (4)")
CALLS.clear(); mb.taskbar_apply(com, 0x5150, None)
check(CALLS == [("SetProgressState", 0x5150, 0), ("SetThumbnailTooltip", 0x5150, None)], "rien : TBPF_NOPROGRESS, bulle d'origine")
CALLS.clear(); com.release()
check(CALLS == [("Release",)], "Release (place 2)")
DLLS["ole32"] = Dll("ole32", {"CoInitializeEx": 0, "CLSIDFromString": 0, "CoCreateInstance": 0x80004002})
try:
    mb.TaskbarCOM(ctypes_mod=FCT); okx = False
except OSError as e:
    okx = "80004002" in str(e)
check(okx, "ITaskbarList3 refusé par Windows : erreur claire, pas de plantage")
# fenêtres de Windows (faux user32)
PID = os.getpid()
HW = {0x10: dict(pid=PID, vis=1, owner=0, rect=(0, 0, 1920, 1040), title="OrcaSlicer"),
      0x20: dict(pid=PID, vis=1, owner=0x10, rect=(0, 0, 640, 640), title="multiACE Bridge - Alerte"),
      0x30: dict(pid=999, vis=1, owner=0, rect=(0, 0, 2560, 1400), title="Chrome"),
      0x40: dict(pid=PID, vis=0, owner=0, rect=(0, 0, 3000, 2000), title="caché"),
      0x50: dict(pid=PID, vis=1, owner=0, rect=(0, 0, 300, 200), title="petite")}
def pidof(h, ref):
    ref._obj.value = HW.get(h, {}).get("pid", 0); return 1
def rectof(h, ref):
    r = ref._obj; x = HW[h]["rect"]
    for i in range(4):
        r[i] = x[i]
    return 1
def enum(cb, lp):
    for h in HW:
        cb(h, None)
    return 1
ICONIC = {"v": 0}
DLLS["user32"] = Dll("user32", {"FindWindowW": lambda cls, t: next((h for h, v in HW.items() if v["title"] == t), None),
                                "GetWindowThreadProcessId": pidof, "IsWindowVisible": lambda h: HW[h]["vis"], "GetWindow": lambda h, c: HW[h]["owner"],
                                "GetWindowRect": rectof, "EnumWindows": enum, "IsIconic": lambda h: ICONIC["v"], "SetWindowPos": 1,
                                "SetWindowLongPtrW": 0, "ShowWindow": 1, "SetForegroundWindow": 1, "IsWindow": 1, "FlashWindowEx": 1})
check(mb.win_find_alert("multiACE Bridge - Alerte", ctypes_mod=FCT) == 0x20 and mb.win_find_alert("Chrome", ctypes_mod=FCT) is None,
      "fenêtre d'alerte trouvée par son titre, seulement dans OrcaSlicer")
check(mb.win_find_orca(ctypes_mod=FCT) == 0x10, "fenêtre d'OrcaSlicer : la plus grande visible du processus, sans propriétaire")
LOGS.clear(); ICONIC["v"] = 1
check(mb.win_on_top(0x20, ctypes_mod=FCT), "au premier plan")
L = [(n, a) for n, a in LOGS if n in ("SetWindowLongPtrW", "SetWindowPos", "ShowWindow", "SetForegroundWindow")]
check(L[0] == ("SetWindowLongPtrW", (0x20, -8, None)) and L[1] == ("ShowWindow", (0x20, 9)) and L[2][0] == "SetWindowPos"
      and L[2][1][0] == 0x20 and L[2][1][1].value == ctypes.c_void_p(-1).value and L[2][1][6] == 0x43 and L[3] == ("SetForegroundWindow", (0x20,)),
      "sans propriétaire (GWLP_HWNDPARENT), restaurée, HWND_TOPMOST + NOSIZE|NOMOVE|SHOWWINDOW, devant %s" % L)
LOGS.clear(); mb.win_front(0x10, ctypes_mod=FCT)
check([n for n, a in LOGS if n in ("ShowWindow", "SetForegroundWindow")] == ["ShowWindow", "SetForegroundWindow"], "OrcaSlicer réduit : remis en grand et devant")
FL = {}
def flash(ref):
    o = ref._obj; FL.update(size=o.cbSize, hwnd=o.hwnd, flags=o.dwFlags); return 1
DLLS["user32"]._r["FlashWindowEx"] = flash; DLLS["user32"]._f.clear()
mb.win_flash(0x10, ctypes_mod=FCT)
check(FL == {"size": ctypes.sizeof(ctypes.c_void_p) * 2 + 12 + (4 if ctypes.sizeof(ctypes.c_void_p) == 8 else 0), "hwnd": 0x10, "flags": 0xE},
      "clignotement : FLASHWINFO (32 octets en 64 bits), FLASHW_TRAY | FLASHW_TIMERNOFG %s" % FL)

# ---------------------------------------------------------------- 6. U1 affichée partout
s = mb.load_settings(); s["host"] = HA; mb.save_settings(s)
FEED_POSTS = []
class FP:
    def post_message(self, d): FEED_POSTS.append(json.loads(json.dumps(d)))
TAB = mb.U1TabPage(); TAB._mb_feed = mb.U1TabFeed(FP())
check(TAB._mb_feed in mb._U1FEEDS, "onglet « U1 » inscrit pour suivre la U1 affichée")
TAB.on_message({"command": "ready"}); time.sleep(0.8)
dd = [x for x in FEED_POSTS if x.get("command") == "data"]
check(dd and dd[-1]["host"] == HA and dd[-1]["u1s"] == [{"host": HA, "name": "Atelier"}, {"host": HB, "name": "Bureau"}]
      and set(dd[-1]["fleet"]) == {HA, HB}, "onglet « U1 » : pastilles (deux U1, état de chacune)")
MA = mb.MultiAcePage()
MA.on_message({"type": "init"}); time.sleep(0.6)
ty = [x["type"] for x in MA.posted]
check(MA in mb._MA_PAGES and ty[:2] == ["multi", "checking"] and MA.posted[-1] == {"type": "open", "url": "http://%s/multiace/" % HA}
      and MA.posted[0]["cur"] == HA and len(MA.posted[0]["u1s"]) == 2, "onglet « multiACE » à deux U1 : bande, puis l'interface d'Atelier %s" % ty)
FEED_POSTS.clear(); MA.posted.clear()
TAB.on_message({"command": "use_u1", "host": HB}); time.sleep(0.8)
check(mb.load_settings()["host"] == HB, "pastille Bureau dans l'onglet « U1 » : Bureau affichée")
check(MA.posted and MA.posted[0]["type"] == "multi" and MA.posted[0]["cur"] == HB and MA.posted[-1] == {"type": "open", "url": "http://%s/multiace/" % HB},
      "l'onglet « multiACE » suit : interface de Bureau %s" % [x["type"] for x in MA.posted])
dd = [x for x in FEED_POSTS if x.get("command") == "data"]
check(dd and dd[-1]["host"] == HB, "l'onglet « U1 » montre Bureau")
check(mb._PANEL.panel is not None and any(x.get("command") == "u1_switched" and x.get("host") == HB for x in mb._PANEL.panel.posts),
      "le panneau est prévenu (u1_switched)")
MA.posted.clear(); MA.on_message({"type": "use_u1", "host": HA}); time.sleep(0.6)
check(mb.load_settings()["host"] == HA and MA.posted[-1] == {"type": "open", "url": "http://%s/multiace/" % HA}, "pastille Atelier dans l'onglet « multiACE »")
MA.posted.clear(); MA.on_message({"type": "use_u1", "host": "10.9.9.9"}); time.sleep(0.2)
check(mb.load_settings()["host"] == HA and not MA.posted, "adresse qui n'est pas dans la liste : refusée")
MA.posted.clear(); MA.on_message({"type": "fleet"})
check(MA.posted and MA.posted[-1]["type"] == "fleet" and set(MA.posted[-1]["fleet"]) == {HA, HB}, "mise à jour des pastilles")
mb._PANEL.on_message({"command": "use_u1", "host": HB}); time.sleep(0.6)
check(MA.posted[-1] == {"type": "open", "url": "http://%s/multiace/" % HB}, "U1 changée dans le panneau : l'onglet « multiACE » suit")
MA1 = mb.MultiAcePage()
s = mb.load_settings(); prs = s["printers"]; s["printers"] = prs[:1]; s["host"] = HA; mb.save_settings(s)
MA1.on_message({"type": "init"}); time.sleep(0.5)
check([x["type"] for x in MA1.posted] == ["checking", "open"], "une seule U1 : comme avant (pas de bande)")
MA1.posted.clear(); MA1.follow(HA)
check(MA1.posted == [], "une seule U1 : ne suit pas (la page a déjà quitté Bridge)")
s = mb.load_settings(); s["printers"] = prs; mb.save_settings(s)

# caméras en pause pendant l'envoi d'un fichier à cette U1 (Tommy, 23 h 07 : « c'est quoi cette lenteur ? »)
FEED_POSTS.clear()
mb._U1PF = types.SimpleNamespace(_busy=True, _stage="upload", job={"host": mb.load_settings()["host"]})
TAB._mb_feed.tick()
dd = [x for x in FEED_POSTS if x.get("command") == "data"]
check(dd and dd[-1]["sending"] is True, "envoi en cours vers la U1 affichée : « sending » dans les données de l'onglet et de la caméra en grand")
mb._U1PF._stage = "prepare"; FEED_POSTS.clear(); TAB._mb_feed.tick()
dd = [x for x in FEED_POSTS if x.get("command") == "data"]
check(dd and dd[-1]["sending"] is False, "préparation (rien ne part encore) : caméra normale")
mb._U1PF = None
check('S.sending=!!(m.slow&&m.sending)' in mb.PANEL and 'document.hidden||S.sending)return;S.camBusy=true' in mb.PANEL,
      "panneau : la caméra s'arrête pendant l'envoi (état « envoi en cours »)")

# écran de bienvenue de la version (« rajoute aussi la MAJ de la version ») ; 0.70.1 : sons rigolos
ACC = ["Nouveau : sons rigolos, alertes et plusieurs U1", "Pause ou erreur : une fenêtre d’alerte passe devant tout, avec la photo de la U1."]
if "Nouveau : envoi plus rapide, sons rigolos, alertes et plusieurs U1" in mb.PANEL:    # 0.70.2 : envoi compressé annoncé
    ACC[0] = "Nouveau : envoi plus rapide, sons rigolos, alertes et plusieurs U1"
check(all(x in mb.PANEL for x in ACC) and "Un seul mode" not in mb.PANEL and 'Bienvenue dans multiACE Bridge __VERSION__' in mb.PANEL,
      "bienvenue : les nouveautés de la 0.70.0 / 0.70.1 (une fois par version), version affichée")
for lang in ("en", "de", "zh", "es", "it", "ja"):
    mb._LANG["v"] = lang
    check(all(mb.tr(x) != x for x in ACC), lang + " : bienvenue traduite (%s)" % mb.tr(ACC[0]))
mb._LANG["v"] = "fr"

# ---------------------------------------------------------------- 7. pages dans Chrome
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True)
os.makedirs("/home/claude/prive/test/shots", exist_ok=True)


def page(html, nm, data=None):
    h = html.replace("<head>", "<head>" + FAKE, 1)
    if data is not None:
        h = h.replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
    path = "/home/claude/testdata/%s.html" % nm
    open(path, "w").write(mb.i18n_page(h))
    return "file://" + path


PHOTO = "data:image/jpeg;base64," + base64.b64encode(JPG).decode()
now = int(time.time())
ITEMS = [{"id": "1", "host": HA, "name": "Atelier", "kind": "done", "title": "Impression terminée", "msg": "", "file": "porte_bobine.gcode",
          "p": 1.0, "t": now - 600, "photo": "", "resolved": False, "test": False},
         {"id": "2", "host": HB, "name": "Bureau", "kind": "pause", "title": "Impression en pause", "msg": "ACE: NO FLOW on head 2", "file": "support_casque_4couleurs.gcode",
          "p": 0.42, "layer": 118, "layers": 280, "rem": 11520, "t": now - 120, "photo": PHOTO, "resolved": False, "test": False},
         {"id": "3", "host": HA, "name": "Atelier", "kind": "klippy", "title": "La U1 signale une erreur", "msg": "MCU 'mcu' shutdown: Timer too close", "file": "",
          "p": None, "t": now - 60, "photo": "", "resolved": "klippy", "test": False}]
TKEYS = json.load(open("/home/claude/prive/test/alertes_keys.json"))
WEBROOT = tempfile.mkdtemp()
os.makedirs(os.path.join(WEBROOT, "multiace"))
import shutil
shutil.rmtree(os.path.join(WEBROOT, "multiace"))
shutil.copytree("/home/claude/src/multiACE/multiace/web/frontend", os.path.join(WEBROOT, "multiace"))     # avec vendor/vue


class WebH(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=WEBROOT, **k)

    def log_message(self, *a):
        pass

    def do_GET(self):
        if "/api/" in self.path:
            b = json.dumps({"detail": "test"}).encode()
            self.send_response(404); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            return
        return super().do_GET()


wsrv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), WebH); threading.Thread(target=wsrv.serve_forever, daemon=True).start()
WEB = "http://127.0.0.1:%d/multiace/" % wsrv.server_address[1]
LANGS = ("fr", "en", "de", "zh", "es", "it", "ja")
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in LANGS:
        mb._LANG["v"] = lang
        fr, full = lang == "fr", lang in ("fr", "en")
        left = lambda txt, fr=fr: [] if fr else [k for k in TKEYS if k in txt]
        # --- fenêtre d'alerte
        pg = br.new_page(viewport={"width": 640, "height": 640}); err = []; pg.on("pageerror", lambda e: err.append(str(e)))
        pg.goto(page(mb.ALERT_PAGE, "alerte_" + lang)); pg.wait_for_timeout(150)
        check(pg.evaluate("window.__p") == [{"command": "ready"}], lang + " : alerte : « ready » au chargement")
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "alerts", "items": ITEMS, "sel": "2", "multi": True, "ringing": True, "muted": False})
        pg.wait_for_timeout(200)
        txt = pg.inner_text("body")
        if full:
            check((("Impression en pause" in txt and "Bureau" in txt and "Message de la U1 : " in txt and "NO FLOW on head 2" in txt and "42 %" in txt
                    and "couche 118 / 280" in txt and "reste environ 3 h 12" in txt and "2 autres alertes" in txt and "Ouvrir le panneau de cette U1" in txt
                    and "Couper le son" in txt and "J’ai vu" in txt) if fr else
                   ("Print paused" in txt and "Message from the U1: " in txt and "NO FLOW on head 2" in txt and "layer 118 / 280" in txt and "about 3 h 12 left" in txt
                    and "2 other alerts" in txt and "Open this U1's panel" in txt and "Mute" in txt and "Got it" in txt)),
                  lang + " : alerte : titre, U1, message, avancement, couche, reste, autres alertes, boutons")
        check(not left(txt), lang + " : alerte : pas de français oublié %s" % left(txt))
        check(pg.evaluate("document.querySelector('.ph')&&document.querySelector('.ph').naturalWidth>0") and
              pg.evaluate("getComputedStyle(document.querySelector('.bar i')).width") != "0px" and "k-pause" in pg.get_attribute("#wrap", "class"),
              lang + " : alerte : photo, barre d'avancement, couleur de la pause")
        if fr:
            pg.screenshot(path="/home/claude/prive/test/shots/v0700_alerte_fr.png", full_page=True)
        if lang == "en":
            pg.screenshot(path="/home/claude/prive/test/shots/v0700_alerte_en.png", full_page=True)
        pg.evaluate("window.__p.length=0"); pg.click("#mute"); pg.wait_for_timeout(80)
        check(pg.evaluate("window.__p") == [{"command": "mute"}] and not pg.is_visible("#mute"), lang + " : Couper le son")
        pg.evaluate("window.__p.length=0"); pg.click(".it[data-id='3']"); pg.wait_for_timeout(80)
        check(pg.evaluate("window.__p") == [{"command": "sel", "id": "3"}] and "k-red" in pg.get_attribute("#wrap", "class")
              and pg.is_visible(".res"), lang + " : clic sur l'autre alerte : Klipper (rouge), réglée")
        if fr:
            check("La U1 répond de nouveau." in pg.inner_text(".res"), "fr : alerte réglée : « La U1 répond de nouveau. »")
        pg.evaluate("window.__p.length=0"); pg.click("#open"); pg.wait_for_timeout(80)
        check(pg.evaluate("window.__p") == [{"command": "panel", "id": "3"}], lang + " : Ouvrir le panneau de cette U1")
        pg.evaluate("window.__p.length=0"); pg.click("#seen"); pg.wait_for_timeout(80)
        check(pg.evaluate("window.__p") == [{"command": "seen"}], lang + " : J'ai vu")
        pg.evaluate("window.__p.length=0"); pg.keyboard.press("Escape"); pg.wait_for_timeout(80)
        check(pg.evaluate("window.__p") == [{"command": "seen"}], lang + " : Échap = J'ai vu")
        one = [dict(ITEMS[1], host=HA, name="U1", test=True)]
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "alerts", "items": one, "sel": "2", "multi": False, "ringing": False, "muted": False}); pg.wait_for_timeout(120)
        t1 = pg.inner_text("body")
        check(pg.query_selector(".u1c") is None and pg.is_hidden("#more") and not pg.is_visible("#mute"), lang + " : une seule U1 : pas de pastille, pas de liste, son coupé")
        if full:
            check(("Ouvrir le panneau multiACE" in t1 and "Essai" in t1) if fr else ("Open the multiACE panel" in t1 and "Test" in t1), lang + " : une U1 : « Ouvrir le panneau multiACE », « Essai »")
        pg.set_viewport_size({"width": 420, "height": 700}); pg.wait_for_timeout(100)
        check(pg.evaluate("document.documentElement.scrollWidth<=420"), lang + " : alerte étroite : rien ne dépasse")
        check(not err, lang + " : alerte sans erreur JS %s" % err)
        pg.close()
        # --- Options › Alertes
        dd = {"lang": lang, "langs": ["auto", "fr", "en"], "u1s": [{"host": HA, "name": "Atelier"}, {"host": HB, "name": "Bureau"}],
              "opts": {k: True for k in mb.SETUP_OPTS}, "camera": "off", "screen": "off", "seen": True,
              "fresh": ["alert_win", "sound_on", "auto_open_err", "taskbar", "watch_all"], "mode": "options",
              "sounds": {"done": "", "err": "alarme atelier.mp3"}, "watch_skip": []}
        dd["opts"].update(alert_end=False, auto_open_err=False, u1_tab=False)
        pg = br.new_page(viewport={"width": 640, "height": 820}); err = []; pg.on("pageerror", lambda e: err.append(str(e)))
        pg.goto(page(mb.DEPART_PAGE.replace("__VERSION__", mb.VERSION), "opt_alertes_" + lang, dd)); pg.wait_for_timeout(250)
        box = pg.evaluate("()=>{var o=document.getElementById('o4');return o?o.closest('.box').innerText:''}")
        check(box and pg.evaluate("[].map.call(document.querySelectorAll('#o4 [data-o]'),i=>i.dataset.o).join()") ==
              "notify,alert_win,alert_end,sound_on,sound_repeat,auto_open_err,taskbar,watch_all",
              lang + " : Options : rubrique Alertes (notify, fenêtre, fins, sons, répétition, panneau, barre, toutes les U1)")
        check(pg.evaluate("document.querySelectorAll('#o4 .new').length") == 5 and pg.query_selector("#o2 [data-o=notify]") is None,
              lang + " : 5 nouveautés marquées, notify n'est plus dans « Pendant l'impression »")
        if full:
            check((("Alertes" in box and "Son de Windows" in box and "alarme atelier.mp3" in box and "Essayer une alerte d’erreur" in box) if fr else
                   ("Alerts" in box and "Windows sound" in box and "alarme atelier.mp3" in box and "Try an error alert" in box)), lang + " : textes de la rubrique")
        check(not left(box), lang + " : Options › Alertes : pas de français oublié %s" % left(box))
        check(pg.evaluate("[].map.call(document.querySelectorAll('#snd select'),s=>s.value).join()") == "fanfare,trombone",
              lang + " : 0.70.1 : listes des sons (fanfare, trombone par défaut ; ↺ remplacé par la liste)")
        wl = pg.evaluate("[].map.call(document.querySelectorAll('#wl [data-wh]'),i=>[i.dataset.wh,i.checked])")
        check(wl == [[HA, True], [HB, True]] and pg.is_visible("#wl"), lang + " : deux U1 cochées sous « Surveiller toutes mes U1 »")
        if fr:
            pg.evaluate("document.getElementById('o4').scrollIntoView()"); pg.wait_for_timeout(100)
            pg.screenshot(path="/home/claude/prive/test/shots/v0700_options_alertes_fr.png", full_page=True)
        if lang == "en":
            pg.screenshot(path="/home/claude/prive/test/shots/v0700_options_alertes_en.png", full_page=True)
        pg.evaluate("window.__p.length=0"); pg.click("[data-sp=err]"); pg.wait_for_timeout(60)
        check(pg.evaluate("window.__p") == [{"a": "sound_play", "kind": "err"}], lang + " : ▶ Écouter")
        pg.evaluate("window.__p.length=0"); pg.select_option("[data-ss=err]", "windows"); pg.wait_for_timeout(60)
        check(pg.evaluate("window.__p") == [{"a": "sound_src", "kind": "err", "src": "windows"}], lang + " : 0.70.1 : « Son de Windows » choisi dans la liste")
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "sound", "ok": True, "kind": "err", "name": "", "src": "windows"}); pg.wait_for_timeout(60)
        check(pg.evaluate("document.querySelector('[data-ss=err]').value") == "windows", lang + " : son de Windows sélectionné")
        wavf = os.path.join(WEBROOT, "bip court.wav"); open(wavf, "wb").write(WAV)
        pg.evaluate("window.__p.length=0")
        with pg.expect_file_chooser() as fc:
            pg.click("[data-sf=done]")
        fc.value.set_files(wavf); pg.wait_for_timeout(300)
        P = pg.evaluate("window.__p")
        check(P and P[-1]["a"] == "sound_set" and P[-1]["kind"] == "done" and P[-1]["name"] == "bip court.wav" and bytes.fromhex(P[-1]["data"]) == WAV,
              lang + " : Choisir un fichier… : le WAV part en hexadécimal")
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "sound", "ok": True, "kind": "done", "name": "bip court.wav", "src": "file"}); pg.wait_for_timeout(60)
        check("bip court.wav" in pg.evaluate("document.querySelector('[data-ss=done]').selectedOptions[0].textContent") and pg.evaluate("document.querySelector('[data-ss=done]').value") == "file",
              lang + " : nom du son affiché (« Mon fichier : bip court.wav »)")
        txtf = os.path.join(WEBROOT, "notes.txt"); open(txtf, "w").write("x")
        pg.evaluate("window.__p.length=0")
        with pg.expect_file_chooser() as fc:
            pg.click("[data-sf=err]")
        fc.value.set_files(txtf); pg.wait_for_timeout(150)
        check(pg.evaluate("window.__p") == [] and "bad" in pg.get_attribute("#note", "class"), lang + " : autre fichier : refusé dans la page")
        pg.evaluate("window.__p.length=0"); pg.click("#atest"); pg.click("#dtest"); pg.wait_for_timeout(60)
        check(pg.evaluate("window.__p") == [{"a": "alert_test", "kind": "err"}, {"a": "alert_test", "kind": "done"}], lang + " : essais d'alerte")
        pg.click("[data-wh='%s']" % HB); pg.evaluate("window.__p.length=0"); pg.click("#save"); pg.wait_for_timeout(80)
        sv = pg.evaluate("window.__p")
        check(sv and sv[-1]["a"] == "save" and sv[-1]["watch_skip"] == [HB] and sv[-1]["opts"]["alert_win"] is True and sv[-1]["opts"]["auto_open_err"] is False,
              lang + " : Enregistrer : Bureau décochée, options")
        check(not err, lang + " : Options sans erreur JS %s" % err)
        pg.close()
        # --- onglet « U1 » : pastilles
        pg = br.new_page(viewport={"width": 1280, "height": 760}); err = []; pg.on("pageerror", lambda e: err.append(str(e)))
        pg.goto(page(mb.U1TAB_PAGE, "u1tab_" + lang)); pg.wait_for_timeout(150)
        data = {"command": "data", "host": HA, "origin": "", "name": "Atelier", "u1s": [{"host": HA, "name": "Atelier"}, {"host": HB, "name": "Bureau"}, {"host": "10.0.0.9", "name": "Salon"}],
                "fleet": {HA: {"st": "printing", "p": 0.4}, HB: {"st": "paused", "p": 0.12}, "10.0.0.9": {"st": "", "p": None, "off": True}},
                "prog": {"state": "printing", "file": "x.gcode", "p": 0.42, "elapsed": 600}, "heads": [], "ma": True}
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", data); pg.wait_for_timeout(150)
        ch = pg.evaluate("[].map.call(document.querySelectorAll('#fleet .u1c'),b=>[b.dataset.u1,b.innerText.replace(/\\s+/g,' ').trim(),b.classList.contains('cur'),b.querySelector('.led').className])")
        if full:
            check(ch == [[HA, "Atelier 42 %", True, "led ok"], [HB, "Bureau en pause" if fr else "Bureau paused", False, "led warn"], ["10.0.0.9", "Salon hors ligne" if fr else "Salon offline", False, "led bad"]],
                  lang + " : onglet U1 : pastilles (42 %% de la U1 affichée, en pause, hors ligne) %s" % ch)
        check(pg.evaluate("document.body.classList.contains('many')") and pg.evaluate("getComputedStyle(document.getElementById('heads')).top") == "104px",
              lang + " : onglet U1 : étiquettes des têtes décalées sous les pastilles")
        if fr:
            pg.screenshot(path="/home/claude/prive/test/shots/v0700_onglet_u1_fr.png")
        pg.evaluate("window.__p.length=0"); pg.click("#fleet [data-u1='%s']" % HB); pg.wait_for_timeout(80)
        check(pg.evaluate("window.__p") == [{"command": "use_u1", "host": HB}] and "cur" in pg.get_attribute("#fleet [data-u1='%s']" % HB, "class"),
              lang + " : onglet U1 : clic sur Bureau")
        pg.evaluate("window.__p.length=0"); pg.click("#fleet [data-u1='%s']" % HB); pg.wait_for_timeout(60)
        check(pg.evaluate("window.__p") == [], lang + " : onglet U1 : clic sur la U1 déjà affichée : rien")
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", dict(data, u1s=[], fleet={})); pg.wait_for_timeout(80)
        check(pg.is_hidden("#fleet") and not pg.evaluate("document.body.classList.contains('many')"), lang + " : onglet U1 : une seule U1 : pas de pastilles")
        check(not err, lang + " : onglet U1 sans erreur JS %s" % err)
        pg.close()
        # --- onglet « multiACE » : bande + interface de multiACE dans un cadre
        pg = br.new_page(viewport={"width": 1280, "height": 760}); err = []; pg.on("pageerror", lambda e: err.append(str(e)))
        pg.goto(page(mb.PAGE, "ma_tab_" + lang)); pg.wait_for_timeout(150)
        check(pg.evaluate("window.__p") == [{"type": "init"}], lang + " : onglet multiACE : init")
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "multi", "cur": HA, "u1s": [{"host": HA, "name": "Atelier"}, {"host": HB, "name": "Bureau"}],
                                                       "fleet": {HA: {"st": "printing", "p": 0.4}, HB: {"st": "", "p": None, "off": True}}})
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "checking", "host": HA}); pg.wait_for_timeout(60)
        check(pg.is_visible("#strip") and pg.is_visible("#wait") and not pg.is_visible("#mf"), lang + " : onglet multiACE : bande + « Connexion »")
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "open", "url": WEB}); pg.wait_for_timeout(2500)
        check(pg.url.startswith("file://") and pg.is_visible("#mf") and pg.get_attribute("#mf", "src") == WEB and not pg.is_visible(".box"),
              lang + " : onglet multiACE : l'interface de multiACE dans le cadre, la page de Bridge reste")
        fr_ = pg.frame(url=lambda u: u.startswith(WEB))
        inner = fr_.evaluate("document.body?document.body.innerText.length:0") if fr_ else 0
        check(fr_ is not None and fr_.evaluate("document.title") != "" and inner > 0, lang + " : onglet multiACE : la vraie interface de multiACE se charge dans le cadre (%s, %d caractères)" % (fr_.evaluate("document.title") if fr_ else None, inner))
        box = pg.evaluate("document.getElementById('mf').getBoundingClientRect().top")
        check(box == 46, lang + " : onglet multiACE : cadre sous la bande (%s)" % box)
        st_txt = pg.inner_text("#strip")
        if full:
            check(("U1 affichée" in st_txt and "Atelier" in st_txt and "40 %" in st_txt and "hors ligne" in st_txt) if fr else ("Shown U1" in st_txt and "offline" in st_txt),
                  lang + " : onglet multiACE : bande %r" % st_txt)
        check(not left(st_txt), lang + " : bande sans français oublié %s" % left(st_txt))
        if fr:
            pg.screenshot(path="/home/claude/prive/test/shots/v0700_onglet_multiace_fr.png")
        pg.evaluate("window.__p.length=0"); pg.click("#strip [data-u1='%s']" % HB); pg.wait_for_timeout(60)
        check(pg.evaluate("window.__p") == [{"type": "use_u1", "host": HB}], lang + " : onglet multiACE : clic sur Bureau")
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "ask", "error": "Pas de multiACE sur cette U1", "host": HB}); pg.wait_for_timeout(60)
        check(pg.is_visible("#form") and pg.is_visible("#strip") and not pg.is_visible("#mf"), lang + " : onglet multiACE : U1 sans multiACE : message, bande gardée")
        check(not err, lang + " : onglet multiACE sans erreur JS %s" % err)
        pg.close()
    # caméras figées pendant l'envoi (onglet « U1 » et « Caméra en grand »), dans Chrome
    mb._LANG["v"] = "fr"
    for nm, html in (("onglet U1", mb.U1TAB_PAGE), ("caméra en grand", mb.BIGCAM_PAGE)):
        pg = br.new_page(viewport={"width": 1000, "height": 700})
        pg.goto(page(html, "cam_envoi")); pg.wait_for_timeout(100)
        A["calls"].clear()
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "data", "host": HA, "origin": "http://" + HA, "name": "", "sending": False}); pg.wait_for_timeout(1600)
        n1 = len([c for c in A["calls"] if "snapshot" in c])
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "data", "host": HA, "origin": "http://" + HA, "name": "", "sending": True}); pg.wait_for_timeout(300)
        A["calls"].clear(); pg.wait_for_timeout(1600)
        n2 = len([c for c in A["calls"] if "snapshot" in c])
        hid = pg.is_hidden("#live")
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "data", "host": HA, "origin": "http://" + HA, "name": "", "sending": False}); pg.wait_for_timeout(1600)
        n3 = len([c for c in A["calls"] if "snapshot" in c])
        check(n1 >= 2 and n2 == 0 and hid and n3 >= 2, "%s : caméra figée pendant l'envoi (%d images avant, %d pendant, %d après)" % (nm, n1, n2, n3))
        pg.close()
    # une seule U1 : la page part vers l'interface (comme avant)
    mb._LANG["v"] = "fr"
    pg = br.new_page(viewport={"width": 1000, "height": 700})
    pg.goto(page(mb.PAGE, "ma_tab_one")); pg.wait_for_timeout(100)
    pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "open", "url": WEB}); pg.wait_for_timeout(1500)
    check(pg.url == WEB, "onglet multiACE, une seule U1 : la page part vers l'interface de multiACE, comme avant")
    br.close()

print("ÉCHECS", fails)
sys.exit(1 if fails else 0)
