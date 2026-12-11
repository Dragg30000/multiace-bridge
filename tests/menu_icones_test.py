"""0.69.4 : boutons du panneau en logo seul (texte au survol), clic droit = menu des actions, double-clic = action
principale armée, nom des bobines dans la fiche (icones_seules.py, menu_nom.py).
1. Python : _edit avec un nom : bobine liée -> ACE_SPOOL_SET LABEL ; voie sans bobine de la table -> ACE_SPOOL_ADD
   LABEL liée à la voie ; « Aucune » choisie -> pas de création ; nom vide -> rien.
2. Chrome (fr, en) : logos seuls, title et aria-label = texte du bouton (+ explication d'avant), « Confirmer ? » visible
   au premier clic ; clic droit sur une bobine et une tête : menu, deux clics, Échap, clic ailleurs ; double-clic ;
   champ « Nom » : Entrée enregistre, nom dans le titre de la fiche."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, json, os, sys, tempfile, types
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
os.makedirs("/home/claude/prive/test/shots", exist_ok=True)

# ---------------------------------------------------------------- 1. Python
class Cl:
    def __init__(self, binding):
        self.calls, self.binding = [], binding
    def set_override(self, *a, **k): self.calls.append(("override",) + a[:2])
    def state(self, timeout=None): return {"spool_binding": dict(self.binding), "spools": {"4": {"id": "4"}}}
    def macro(self, name, args, timeout=None): self.calls.append((name, dict(args)))
PN = mb._PANEL
def edit(msg, binding):
    cl, got = Cl(binding), []
    W0 = PN._work; PN._work = lambda label, job: (got.append(label), job(cl)); P0 = PN._post; PN._post = lambda d: got.append(d)
    try:
        PN._edit(dict({"ace": 0, "slot": 1, "color": "#112233", "material": "PLA", "brand": "", "subtype": "", "weight": "", "apply_spool": False}, **msg))
    finally:
        PN._work, PN._post = W0, P0
    return [c for c in cl.calls if c[0] != "override"]
c = edit({"spool": None, "label": "PLA 10"}, {"0_1": "4"})
check(c == [("ACE_SPOOL_SET", {"ID": "4", "LABEL": "PLA 10"}), ("MULTIACE_REFRESH_OVERRIDES", {})], "bobine liée : ACE_SPOOL_SET LABEL %s" % c)
c = edit({"spool": None, "label": "Bleu nuit 2"}, {})
check(c and c[0][0] == "ACE_SPOOL_ADD" and c[0][1].get("LABEL") == "Bleu nuit 2" and c[0][1].get("ACE") == 0 and c[0][1].get("SLOT") == 1,
      "voie sans bobine de la table : ACE_SPOOL_ADD avec le nom, liée à la voie %s" % c[:1])
c = edit({"spool": "", "label": "X"}, {})
check(not any(x[0] == "ACE_SPOOL_ADD" for x in c), "« Aucune » choisie : pas de bobine créée %s" % c)
c = edit({"spool": None, "label": ""}, {"0_1": "4"})
check(not any("LABEL" in x[1] for x in c), "nom vide : rien %s" % c)
c = edit({"spool": None}, {"0_1": "4"})
check(not any("LABEL" in x[1] for x in c), "sans nom : comme avant %s" % c)
c = edit({"spool": "new", "label": "Neuve"}, {})
check(c and c[0][0] == "ACE_SPOOL_ADD" and c[0][1].get("LABEL") == "Neuve", "« Nouvelle bobine » avec un nom %s" % c[:1])

# ---------------------------------------------------------------- 2. Chrome
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
FX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json")); FX["printer_state"] = "standby"
FX["toolheads"][1].update({"ace": 0, "slot": 1, "color": "#000000", "material": "PLA"})
for h in FX["toolheads"][2:]: h.update({"filament_detected": False, "ace": None, "slot": None})
FX["spool_binding"] = {"0_0": "1", "0_2": "3"}
SEL = lambda pg: pg.evaluate("(function(){var e=document.querySelector('#sheet .ed');return e?'s:'+e.dataset.ace+':'+e.dataset.slot:null})()")
P = lambda pg: [x for x in pg.evaluate("window.__p") if x.get("command") not in ("screen", "refresh", "prefs_get")]
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en"):
        mb._LANG["v"] = lang
        open("/tmp/mi_%s.html" % lang, "w").write(mb.i18n_page(mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)))
        mb._LANG["v"] = "fr"
        pg = br.new_page(viewport={"width": 380, "height": 1100}); er = []; pg.on("pageerror", lambda e: er.append(str(e)))
        pg.goto("file:///tmp/mi_%s.html" % lang); pg.wait_for_timeout(150)
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "state", "state": FX, "host": "127.0.0.1:1"}); pg.wait_for_timeout(250)
        L = (lambda fr, en: fr if lang == "fr" else en)
        # logos seuls
        pg.click('#map [data-pk="s:0:2"]'); pg.wait_for_timeout(200)
        info = pg.evaluate("Array.prototype.map.call(document.querySelectorAll('#sheet .btns button'),function(b){var r=b.getBoundingClientRect();return {c:b.className,t:b.title,a:b.getAttribute('aria-label'),w:Math.round(r.width),x:b.innerText.trim(),fs:getComputedStyle(b).fontSize}})")
        vis = [i for i in info if i["w"] > 0]
        check(vis and all("ico" in i["c"] and i["w"] <= 44 and i["fs"] == "0px" for i in vis), lang + " : boutons de la fiche en logo seul %s" % [(i["x"], i["w"]) for i in vis])
        ld = [i for i in vis if i["x"].startswith(L("Charger dans", "Load into"))]
        check(ld and ld[0]["t"] == ld[0]["x"] and ld[0]["a"] == ld[0]["x"], lang + " : texte au survol (title) et aria-label : %s" % (ld[0]["t"] if ld else None))
        cp = [i for i in vis if i["x"] == L("Calibrer le débit", "Calibrate flow")]
        check(cp and cp[0]["t"].startswith(cp[0]["x"] + "\n") and len(cp[0]["t"]) > len(cp[0]["x"]) + 10, lang + " : l'explication d'avant suit le texte dans la bulle")
        if lang == "fr":
            pg.locator("#sheet").screenshot(path="/home/claude/prive/test/shots/v0694_logos_fr.png")
        # double-clic
        pg.evaluate("window.__p.length=0")
        pg.dblclick('#map [data-pk="s:0:3"]'); pg.wait_for_timeout(200)
        arm = pg.evaluate("(function(){var b=document.querySelector('#sheet .btns button.arm');return b&&[b.dataset.act,b.innerText.trim(),Math.round(b.getBoundingClientRect().width),getComputedStyle(b).fontSize]})()")
        check(arm and arm[0] == "load" and arm[1] == L("Confirmer ?", "Confirm?") and arm[2] > 60 and arm[3] != "0px" and SEL(pg) == "s:0:3",
              lang + " : double-clic sur une bobine : fiche ouverte, « Charger » armé et lisible %s" % (arm,))
        check(not [x for x in P(pg) if x.get("command") in ("load", "swap", "unload")], lang + " : double-clic : rien lancé avant la confirmation")
        if lang == "fr":
            pg.locator("#sheet").screenshot(path="/home/claude/prive/test/shots/v0694_double_clic_fr.png")
        pg.click("#sheet .btns button.arm"); pg.wait_for_timeout(100)
        got = [x for x in P(pg) if x.get("command") == "load"]
        check(got and got[0].get("ace") == 0 and got[0].get("slot") == 3, lang + " : confirmation : chargement envoyé %s" % got)
        # clic droit sur une bobine
        pg.evaluate("window.__p.length=0")
        pg.click('#map [data-pk="s:0:2"]', button="right"); pg.wait_for_timeout(200)
        items = pg.evaluate("Array.prototype.map.call(document.querySelectorAll('#ctxm .ctxi'),function(b){return [b.innerText.trim(),b.disabled,getComputedStyle(b,'::before').webkitMaskImage.slice(0,20)]})")
        sheet = pg.evaluate("Array.prototype.filter.call(document.querySelectorAll('#sheet .btns button'),function(b){return b.offsetWidth>0}).map(function(b){return b.innerText.trim()})")
        check(items and [i[0] for i in items] == sheet and SEL(pg) == "s:0:2", lang + " : clic droit : menu = actions de la fiche %s" % [i[0] for i in items])
        check(all(i[2].startswith("url(") for i in items), lang + " : menu : logo + texte")
        if lang == "fr":
            pg.screenshot(path="/home/claude/prive/test/shots/v0694_menu_fr.png", clip={"x": 0, "y": 0, "width": 380, "height": 900})
        first = pg.locator("#ctxm .ctxi").first
        first.click(); pg.wait_for_timeout(80)
        check(pg.locator("#ctxm").count() == 1 and first.inner_text().strip() == L("Confirmer ?", "Confirm?") and not [x for x in P(pg) if x.get("command") == "load"],
              lang + " : menu : premier clic = « Confirmer ? », rien lancé")
        first.click(); pg.wait_for_timeout(100)
        got = [x for x in P(pg) if x.get("command") == "load"]
        check(got and got[0].get("slot") == 2 and pg.locator("#ctxm").count() == 0, lang + " : menu : second clic lance et ferme %s" % got)
        # clic droit sur une tête, Échap, clic ailleurs
        pg.click('#map [data-pk="h:1"]', button="right"); pg.wait_for_timeout(200)
        it2 = pg.evaluate("Array.prototype.map.call(document.querySelectorAll('#ctxm .ctxi'),function(b){return b.innerText.trim()})")
        check(L("Tout décharger", "Unload all") in it2 and L("Remise à zéro", "Reset") in it2, lang + " : clic droit sur une tête : %s" % it2)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(60)
        check(pg.locator("#ctxm").count() == 0, lang + " : Échap ferme le menu")
        pg.click('#map [data-pk="s:0:0"]', button="right"); pg.wait_for_timeout(150)
        pg.mouse.click(5, 5); pg.wait_for_timeout(60)
        check(pg.locator("#ctxm").count() == 0, lang + " : clic ailleurs ferme le menu")
        # nom de la bobine
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "state", "state": FX, "host": "127.0.0.1:1"}); pg.wait_for_timeout(200)
        if SEL(pg) != "s:0:0":
            pg.click('#map [data-pk="s:0:0"]'); pg.wait_for_timeout(200)
        n = pg.locator("#e_n")
        check(n.count() == 1 and n.is_visible() and n.input_value() == "Magenta" and n.get_attribute("placeholder") == L("ex. PLA 10", "e.g. PLA 10"),
              lang + " : champ « Nom » visible, rempli avec le nom de la table")
        check("· Magenta" in pg.inner_text("#sheet .sh .t"), lang + " : nom dans le titre de la fiche (%s)" % pg.inner_text("#sheet .sh .t").replace("\n", " "))
        pg.evaluate("window.__p.length=0")
        n.fill("PLA 10 rose"); n.press("Enter"); pg.wait_for_timeout(100)
        got = [x for x in P(pg) if x.get("command") == "edit"]
        check(got and got[0].get("label") == "PLA 10 rose" and got[0].get("ace") == 0 and got[0].get("slot") == 0, lang + " : Entrée : nom enregistré %s" % [g.get("label") for g in got])
        if lang == "fr":
            pg.locator("#sheet").screenshot(path="/home/claude/prive/test/shots/v0694_nom_fr.png")
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "state", "state": FX, "host": "127.0.0.1:1"}); pg.wait_for_timeout(200)
        pg.click('#map [data-pk="s:0:2"]'); pg.wait_for_timeout(200)
        if SEL(pg) != "s:0:2":
            pg.click('#map [data-pk="s:0:2"]'); pg.wait_for_timeout(200)
        pg.evaluate("window.__p.length=0")
        pg.locator("#e_hex").fill("#123456"); pg.click("#e_ok"); pg.wait_for_timeout(100)
        got = [x for x in P(pg) if x.get("command") == "edit"]
        check(got and got[0].get("label") is None, lang + " : nom pas touché : rien envoyé pour le nom")
        check(not er, lang + " : pas d'erreur JS %s" % er[:2]); pg.close()
    br.close()
print("ÉCHECS : %d" % fails)
