"""0.67.9 : « Auto-refill : autre couleur permise » (REPLENISH_IGNORE_COLOR de la U1) dans les réglages de l'imprimante
de la fenêtre d'envoi : lecture (print_task_config.replenish_ignore_color), commande, case dans la fenêtre (français,
anglais), cachée quand la U1 ne connaît pas le réglage, envoi par la fenêtre jusqu'à la commande."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, json, sys, time
sys.path.insert(0, "/home/claude/prive/test")
exec(open("/home/claude/prive/test/conseil_scenario.py").read())      # mb, W, d_cas2 : vrai code multiACE
from playwright.sync_api import sync_playwright

FAILS = []


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        FAILS.append(m)


FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""


def url(dd, nm, en=False):
    h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(mb.i18n_page(h) if en else h)
    return "file:///home/claude/testdata/%s.html" % nm


# ---------------------------------------------------------------- 1. lecture dans la U1 et commande
class Resp:
    def __init__(self, obj):
        self.b = json.dumps(obj).encode()

    def read(self):
        return self.b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Opener:
    def __init__(self, status):
        self.status, self.urls = status, []

    def open(self, u, timeout=None):
        self.urls.append(u)
        if self.status is None:
            raise OSError("refusé")
        return Resp({"result": {"status": self.status}})


class FC:
    host = "192.168.1.50"

    def state(self, timeout=None):
        return {"airprint_detection": True, "quad_replenish": False, "aces": []}


ok("refill_color" in mb.PSET_KEYS and mb.PSET_KEYS.index("refill_color") == mb.PSET_KEYS.index("refill") + 1,
   "clé refill_color juste après refill")
op0 = mb._OPENER
try:
    for v in (True, False):
        mb._OPENER = Opener({"print_task_config": {"auto_replenish_filament": True, "end_led_turn_off": False,
                                                   "replenish_ignore_color": v}})
        ps = mb.printer_settings(FC())
        u = mb._OPENER.urls[-1]
        ok(ps["refill_color"] is v and ps["refill"] is True, "lecture : replenish_ignore_color = %s" % v)
    ok("print_task_config=auto_replenish_filament,end_led_turn_off,replenish_ignore_color" in u and len(mb._OPENER.urls) == 1,
       "même requête Moonraker qu'avant, un champ de plus (%s)" % u)
    mb._OPENER = Opener({"print_task_config": {"auto_replenish_filament": True, "end_led_turn_off": False}})
    ok(mb.printer_settings(FC())["refill_color"] is None, "firmware sans le réglage : inconnu (case cachée)")
    mb._OPENER = Opener({"print_task_config": {"auto_replenish_filament": True, "replenish_ignore_color": 1}})
    ok(mb.printer_settings(FC())["refill_color"] is None, "valeur qui n'est pas un booléen : ignorée")
finally:
    mb._OPENER = op0

C = mb.printer_setting_command
ok(C("refill_color", True) == ("SET_PRINT_PREFERENCES", {"REPLENISH_IGNORE_COLOR": 1})
   and C("refill_color", False) == ("SET_PRINT_PREFERENCES", {"REPLENISH_IGNORE_COLOR": 0})
   and C("refill_color", 1) is None and C("refill_color", "1") is None and C("refill_color", "high") is None,
   "commande : SET_PRINT_PREFERENCES REPLENISH_IGNORE_COLOR=0|1, vrai booléen seulement")
ok(C("refill", True) == ("SET_PRINT_PREFERENCES", {"AUTO_REPLENISH_FILAMENT": 1}), "Auto-refill de la U1 inchangé")

# ---------------------------------------------------------------- 2. fenêtre
d = copy.deepcopy(d_cas2)
base = {"airprint": True, "quad": False, "refill": True, "refill_color": False, "spaghetti": False, "objects": False,
        "led": False, "spaghetti_sens": None, "objects_sens": None}
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = br.new_page(viewport={"width": 1220, "height": 1600})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    d["printer"] = dict(base)
    pg.goto(url(d, "refill_couleur"))
    pg.wait_for_timeout(300)
    keys = pg.eval_on_selector_all(".pset .ps", "es=>es.map(function(e){return e.dataset.ps})")
    ok("refill_color" in keys and keys.index("refill_color") == keys.index("refill") + 1,
       "case affichée juste sous « Auto-refill de la U1 » (%s)" % keys)
    if pg.query_selector(".u2 .pset:not(.uopen)"): pg.click(".pset>h2")      # 0.69.0 : réglages repliés
    t = pg.inner_text(".pset")
    ok("Auto-refill : autre couleur permise" in t and "couleur la plus proche" in t, "texte en français")
    ok(not pg.is_checked("[data-ps=refill_color]"), "état lu sur la U1 : décochée")
    pg.click(".pset label:has([data-ps=refill_color])")
    pg.wait_for_timeout(80)
    ok(pg.evaluate("window.__p")[-1] == {"a": "pset", "key": "refill_color", "on": True}, "clic : réglage demandé")
    ok(pg.is_disabled("[data-ps=refill_color]") and "…" in pg.inner_text(".pset"), "en attente de la U1")
    p2 = dict(base, refill_color=True)
    pg.evaluate("window.__h[0](%s)" % json.dumps({"type": "pset", "key": "refill_color", "ok": True, "err": None, "printer": p2}))
    pg.wait_for_timeout(80)
    ok(pg.is_checked("[data-ps=refill_color]") and not pg.is_disabled("[data-ps=refill_color]") and "✓" in pg.inner_text(".pset"),
       "réponse de la U1 : cochée, ✓")
    pg.locator(".pset").screenshot(path="/home/claude/prive/test/shots/refill_couleur_fr.png")
    d["printer"] = dict(base, refill_color=None)
    pg.goto(url(d, "refill_couleur_absent"))
    pg.wait_for_timeout(300)
    ok(pg.locator("[data-ps=refill_color]").count() == 0 and pg.locator("[data-ps=refill]").count() == 1,
       "U1 sans le réglage : case cachée, le reste affiché")
    d["printer"] = dict(base, refill_color=True)
    lang0 = mb._LANG.get("v")
    mb._LANG["v"] = "en"
    try:
        u_en = url(d, "refill_couleur_en", en=True)
    finally:
        mb._LANG["v"] = lang0
    pg.goto(u_en)
    pg.wait_for_timeout(300)
    if pg.query_selector(".u2 .pset:not(.uopen)"): pg.click(".pset>h2")      # 0.69.0 : réglages repliés
    t = pg.inner_text(".pset")
    ok("Auto-refill: other colours allowed" in t and "closest colour" in t and "autre couleur" not in t,
       "texte en anglais")
    ok(pg.is_checked("[data-ps=refill_color]"), "anglais : état coché")
    ok(not errs, "pas d'erreur JS (%s)" % errs[:2])
    br.close()

for lang, tab in (("de", mb._I18N_DE), ("zh", mb._I18N_ZH)):
    ok(tab.get("Auto-refill : autre couleur permise") and
       tab.get("aucune tête de la même couleur : la U1 prend une tête de même marque et même matière, de la couleur la plus proche"),
       "traduction %s" % lang)


# ---------------------------------------------------------------- 3. fenêtre → Python → commande à la U1
class FakeWin:
    def __init__(self):
        self.posts = []

    def post(self, m):
        self.posts.append(json.loads(json.dumps(m)))

    def is_open(self):
        return True


class FakeClient:
    calls = []

    def __init__(self, host):
        self.host = host

    def macro(self, name, args, timeout=None):
        FakeClient.calls.append((name, args))


MA, PS, win0 = mb.MultiAce, mb.printer_settings, W.window
mb.MultiAce, mb.printer_settings = FakeClient, lambda c, timeout=None: dict(base, refill_color=True)
W.window = fw = FakeWin()
try:
    W.on_message({"a": "pset", "key": "refill_color", "on": "1"})
    time.sleep(0.3)
    ok(FakeClient.calls == [] and fw.posts == [], "valeur pas booléenne : rien n'est envoyé")
    W.on_message({"a": "pset", "key": "refill_color", "on": True})
    for _ in range(40):
        time.sleep(0.05)
        if fw.posts:
            break
    ok(FakeClient.calls == [("SET_PRINT_PREFERENCES", {"REPLENISH_IGNORE_COLOR": 1})] and fw.posts and fw.posts[-1]["ok"]
       and fw.posts[-1]["key"] == "refill_color" and fw.posts[-1]["printer"]["refill_color"] is True,
       "commande envoyée à la U1, état relu et renvoyé à la fenêtre (%s)" % FakeClient.calls)
finally:
    mb.MultiAce, mb.printer_settings, W.window = MA, PS, win0

print("ÉCHECS : %d" % len(FAILS))
for f in FAILS:
    print("FAIL " + f)
