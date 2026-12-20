"""0.70.5 : plusieurs OrcaSlicer ouverts (ORCA_PLUS…) : une seule copie de Bridge mène (sons, alertes, notifications
de fin, garde-fou, séchage long), les autres restent muettes ; relais quand la copie qui mène se ferme ou plante ;
plans de séchage long relus quand une autre fenêtre les change. Simulation : faux OrcaSlicer, pas de réseau."""
import sys, os, types, importlib.util, tempfile, time, threading, subprocess, json
FILE = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("MB_FILE", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "multiace_bridge_any.py"))
STORE = os.environ.get("UC_STORE") or tempfile.mkdtemp()
R = types.SimpleNamespace(success=lambda *a: ("ok",) + a, failure=lambda *a: ("fail",) + a, skipped=lambda *a: ("skip",) + a)
PR = types.SimpleNamespace(RecoverableError="RecoverableError", FatalError="FatalError")
Step = types.SimpleNamespace(psGCodePostProcess="post", other="other")
class P:
    def __init__(s, d): s.d = d
    def config_value(s, k): return s.d.get(k, "")
bundle = types.SimpleNamespace(current_printer_preset=lambda: P({"printer_model": "Snapmaker U1", "print_host": "192.168.1.50"}),
                               full_config_value=lambda k: "", prints=types.SimpleNamespace(edited_preset=lambda: P({})))
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
  slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object, Step=Step), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
  base=object, plugin=lambda c: c, ExecutionResult=R, PluginResult=PR,
  host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: STORE), preset_bundle=lambda: bundle))

def load(name):
    spec = importlib.util.spec_from_file_location(name, FILE); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m

if os.environ.get("UC_CHILD"):            # une autre fenêtre d'OrcaSlicer, qui mène puis plante (tuée)
    c = load("enfant"); print("lead=%s" % c.bridge_lead(), flush=True); time.sleep(60); sys.exit(0)

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

A = load("fenetre_a")          # premier OrcaSlicer ouvert
B = load("fenetre_b")          # deuxième (onglet ORCA_PLUS, ou copie privée à côté de la publique)
notes = {"A": [], "B": []}
for k, m in (("A", A), ("B", B)):
    m._orca_notice = (lambda lst: (lambda text, warn=False: lst.append(text) or True))(notes[k])
ok(os.path.dirname(A._settings_path()) == os.path.dirname(B._settings_path()), "les deux copies partagent le dossier de réglages")

# 1. une seule copie mène
ok(A.bridge_lead() is True, "1re fenêtre : mène")
ok(B.bridge_lead() is False, "2e fenêtre : ne mène pas")
ok(A.bridge_lead() is True and B.bridge_lead() is False, "état stable aux appels suivants")
ok(notes["B"] == [B.tr(B.LEAD_TXT)] and not notes["A"], "une seule notice dans la 2e fenêtre (%s)" % notes)
B.bridge_lead(); B._LEAD["t"] = None; B.bridge_lead()
ok(len(notes["B"]) == 1, "pas de notice répétée quand la 2e réessaie")
info = json.load(open(os.path.join(os.path.dirname(A._settings_path()), "bridge_active.json")))
ok(info.get("pid") == os.getpid() and info.get("version") == A.VERSION, "bridge_active.json : pid et version de la copie qui mène")

# 2. sons : seulement la copie qui mène ; « Écouter » (forcé) marche partout
for m in (A, B): m._SOUND.log.clear()
A._SOUND.play("done"); B._SOUND.play("done")
ok(len(A._SOUND.log) == 1 and len(B._SOUND.log) == 0, "son de fin joué une seule fois (A %d, B %d)" % (len(A._SOUND.log), len(B._SOUND.log)))
B._SOUND.play("err", force=True)
ok(len(B._SOUND.log) == 1, "« Écouter » dans la 2e fenêtre : son joué quand même")

# 3. notifications et alertes de fin / pause / erreur : une seule fois
said = {"A": [], "B": []}
for k, m in (("A", A), ("B", B)):
    m.notify_print = (lambda lst: (lambda t, x, w=False: lst.append(("notify", t)) or True))(said[k])
    m._ALERTS.event = (lambda lst: (lambda host, kind, title, text="", info=None, test=False: lst.append(("alert", kind))))(said[k])
for m in (A, B):
    m._WATCH._say("192.168.1.50", "Impression terminée", "x.gcode", False, kind="completed", alert=True)
    m._WATCH._say("192.168.1.50", "La U1 signale une erreur", "boom", True, kind="klippy", alert=True)
ok(said["A"] == [("notify", A.tr("Impression terminée")), ("alert", "done"), ("notify", A.tr("La U1 signale une erreur")), ("alert", "klippy")],
   "1re fenêtre : notification + alerte (%s)" % said["A"])
ok(said["B"] == [], "2e fenêtre : ni notification ni alerte (%s)" % said["B"])

# 4. garde-fou et séchage long : une seule copie agit sur la U1
seen = {"A": 0, "B": 0}
for k, m in (("A", A), ("B", B)):
    m.load_settings = lambda: {"host": "192.168.1.50", "printers": [{"host": "192.168.1.50", "name": "U1"}], "ace_guard": True}
    m.GUARD_POLL = 0.05
    m._GUARD._watch = (lambda kk: (lambda host, st, guards: seen.__setitem__(kk, seen[kk] + 1)))(k)
    m._STOP.clear()
ths = [threading.Thread(target=m._GUARD._loop, daemon=True) for m in (A, B)]
for t in ths: t.start()
time.sleep(0.6)
A._STOP.set(); B._STOP.set()
for t in ths: t.join(2)
ok(seen["A"] >= 3 and seen["B"] == 0, "garde-fou : 1re fenêtre seulement (A %d passages, B %d)" % (seen["A"], seen["B"]))
A._STOP.clear(); B._STOP.clear()

# 5. la 1re fenêtre se ferme : la 2e prend le relais (au plus LEAD_EVERY s plus tard)
A.lead_release()
ok(B.bridge_lead() is False, "relais pas immédiat : la 2e attend son prochain essai")
B._LEAD["t"] -= B.LEAD_EVERY + 0.1
ok(B.bridge_lead() is True, "relais : la 2e fenêtre mène après la fermeture de la 1re")
ok(notes["B"][-1] == B.tr(B.TAKE_TXT), "notice « cette fenêtre prend le relais »")
A._LEAD["t"] = None
ok(A.bridge_lead() is False, "la 1re rouverte ne reprend pas la main")
for m in (A, B): m._SOUND.log.clear()
A._SOUND.play("done"); B._SOUND.play("done")
ok(len(A._SOUND.log) == 0 and len(B._SOUND.log) == 1, "après le relais : le son vient de la 2e fenêtre")
B.lead_release(); A.lead_release()

# 6. une fenêtre qui plante (tuée) rend la main
env = dict(os.environ, UC_CHILD="1", UC_STORE=STORE)
p = subprocess.Popen([sys.executable, os.path.abspath(__file__), FILE], env=env, stdout=subprocess.PIPE, text=True)
line = p.stdout.readline().strip()
ok(line == "lead=True", "autre OrcaSlicer (processus) : mène (%s)" % line)
A._LEAD["t"] = None
ok(A.bridge_lead() is False, "pendant ce temps, celle-ci ne mène pas")
p.kill(); p.wait()
A._LEAD["t"] = None
ok(A.bridge_lead() is True, "OrcaSlicer planté : verrou rendu par le système, celle-ci prend le relais")
A.lead_release()

# 7. verrou impossible (dossier illisible) : comme avant, la copie mène
C = load("fenetre_c")
C._orca_notice = lambda *a, **k: True
C._lead_path = lambda: os.path.join(STORE, "pas", "de", "dossier", "bridge_active.lock")
ok(C.bridge_lead() is True, "verrou impossible : Bridge mène comme avant (rien de muet par erreur)")

# 8. séchage long : un plan lancé ou arrêté dans une fenêtre est vu par l'autre
path = os.path.join(tempfile.mkdtemp(), "dry_plan_test.json")
d1 = A.DryPlans(path_fn=lambda: path, queued_fn=lambda a: False)
d2 = B.DryPlans(path_fn=lambda: path, queued_fn=lambda a: False)
ok(d2.active() == set(), "aucun plan au départ")
time.sleep(0.02)
d1.start(1, 55, 240)
ok(d2.active() == {1}, "plan lancé dans la 2e fenêtre : vu par celle qui mène")
r = d2.rt.get(1) or {}
ok(r.get("kick") is not None, "plan vu d'ailleurs : délai laissé au premier cycle (pas de 2e commande tout de suite)")
st = {"aces": [{"idx": 1, "connected": True, "dryer": {"status": "stop"}}]}
acts = d2.step(st, time.time(), time.monotonic())
ok(not any(a[0] == "dry_run" for a in acts), "pas de relance en double pendant le démarrage (%s)" % acts)
time.sleep(0.02)
d1.clear(1)
ok(d2.active() == set() and 1 not in d2.rt, "plan arrêté ailleurs : oublié par l'autre fenêtre")
time.sleep(0.02)
d2.start(2, 50, 120); mt = d2._mt
ok(d2.active() == {2} and d2._mt == mt, "notre propre écriture ne relit rien")
ok(d1.view().keys() == {"2"}, "vue du panneau de l'autre fenêtre à jour (%s)" % list(d1.view()))

# 9. textes dans les 7 langues, écran Bienvenue
code = open(FILE, encoding="utf-8").read()
acc = code.split('<div id="acc" class="acc"', 1)[1][:4000] if '<div id="acc" class="acc"' in code else ""
ok("<li>" + A.NEWS_TXT + "</li>" in acc if hasattr(A, "NEWS_TXT") else "sons, alertes et garde-fou une seule fois" in acc, "Bienvenue : nouveauté annoncée")
for L in ("en", "de", "zh", "es", "it", "ja"):
    A._LANG["v"] = L
    t1, t2 = A.tr(A.LEAD_TXT), A.tr(A.TAKE_TXT)
    ok(t1 != A.LEAD_TXT and t2 != A.TAKE_TXT and "garde-fou" not in t1 + t2, "%s : notices traduites (%s)" % (L, t1[:60]))
A._LANG["v"] = "fr"

print("ÉCHECS : %d" % len(fails))
sys.exit(1 if fails else 0)
