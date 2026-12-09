"""0.54.0 : fenêtre d'impression en mode guidé ou avancé.
1. Python : choix retenu seulement avec « Se souvenir de ce choix » (réglage print_view_keep : guide / pro), mis à jour
   par un changement de mode, envoyé à la fenêtre ; fenêtre Options (demander à chaque fois / toujours guidée / avancée) ;
2. Chrome, mode multi : sans choix, d'abord la question « Guidé / Avancé », seule ; « Avancé » : la fenêtre d'avant ; « Guidé » : le plan (cartes,
   « le plus rapide », plan impossible grisé), les bobines (carte, ce qu'il y a à faire, Modifier les bobines),
   placer (pas à pas, puis « en place » avec Revenir en arrière), options (départ, fin, envoi) ; Retour / Suivant ;
   « Mode avancé » et « Mode guidé » ; anglais, allemand, chinois sans mot français ;
3. Chrome, mode tête (vrai code multiACE) : 1re question « Tes bobines » (Bobines chargées / Toutes les voies)."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, json, os, re, sys, tempfile, types

S0 = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0)))
FILE = "/home/claude/prive/multiace_bridge_any.py"
sp = importlib.util.spec_from_file_location("mb", FILE); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1

# ---------------------------------------------------------------- 1. Python
K = "print_view_keep"
check(mb.load_settings()[K] is None, "pas encore de choix retenu")
W = mb.U1PreflightWindow(); W.job = {"path": "/tmp/g.gcode", "name": "g.gcode", "host": "127.0.0.1:1", "id": 1}
# 0.62.3 : le mode guidé est une option : les messages « view » de la fenêtre ne changent plus le réglage
for msg in ({"a": "view", "v": "guide", "keep": True}, {"a": "view", "v": "pro"}, {"a": "view", "v": "guide", "keep": False}, {"a": "view", "v": "x", "keep": True}):
    W.on_message(msg)
check(mb.load_settings()[K] is None, "messages « view » de la fenêtre : le réglage ne change pas (désactivé)")
st = mb.load_settings(); st[K] = "guide"; mb.save_settings(st)
for msg in ({"a": "view", "v": "pro"}, {"a": "view", "v": "pro", "keep": False}, {"a": "view", "v": "pro", "keep": True}):
    W.on_message(msg)
check(mb.load_settings()[K] == "guide", "option activée : quitter le guide ne la désactive pas")
st = mb.load_settings(); st[K] = None; mb.save_settings(st)
st = mb.load_settings(); st[K] = "nimporte"; mb.save_settings(st)
check(mb.load_settings()[K] is None, "réglage illisible : pas de choix")
st = mb.load_settings(); st["print_view"] = "guide"; mb.save_settings(st)
check(mb.load_settings()[K] is None, "ancien réglage de la 0.54.0 (retenu sans la case) : la question revient")
src = open(FILE, encoding="utf-8").read()
check('"view": "guide" if load_settings().get("print_view_keep") == "guide" else "pro",' in src and '"guide_on": load_settings().get("print_view_keep") == "guide",' in src,
      "fenêtre : guidée seulement si l'option est activée, sinon directe, sans question")
# fenêtre Options : « Fenêtre d'impression »
check(mb._SETUP.data()["print_view"] == "ask", "fenêtre Options : « demander à chaque fois » sans choix retenu")
mb._SETUP._save({"u1s": [], "opts": {}, "camera": "off", "screen": "off", "print_view": "pro", "lang": "fr"})
check(mb.load_settings()[K] == "pro", "fenêtre Options : « toujours avancée » enregistré")
mb._SETUP._save({"u1s": [], "opts": {}, "camera": "off", "screen": "off", "print_view": "ask", "lang": "fr"})
check(mb.load_settings()[K] is None, "fenêtre Options : « demander à chaque fois » : rien retenu")
mb._SETUP._save({"u1s": [], "opts": {}, "camera": "off", "screen": "off", "print_view": "x", "lang": "fr"})
check(mb.load_settings()[K] is None, "fenêtre Options : valeur inconnue ignorée")
st = mb.load_settings(); st[K] = "guide"; mb.save_settings(st)
check(mb._SETUP.data()["print_view"] == "guide", "fenêtre Options : choix retenu affiché")

# ---------------------------------------------------------------- 2. Chrome, mode multi
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
FRENCH = re.compile(r"\b([Bb]obines?|[Tt]êtes?|[Ii]mpression|[Aa]ucune?|[Cc]hargée?s?|[Dd]échargement|[Ss]échage|[Rr]églages?|[Vv]oie|[ÉéEe]changes?|filaments?|[Gg]uidé|[Aa]vancé|[Ss]uivant|[Rr]etour)\b")
real = ["Haut débit", "Haut débit", "Standard", "Haut débit"]
def rep(moved, opt_ok=True):
    a0, a1 = (0, 3) if moved else (1, 2)
    return {"plans": {"slicer": {"feasible": True, "swaps": 6, "estimate": {"total_s": 7200, "purge": {"g": 9}},
                                 "mapping": [{"t": 0, "slot": {"ace": 0, "slot": 0 if moved else a0, "color": "#123456", "material": "PETG"}, "tier": "exact_hex"},
                                             {"t": 1, "slot": {"ace": 0, "slot": a1, "color": "#e02020", "material": "PLA"}, "tier": "exact_hex"}]},
                      "optimize": {"feasible": opt_ok, "swaps": 1, "estimate": {"total_s": 5400, "purge": {"g": 2}}, "reason": None if opt_ok else "no feasible head assignment",
                                   "mapping": [{"t": 0, "slot": {"ace": 0, "slot": 0, "color": "#123456"}, "tier": "planned"},
                                               {"t": 1, "slot": {"ace": 0, "slot": 3, "color": "#e02020"}, "tier": "planned"}]}},
            "slicer_colors": [{"t": 0, "hex": "#123456"}, {"t": 1, "hex": "#e02020"}],
            "live_slots": [{"ace": 0, "slot": 0 if moved else a0, "color": "#123456", "material": "PETG"}, {"ace": 0, "slot": a1, "color": "#e02020", "material": "PLA"}],
            "num_aces": 1}
def data(moved=False, view=None, undo=0, opt_ok=True):
    return {"name": "x.gcode", "report": rep(moved, opt_ok), "labels": mb.PLAN_LABELS, "prefs": {}, "info": {"sliced": [], "grams": [], "order": []},
            "load": {"slots": {}, "real": real, "dia": "0.4"}, "can_force": True, "can_queue": True, "undo": undo, "view": view, "guide_on": True}
def page(nm, d):
    open("/home/claude/testdata/%s.html" % nm, "w").write(mb.i18n_page(mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(d))))
    return "file:///home/claude/testdata/%s.html" % nm
posts = lambda pg: [m for m in pg.evaluate("window.__p") if m.get("a") not in ("watch", "forced_est")]
steps = lambda pg: pg.eval_on_selector_all(".gsteps li", "o=>o.map(x=>[x.innerText.replace(/\\s+/g,' ').trim(),x.className])")
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = br.new_page(viewport={"width": 1100, "height": 1300}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    snd = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
    pg.goto(page("guide_fr", data())); pg.wait_for_timeout(250)
    check(pg.locator(".gd [data-gview]").count() == 2 and pg.locator(".pr[data-plan]").count() == 0 and pg.locator(".bar,.alerts,.gsteps").count() == 0
          and pg.locator(".hd").count() == 1, "pas encore de choix : d'abord la question « Guidé / Avancé », seule sous l'en-tête")
    check(pg.locator("#gkeep").count() == 1 and not pg.is_checked("#gkeep") and "Se souvenir de ce choix" in pg.inner_text(".gd"),
          "case « Se souvenir de ce choix », décochée")
    pg.screenshot(path="/home/claude/prive/test/shots/v054_choix_fr.png")
    pg.click('.gd [data-gview="guide"]'); pg.wait_for_timeout(120)
    check(posts(pg)[-1] == {"a": "view", "v": "guide", "keep": False} and pg.locator("[data-gview]").count() == 0 and pg.locator(".gsteps").count() == 1
          and pg.locator(".pr[data-plan]").count() == 0, "« Guidé » : choix envoyé, fenêtre guidée")
    check([s[0] for s in steps(pg)] == ["1 Le plan", "2 Bobines du plan", "3 Options"] and "on" in steps(pg)[0][1],
          "étapes sans portée ni placement (plan « Comme tranché ») : %s" % steps(pg))
    cards = pg.eval_on_selector_all("[data-gplan]", "o=>o.map(x=>[x.dataset.gplan,x.className,x.innerText.replace(/\\s+/g,' ')])")
    check(len(cards) == 2 and "on" in cards[0][1] and "le plus rapide" in cards[1][2] and "le plus rapide" not in cards[0][2]
          and "1 h 30" in cards[1][2] and "Échanges" in cards[1][2], "cartes des plans, le plus rapide signalé : %s" % cards)
    check(pg.inner_text(".bar .wait") == "Étape 1 sur 3" and pg.locator("#gback").count() == 0 and pg.locator("#go").count() == 0,
          "barre : étape 1 sur 3, Suivant seulement")
    pg.click('[data-gplan="optimize"]'); pg.wait_for_timeout(100)
    check([s[0] for s in steps(pg)] == ["1 Le plan", "2 Bobines du plan", "3 Placer", "4 Options"], "Optimisé : l'étape Placer apparaît")
    pg.screenshot(path="/home/claude/prive/test/shots/v054_plan_fr.png")
    pg.click('[data-gstep="opts"]'); pg.wait_for_timeout(80)
    check("on" in steps(pg)[3][1] and pg.locator(".gbody .fin").count() == 1, "étapes cliquables : « Options » directement")
    pg.click('[data-gstep="spools"]'); pg.wait_for_timeout(100)
    check("on" in steps(pg)[1][1], "puis « Bobines du plan »")
    stt = re.sub(r"\s+", " ", pg.inner_text(".gstat"))
    check("Optimisé" in stt and "1 h 30" in stt and "Échanges 1" in stt and "Purge 2 g" in stt, "chiffres du plan : %s" % stt)
    gs = pg.inner_text(".gbody .gs")
    check(pg.locator("#pmap .tray").count() >= 1 and "2 à déplacer" in gs and "L’étape suivante te guide geste par geste." in gs
          and pg.inner_text("#fo") == "Modifier les bobines", "les bobines : carte, ce qu'il y a à faire, « Modifier les bobines » (%s)" % gs)
    pg.click("#fo"); pg.wait_for_timeout(80)
    check(pg.locator(".ftab").count() == 1 and pg.inner_text("#fo") == "Masquer mes bobines", "Modifier les bobines : choix des bobines ouvert")
    pg.locator("[data-pk]").first.click(); pg.wait_for_timeout(60)
    pg.locator('[data-ch]:not([data-v=""])').first.click(); pg.wait_for_timeout(80)
    fe = [m for m in pg.evaluate("window.__p") if m.get("a") == "forced_est"]
    check(fe and "Calcul avec tes choix" in pg.inner_text(".gstat"), "bobine modifiée : calcul demandé, affiché")
    snd({"type": "fest", "key": fe[-1]["key"], "res": {"swaps": 3, "estimate": {"total_s": 6600, "purge": {"g": 4}}}}); pg.wait_for_timeout(100)
    stt = re.sub(r"\s+", " ", pg.inner_text(".gstat"))
    check("Comme tranché" in stt and "Échanges 3" in stt and "Avant tes choix" in stt and "Échanges 6" in stt and "2 h 00" in stt,
          "avec la bobine modifiée : nouveaux chiffres et « avant tes choix » : %s" % stt)
    pg.screenshot(path="/home/claude/prive/test/shots/v054_bobines_choix_fr.png")
    pg.click("#unforce"); pg.wait_for_timeout(80)
    check("Avant tes choix" not in pg.inner_text(".gstat") and "Optimisé" in pg.inner_text(".gstat"), "« Revenir au choix de la U1 » : chiffres d'avant")
    pg.click("#fo"); pg.wait_for_timeout(60)
    pg.screenshot(path="/home/claude/prive/test/shots/v054_bobines_fr.png")
    pg.click("#gnext"); pg.wait_for_timeout(80)
    check(pg.locator(".gbody #place").count() == 1 and "2 à déplacer" in pg.inner_text(".gbody"), "placer : « Placer pas à pas »")
    pg.click("#place"); pg.wait_for_timeout(100)
    check(pg.locator(".cur").count() == 1 and "1 / 2" in pg.inner_text(".prog"), "pas à pas (comme en avancé)")
    for k in range(2):
        pg.locator(".cur [data-mv]").click(); m = posts(pg)[-1]
        snd({"type": "done", "ok": True, "text": "Bobine notée", "step": m["step"], "undo": k + 1}); pg.wait_for_timeout(80)
    check(posts(pg)[-1] == {"a": "reload"}, "tout placé : bobines relues")
    snd({"type": "data", "data": data(moved=True, view="guide", undo=2)}); pg.wait_for_timeout(150)
    check("Les bobines sont en place" in pg.inner_text(".gbody") and pg.locator(".gbody #undo").count() == 1
          and "on" in steps(pg)[2][1], "retour au guide, étape Placer : bobines en place, « Revenir en arrière »")
    pg.click("#gnext"); pg.wait_for_timeout(80)
    check(pg.locator(".gbody .gstat").count() == 1, "options : chiffres du plan en tête")
    check(pg.locator(".gbody .fin .eu").count() >= 1 and pg.locator(".gbody .start").count() >= 2 and pg.locator("#go").count() == 1
          and pg.locator("#gback").count() == 1 and not pg.is_disabled("#go"), "options : départ, fin, réglages, Lancer l’impression")
    pg.screenshot(path="/home/claude/prive/test/shots/v054_options_fr.png", full_page=True)
    pg.click("#gback"); pg.wait_for_timeout(80)
    check([s_[0] for s_ in steps(pg)] == ["1 Le plan", "2 Bobines du plan", "3 Placer", "4 Options"] and "on" in steps(pg)[2][1],
          "Retour : étape Placer (elle reste dans la liste une fois les bobines en place)")
    pg.click("#gpro"); pg.wait_for_timeout(100)
    check(posts(pg)[-1] == {"a": "view", "v": "pro"} and pg.locator(".pr[data-plan]").count() == 2 and pg.locator(".gd").count() == 0,
          "« Mode avancé » : fenêtre d'avant")
    if "'<button id=\"gguide\">Mode guidé</button>':'')" in open(FILE, encoding="utf-8").read():
        # 0.55.0 : « Mode guidé » dans la barre du bas, plus dans le menu ⋯
        check(pg.locator(".bar .acts > #gguide").count() == 1 and pg.inner_text(".bar .acts > #gguide") == "Mode guidé", "barre : « Mode guidé »")
        pg.click("#mo"); pg.wait_for_timeout(60)
        check(pg.locator(".more #gguide").count() == 0, "menu ⋯ : plus de « Mode guidé » (il est dans la barre)")
    else:
        pg.click("#mo"); pg.wait_for_timeout(60)
        check(pg.locator("#gguide").count() == 1, "menu ⋯ : « Mode guidé »")
    pg.click("#gguide"); pg.wait_for_timeout(100)
    check(posts(pg)[-1] == {"a": "view", "v": "guide"} and pg.locator(".gsteps").count() == 1, "retour au mode guidé")
    check(not errs, "aucune erreur JS : %s" % errs)
    pg.close()
    # « Avancé » dès la question
    pg = br.new_page(viewport={"width": 1100, "height": 1000}); e0 = []; pg.on("pageerror", lambda e: e0.append(str(e)))
    pg.goto(page("guide_pro", data())); pg.wait_for_timeout(200)
    pg.click(".gkeep"); pg.wait_for_timeout(40); pg.click('.gd [data-gview="pro"]'); pg.wait_for_timeout(120)
    check(posts(pg)[-1] == {"a": "view", "v": "pro", "keep": True} and pg.locator(".pr[data-plan]").count() == 2 and pg.locator(".gd").count() == 0 and pg.locator("#go").count() == 1,
          "« Avancé » : la fenêtre d'avant")
    check(not e0, "aucune erreur JS : %s" % e0)
    pg.close()
    # alertes : seulement à l'étape des bobines ; couleur différente sur la carte du plan
    da = data(view="guide"); da["report"]["missing_materials"] = ["ABS"]
    da["report"]["plans"]["slicer"]["mapping"][1]["slot"]["color"] = "#00ff00"; da["report"]["live_slots"][1]["color"] = "#00ff00"
    pg = br.new_page(viewport={"width": 1100, "height": 1000}); ea = []; pg.on("pageerror", lambda e: ea.append(str(e)))
    pg.goto(page("guide_al", da)); pg.wait_for_timeout(200)
    c0 = pg.inner_text('[data-gplan="slicer"]')
    check(pg.locator(".alerts").count() == 0 and "couleur différente" in c0, "étape du plan : pas d'alertes, la carte dit « 1 couleur différente »")
    pg.click("#gnext"); pg.wait_for_timeout(100)
    check(pg.locator(".gbody .gal .alerts").count() == 1 and "ABS" in pg.inner_text(".gbody .gal"), "étape des bobines : les alertes")
    check(not ea, "aucune erreur JS : %s" % ea)
    pg.close()
    # plan impossible
    pg = br.new_page(viewport={"width": 1100, "height": 1000}); e1 = []; pg.on("pageerror", lambda e: e1.append(str(e)))
    pg.goto(page("guide_off", data(view="guide", opt_ok=False))); pg.wait_for_timeout(200)
    off = pg.eval_on_selector_all('[data-gplan="optimize"]', "o=>o.map(x=>[x.disabled,x.className,x.innerText])")
    check(off and off[0][0] and "off" in off[0][1] and "Impossible ici" in off[0][2], "plan impossible : grisé, avec la raison")
    check(not e1, "aucune erreur JS : %s" % e1)
    pg.close()
    # langues
    for lang in ("en", "de", "zh"):
        mb._LANG["v"] = lang
        pg = br.new_page(viewport={"width": 1100, "height": 1300}); e2 = []; pg.on("pageerror", lambda e: e2.append(str(e)))
        pg.goto(page("guide_" + lang, data())); pg.wait_for_timeout(300)
        left = sorted(set(FRENCH.findall(pg.inner_text(".gd"))))
        check(not left, lang + " : choix Guidé / Avancé traduit (%s)" % left)
        pg.click('.gd [data-gview="guide"]'); pg.wait_for_timeout(150)
        pg.click('[data-gplan="optimize"]'); pg.wait_for_timeout(120)
        seen = []
        for _ in range(4):
            seen.append(pg.inner_text(".gd") + "\n" + pg.inner_text(".bar"))
            if pg.locator("#gnext").count() == 0:
                break
            pg.click("#gnext"); pg.wait_for_timeout(120)
        left = sorted(set(w for t in seen for w in FRENCH.findall(t) if not (lang == "en" and w.startswith("filament"))))
        check(not left, lang + " : guide traduit, aucune étape avec des mots français (%s)" % left)
        if lang == "en":
            pg.click("#gback"); pg.wait_for_timeout(80); pg.click("#gback"); pg.wait_for_timeout(80); pg.click("#gback"); pg.wait_for_timeout(80)
            pg.screenshot(path="/home/claude/prive/test/shots/v054_plan_en.png")
        check(not e2, lang + " : aucune erreur JS : %s" % e2)
        pg.close()
    mb._LANG["v"] = "fr"
    # fenêtre Options : « Fenêtre d'impression »
    OB = {"langs": ["auto", "fr", "en", "de", "zh"], "u1s": [{"host": "192.168.1.50", "name": "Atelier"}],
          "opts": {"u1_code": True, "auto_pipeline": True, "progress": True, "ace_guard": True, "auto_home": True, "auto_panel": True},
          "camera": "off", "screen": "off", "seen": True, "fresh": [], "lang": "fr", "mode": "options", "pipe": None, "print_view": "guide"}
    pg = br.new_page(viewport={"width": 640, "height": 900}); e4 = []; pg.on("pageerror", lambda e: e4.append(str(e)))
    open("/home/claude/testdata/guide_opts.html", "w").write(mb.i18n_page(mb.DEPART_PAGE.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
                                                                          .replace("__DATA__", json.dumps(OB))))
    pg.goto("file:///home/claude/testdata/guide_opts.html"); pg.wait_for_timeout(250)
    opts_pv = pg.eval_on_selector_all("#pv option", "o=>o.map(x=>[x.value,x.textContent])")
    check(pg.eval_on_selector("#pv", "e=>e.value") == "guide" and opts_pv == [["pro", "mode guidé désactivé"], ["guide", "mode guidé activé"]]
          and "Mode guidé" in pg.inner_text("body"), "fenêtre Options : « Mode guidé », activé affiché : %s" % opts_pv)
    pg.select_option("#pv", "pro"); pg.click("#save"); pg.wait_for_timeout(80)
    sv = [m for m in pg.evaluate("window.__p") if m.get("a") == "save"]
    check(sv and sv[-1].get("print_view") == "pro", "fenêtre Options : « mode guidé désactivé » envoyé à l’enregistrement")
    pg.screenshot(path="/home/claude/prive/test/shots/v0541_options_fenetre_fr.png")
    check(not e4, "fenêtre Options : aucune erreur JS : %s" % e4)
    pg.close()
    br.close()

# ---------------------------------------------------------------- 3. mode tête : 1re question « Tes bobines »
HS = {"__name__": "guide_tete"}
exec(open("/home/claude/prive/test/head_scenario.py").read(), HS)
dh = HS["run"](HS["LIVE_H2"], HS["head_ctx"](), HS["LOAD_H2"])
r = dh.get("report") or {}
check(bool(r.get("head_mode")), "mode tête : rapport de la U1")
if not r.get("plans_reorder"):
    r["plans_reorder"] = copy.deepcopy(r.get("plans") or {})      # portée « Bobines chargées » (multiACE 1.94)
dh["view"] = "guide"
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = br.new_page(viewport={"width": 1100, "height": 1300}); e3 = []; pg.on("pageerror", lambda e: e3.append(str(e)))
    pg.goto(page("guide_tete", dh)); pg.wait_for_timeout(300)
    st3 = steps(pg)
    sc = pg.eval_on_selector_all(".gbody [data-scope]", "o=>o.map(x=>[x.dataset.scope,x.className])")
    check(st3 and st3[0][0] == "1 Tes bobines" and [x[0] for x in sc] == ["reorder", "all"] and "on" in sc[0][1],
          "1re question : garder les bobines (choisi) ou en déplacer : %s" % sc)
    pg.screenshot(path="/home/claude/prive/test/shots/v054_portee_fr.png")
    pg.click('.gbody [data-scope="all"]'); pg.wait_for_timeout(120)
    check(posts(pg)[-1] == {"a": "scope", "v": "all"} and "on" in pg.get_attribute('.gbody [data-scope="all"]', "class"),
          "« Oui, je peux en déplacer » : Toutes les voies")
    pg.click("#gnext"); pg.wait_for_timeout(100)
    check(pg.locator("[data-gplan]").count() >= 3 and "on" in steps(pg)[1][1], "puis les plans du mode tête : %d" % pg.locator("[data-gplan]").count())
    check(not e3, "mode tête : aucune erreur JS : %s" % e3)
    br.close()
print("TOUT OK" if not fails else "%d ÉCHEC(S)" % fails)
