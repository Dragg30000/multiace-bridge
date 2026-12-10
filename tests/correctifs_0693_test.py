"""0.69.3 : logos des boutons du panneau, langue et taille de l'écran sans ctypes (correctifs_0693.py) ; l'éjection
des bobines, essayée le même soir, est retirée (rien de l'éjection ne reste).
1. Python : langue d'après la locale (Windows) puis l'environnement ; taille de l'écran donnée par une page, gardée ;
   la bulle Windows garde ctypes ; panneau et fenêtre transmettent la taille de l'écran ;
2. panneau (Chrome) : logos sur les boutons des fiches (bobine, tête), gardés pendant « Confirmer ? », pas sur les
   petits boutons de l'ACE ; pas de bouton « Éjecter » ; fenêtre : pas de ligne « Éjecter » ; français et anglais."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, inspect, json, os, sys, tempfile, types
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
SRC = open("/home/claude/prive/multiace_bridge_any.py", encoding="utf-8").read()
check(not any(k in SRC for k in ("ACE_EJECT", "ejHTML", "ejBtn", "eject_choice", "can_eject", "data-act=\"eject\"")), "éjection retirée : rien ne reste")

# ---------------------------------------------------------------- 1. Python
check("import ctypes" not in inspect.getsource(mb.system_lang) and "import ctypes" not in inspect.getsource(mb._work_area)
      and "import ctypes" in inspect.getsource(mb._win_balloon), "langue et écran sans ctypes, la bulle Windows le garde")
L = mb.lang_of_locale
check(L(["fr_FR"]) == "fr" and L(["French_France"]) == "fr" and L(["German_Germany"]) == "de" and L(["zh_CN"]) == "zh"
      and L(["Chinese (Simplified)_China"]) == "zh" and L(["Japanese_Japan"]) == "ja" and L(["es_ES"]) == "es" and L(["Italian_Italy"]) == "it"
      and L(["pt_BR"]) == "en" and L(["English_United States"]) == "en", "langue d'après la locale (noms Windows et codes)")
check(L([None, "C", "fr_FR"]) == "fr" and L(["C.UTF-8"]) is None and L([]) is None and L([None]) is None, "locale C ou vide : ignorée")
old = {k: os.environ.get(k) for k in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE")}
for k in old: os.environ.pop(k, None)
on0, ln0 = mb.os.name, mb._locale_names
try:
    mb._locale_names = lambda: ["German_Germany", "de_DE"]
    check(mb.system_lang() == "fr", "hors Windows : la locale n'est pas lue (rien dans l'environnement : fr)")
    os.environ["LANG"] = "it_IT.UTF-8"
    check(mb.system_lang() == "it", "hors Windows : variable LANG")
    mb.os.name = "nt"
    check(mb.system_lang() == "de", "Windows : réglage régional d'abord (de)")
    mb._locale_names = lambda: [None, None]
    check(mb.system_lang() == "it", "Windows sans locale lisible : variable LANG")
    os.environ.pop("LANG")
    check(mb.system_lang() == "fr", "Windows sans rien : fr")
finally:
    mb.os.name, mb._locale_names = on0, ln0
    for k, v in old.items():
        os.environ.pop(k, None)
        if v is not None: os.environ[k] = v
check(mb._locale_names() and all(x is None or isinstance(x, str) for x in mb._locale_names()), "noms de locale lus ici sans erreur %s" % mb._locale_names())
# écran
mb._WA.update(v=None, read=False)
p = mb._wa_file()
if os.path.exists(p): os.remove(p)
check(mb._work_area() is None and mb.fit_window(1220, 900) == (1220, 900), "aucune page n'a donné l'écran : taille demandée")
mb.screen_seen(1280, 688)
check(mb._work_area() == (1280.0, 688.0) and json.load(open(p)) == {"w": 1280.0, "h": 688.0}, "écran donné par une page : gardé (ecran.json)")
check(mb.fit_window(1220, 900) == (1203, 619), "fenêtre réduite pour tenir dans 1280 × 688 : %s" % (mb.fit_window(1220, 900),))
mb._WA.update(v=None, read=False)
check(mb._work_area() == (1280.0, 688.0), "relu au démarrage suivant")
for w, h in ((None, 700), ("x", 700), (100, 100), (float("nan"), 800), (True, 900), (99999, 800)):
    mb.screen_seen(w, h)
check(mb._work_area() == (1280.0, 688.0), "tailles absurdes ignorées")
mb.screen_seen("1920", 1040)
check(mb._work_area() == (1920.0, 1040.0), "nouvelle taille (texte) gardée")
mb._WA.update(v=None, read=False); os.remove(p)
# panneau et fenêtre : la page donne la taille de l'écran
got = []
SS0 = mb.screen_seen; mb.screen_seen = lambda w, h: got.append((w, h))
mb._PANEL.on_message({"command": "screen", "w": 1500, "h": 900})
mb.screen_seen = SS0
check(got == [(1500, 900)], "panneau : « screen » reçu %s" % got)
check('elif a == "screen":' in SRC and 'post({a:"screen",w:screen.availWidth,h:screen.availHeight})' in mb.U1_PAGE
      and 'post({command:"screen",w:screen.availWidth,h:screen.availHeight})' in mb.PANEL, "fenêtre et panneau envoient la taille de l'écran")

# ---------------------------------------------------------------- 2. Chrome
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
FX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
FX["printer_state"] = "standby"; FX["eject_lock"] = []
FX["toolheads"][1].update({"ace": 0, "slot": 1, "color": "#000000", "material": "PLA"})
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/tmp/c0693_%s.html" % lang, "w").write(mb.i18n_page(h)); mb._LANG["v"] = "fr"
        pg = br.new_page(viewport={"width": 380, "height": 1100}); er = []; pg.on("pageerror", lambda e: er.append(str(e)))
        pg.goto("file:///tmp/c0693_%s.html" % lang); pg.wait_for_timeout(150)
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "state", "state": FX, "host": "127.0.0.1:1"}); pg.wait_for_timeout(250)
        scr = [x for x in pg.evaluate("window.__p") if x.get("command") == "screen"]
        check(scr and scr[0]["w"] > 0 and scr[0]["h"] > 0, lang + " : panneau : taille de l'écran envoyée")
        pg.click('#map [data-pk="s:0:1"]'); pg.wait_for_timeout(150)
        check(pg.locator('#sheet button[data-act="eject"]').count() == 0, lang + " : pas de bouton « Éjecter »")
        ic = pg.evaluate("""()=>Array.prototype.map.call(document.querySelectorAll('#sheet .btns button'),function(b){var s=getComputedStyle(b,'::before');return [b.dataset.act||'ed',s.content,(s.webkitMaskImage||s.maskImage||'').slice(0,30)]})""")
        check(ic and all(x[1] == '""' and x[2].startswith('url("data:image/svg+xml') for x in ic), lang + " : logos sur les boutons de la fiche d'une bobine %s" % [(x[0], x[1]) for x in ic])
        if lang == "fr":
            pg.locator("#sheet").screenshot(path="/home/claude/prive/test/shots/c0693_bobine_fr.png")
            b = pg.locator('#sheet button[data-act="calpa"]')
            if b.count() and not b.is_disabled():
                b.click(); pg.wait_for_timeout(60)
                check(b.inner_text() == "Confirmer ?" and pg.evaluate("getComputedStyle(document.querySelector('#sheet button[data-act=calpa]'),'::before').content") == '""',
                      "logo gardé pendant « Confirmer ? »")
                pg.keyboard.press("Escape")
        pg.click('#map [data-pk="h:0"]'); pg.wait_for_timeout(150)
        ich = pg.evaluate("""()=>Array.prototype.map.call(document.querySelectorAll('#sheet .btns button'),function(b){return [b.id||b.dataset.act,getComputedStyle(b,'::before').content]})""")
        check(ich and all(x[1] == '""' for x in ich), lang + " : fiche d'une tête : logos %s" % ich)
        if lang == "fr":
            pg.locator("#sheet").screenshot(path="/home/claude/prive/test/shots/c0693_tete_fr.png")
        gut = pg.evaluate("Array.prototype.map.call(document.querySelectorAll('.gut button'),function(b){return getComputedStyle(b,'::before').content})")
        check(all(x in ("none", "normal") for x in gut), lang + " : petits boutons de l'ACE sans logo %s" % gut[:3])
        check(not er, lang + " : pas d'erreur JS %s" % er[:2]); pg.close()
    br.close()
print("ÉCHECS : %d" % fails)
