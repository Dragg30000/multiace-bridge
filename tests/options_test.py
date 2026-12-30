"""0.53.0 : le bouton Options du panneau ouvre une fenêtre flottante (la fenêtre des réglages de départ en mode « Options »).
Faux OrcaSlicer et fausses U1 de plusieurs_test (même préambule), pages dans Chrome en français, anglais, allemand et chinois.
1. Python : titre et mode selon l'ouverture (premier lancement / bouton Options), mode gardé quand la langue change,
   état de l'étape Preflight transmis à la fenêtre ;
2. Chrome : le bouton Options du panneau demande la fenêtre (la carte d'options ne s'ouvre plus), infobulle traduite ;
   fenêtre en mode Options (titre, phrase, pas de note en bas, état de l'étape Preflight et alerte « autre copie ») ;
   fenêtre en mode réglages de départ (note en bas, pas de ligne Preflight sans état), puis rouverte après un changement de
   langue (note : le panneau la prendra quand il sera rouvert) ; plus de mots français en allemand et en chinois."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import json, os

_src = open("/home/claude/prive/test/plusieurs_test.py", encoding="utf-8").read()
exec(_src.split("# ---------------------------------------------------------------- 1. réglages", 1)[0])

# ---------------------------------------------------------------- 1. Python
def data_of(w):
    return json.loads(w.k["html"].split("var D=", 1)[1].split(",$=function", 1)[0])

check(mb.VERSION in ("0.53.0", "0.54.0", "0.54.1", "0.54.2", "0.55.0", "0.56.0", "0.57.0", "0.57.1", "0.57.2", "0.58.0", "0.58.1", "0.58.2", "0.59.0", "0.59.1", "0.60.0", "0.61.0", "0.61.1", "0.61.2", "0.61.3", "0.62.0", "0.62.1", "0.62.2", "0.62.3", "0.62.4", "0.63.0", "0.64.0", "0.64.1", "0.65.0", "0.65.1", "0.65.2", "0.66.0", "0.67.0", "0.67.1", "0.67.2", "0.67.3", "0.67.4", "0.67.5", "0.67.6", "0.67.7", "0.67.8", "0.67.9", "0.67.10", "0.67.11", "0.68.0", "0.68.1", "0.69.0", "0.69.1", "0.69.2", "0.69.3", "0.69.4", "0.69.5", "0.69.6", "0.69.7", "0.69.8", "0.70.0", "0.70.1", "0.70.2", "0.70.3", "0.70.4", "0.70.5", "0.71.0", "0.71.1", "0.71.3", "0.72.0", "0.72.1", "0.72.2"), "version %s" % mb.VERSION)
WINS.clear(); mb.maybe_open_setup()
check(len(WINS) == 1 and WINS[0].k["title"] == "multiACE Bridge - Réglages de départ" and data_of(WINS[0])["mode"] == "setup",
      "premier lancement : fenêtre « Réglages de départ », mode setup")
mb._SETUP.on_message({"a": "close"})
mb._PANEL.open(force=True); ap = mb._PANEL
mb._PIPE["status"] = {"state": "present", "preset": "0.20mm Standard @Snapmaker U1", "ran_version": "0.52.0", "ran_here": False, "version": "0.53.0"}
mb._PIPE["t"] = time.monotonic()          # état récent : pas recalculé pendant le test
WINS.clear(); ap.on_message({"command": "setup_open", "mode": "options"})
check(len(WINS) == 1 and WINS[0].k["title"] == "multiACE Bridge - Options", "bouton Options : fenêtre « multiACE Bridge - Options »")
d = data_of(WINS[0])
check(d["mode"] == "options" and d["pipe"]["state"] == "present" and d["pipe"]["ran_here"] is False, "mode options, état de l'étape Preflight transmis")
ap.on_message({"command": "setup_open", "mode": "options"})
check(len(WINS) == 1, "déjà ouverte : pas une deuxième fenêtre")
mb._SETUP.on_message({"a": "lang", "lang": "en", "draft": {"u1s": [{"host": HA, "name": "Atelier", "was": HA}], "opts": {}}})
check(len(WINS) == 2 and WINS[1].k["title"] == "multiACE Bridge - Options" and data_of(WINS[1])["mode"] == "options",
      "langue changée : rouverte en mode Options (titre anglais : %s)" % WINS[1].k["title"])
st = mb.load_settings(); st["lang"] = "fr"; mb.save_settings(st); mb._LANG["v"] = "fr"
mb._SETUP.on_message({"a": "close"})
WINS.clear(); ap.on_message({"command": "setup_open"})
check(len(WINS) == 1 and WINS[0].k["title"] == "multiACE Bridge - Réglages de départ" and data_of(WINS[0])["mode"] == "setup",
      "sans mode : réglages de départ")
mb._SETUP.on_message({"a": "close"})
mb._LANG["v"] = "de"; WINS.clear(); ap.on_message({"command": "setup_open", "mode": "options"})
check(WINS and WINS[0].k["title"] == "multiACE Bridge - Optionen", "titre allemand : %s" % (WINS and WINS[0].k["title"]))
mb._SETUP.on_message({"a": "close"}); mb._LANG["v"] = "fr"

# ---------------------------------------------------------------- 2. Chrome
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
def page(html, nm, data=None):
    h = html.replace("<head>", "<head>" + FAKE, 1)
    if data is not None:
        h = h.replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(mb.i18n_page(h))
    return "file:///home/claude/testdata/%s.html" % nm
import re
FRENCH = re.compile(r"\b([Bb]obines?|[Tt]êtes?|[Ii]mpression|[Aa]ucune?|[Cc]hargée?s?|[Dd]échargement|[Ss]échage|[Rr]églages?|[Vv]oie|[ÉéEe]changes?|filaments?)\b")   # comme langues_test
PRESET = "0.20mm Standard @Snapmaker U1"
PIPE = {"state": "present", "preset": PRESET, "ran_version": "0.52.0", "ran_here": False, "version": "0.53.0"}
PIPE2 = {"state": "added", "preset": PRESET, "ran_version": "0.52.0", "ran_here": True, "version": "0.53.0"}
PIPE3 = {"state": "present", "preset": PRESET, "ran_version": "0.53.0", "ran_here": True, "version": "0.53.0"}
U1S = [{"host": "192.168.1.50", "name": "Atelier"}, {"host": "192.168.1.51", "name": "Bureau"}]   # adresses d'exemple (captures)
ST0 = {"display_index_base": 1, "mode": "multi", "printer_state": "printing", "aces": [], "toolheads": []}
BASE = {"langs": ["auto", "fr", "en", "de", "zh"], "u1s": U1S,
        "opts": {"u1_code": True, "auto_pipeline": True, "progress": True, "ace_guard": True, "auto_home": True, "auto_panel": True},
        "camera": "bottom", "screen": "off", "seen": True, "fresh": []}
TIP = {"fr": "Options : tes U1, la langue et toutes les options", "en": "Options: your U1s, the language and every option",
       "de": "Optionen: deine U1, die Sprache und alle Optionen", "zh": "选项：你的 U1、语言和所有选项"}
H1 = {"fr": "Options", "en": "Options", "de": "Optionen", "zh": "选项"}
LEAD = {"fr": "Tes U1, la langue et toutes les options du plugin. « Enregistrer » les applique tout de suite.",
        "en": "Your U1s, the language and every plugin option. “Save” applies them right away.",
        "de": "Deine U1, die Sprache und alle Optionen des Plugins. „Speichern“ wendet sie sofort an.",
        "zh": "你的 U1、语言和插件的所有选项。点击“保存”立即生效。"}
NOTE = {"fr": "Tu pourras rouvrir cette fenêtre avec le bouton Options du panneau.",
        "en": "You can reopen this window with the panel’s Options button.",
        "de": "Du kannst dieses Fenster mit der Schaltfläche „Optionen“ im Panel wieder öffnen.",
        "zh": "可通过面板上的“选项”按钮重新打开此窗口。"}
LNOTE = {"fr": "Langue enregistrée. Le panneau la prendra quand tu le rouvriras (ou au prochain démarrage d’OrcaSlicer).",
         "en": "Language saved. The panel will use it when you reopen it (or the next time OrcaSlicer starts).",
         "de": "Sprache gespeichert. Das Panel übernimmt sie, wenn du es wieder öffnest (oder beim nächsten Start von OrcaSlicer).",
         "zh": "语言已保存。重新打开面板（或下次启动 OrcaSlicer）后，面板将使用该语言。"}
FR_PIPE = ("✓ Étape Preflight présente dans « %s »⚠ Le dernier export est passé par une autre copie du plugin (v0.52.0) : "
           "garde une seule copie de multiACE Bridge dans Fichier → Plugins." % PRESET)
FR_PIPE3 = "✓ Étape Preflight présente dans « %s »Dernier export préparé par cette copie (v0.53.0)" % PRESET
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh"):
        mb._LANG["v"] = lang
        # panneau : le bouton Options demande la fenêtre ; textes de l'étape Preflight du panneau (référence)
        pg = br.new_page(viewport={"width": 340, "height": 700}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(page(mb.PANEL.replace("__VERSION__", mb.VERSION), "opt_panel_" + lang)); pg.wait_for_timeout(150)
        check(pg.get_attribute("#opt", "title") == TIP[lang], lang + " : infobulle du bouton Options : %s" % pg.get_attribute("#opt", "title"))
        pg.evaluate("window.__p.length=0"); pg.click("#opt"); pg.wait_for_timeout(80)
        sent = pg.evaluate("window.__p.filter(m=>m.command!=='refresh')")
        check(sent == [{"command": "setup_open", "mode": "options"}], lang + " : clic sur Options : %s" % sent)
        pg.click("#opt"); pg.wait_for_timeout(80)
        check(pg.evaluate("document.getElementById('optsCard').hidden") is True and len(pg.evaluate("window.__p.filter(m=>m.command!=='refresh')")) == 2,
              lang + " : deuxième clic : encore la fenêtre, la carte d'options du panneau ne s'ouvre plus")
        REF = {}
        for nm, pp in (("p1", PIPE), ("p2", PIPE2), ("p3", PIPE3)):
            pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "state", "state": ST0, "host": "192.168.1.50", "u1s": U1S, "printer": "Atelier", "pipe": pp})
            pg.wait_for_timeout(120)
            REF[nm] = pg.evaluate("document.getElementById('pipeSt').textContent")
        check(not errs, lang + " : panneau sans erreur JS : %s" % errs)
        pg.close()
        # fenêtre en mode Options
        for nm, pp in (("p1", PIPE), ("p2", PIPE2), ("p3", PIPE3)):
            pg = br.new_page(viewport={"width": 640, "height": 820}); e2 = []
            pg.on("pageerror", lambda e: e2.append(str(e)))
            pg.goto(page(mb.DEPART_PAGE.replace("__VERSION__", mb.VERSION), "opt_win_%s_%s" % (nm, lang), dict(BASE, lang=lang, mode="options", pipe=pp)))
            pg.wait_for_timeout(250)
            pt = pg.evaluate("document.getElementById('pipe').textContent")
            cls = pg.get_attribute("#pipe", "class")
            if nm == "p1":
                check(pg.inner_text("#h1") == H1[lang], lang + " : titre « %s »" % pg.inner_text("#h1"))
                check(pg.inner_text("#lead") == LEAD[lang], lang + " : phrase : %s" % pg.inner_text("#lead"))
                check(pg.evaluate("document.getElementById('note').textContent") == "", lang + " : pas de note en bas")
                if lang in ("fr", "en"):
                    pg.screenshot(path="/home/claude/prive/test/shots/v053_options_%s.png" % lang)
                if lang in ("de", "zh"):
                    left = sorted(set(FRENCH.findall(pg.inner_text("body"))))
                    check(not left, lang + " : plus de mots français dans la fenêtre : %s" % left)
            check(pg.evaluate("document.getElementById('pipe').hidden") is False and pt == REF[nm] and bool(pt),
                  lang + " : %s : étape Preflight comme dans le panneau : %s" % (nm, pt))
            check(("warn" in cls) == (nm in ("p1", "p2")), lang + " : %s : couleur d'alerte seulement quand il faut agir (%s)" % (nm, cls))
            if lang == "fr" and nm == "p1":
                check(pt == FR_PIPE, "fr : texte exact (présente + autre copie)")
            if lang == "fr" and nm == "p3":
                check(pt == FR_PIPE3, "fr : texte exact (présente + cette copie)")
            if lang == "fr" and nm == "p2":
                check("enregistre le profil" in pt and "— avant la mise à jour" in pt, "fr : ajoutée + export d'avant la mise à jour : " + pt)
            check(not e2, lang + " : %s : fenêtre sans erreur JS : %s" % (nm, e2))
            pg.close()
        # fenêtre en mode réglages de départ, sans état Preflight ; puis rouverte après un changement de langue
        for nm, extra in (("setup", {}), ("lang", {"draft": {"u1s": U1S, "opts": {}}})):
            pg = br.new_page(viewport={"width": 640, "height": 820}); e3 = []
            pg.on("pageerror", lambda e: e3.append(str(e)))
            pg.goto(page(mb.DEPART_PAGE.replace("__VERSION__", mb.VERSION), "opt_%s_%s" % (nm, lang),
                         dict(BASE, lang=lang, mode="setup", pipe=None, seen=False, **extra)))
            pg.wait_for_timeout(250)
            check(pg.inner_text("#h1") != H1[lang], lang + " : %s : titre réglages de départ « %s »" % (nm, pg.inner_text("#h1")))
            want = NOTE[lang] if nm == "setup" else LNOTE[lang]
            got = pg.evaluate("document.getElementById('note').textContent")
            check(got == want, lang + " : %s : note en bas : %s" % (nm, got))
            check(pg.evaluate("document.getElementById('pipe').hidden") is True, lang + " : %s : pas de ligne Preflight sans état" % nm)
            if nm == "lang":
                check(pg.evaluate("document.querySelectorAll('.u1r').length") == 2, lang + " : brouillon repris (deux U1)")
            check(not e3, lang + " : %s : sans erreur JS : %s" % (nm, e3))
            pg.close()
    br.close()
mb._LANG["v"] = "fr"
print("TOUT OK" if not fails else "%d ÉCHEC(S)" % fails)
