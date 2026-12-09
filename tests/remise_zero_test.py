"""0.67.6 (remise_zero.py) : « Remise à zéro ».
1. Python (fausse U1) : file de Bridge vidée, Tout décharger, têtes vérifiées vides, ACE_CLEAR_HEADS, message final ;
   refus (impression, pause, échange, Tout décharger en cours, action de la file en cours) sans rien envoyer ;
   homing seulement avec l'option ; tête encore pleine après Tout décharger : arrêt, mémoire PAS effacée ; têtes
   manuelles / chargeurs ignorées.
2. Panneau dans Chrome (fr, en) : bouton dans la fiche d'une tête, deux clics, message reset_heads envoyé, grisé
   pendant l'impression."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, json, os, sys, tempfile, time, types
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
mb.RESET_SETTLE = 0.3; mb.QUEUE_POLL = 0.01

class U1:
    def __init__(self):
        self.ps, self.swap, self.ua, self.homed = "standby", False, False, "xyz"
        self.heads = [{"idx": h, "filament_detected": True, "ace": 0, "slot": h} for h in range(4)]
        self.stuck, self.calls = set(), []
    def state(self, timeout=None):
        return {"printer_state": self.ps, "swap_in_progress": self.swap, "unload_all_active": self.ua,
                "toolheads": copy.deepcopy(self.heads)}
    def homed_axes(self, timeout=None): return self.homed
    def home(self, timeout=None): self.calls.append(("G28",)); self.homed = "xyz"
    def macro(self, name, args, timeout=None):
        self.calls.append((name, dict(args)))
        if name == "ACE_UNLOAD_ALL_HEADS":
            for t in self.heads:
                if t["idx"] not in self.stuck and not t.get("manual") and not t.get("feeder"):
                    t.update(filament_detected=False, ace=None, slot=None)
        if name == "ACE_CLEAR_HEADS":
            for t in self.heads: t.update(ace=None, slot=None)
P = mb._PANEL
posts = []
P._post = lambda d: posts.append(d)
P._queue_post = lambda: None
def run(u, auto_home=True, queue=None):
    posts.clear()
    mb.MultiAce = lambda h: u
    mb.load_settings = (lambda f: (lambda: dict(f(), auto_home=auto_home)))(mb._orig_ls)
    with P._qlock:
        P._queue = queue or []
    try:
        P._reset_heads("u1.test"); return None
    except mb.MultiAceError as e:
        return str(e)
mb._orig_ls = mb.load_settings

u = U1(); P._queue = []
err = run(u, queue=[{"id": 1, "status": "attente"}, {"id": 2, "status": "échec"}])
check(err is None and u.calls == [("ACE_UNLOAD_ALL_HEADS", {}), ("ACE_CLEAR_HEADS", {})], "remise à zéro : Tout décharger puis ACE_CLEAR_HEADS %s" % u.calls)
check(P._queue == [] and not P._paused, "file de Bridge vidée")
done = [p for p in posts if p.get("command") == "done"]
check(done and done[-1]["ok"] and "Éteins puis rallume la U1" in done[-1]["text"], "message final : éteindre / rallumer, recharger")
check(any(p.get("command") == "status" and "déchargement de toutes les têtes" in p.get("text", "") for p in posts), "état affiché pendant le déchargement")
for ps, sw, ua, nm in (("printing", False, False, "impression"), ("paused", False, False, "pause"), ("standby", True, False, "échange"),
                       ("standby", False, True, "Tout décharger en cours"), ("busy", False, False, "U1 occupée")):
    u = U1(); u.ps, u.swap, u.ua = ps, sw, ua
    err = run(u)
    check(err and "remise à zéro refusée" in err and not u.calls, "refus (%s) : rien envoyé (%s)" % (nm, err))
u = U1(); err = run(u, queue=[{"id": 1, "status": "en cours"}, {"id": 2, "status": "attente"}])
check(err and "file est en cours" in err and not u.calls and len(P._queue) == 2, "action de la file en cours : refus, file gardée")
u = U1(); u.homed = "xy"; err = run(u, auto_home=False)
check(err and "homing" in err and not u.calls, "pas référencée, homing automatique décoché : message, rien bougé")
u = U1(); u.homed = "xy"; err = run(u, auto_home=True)
check(err is None and u.calls[0] == ("G28",), "homing automatique coché : G28 d'abord")
u = U1(); u.stuck = {2}; err = run(u)
check(err and err.startswith("T3 encore pleine(s)") and ("ACE_CLEAR_HEADS", {}) not in u.calls, "T3 encore pleine : arrêt, mémoire PAS effacée (%s)" % err)
u = U1(); u.heads[3].update(manual=True); u.heads[1].update(feeder=0); err = run(u)
check(err is None and ("ACE_CLEAR_HEADS", {}) in u.calls, "têtes manuelles / chargeurs ignorées pour la vérification")
mb.load_settings = mb._orig_ls

# commande reçue du panneau -> _safety -> travail
got = []
P._reset_heads = lambda host: got.append(host)
mb.effective_host = lambda: "u1.test"
P.on_message({"command": "reset_heads"}); time.sleep(0.3)
check(got == ["u1.test"], "commande reset_heads du panneau : remise à zéro lancée")

# ---------------------------------------------------------------- 2
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
os.makedirs("/home/claude/testdata", exist_ok=True)
send = lambda pg, m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        if lang != "fr":
            h = mb.i18n_page(h)
        open("/home/claude/testdata/remise_zero_%s.html" % lang, "w").write(h)
        pg = br.new_page(viewport={"width": 460, "height": 1200}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/remise_zero_%s.html" % lang)
        send(pg, {"command": "prefs", "host": "u1.test", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
        f = copy.deepcopy(FIX); f["printer_state"] = "ready"
        send(pg, {"command": "state", "state": f, "dry": {}, "printer": "U1"}); time.sleep(0.6)
        sel = pg.evaluate("""(function(){var e=document.querySelector('.head[data-pk="h:0"]');if(e){e.click();return e.getAttribute('data-pk')}return null})()""")
        time.sleep(0.4)
        b = pg.query_selector('button[data-act="reset"]')
        check(sel and b is not None, lang + " : bouton dans la fiche de la tête (%s)" % sel)
        if b:
            lab = b.inner_text()
            check(lab == ("Remise à zéro" if lang == "fr" else "Reset") and not b.is_disabled(), lang + " : libellé « %s », actif au repos" % lab)
            b.click(); time.sleep(0.2)
            n1 = len([x for x in pg.evaluate("window.__p") if x.get("command") == "reset_heads"])
            pg.click('button[data-act="reset"]'); time.sleep(0.3)
            n2 = len([x for x in pg.evaluate("window.__p") if x.get("command") == "reset_heads"])
            check(n1 == 0 and n2 == 1, lang + " : deux clics, un seul envoi (%d puis %d)" % (n1, n2))
            check(pg.inner_text('button[data-act="reset"]') == lab, lang + " : le bouton reprend son nom après l'envoi")
            if lang == "fr":
                pg.screenshot(path="/home/claude/prive/test/shots/remise_zero_fr.png", full_page=True)
        f = copy.deepcopy(FIX); f["printer_state"] = "printing"
        send(pg, {"command": "done", "ok": True, "text": "x"})
        send(pg, {"command": "state", "state": f, "dry": {}, "printer": "U1"}); time.sleep(0.5)
        pg.evaluate("""(function(){var e=document.querySelector('.head[data-pk="h:0"]');if(e&&!document.querySelector('button[data-act="reset"]'))e.click()})()""")
        time.sleep(0.3)
        b = pg.query_selector('button[data-act="reset"]')
        check(b is not None and b.is_disabled(), lang + " : grisé pendant l'impression")
        check(not errs, lang + " : pas d'erreur JS %s" % errs[:2])
        pg.close()
    br.close()
mb._LANG["v"] = "fr"
print("\nÉCHECS : %d" % fails)
