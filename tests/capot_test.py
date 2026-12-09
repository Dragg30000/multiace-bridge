"""0.67.11 : ventilateurs du capot pour chaque impression (capot_ventilateurs.py), multiACE 1.99 (tag v1.99).
Fausse U1 servant le vrai code de multiACE : v1.99 (enclosure_choice / apply_enclosure) et v1.97 (sans). Préparation
avec le vrai export de 100 Mo : ACE_ENCLOSURE_FANS écrit pour « Personnalisé » et « Éteints », rien pour « Auto »,
marques de restauration toujours bonnes ; fenêtre : bloc affiché seulement si la U1 le propose, choix envoyé."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, json, os, re, shutil, sys, time
exec(open("/home/claude/prive/test/restauration_test.py").read().split("# ---------------------------------------------------------------- 1.")[0])
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1

# ---------------------------------------------------------------- 1. code de la U1
use("v1.99")
rep, live, sha = mb.u1_report(c, full, "real.gcode")
check(mb._u1code["caps"].get("enclosure"), "multiACE 1.99 : ventilateurs du capot reconnus")
check(mb.enclosure_clean({"mode": "custom", "exhaust": "73", "inner": 140}) == {"mode": "custom", "exhaust": 73, "inner": 100}
      and mb.enclosure_clean({"mode": "turbo"}) is None and mb.enclosure_clean(None) is None
      and mb.enclosure_clean({"mode": "off"}) == {"mode": "off", "exhaust": 60, "inner": 0}, "choix de la fenêtre nettoyé")
for enc, want in (({"mode": "custom", "exhaust": 70, "inner": 30}, "ACE_ENCLOSURE_FANS EXHAUST=70 INNER=30"),
                  ({"mode": "off", "exhaust": 70, "inner": 30}, "ACE_ENCLOSURE_FANS EXHAUST=0 INNER=0"),
                  ({"mode": "auto", "exhaust": 70, "inner": 30}, None), (None, None)):
    pr = dict(PREFS, enclosure=enc)
    out = text(shutil.copy(mb.u1_prepare(c, full, "real.gcode", "slicer", pr, mb._signature(live)), g + ".enc.gcode"))
    n = len(re.findall(r"^ACE_ENCLOSURE_FANS\b", out, re.M))
    if want:
        check(n == 1 and re.search(r"^%s" % re.escape(want), out, re.M), "%s : « %s » écrit une fois" % (enc["mode"], want))
        pos, ps = out.find(want), re.search(r"^PRINT_START\b", out, re.M)
        check(ps is None or pos < ps.start() or "multiACE enclosure fans: SET_PURIFIER_MODE" in out, "%s : avant PRINT_START ou à la place du mode du capot" % enc["mode"])
    else:
        check(n == 0, "%s : fichier laissé tel quel (pas de ACE_ENCLOSURE_FANS)" % ((enc or {}).get("mode") or "rien"))
    check(mb._RESTORE["ok"] is True and mb._u1code["pp"].restore_original_to_file(g + ".enc.gcode", g + ".back.gcode")[0] and text(g + ".back.gcode") == FULL,
          "%s : marques de restauration, export retrouvé à l'identique" % ((enc or {}).get("mode") or "rien"))
use("v1.97")
rep, live, sha = mb.u1_report(c, full, "real.gcode")
check(not mb._u1code["caps"].get("enclosure"), "multiACE 1.97 : pas de ventilateurs du capot")
out = text(mb.u1_prepare(c, full, "real.gcode", "slicer", dict(PREFS, enclosure={"mode": "custom", "exhaust": 50, "inner": 50}), mb._signature(live)))
check("ACE_ENCLOSURE_FANS" not in out, "multiACE 1.97 : choix ignoré, fichier comme avant")
use("v1.99"); mb.u1_report(c, full, "real.gcode")

# ---------------------------------------------------------------- 2. gardé sur la U1 à l'envoi
posted = []
class FakeMA:
    def __init__(self, h): pass
    def post_json(self, path, body, timeout=None): posted.append((path, body))
MA0 = mb.MultiAce; mb.MultiAce = FakeMA
mb.save_send_prefs("x", {"bed": True, "cam": False, "flow": True, "enclosure": {"mode": "custom", "exhaust": 80, "inner": 20}})
mb.save_send_prefs("x", {"bed": False, "cam": False, "flow": False, "enclosure": None})
mb.MultiAce = MA0
check(posted[0] == ("/send-prefs", {"bed_mesh": True, "camera": False, "flow_cal": True, "enclosure": {"mode": "custom", "exhaust": 80, "inner": 20}})
      and "enclosure" not in posted[1][1], "envoi : choix gardé sur la U1 (send-prefs), rien si la U1 ne le propose pas")

# ---------------------------------------------------------------- 3. fenêtre
from playwright.sync_api import sync_playwright
exec(open("/home/claude/prive/test/conseil_scenario.py").read().split("# cas 1")[0])
d0 = run([P(0, 0, "#f4f4f4"), P(0, 1, "#ffd23f"), P(0, 2, "#2e9e4f"), P(0, 3, "#9e9e9e")], [0], "capot.gcode")
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
def url(dd, nm, lang="fr"):
    mb._LANG["v"] = lang
    h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(h if lang == "fr" else mb.i18n_page(h))
    mb._LANG["v"] = "fr"
    return "file:///home/claude/testdata/%s.html" % nm
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0}", s)
SP = {"bed_mesh": False, "camera": False, "flow_cal": False, "after_print": "none", "keep_locked": True, "enclosure": {"mode": "custom", "exhaust": 60, "inner": 20}}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    d = copy.deepcopy(d0); d["view"] = "pro"; d["sp"] = SP; d["can_enc"] = True
    pg = br.new_page(viewport={"width": 1220, "height": 1600}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(url(d, "capot_fr")); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(250)
    check(vis(pg, ".encw") and "Ventilateurs du capot" in pg.inner_text(".encw"), "fenêtre : « Ventilateurs du capot » dans « Au départ »")
    check(pg.evaluate("(document.querySelector('[data-enc].on')||{dataset:{}}).dataset.enc") == "custom" and pg.evaluate("+document.getElementById('encx').value") == 60
          and pg.evaluate("+document.getElementById('enci').value") == 20, "fenêtre : choix gardé sur la U1 (Personnalisé, 60 %, 20 %)")
    pg.locator(".encw").screenshot(path="/home/claude/prive/test/shots/capot_fr.png")
    pg.evaluate("()=>{var e=document.getElementById('encx');e.value=80;e.dispatchEvent(new Event('input'))}")
    check(pg.inner_text("#encxv") == "80 %", "curseur Extraction : 80 %")
    pg.click("#go"); pg.wait_for_timeout(250)
    m = [x for x in pg.evaluate("window.__p") if x.get("a") == "print"]
    check(m and m[-1].get("enclosure") == {"mode": "custom", "exhaust": 80, "inner": 20}, "Lancer : choix envoyé avec l'impression %s" % (m[-1].get("enclosure") if m else None))
    pg.close()
    pg = br.new_page(viewport={"width": 1220, "height": 1600}); pg.goto(url(d, "capot_fr2")); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(250)
    pg.click('[data-enc="off"]'); pg.wait_for_timeout(150)
    check(not vis(pg, "#encx") and "restent coupés" in pg.inner_text(".encw"), "Éteints : pas de curseurs, « les deux ventilateurs restent coupés »")
    pg.click("#go"); pg.wait_for_timeout(250)
    m = [x for x in pg.evaluate("window.__p") if x.get("a") == "print"]
    check(m and m[-1].get("enclosure", {}).get("mode") == "off", "Éteints envoyé")
    check(not errs, "pas d'erreur JS %s" % errs[:2])
    pg.close()
    for nm, dd in (("sans_capot_code", dict(d, can_enc=False)), ("sans_sp", dict(d, sp={k: v for k, v in SP.items() if k != "enclosure"}))):
        pg = br.new_page(viewport={"width": 1220, "height": 1600}); pg.goto(url(dd, "capot_" + nm)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(250)
        check(not vis(pg, ".encw"), nm + " : pas de bloc")
        pg.click("#go"); pg.wait_for_timeout(200)
        m = [x for x in pg.evaluate("window.__p") if x.get("a") == "print"]
        check(m and "enclosure" not in m[-1], nm + " : rien envoyé pour le capot")
        pg.close()
    pg = br.new_page(viewport={"width": 1220, "height": 1600}); pg.goto(url(d, "capot_en", "en")); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(250)
    t = pg.inner_text(".encw")
    check("Enclosure fans" in t and "Custom" in t and "Exhaust" in t and "capot" not in t, "anglais : bloc traduit")
    pg.close()
    br.close()
print("ÉCHECS : %d" % fails)
