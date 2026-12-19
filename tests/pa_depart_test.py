"""0.59.0 : le PA mesuré au départ est gardé sur la bobine par le plugin (pa_depart.py). Aucune vraie U1.
1. pa_plan : têtes mesurées, voie de départ de chacune, fin de la mesure, sur un fichier écrit à la main et sur les
   fichiers préparés par le vrai code de multiACE 1.94 et 1.97 ;
2. PaKeeper sur une fausse U1 (Moonraker + multiACE) : rien avant la fin de la mesure, ACE_SPOOL_PA pour une bobine
   sans PA, rien pour une bobine qui l'a déjà, tête qui a changé de bobine, voie sans bobine, buse haut débit, refus de
   multiACE, U1 occupée un instant, autre impression, impression jamais lancée, et la boucle en arrière-plan ;
3. envoi depuis la fenêtre (vrai code de la U1) : suivi seulement avec « Débit (PA) au départ », message de l'envoi ;
4. fenêtre dans Chrome, en quatre langues : ce qui arrivera au PA de chaque tête mesurée au départ."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, json, os, re, sys, tempfile, threading, time
src = open("/home/claude/prive/test/u1code_test.py").read()
exec(src.split('ALL = {"bed": True, "flow": True, "cam": True}')[0])
from playwright.sync_api import sync_playwright

fails = 0
def check(c_, m):
    global fails
    print(("PASS " if c_ else "FAIL ") + m, flush=True)
    fails += 0 if c_ else 1

import subprocess
def _git_src(ref):
    def gs(p):
        try:
            return subprocess.check_output(["git", "-C", "/home/claude/src/multiACE", "show", "%s:multiace/%s" % (ref, p)],
                                           stderr=subprocess.DEVNULL).decode()
        except subprocess.CalledProcessError:
            return None
    out = {k: gs(p) for k, p in (("postprocess", "tools/post_process_virtual_toolheads.py"),
                                 ("core", "web/backend/preflight_core.py"), ("swap_cost", "tools/swap_cost.py"))}
    return {k: v for k, v in out.items() if v is not None}

# ---------------------------------------------------------------- 1. pa_plan
D = tempfile.mkdtemp()
A = os.path.join(D, "a.gcode")
lines = ["; HEADER_BLOCK_START\n", "M104 S220\n", "; multiACE auto-load: load 3 head(s)\n", "ACE_SET_PURGE RESET=1\n",
         "ACE_SWAP_HEAD HEAD=0 ACE=0 SLOT=2 INITIAL=1\n", "ACE_BG_SWAP HEAD=3 ACE=1 SLOT=0 ANTI_OOZE=0 QUIET=1\n",
         "ACE_SWAP_HEAD HEAD=1 ACE=0 SLOT=1 INITIAL=1\n", "ACE_SWAP_HEAD HEAD=3 ACE=1 SLOT=0 INITIAL=1\n",
         "; multiACE auto-load: end\n", "; multiACE preflight: flow calibration (moved behind the auto-load, heads loaded)\n",
         "T1 A0\n", "FLOW_CALIBRATE EXTRUDER=1\n", "; multiACE Bridge skipped: T3 A0\n", "; multiACE Bridge skipped: FLOW_CALIBRATE EXTRUDER=3\n",
         "T0 A0\n", "FLOW_CALIBRATE EXTRUDER=0\n", "T0\n", "; multiACE preflight: flow calibration end\n"]
END = sum(len(x.encode()) for x in lines)
open(A, "w").write("".join(lines) + "G1 X10 Y10 E1\nACE_SWAP_HEAD HEAD=1 ACE=0 SLOT=3\n" * 50)
check(mb.pa_plan(A) == {"heads": [1, 0], "initial": {1: (0, 1), 0: (0, 2)}, "end": END},
      "fichier écrit à la main : têtes 2 et 1 mesurées (4 décochée), voies de départ, fin de la mesure : %s" % mb.pa_plan(A))
B = os.path.join(D, "b.gcode"); open(B, "w").write("".join(lines[:9]) + "G1 X1\n" * 20)
check(mb.pa_plan(B) is None and mb.pa_plan(os.path.join(D, "absent.gcode")) is None, "sans mesure au départ (ou sans fichier) : rien")
import shutil
CAP = []
_pw = mb.pa_watch
mb.pa_watch = lambda h_, p_, t_, pr_: (CAP.append((p_, t_, dict(pr_ or {}))) or "")
if hasattr(mb, "clean_work_files"):       # 0.70.4 : le test relit le fichier préparé après l'envoi
    mb.clean_work_files = lambda: None
for ref in ("v1.94", "v1.97"):
    SRC.clear(); SRC.update(_git_src(ref)); LIVE.clear(); LIVE.update(LIVE_NOW); mb._u1code.update(sha=None)
    W.window = None; sent.clear()
    W.start(g, "real.gcode", host, delay=0)
    for _ in range(200):
        time.sleep(0.25)
        if sent and sent[-1].get("report"):
            break
    out1 = os.path.join(D, "f1_%s.gcode" % ref); out2 = os.path.join(D, "f2_%s.gcode" % ref)
    # fichier préparé comme pour « Envoyer sans lancer » : multiACE ajoute la mesure après le chargement automatique
    CAP.clear(); sent.clear()
    W._print("loadout", {"bed": False, "flow": True, "cam": False}, None, "upload")
    check(CAP and sent and sent[-1].get("done"), "%s : fichier préparé par le code de la U1 (%s)" % (ref, sent and sent[-1].get("text", "")[:80]))
    shutil.copy(CAP[0][0], out1)
    pl = mb.pa_plan(out1)
    txt = open(out1, encoding="utf-8", errors="replace").read(4 << 20)
    blk = txt[txt.index("; multiACE preflight: flow calibration ("):txt.index("; multiACE preflight: flow calibration end")]
    want = [int(x) for x in re.findall(r"^FLOW_CALIBRATE EXTRUDER=(\d)", blk, re.M)]
    ini = {int(a_): (int(b_), int(s_)) for a_, b_, s_ in re.findall(r"^ACE_SWAP_HEAD HEAD=(\d) ACE=(\d+) SLOT=(\d+)\b.*INITIAL=1", txt, re.M)}
    check(pl and pl["heads"] == want and len(want) >= 2 and all(pl["initial"][h] == ini.get(h) for h in want)
          and txt.encode("utf-8")[:pl["end"]].decode("utf-8", "replace").rstrip().endswith("; multiACE preflight: flow calibration end"),
          "%s : têtes mesurées au départ %s, voies %s" % (ref, pl and pl["heads"], pl and pl["initial"]))
    mb.limit_flow_heads(out1, out2, [want[0]])
    p2 = mb.pa_plan(out2)
    check(p2 and p2["heads"] == [want[0]], "%s : têtes décochées dans la fenêtre : pas suivies (%s)" % (ref, p2 and p2["heads"]))
mb.pa_watch = _pw
SRC.clear(); SRC.update(SRC_NOW); LIVE.clear(); LIVE.update(LIVE_NOW); mb._u1code.update(sha=None)

# ---------------------------------------------------------------- 2. PaKeeper sur une fausse U1
U = {}
def reset(**kw):
    U.clear()
    U.update({"ps": {"state": "printing", "filename": "x_multiACE.gcode"}, "pos": 0, "pa": {"extruder": 0.028, "extruder1": 0.0321},
              "state": {"printer_state": "printing", "nozzle_keys": ["0.4_standard"],
                        "toolheads": [{"idx": 0, "ace": 0, "slot": 2, "filament_detected": True}, {"idx": 1, "ace": 0, "slot": 1, "filament_detected": True},
                                      {"idx": 2, "ace": None, "slot": None}, {"idx": 3, "ace": 1, "slot": 0, "filament_detected": True}],
                        "spool_binding": {"0_2": "12", "0_1": "44"},
                        "spools": {"12": {"label": "Bambu Noir", "pa_matrix": {"0.4_standard": 0.028}}, "44": {"label": "CALAIB PLA"}}},
              "hc": {"head_nozzles": {"0": 0.4, "1": 0.4, "2": 0.4, "3": 0.4}, "head_nozzle_types": {"0": "standard", "1": "standard"}},
              "ext": {}, "macros": [], "macro_err": None, "state_err": 0})
    U.update(kw)
class P(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _j(self, code, obj):
        b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith("/printer/objects/query?print_stats"):
            return self._j(200, {"result": {"status": {"print_stats": U["ps"], "virtual_sdcard": {"file_position": U["pos"], "is_active": True}}}})
        if self.path.startswith("/printer/objects/query?extruder"):
            out = {}                                # comme Moonraker : les champs demandés que l'objet a
            for n, fields in re.findall(r"(extruder\d?)=([a-z_,]+)", self.path):
                d = dict(U["ext"].get(n) or {})
                if n in U["pa"]:
                    d["pressure_advance"] = U["pa"][n]
                out[n] = {f: d[f] for f in fields.split(",") if f in d}
            return self._j(200, {"result": {"status": out}})
        if self.path.endswith("/multiace/api/state"):
            if U["state_err"]:
                U["state_err"] -= 1
                return self._j(500, {"detail": "Klipper busy"})
            return self._j(200, U["state"])
        if self.path.endswith("/multiace/api/preflight/livedata"):
            return self._j(200, {"live_slots": [], "head_ctx": U["hc"]})
        self._j(404, {})
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); body = json.loads(self.rfile.read(n) or b"{}")
        if self.path.endswith("/multiace/api/macro"):
            U["macros"].append(body)
            if U["macro_err"]:
                return self._j(500, {"detail": json.dumps({"error": {"message": U["macro_err"]}})})
            a = body.get("args") or {}
            if body.get("name") == "ACE_SPOOL_PA":
                U["state"]["spools"][str(a["ID"])].setdefault("pa_matrix", {})[a["KEY"]] = a["VALUE"]
            return self._j(200, {"ok": True})
        self._j(404, {})
ps_ = http.server.ThreadingHTTPServer(("127.0.0.1", 0), P); threading.Thread(target=ps_.serve_forever, daemon=True).start()
H2 = "127.0.0.1:%d" % ps_.server_address[1]
POSTS = []
mb._PANEL._post = lambda d: POSTS.append(d)
K = mb.PaKeeper()
K.thread = threading.current_thread()       # pas de boucle en arrière-plan : on appelle tick à la main
def job():
    POSTS.clear()
    K.add(H2, A, "x_multiACE.gcode")
    return K.jobs[(H2, "x_multiACE.gcode")]
def spa():
    return [(m["args"]["ID"], m["args"]["KEY"], m["args"]["VALUE"]) for m in U["macros"] if m.get("name") == "ACE_SPOOL_PA"]

reset(ps={"state": "standby", "filename": ""})
j = job(); K.tick(j)
check(not U["macros"] and (H2, "x_multiACE.gcode") in K.jobs and not j["seen"], "pas encore lancée : on attend")
U["ps"] = {"state": "printing", "filename": "x_multiACE.gcode"}; U["pos"] = END - 1; K.tick(j)
check(not U["macros"] and j["seen"] and (H2, "x_multiACE.gcode") in K.jobs, "mesure du départ pas finie : on attend encore")
U["pos"] = END + 500; K.tick(j)
check(spa() == [("44", "0.4_standard", 0.0321)] and (H2, "x_multiACE.gcode") not in K.jobs,
      "mesure finie : PA de T2 écrit sur la bobine #44 (ACE_SPOOL_PA), rien pour la #12 qui l'a déjà : %s" % spa())
check(POSTS and POSTS[-1]["kind"] == "info" and POSTS[-1]["command"] == "guard"
      and POSTS[-1]["text"] == "PA mesuré au départ gardé sur la bobine #44 (T2, 0.4 mm standard) : 0.0321. "
                               "PA déjà gardé sur la bobine #12 (T1) : 0.0280.",
      "panneau : %s" % (POSTS and POSTS[-1]["text"]))
reset(); U["pos"] = END
U["state"]["toolheads"][1].update(ace=0, slot=3)
j = job(); K.tick(j)
check(spa() == [] and POSTS[-1]["kind"] == "warn" and "T2 : la bobine a changé avant la lecture du PA, rien gardé." in POSTS[-1]["text"],
      "T2 a déjà changé de bobine : rien gardé pour elle : %s" % POSTS[-1]["text"])
reset(); U["pos"] = END; U["state"]["spool_binding"] = {"0_2": "12"}
j = job(); K.tick(j)
check(spa() == [] and "T2 : PA mesuré (0.0321) non gardé : aucune bobine liée à la voie." in POSTS[-1]["text"], "voie sans bobine liée : dit, rien écrit")
reset(); U["pos"] = END; U["hc"]["head_nozzle_types"]["1"] = "high_flow"
j = job(); K.tick(j)
check(spa() == [("44", "0.4_high_flow", 0.0321)] and "(T2, 0.4 mm haut débit)" in POSTS[-1]["text"], "buse haut débit : clé 0.4_high_flow : %s" % spa())
reset(); U["pos"] = END; U["hc"] = {}; U["state"]["nozzle_keys"] = ["0.4_standard", "0.6_standard"]
j = job(); K.tick(j)
check(spa() == [] and "T2 : buse de la tête inconnue, PA (0.0321) non gardé." in POSTS[-1]["text"], "buses inconnues et différentes : rien écrit")
reset(); U["pos"] = END; U["hc"] = {}
j = job(); K.tick(j)
check(spa() == [("44", "0.4_standard", 0.0321)], "U1 sans diamètres dans livedata : la seule clé de multiACE")
reset(); U["pos"] = END; U["ext"] = {"extruder1": {"nozzle_diameter": 0.6, "nozzle_volume_type": "high_flow"}}
j = job(); K.tick(j)
check(spa() == [("44", "0.6_high_flow", 0.0321)] and "(T2, 0.6 mm haut débit)" in POSTS[-1]["text"],
      "clé de buse lue sur l'objet extruder de Moonraker comme multiACE, avant livedata : %s" % spa())
reset(); U["pos"] = END; U["hc"] = {}; U["state"]["nozzle_keys"] = []; U["ext"] = {"extruder1": {"nozzle_diameter": 0.4}}
j = job(); K.tick(j)
check(spa() == [("44", "0.4_standard", 0.0321)], "U1 sans type de buse (firmware d'avant 1.6) : « standard », comme multiACE : %s" % spa())
reset(); U["pos"] = END; U["macro_err"] = "PA is managed by SpoolLink in this spool mode"
j = job(); K.tick(j)
check(POSTS[-1]["kind"] == "warn" and "T2 : PA mesuré (0.0321) non gardé : PA is managed by SpoolLink in this spool mode" in POSTS[-1]["text"],
      "multiACE refuse (SpoolLink) : dit : %s" % POSTS[-1]["text"])
reset(); U["pos"] = END; U["state_err"] = 2
j = job(); K.tick(j); K.tick(j)
check(not U["macros"] and (H2, "x_multiACE.gcode") in K.jobs, "U1 occupée un instant : on réessaie")
K.tick(j)
check(spa() == [("44", "0.4_standard", 0.0321)], "au 3e essai : gardé")
reset(); U["pos"] = END; U["state_err"] = 9
j = job(); K.tick(j); K.tick(j); K.tick(j)
check(not U["macros"] and (H2, "x_multiACE.gcode") not in K.jobs and "non gardé" in POSTS[-1]["text"], "U1 injoignable 3 fois : abandon, dit")
reset(); U["pos"] = 0
j = job(); K.tick(j); U["ps"] = {"state": "printing", "filename": "autre.gcode"}; U["pos"] = END + 10; K.tick(j)
check(not U["macros"] and (H2, "x_multiACE.gcode") not in K.jobs, "une autre impression a pris la place : oublié")
reset(ps={"state": "standby", "filename": ""})
j = job(); j["at"] -= 7 * 3600; K.tick(j)
check((H2, "x_multiACE.gcode") not in K.jobs, "jamais lancée après 6 h : oublié")
check(mb.pa_watch(H2, A, "y.gcode", {"flow": False}) == "" and mb.pa_watch(H2, B, "y.gcode", {"flow": True}) == ""
      and not mb._PA.jobs, "« Débit (PA) au départ » décoché, ou pas de mesure dans le fichier : rien à suivre")
# la vraie boucle en arrière-plan
reset(); U["pos"] = END
note = mb.pa_watch(H2, A, "x_multiACE.gcode", {"flow": True})
t0 = time.time()
while time.time() - t0 < 15 and not spa():
    time.sleep(0.2)
check(note.startswith(" Le PA mesuré au départ sera gardé sur les bobines par le plugin") and spa() == [("44", "0.4_standard", 0.0321)],
      "boucle en arrière-plan : gardé en %.1f s" % (time.time() - t0))
t0 = time.time()
while time.time() - t0 < 15 and mb._PA.thread is not None:
    time.sleep(0.2)
check(mb._PA.thread is None and not mb._PA.jobs, "plus rien à suivre : la boucle s'arrête")

# ---------------------------------------------------------------- 3. envoi depuis la fenêtre (vrai code de la U1 1.94)
SRC.clear(); SRC.update(_git_src("v1.94")); LIVE.clear(); LIVE.update(LIVE_NOW); mb._u1code.update(sha=None)
W.window = None; sent.clear()
W.start(g, "real.gcode", host, delay=0)
for _ in range(200):
    time.sleep(0.25)
    if sent and sent[-1].get("report"):
        break
d94 = copy.deepcopy(sent[-1])
_add = mb._PA.add
ADDED = []
mb._PA.add = lambda h_, p_, t_: ADDED.append((h_, t_, mb.pa_plan(p_))) or True
for flow in (True, False):
    ADDED.clear(); UP.clear(); sent.clear()
    W._print("loadout", {"bed": False, "flow": flow, "cam": False}, None, "print")
    r_ = sent[-1] if sent else {}
    if flow:
        check(r_.get("done") and ADDED and ADDED[0][0] == host and re.fullmatch(r"real_multiACE_\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d(-\d+)?\.gcode", ADDED[0][1]) and ADDED[0][2]["heads"]
              and "Le PA mesuré au départ sera gardé sur les bobines par le plugin" in r_.get("text", ""),
              "Lancer avec « Débit (PA) au départ » : suivi (%s), dit dans le message" % (ADDED and ADDED[0][2]["heads"]))
    else:
        check(r_.get("done") and not ADDED and "PA mesuré au départ" not in r_.get("text", ""), "sans « Débit (PA) au départ » : rien à suivre")
ADDED.clear(); sent.clear()
W._print("loadout", {"bed": False, "flow": True, "cam": False}, None, "upload")
check(ADDED and re.fullmatch(r"real_multiACE_\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d(-\d+)?\.gcode", ADDED[0][1]), "envoyer sans lancer : suivi aussi (lancé plus tard depuis l'écran)")
mb._PA.add = _add

# ---------------------------------------------------------------- 4. fenêtre dans Chrome
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True)
def url(dd, nm, lang):
    mb._LANG["v"] = lang
    h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(h if lang == "fr" else mb.i18n_page(h))
    return "file:///home/claude/testdata/%s.html" % nm
lanes = ["%d_%d" % (s_["ace"], s_["slot"]) for s_ in d94["report"]["live_slots"]]
CASES = {"pa": ({k: {"spool": "12", "grams": 500, "pa": {"0.4_standard": 0.028}} for k in lanes},
                {"fr": "PA mémorisé 0.0280", "en": "Stored PA 0.0280", "de": None, "zh": None}),
         "kept": ({k: {"spool": "44", "grams": 500, "pa": {}} for k in lanes},
                  {"fr": "mesuré au départ, gardé sur la bobine #44", "en": "measured at start, saved on spool #44",
                   "de": "beim Start gemessen, auf Spule #44 gespeichert", "zh": "开始时测量，保存到料盘 #44"}),
         "lost": ({}, {"fr": "aucune bobine liée à la voie : le PA mesuré ne sera pas gardé", "en": "no spool linked to the lane: the measured PA won't be saved",
                       "de": "keine Spule mit dem Slot verknüpft: der gemessene PA wird nicht gespeichert", "zh": "槽位未关联料盘：测得的 PA 不会被保存"})}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh"):
        for case, (slots, exp) in CASES.items():
            dd = copy.deepcopy(d94); dd["view"] = "pro"
            dd["prefs"] = {"bed": False, "zone": True, "flow": True, "cam": False, "soft": True, "unload": None}
            dd["load"]["slots"] = slots; dd["load"]["dia"] = "0.4"; dd["load"]["real"] = ["Standard"] * 4
            pg = br.new_page(viewport={"width": 1220, "height": 1700}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(url(dd, "pa_%s_%s" % (case, lang), lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(150)
            sm = pg.evaluate("""()=>Array.prototype.map.call(document.querySelectorAll('.start .fh'),function(e){var s=e.closest('label').querySelector('small');return s?s.textContent:null})""")
            ok = sm and all(x is not None and (exp[lang] is None or x == exp[lang]) for x in sm)
            if exp[lang] is None:
                ok = ok and all(re.search(r"0\.0280$", x) for x in sm)
            check(ok and not errs, "%s : %s : sous chaque tête mesurée au départ : %s" % (lang, case, sm))
            if lang in ("fr", "en") and case == "lost":
                pg.screenshot(path="/home/claude/prive/test/shots/v0590_pa_depart_%s.png" % lang, full_page=True)
            pg.close()
    br.close()

mb._LANG["v"] = "fr"
ps_.shutdown(); srv.shutdown()
print("ÉCHECS :", fails)
sys.exit(1 if fails else 0)
