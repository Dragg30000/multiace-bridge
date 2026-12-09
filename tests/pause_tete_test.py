"""0.67.5 (pause_tete.py).
1. heads_by_sensor : pour une tête ACE, filament_detected = filament_at_extruder (porte gardée) ; rien sinon ;
   MultiAce.state l'utilise.
2. _exec : en pause, Charger / Échanger / Décharger une tête acceptés, recharger la même bobine = vider puis charger,
   décharger une tête vue vide = envoyé ; en impression tout refusé ; « Tout décharger » et échange multiACE en cours :
   refusés ; hors pause « Déjà en place » / « Déjà vide » comme avant ; porte pleine mais capteur vide : « Charger » part.
3. Panneau dans Chrome (mode tête de multiACE) : boutons actifs en pause, grisés en impression et pendant un échange,
   « Tout décharger » grisé en pause."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, inspect, json, os, sys, tempfile, time, types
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
check(not hasattr(mb, "EndsWatch") and "endsHTML" not in mb.U1_PAGE and "ends_prepare" not in inspect.getsource(mb),
      "« Finir mes fins de bobine » n'est plus dans le plugin")

# ---------------------------------------------------------------- 1
HB = mb.heads_by_sensor
st = {"toolheads": [{"filament_detected": True, "filament_at_extruder": False},
                    {"filament_detected": False, "filament_at_extruder": True},
                    {"filament_detected": True, "filament_at_extruder": None},
                    {"filament_detected": True, "filament_at_extruder": False, "manual": True}]}
r = HB(copy.deepcopy(st)); t = r["toolheads"]
check(t[0]["filament_detected"] is False and t[0]["filament_gate"] is True, "porte pleine, capteur vide : tête vide")
check(t[1]["filament_detected"] is True, "capteur plein : tête chargée")
check(t[2]["filament_detected"] is True and "filament_gate" not in t[2], "multiACE sans capteur : inchangé")
check(t[3]["filament_detected"] is True, "tête manuelle : inchangée")
check(HB(r) == r and HB(None) is None and HB({"x": 1}) == {"x": 1}, "deux fois de suite / autre chose : sans effet")
check("heads_by_sensor(" in inspect.getsource(mb.MultiAce.state), "MultiAce.state passe par heads_by_sensor")

# ---------------------------------------------------------------- 2
class U1:
    """Comme multiACE 1.97 : filament_detected = porte de la voie, filament_at_extruder = capteur de la tête."""
    def __init__(self):
        self.ps, self.swap = "standby", False
        self.h = [{"ace": 0, "slot": h, "sensor": True} for h in range(4)]
        self.calls = []
    def state(self, timeout=None):
        hs = [{"idx": i, "ace": x["ace"], "slot": x["slot"], "filament_detected": x["ace"] is not None,
               "filament_at_extruder": x["sensor"]} for i, x in enumerate(self.h)]
        return HB({"printer_state": self.ps, "toolheads": hs, "swap_in_progress": self.swap,
                   "aces": [{"idx": a, "slots": [{"idx": s, "material": "PLA", "color": "#888888", "state": "ready"} for s in range(4)]} for a in (0, 1)]})
    def homed_axes(self, timeout=None): return "xyz"
    def macro(self, name, args, timeout=None):
        self.calls.append((name, dict(args)))
        x = self.h[args["HEAD"]] if "HEAD" in args else None
        if name == "ACE_UNLOAD_HEAD": x.update(ace=None, slot=None, sensor=False)
        elif name in ("ACE_LOAD_HEAD", "ACE_SWAP_HEAD"): x.update(ace=args["ACE"], slot=args["SLOT"], sensor=True)
P = mb._PANEL; P._post = lambda d: None
mb.load_settings = (lambda f: (lambda: dict(f(), auto_home=False)))(mb.load_settings)
def ex(ps, name, args, prep=None, swap=False):
    u = U1(); u.ps = ps; u.swap = swap
    if prep: prep(u)
    ok, text = None, ""
    try:
        ok, text, _f = P._exec(u, name, args, False, queued=True)
    except Exception as e:
        text = str(e)
    return ok, text, u.calls
def empty1(u): u.h[1].update(ace=None, slot=None, sensor=False)
def empty0(u): u.h[0].update(ace=None, slot=None, sensor=False)
ok, t, c = ex("paused", "ACE_LOAD_HEAD", {"HEAD": 1, "ACE": 0, "SLOT": 1}, empty1)
check(ok and c == [("ACE_LOAD_HEAD", {"HEAD": 1, "ACE": 0, "SLOT": 1})], "pause : Charger accepté (%s)" % t)
ok, t, c = ex("paused", "ACE_UNLOAD_HEAD", {"HEAD": 0})
check(ok and c == [("ACE_UNLOAD_HEAD", {"HEAD": 0})], "pause : Décharger accepté (%s)" % t)
ok, t, c = ex("paused", "ACE_LOAD_HEAD", {"HEAD": 0, "ACE": 1, "SLOT": 0})
check(ok and c and c[0][0] == "ACE_SWAP_HEAD", "pause : tête pleine -> Échanger (%s)" % c)
ok, t, c = ex("paused", "ACE_LOAD_HEAD", {"HEAD": 0, "ACE": 0, "SLOT": 0})
check(ok and c == [("ACE_UNLOAD_HEAD", {"HEAD": 0}), ("ACE_LOAD_HEAD", {"HEAD": 0, "ACE": 0, "SLOT": 0})], "pause : recharger la même bobine = vider puis charger %s" % c)
ok, t, c = ex("paused", "ACE_UNLOAD_HEAD", {"HEAD": 0}, empty0)
check(ok and c == [("ACE_UNLOAD_HEAD", {"HEAD": 0})], "pause : décharger une tête vue vide = envoyé (%s)" % t)
ok, t, c = ex("printing", "ACE_LOAD_HEAD", {"HEAD": 1, "ACE": 0, "SLOT": 1}, empty1)
check(not ok and "en impression" in t and not c, "impression : toujours refusé")
ok, t, c = ex("paused", "ACE_UNLOAD_ALL_HEADS", {})
check(not ok and "en pause" in t and not c, "pause : « Tout décharger » refusé")
ok, t, c = ex("paused", "ACE_LOAD_HEAD", {"HEAD": 1, "ACE": 0, "SLOT": 1}, empty1, swap=True)
check(not ok and not c, "pause pendant un échange multiACE : refusé")
ok, t, c = ex("standby", "ACE_LOAD_HEAD", {"HEAD": 0, "ACE": 0, "SLOT": 0})
check(ok and not c and t.startswith("Déjà en place"), "hors pause : « Déjà en place »")
ok, t, c = ex("standby", "ACE_UNLOAD_HEAD", {"HEAD": 0}, empty0)
check(ok and not c and t.startswith("Déjà vide"), "hors pause : « Déjà vide »")
def stub(u): u.h[1]["sensor"] = False
ok, t, c = ex("standby", "ACE_LOAD_HEAD", {"HEAD": 1, "ACE": 0, "SLOT": 1}, stub)
check(ok and c == [("ACE_LOAD_HEAD", {"HEAD": 1, "ACE": 0, "SLOT": 1})], "porte pleine mais capteur vide : « Charger » part (avant : « Déjà en place ») %s" % c)

# ---------------------------------------------------------------- 3
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state_head.json"))
os.makedirs("/home/claude/testdata", exist_ok=True)
h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
open("/home/claude/testdata/pause_tete_panel.html", "w").write(h)
send = lambda pg, m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = br.new_page(viewport={"width": 460, "height": 1100}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file:///home/claude/testdata/pause_tete_panel.html")
    send(pg, {"command": "prefs", "host": "u1.test", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
    res = {}
    for ps, swap in (("paused", False), ("printing", False), ("paused", True)):
        f = copy.deepcopy(FIX); f["printer_state"] = ps; f["swap_in_progress"] = swap
        send(pg, {"command": "state", "state": f, "dry": {}, "printer": "U1"}); time.sleep(0.6)
        if pg.query_selector("#legacy .hm4"):          # 0.69.0 : mode tête en colonnes : les boutons sont dans la fiche
            got = []
            for key in pg.eval_on_selector_all("#legacy [data-pk]", "es=>es.filter(function(e){return !e.classList.contains('vide')}).map(function(e){return e.dataset.pk})"):
                pg.click('#legacy [data-pk="%s"]' % key); pg.wait_for_timeout(80)
                got += pg.eval_on_selector_all("#sheet button[data-act=unload],#sheet button[data-act=load],#sheet button[data-act=swap]", "b=>b.map(x=>x.disabled)")
                if pg.query_selector("#sheet [data-close]"): pg.click("#sheet [data-close]"); pg.wait_for_timeout(50)
            res[(ps, swap)] = got
        else:
            res[(ps, swap)] = pg.eval_on_selector_all("button[data-act=unload],button[data-act=load],button[data-act=swap]", "b=>b.map(x=>x.disabled)")
    check(res[("paused", False)] and not any(res[("paused", False)]), "panneau en pause : boutons Charger / Décharger actifs %s" % res[("paused", False)])
    check(res[("printing", False)] and all(res[("printing", False)]), "panneau en impression : boutons grisés")
    check(res[("paused", True)] and all(res[("paused", True)]), "pause pendant un échange : boutons grisés")
    f = copy.deepcopy(FIX); f["printer_state"] = "paused"; send(pg, {"command": "state", "state": f, "dry": {}, "printer": "U1"}); time.sleep(0.5)
    ua = pg.eval_on_selector("#ua", "b=>b.disabled") if pg.query_selector("#ua") else True
    check(ua, "pause : « Tout décharger » grisé")
    check(not errs, "pas d'erreur JS %s" % errs[:2])
    br.close()
print("\nÉCHECS : %d" % fails)
