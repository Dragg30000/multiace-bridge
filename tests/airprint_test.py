"""0.58.2 : description d'« Air-Print Detection » (airprint.py). Aucune U1 : fenêtre d'impression dans Chrome.
Vérifie : l'ancienne promesse (« avant d'imprimer dans le vide ») a disparu de la fenêtre ; la nouvelle description
(pause sur bouchon ou filament mâché, impression dans le vide seulement notée dans le journal) est affichée sous la case,
traduite en anglais, en allemand et en chinois ; la rubrique « Réglages de l'imprimante » marche comme avant."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, json, re, sys
exec(open("/home/claude/prive/test/conseil_scenario.py").read())      # mb, W, d_cas2 : vrai code multiACE
from playwright.sync_api import sync_playwright
FAILS = []


def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


FR = ("pause sur un bouchon ou si l’extrudeur mâche le filament ; l’impression dans le vide n’est pour l’instant que "
      "notée dans le journal (multiACE)")
check("avant d’imprimer dans le vide" not in mb.U1_PAGE and mb.U1_PAGE.count(FR) == 1, "fenêtre : nouvelle description, plus l'ancienne")
EXP = {"en": "pauses on a clog or when the extruder chews the filament; printing in the air is only logged for now (multiACE)",
       "de": "pausiert bei einer Verstopfung oder wenn der Extruder das Filament zerkaut; Drucken ins Leere wird vorerst nur protokolliert (multiACE)",
       "zh": "堵料或挤出机啃料时暂停；空打目前只记录在日志中（multiACE）"}
for lang, want in EXP.items():
    mb._LANG["v"] = lang
    check(mb.tr(FR) == want, "%s : %s" % (lang, mb.tr(FR)))
mb._LANG["v"] = "fr"

FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
d = copy.deepcopy(d_cas2)
d["printer"] = {"airprint": True, "quad": True, "refill": True, "spaghetti": True, "objects": True, "led": False,
                "spaghetti_sens": "low", "objects_sens": "low"}
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh"):
        mb._LANG["v"] = lang
        h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(d).replace("</", "<\\/"))
        open("/home/claude/testdata/airprint_%s.html" % lang, "w").write(mb.i18n_page(h))
        pg = br.new_page(viewport={"width": 1220, "height": 1600}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/airprint_%s.html" % lang); pg.wait_for_timeout(400)
        txt = pg.evaluate("()=>{var l=document.querySelector('.pset label:has([data-ps=airprint])');return l?l.querySelector('small').textContent:''}")
        check(txt == (FR if lang == "fr" else EXP[lang]), "%s : sous la case : %s" % (lang, txt))
        check(pg.locator(".pset .ps").count() == 6 and pg.is_checked("[data-ps=airprint]"), "%s : 6 réglages, Air-Print Detection cochée (lue sur la U1)" % lang)
        if lang == "fr":
            pg.evaluate("()=>document.querySelector('.pset').scrollIntoView()"); pg.wait_for_timeout(100)
            pg.locator(".pset").screenshot(path="/home/claude/prive/test/shots/v0582_airprint_fr.png")
        check(not errs, "%s : aucune erreur JS %s" % (lang, errs[:1]))
        pg.close()
    br.close()
mb._LANG["v"] = "fr"
print("AIRPRINT", "FAIL" if FAILS else "OK", len(FAILS))
sys.exit(1 if FAILS else 0)
