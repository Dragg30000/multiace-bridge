"""0.72.0 (preparer_filaments.py) : remplir les filaments de « Préparer ». Faux OrcaSlicer (2.5 sans couleur, 2.6 avec) et fausse U1."""
import importlib.util, json, sys, tempfile, time, types
SRC = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/prive/multiace_bridge_any.py"
S0 = tempfile.mkdtemp()
class Preset:
    def __init__(s, name, mat, user=False, ven="Generic", vis=True, comp=True):
        s.name, s.cfg, s.u, s.is_visible, s.is_compatible, s.is_default, s.is_dirty = name, {"filament_type": '"%s"' % mat, "filament_vendor": '"%s"' % ven}, user, vis, comp, False, False
    def config_value(s, k): return s.cfg.get(k, "")
    def is_user(s): return s.u
class Fils(list):
    def size(s): return len(s)
    def preset(s, i): return s[i]
    def find_preset(s, n): return next((p for p in s if p.name == n), None)
    def get_edited_preset(s): return s.find_preset(O["names"][0])
P = Fils([Preset("Mon PLA", "PLA", True, "Sunlu"), Preset("Mon PETG Sunlu", "PETG", True, "Sunlu"), Preset("Mon PETG", "PETG", True, "Autre"), Preset("Generic PETG @U1", "PETG"),
          Preset("PETG caché", "PETG", vis=False), Preset("PETG autre imprimante", "PETG", comp=False), Preset("Generic PLA @U1", "PLA"), Preset("PLA-CF", "PLA-CF")])
O = {"names": ["Mon PLA", "Mon PLA", "Mon PLA"], "cols": ["#FFFFFF", "#112233FF", "#000000"], "model": "Snapmaker U1", "calls": [], "err": None}
class Bundle:
    filaments = P
    def current_printer_preset(s): return types.SimpleNamespace(config_value=lambda k: O["model"])
    def current_filament_preset_names(s): return list(O["names"])
    def full_config_value(s, k): return ";".join(O["cols"])
class FilEd:
    def begin_update(s, n, name=None):
        O["calls"].append(("preset", n, name))
        if O["err"]: raise RuntimeError(O["err"])
        O["names"][n - 1] = name
        return types.SimpleNamespace(set=lambda *a: O["calls"].append(("SET",)), commit=lambda: O["calls"].append(("COMMIT",)))
ui = types.SimpleNamespace(NotificationLevel=types.SimpleNamespace(RegularNotificationLevel="R", WarningNotificationLevel="W"), push_notification=lambda *a: None)
host = types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0), ui=ui, preset_bundle=lambda: Bundle(), preset=types.SimpleNamespace(filament=FilEd()))
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object), slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object),
    script=types.SimpleNamespace(ScriptPluginCapabilityBase=object), base=object, plugin=lambda c: c, host=host)
sp = importlib.util.spec_from_file_location("mb", SRC); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True); fails += 0 if c else 1
sl = lambda i, c, m, b="", st="ready": {"idx": i, "color": c, "material": m, "brand": b, "state": st, "subtype": ""}
STATE = {"aces": [{"idx": 0, "slots": [sl(0, "#ff0000", "PLA"), sl(1, "#00ff00", "PETG", "Sunlu"), sl(2, "", "", st="empty"), sl(3, "#0000ff", "TPU")]}],
         "toolheads": [{"idx": 2, "feeder": True, "filament_detected": True, "color": "#ffffff", "material": "PETG", "brand": ""}, {"idx": 0, "filament_detected": True, "ace": 0, "slot": 0}],
         "spools": {"7": {"material": "PETG"}}, "spool_binding": {"0_1": 7}}
class MA:
    def __init__(s, h): pass
    def state(s, timeout=None): return STATE
mb.MultiAce = MA
check([mb._mat_base(x) for x in ('"PLA"', "PLA+", "pla silk", "PLA-CF", "PETG (HF)", None)] == ["PLA", "PLA", "PLA", "PLA-CF", "PETG", ""], "matières comparées")
f = mb.fill_payload("u1")
S = {s["key"]: s for s in f["spools"]}
check([s["key"] for s in f["spools"]] == ["0_0", "0_1", "0_3", "h2"], "bobines dans l'ordre des MMU puis têtes sur le côté, vide ignorée")
check(S["0_1"]["cands"] == ["Mon PETG Sunlu", "Mon PETG", "Generic PETG @U1"], "profils : même matière, les siens et la marque d'abord ; cachés et autres imprimantes absents %s" % S["0_1"]["cands"])
check(S["0_0"]["cands"] == ["Mon PLA", "Generic PLA @U1"] and S["0_3"]["cands"] == [], "PLA-CF pas proposé pour du PLA ; TPU : aucun profil")
check(f["auto"] is False and f["rows"][1]["color"] == "#112233" and f["dirty"] is False, "OrcaSlicer 2.5 : couleurs pas modifiables, reconnues")
check(not O["calls"], "aperçu : rien n'est changé dans OrcaSlicer")
names = lambda: list(O["names"])
R = [{"n": 1, "color": "#FF0000", "mem": S["0_0"]["mem"], "preset": None}, {"n": 2, "color": "#00FF00", "mem": S["0_1"]["mem"], "preset": "Mon PETG"}]
r = mb.fill_apply({"names": ["x"], "rows": R}); check(not r["ok"] and not O["calls"], "liste changée entre-temps : refusé")
r = mb.fill_apply({"names": names(), "rows": [dict(R[1], preset="PETG caché")]}); check(not r["ok"] and not O["calls"], "profil pas dans la liste d'Orca : refusé")
P[0].is_dirty = True
r = mb.fill_apply({"names": names(), "rows": R}); check(r.get("ask") and not O["calls"], "réglages pas enregistrés : rien sans accord")
O["err"] = "Switching the edited filament preset was canceled"
r = mb.fill_apply({"names": names(), "rows": R, "dirty_ok": True}); check(not r["ok"] and "gardé tes réglages" in r["text"] and not mb.load_settings()["fill_presets"], "« Annuler » dans OrcaSlicer : arrêté, rien de mémorisé")
O["err"] = None; P[0].is_dirty = False; O["calls"].clear()
r = mb.fill_apply({"names": names(), "rows": R})
check(r["ok"] and O["calls"] == [("preset", 2, "Mon PETG")], "même matière : profil gardé (aucun appel) ; autre matière : profil validé, sans set() ni commit() %s" % O["calls"])
check(mb.load_settings()["fill_presets"] == {"id:7": "Mon PETG"}, "choix gardé pour cette bobine")
check([s for s in mb.fill_payload("u1")["spools"] if s["key"] == "0_1"][0]["mine"] == "Mon PETG", "choix reproposé la fois suivante")
# 2.6 : couleurs
TC = []
host.tools = types.SimpleNamespace(call=lambda n, a=None: TC.append((n, a)))
O["calls"].clear()
r = mb.fill_apply({"names": names(), "rows": [dict(R[0]), {"n": 2, "color": "#00FF00", "preset": "Mon PETG Sunlu"}]})
check(mb.fill_payload("u1")["auto"] and r["ok"] and TC == [("filament_set_colour", {"filament_slot": 1, "colour": "#FF0000"}), ("filament_set_colour", {"filament_slot": 2, "colour": "#00FF00"})], "2.6 : couleurs posées par Bridge, après les profils")
def no(n, a=None): raise RuntimeError("tools_not_allowed")
host.tools = types.SimpleNamespace(call=no)
r = mb.fill_apply({"names": names(), "rows": R[:1]}); check(not r["ok"] and "tools_not_allowed" in r["text"], "2.6 sans autorisation : dit clairement")
del host.tools
L = []; host.preset.filament.set_slot_color = lambda n, c: L.append((n, c))
mb.fill_apply({"names": names(), "rows": R[:1]}); check(L == [(1, ["#FF0000"])], "set_slot_color (#17114) reconnu")
del host.preset.filament.set_slot_color
O["model"] = "Bambu P1S"; check(mb.fill_payload("u1").get("err") == "u1", "pas une U1 : le dit"); O["model"] = "Snapmaker U1"
posts = []; mb._PANEL._post = lambda d: posts.append(json.loads(json.dumps(d))); mb.effective_host = lambda: "u1"
mb._PANEL.on_message({"command": "fill"}); time.sleep(.5)
check(posts and posts[-1]["command"] == "fill" and len(posts[-1]["rows"]) == 3, "panneau : « fill » répond")

# fenêtre
O.update(names=["Mon PLA", "Mon PLA", "Mon PLA"], cols=["#FFFFFF", "#112233", "#000000"])
d = mb.fill_payload("u1")
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};window.__say=function(m){window.__h.forEach(function(f){f(m)})}</script>"""
import os
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
def page(br, lang="fr"):
    mb._LANG["v"] = lang
    h = mb.PANEL.replace("<head>", "<head>" + FAKE, 1); h = mb.i18n_page(h); mb._LANG["v"] = "fr"
    fn = "/home/claude/testdata/prep_%s.html" % lang; open(fn, "w").write(h)
    pg = br.new_page(viewport={"width": 420, "height": 1100}); pg.goto("file://" + fn); pg.wait_for_timeout(300); return pg
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = page(br); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.evaluate("document.getElementById('flb').click()")
    check(pg.evaluate("window.__p.some(x=>x.command==='fill')"), "bouton : demande l'aperçu")
    pg.evaluate("m=>window.__say(m)", d); pg.wait_for_timeout(200)
    pg.screenshot(path="/home/claude/prive/test/shots/preparer_fr.png")
    check(pg.evaluate("[...document.querySelectorAll('[data-fs]')].map(e=>e.value)") == ["0_0", "0_1", "0_3"], "aperçu : bobines dans l'ordre")
    check(pg.evaluate("[...document.querySelectorAll('[data-fp]')].map(e=>e.value)") == ["", "Mon PETG", ""], "aperçu : profil gardé si même matière, proposé sinon, gardé si aucun")
    check("4" not in pg.inner_text("#fill")[:3] and "bobine(s) de plus" in pg.inner_text("#fill"), "aperçu : une bobine de plus que de filaments")
    check(not pg.evaluate("window.__p.some(x=>x.command==='fill_apply')"), "rien d'appliqué sans clic")
    pg.select_option('[data-fs="3"]', ""); pg.click("#fila"); pg.wait_for_timeout(100)
    m = pg.evaluate("window.__p.filter(x=>x.command==='fill_apply').pop()")
    check([(x["n"], x["preset"]) for x in m["rows"]] == [(1, None), (2, "Mon PETG")] and m["names"] == ["Mon PLA"] * 3, "Appliquer : filaments choisis seulement %s" % m["rows"])
    r = mb.fill_apply(m); pg.evaluate("m=>window.__say(m)", dict(mb.fill_payload("u1"), res=r)); pg.wait_for_timeout(200)
    t = pg.inner_text("#fill"); pg.screenshot(path="/home/claude/prive/test/shots/preparer_mains_fr.png")
    check("Couleurs à mettre à la main" in t and "#FF0000" in t and "#00FF00" in t and "#0000FF" not in t.split("Filament 1")[0], "2.5 : couleurs à la main listées")
    check(pg.evaluate("[...document.querySelectorAll('[data-fs]')].map(e=>e.value)") == ["0_0", "0_1", ""], "« Ne pas toucher » gardé après")
    O["cols"][0] = "#FF0000"; pg.evaluate("m=>window.__say(m)", {"command": "fill_colours", "rows": mb.fill_now()["rows"]}); pg.wait_for_timeout(100)
    check(pg.inner_text("#filh").count("✓") == 1, "couleur mise dans OrcaSlicer : cochée toute seule")
    pg.evaluate("m=>window.__say(m)", dict(mb.fill_payload("u1"), dirty=True)); pg.select_option('[data-fs="3"]', "0_1"); pg.wait_for_timeout(100)
    check(pg.is_disabled("#fila"), "réglages pas enregistrés : Appliquer attend la case"); pg.check("#filk"); check(not pg.is_disabled("#fila"), "case cochée : possible")
    check(not errs, "pas d'erreur JS %s" % errs[:2])
    for lg, w in (("en", "Fill “Prepare”"), ("de", "Vorbereiten"), ("ja", "準備")):
        pg = page(br, lg); pg.evaluate("document.getElementById('flb').click()"); pg.evaluate("m=>window.__say(m)", d); pg.wait_for_timeout(300)
        t = pg.inner_text("#fils"); check(w in t and "Garder" not in t and "Ne pas toucher" not in t and "bobine" not in t, "langue " + lg)
    br.close()
print("ECHECS", fails); sys.exit(1 if fails else 0)
