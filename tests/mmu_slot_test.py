"""0.68.0 (mmu_slot.py, langues2.py, visibilite.py) : « ACE » → « MMU », « voie » → « slot », à l'affichage ;
espagnol, italien, japonais ; ligne « un like aide » de l'écran Bienvenue.
1. Python : règles en français (accords), anglais, allemand, chinois ; produits « ACE Pro » / « ACE 2 Pro », multiACE,
   macros, noms d'étapes gardés ; tr() ; les 39 phrases avec « voie » et toutes celles avec « ACE ».
2. Dictionnaires es / it / ja complets, %s / %d dans l'ordre ; tr() ; jours ; langue de Windows ; guillemets.
3. Pages (Chrome) : panneau en français (MMU, slot), anglais (MMU, slot), espagnol / italien / japonais sans mot
   français, liste des langues, écran Bienvenue et son lien Orca Cloud."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import importlib.util, json, os, re, sys, tempfile, time, types
S0 = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0)))
os.environ.pop("MB_NO_TERMS", None)
sp = importlib.util.spec_from_file_location("mb", "/home/claude/prive/multiace_bridge_any.py"); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1

T = mb.terms
cases = {
    "Chargement de T1 (ACE 1, voie 3) ajouté": "Chargement de T1 (MMU 1, slot 3) ajouté",
    "Humidité dans l’ACE": "Humidité dans le MMU",
    "Arrêt du séchage de l’ACE 2": "Arrêt du séchage du MMU 2",
    "Garde-fou : relancer après une déconnexion d'ACE": "Garde-fou : relancer après une déconnexion de MMU",
    "Toutes les voies": "Tous les slots",
    "Retire d'abord la bobine de cette voie (Voie : En stock).": "Retire d'abord la bobine de ce slot (Slot : En stock).",
    "voie pleine, voies occupées, voie actuelle": "slot plein, slots occupés, slot actuel",
    "(aucune bobine associée à la voie)": "(aucune bobine associée au slot)",
    "la nouvelle voie": "le nouveau slot",
    "Cet ACE sèche": "Ce MMU sèche",
}
bad = {k: T(k, "fr") for k, v in cases.items() if T(k, "fr") != v}
check(not bad, "français : MMU / slot avec les accords %s" % bad)
keep = ["L’ACE 2 Pro mesure son humidité", "L’ACE Pro n’a pas de capteur", "multiACE : envoyer au Preflight", "ACE_LOAD_HEAD HEAD=0 ACE=1", "TRACE PLACE", "multiACE+"]
check(all(T(k, "fr") == k for k in keep), "gardés : ACE Pro, ACE 2 Pro, multiACE, macros %s" % [T(k, "fr") for k in keep if T(k, "fr") != k])
en = {"Loading T1: ACE 1, lane 3": "Loading T1: MMU 1, slot 3", "the ACEs and the feeders": "the MMUs and the feeders", "All lanes": "All slots", "ACE 2 Pro": "ACE 2 Pro", "an ACE disconnects": "an MMU disconnects"}
check(all(T(k, "en") == v for k, v in en.items()), "anglais : MMU / slot %s" % [T(k, "en") for k in en])
check(T("ACE %d · Slot %d", "de") == "MMU %d · Slot %d" and T("ACE 2 槽位", "zh") == "MMU 2 槽位" and T("ACE 1", "ja") == "MMU 1", "allemand, chinois, japonais : MMU")
check(mb.tr("Humidité dans l’ACE") == "Humidité dans le MMU", "tr() en français : MMU")
check(mb.SendToPreflight().get_name() == "multiACE : envoyer au Preflight" and mb.AcePanel().get_name() == "multiACE : panneau ACE", "noms d'étapes et de capacités gardés (profils d'OrcaSlicer)")
voie = [T(k, "fr") for k in mb._I18N_EN if re.search(r"\b[Vv]oies?\b", k)]
left = [x for x in voie if re.search(r"\b[Vv]oies?\b|\b(la|une|cette|toute|aucune) slot|slot (pleine|occupée|choisie|actuelle)", x)]
check(len(voie) >= 39 and not left, "les %d phrases avec « voie » : rien d'oublié, accords faits %s" % (len(voie), left[:3]))
ace = [T(k, "fr") for k in mb._I18N_EN if re.search(r"(?<![\w])ACE(?![\w])", k)]
left = [x for x in ace if re.search(r"(?<![\w])ACE(?![\w])(?!\s(?:\d+\s)?Pro)", x)]
check(len(ace) > 90 and not left and not [x for x in ace if re.search(r"\bl['’]MMU|\bd['’]MMU|\bcet MMU", x)], "les %d phrases avec « ACE » : MMU partout, sans « l’MMU » %s" % (len(ace), left[:3]))
mb._LANG["v"] = "en"
check(mb.tr("Toutes les voies") == "All slots" and mb.tr("ACE %d déconnecté." % 2) == "MMU 2 disconnected.", "tr() en anglais : traduit puis MMU / slot (%s)" % mb.tr("ACE %d déconnecté." % 2))
os.environ["MB_NO_TERMS"] = "1"
sp2 = importlib.util.spec_from_file_location("mb2", "/home/claude/prive/multiace_bridge_any.py"); mb2 = importlib.util.module_from_spec(sp2); sp2.loader.exec_module(mb2)
os.environ.pop("MB_NO_TERMS")
check(mb2.terms("ACE 1, voie 3", "fr") == "ACE 1, voie 3" and mb2._terms_js("fr") == [], "MB_NO_TERMS=1 (suites d'avant) : mots d'origine")

# ---------------------------------------------------------------- 2. es / it / ja
keys = [r["fr"] for r in json.load(open("/home/claude/prive/i18n_new/keys.json", encoding="utf-8"))]
for L in ("es", "it", "ja"):
    d = mb._I18N[L]
    miss = [k for k in keys if k not in d]
    order = [k for k, v in d.items() if re.findall(r"%[sd]", k) != re.findall(r"%[sd]", v)]
    fr_left = [v for k, v in d.items() if len(k) > 12 and v == k and "multiACE" not in k and "%" not in k]
    check(not miss and not order and len(d) >= 1320 and len(fr_left) < 5, "%s : %d textes, aucun manquant, %%s / %%d dans l'ordre, pas de français recopié %s" % (L, len(d), (miss[:2], order[:2], fr_left[:3])))
mb._LANG["v"] = "es"; es = mb.tr("Impression terminée")
mb._LANG["v"] = "it"; it = mb.tr("Impression terminée")
mb._LANG["v"] = "ja"; ja = mb.tr("Impression terminée")
check((es, it, ja) == ("Impresión terminada", "Stampa terminata", "印刷完了"), "tr() : %s / %s / %s" % (es, it, ja))
mb._LANG["v"] = "ja"
check(mb.tr("Chargement de T%s : ACE %s, voie %s" % (1, 2, 3)) == "T1 をロード：MMU 2、スロット 3" and mb.tr("« Recharger »") == "「再読み込み」",
      "japonais : ponctuation pleine chasse, guillemets 「」, MMU (%s, %s)" % (mb.tr("Chargement de T%s : ACE %s, voie %s" % (1, 2, 3)), mb.tr("« Recharger »")))
check(mb.fmt_left(26 * 3600).startswith("1 日"), "japonais : jours (%s)" % mb.fmt_left(26 * 3600))
mb._LANG["v"] = "it"
check(mb.tr("« Recharger »") == "«Ricarica»" and mb.fmt_left(26 * 3600).startswith("1 g"), "italien : « » sans espace, jours (%s)" % mb.tr("« Recharger »"))
mb._LANG["v"] = "es"
check(mb.tr("« Recharger »") == "“Recargar”" and mb.tr("Le PC doit rester allumé (pas en veille) avec OrcaSlicer ouvert.").startswith("El PC debe"), "espagnol : “ ”, phrases")
mb._LANG["v"] = None
st = mb.load_settings()
for L in ("es", "it", "ja"):
    st["lang"] = L; mb.save_settings(st); mb._LANG["v"] = None
    check(mb.ui_lang() == L and mb.load_settings()["lang"] == L, "réglage de langue « %s » gardé" % L)
st["lang"] = "auto"; mb.save_settings(st); mb._LANG["v"] = None
os.environ["LANG"] = "ja_JP.UTF-8"
check(mb.system_lang() == "ja", "langue de l'environnement : ja")
os.environ["LANG"] = "it_IT.UTF-8"
check(mb.system_lang() == "it", "langue de l'environnement : it")
check(mb.CLOUD_URL.startswith("https://cloud.orcaslicer.com/") and "3e04fba9-887d-4edf-b77a-e38a4bd4fc3d" in mb.CLOUD_URL, "lien Orca Cloud du plugin")
opened = []
mb.open_browser = lambda u: opened.append(u) or True
pc = mb.AcePanelController(); pc._post = lambda d: None
pc.on_message({"command": "open_cloud"}); time.sleep(0.3)
check(opened == [mb.CLOUD_URL], "écran Bienvenue : « Ouvrir la page » -> navigateur (Orca Cloud)")

# ---------------------------------------------------------------- 3. pages
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
FRENCH = re.compile(r"\b([Bb]obines?|[Tt]êtes?|[Ii]mpression|[Aa]ucune?|[Cc]hargée?s?|[Dd]échargement|[Ss]échage|[Rr]églages?|[Vv]oie|[ÉéEe]changes?|[Ss]ans|[Aa]vec)\b")
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json")); FIX["printer_state"] = "printing"
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "es", "it", "ja"):
        mb._LANG["v"] = lang
        open("/home/claude/testdata/mmu_panel_%s.html" % lang, "w").write(mb.i18n_page(mb.PANEL.replace("__VERSION__", mb.VERSION)).replace("<head>", "<head>" + FAKE, 1))
        pg = br.new_page(viewport={"width": 360, "height": 1400}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/mmu_panel_%s.html" % lang); pg.wait_for_timeout(200)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        send({"command": "prefs", "host": "10.0.0.5", "progress": True, "folds": {}, "lang": lang})
        send({"command": "state", "state": FIX, "printer": "U1", "prog": {"state": "printing", "file": "Bear.gcode", "p": 0.42, "elapsed": 7800, "layer": 120, "layers": 650}})
        pg.wait_for_timeout(300)
        body = pg.inner_text("body")
        aces = re.findall(r"(?<![\w])ACE(?![\w_])(?!\s(?:\d+\s)?Pro)", body)
        check(not errs and "MMU" in body and not aces, "%s : panneau : MMU, plus de « ACE » seul (%d) %s" % (lang, len(aces), errs[:1]))
        if lang == "fr":
            check(not re.search(r"\b[Vv]oies?\b", body), "fr : panneau : plus de « voie »")
            pg.screenshot(path="/home/claude/prive/test/shots/mmu_panel_fr.png", full_page=True)
        elif lang == "en":
            check(not re.search(r"\b[Ll]anes?\b", body), "en : panneau : plus de « lane »")
        else:
            left = sorted(set(FRENCH.findall(body)))
            check(not left and pg.evaluate("document.documentElement.lang") == lang, "%s : panneau sans mot français %s" % (lang, left))
            pg.screenshot(path="/home/claude/prive/test/shots/mmu_panel_%s.png" % lang, full_page=True)
        check(pg.evaluate("[].map.call(document.querySelectorAll('#lang option'),o=>o.value)") == ["auto", "fr", "en", "de", "zh", "es", "it", "ja"], "%s : liste des langues avec es, it, ja" % lang)
        pg.evaluate("window.__p.length=0")
        send({"command": "prefs", "host": "10.0.0.5", "progress": True, "folds": {}, "lang": lang, "mode_ask": True}); pg.wait_for_timeout(200)
        if pg.locator("#acclike").count() and pg.is_visible("#acclike"):
            pg.click("#acclike"); pg.wait_for_timeout(100)
            check({"command": "open_cloud"} in pg.evaluate("window.__p") and "♥" in pg.inner_text(".acclk"), "%s : écran Bienvenue : ligne ♥ et « Ouvrir la page » -> open_cloud" % lang)
            if lang == "fr":
                pg.locator("#acc .accw").screenshot(path="/home/claude/prive/test/shots/bienvenue_like_fr.png")
        else:
            check(False, "%s : écran Bienvenue avec la ligne ♥ visible" % lang)
        pg.close()
    # Options (réglages de départ) en japonais : langues, sans erreur
    mb._LANG["v"] = "ja"
    html = mb.DEPART_PAGE.replace("__VERSION__", mb.VERSION).replace("__DATA__", json.dumps(mb.SetupWindow().data()).replace("</", "<\\/"))
    open("/home/claude/testdata/mmu_depart_ja.html", "w").write(mb.i18n_page(html).replace("<head>", "<head>" + FAKE, 1))
    pg = br.new_page(viewport={"width": 640, "height": 1400}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file:///home/claude/testdata/mmu_depart_ja.html"); pg.wait_for_timeout(300)
    body = pg.inner_text("body"); left = sorted(set(FRENCH.findall(body)))
    check(not errs and not left and "日本語" in pg.content() and "印刷終了時に通知" in body, "ja : Options traduites, 日本語 dans la liste %s %s" % (left, errs[:1]))
    pg.screenshot(path="/home/claude/prive/test/shots/options_ja.png", full_page=True)
    pg.close()
    br.close()
mb._LANG["v"] = "fr"
print("\nÉCHECS : %d" % fails)
