"""0.64.0 : « Mes bobines » (bobines.py) : la table des bobines de multiACE dans le panneau.
1. Python : message « spool » (ajout au stock, nom, poids, voie) → ACE_SPOOL_ADD / SET / ASSIGN, valeurs refusées,
   bobine déjà sur une voie pleine, détachement de l'ancienne voie vide.
2. Panneau (Chrome) : bouton, ligne du mode Simple, rangement par couleur / emplacement / poids, filtres, alertes
   (presque vide, sans nom, même nom), fiche d'une bobine → message, ajout, Échap, anglais sans français, pas d'erreur JS."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, json, os, re, sys, tempfile, time, types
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

FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
def spool(i, mat, colr, vendor, label, g, ini, pa=None):
    d = {"id": str(i), "material": mat, "color": colr, "vendor": vendor, "subtype": "Basic", "spoolman_id": "", "label": label, "sku": "", "used_mm": 100.0}
    if g is not None: d["weight_g"] = g; d["weight_initial_g"] = ini
    if pa: d["pa_matrix"] = pa
    return d
SPOOLS = [spool(5, "PETG", "EFF0F1", "Anycubic", "PETG 002", 556.1, 1000), spool(6, "PETG", "050505", "Anycubic", "PETG 03", 841.6, 1000),
          spool(20, "PETG", "FE9539", "Generic", "", 25.6, 1000), spool(23, "PLA", "FFFFFF", "Anycubic", "PLA 01", 9.8, 500, {"0.4_standard": 0.024213}),
          spool(27, "PLA", "E02020", "Cailaib", "PLA 07", 10.9, 200), spool(30, "PLA", "000000", "Elegoo", "PLA 09", 301.9, 750),
          spool(31, "PLA", "E02020", "Polymaker", "PLA 10", 472.0, 750), spool(32, "PLA", "009639", "Generic", "PLA 11", 672.7, 1000),
          spool(33, "PLA", "7A4A1E", "JAYO", "PLA 12", 52.3, 100), spool(35, "PLA", "C8C8C8", "Generic", "PLA 14", 473.3, 500),
          spool(36, "PLA", "F5D800", "Snapmaker", "", None, None), spool(38, "PLA", "003594", "Anycubic", "", 898.4, 900),
          spool(39, "PLA", "8464DD", "JAYO", "PLA 16", 192.1, 1000), spool(40, "PLA", "D3D0C0", "SUNLUN", "PLA 17", 34.6, 200),
          spool(41, "PLA", "000000", "Elegoo", "PLA 09", 652.1, 750), spool(45, "PLA", "E02020", "Polymaker", "PLA 10", 747.9, 750),
          spool(37, "PLA", "FF8DA1", "Anycubic", "PLA 15", 985.5, 1000), spool(26, "PLA", "D4AF37", "JAYO", "PLA 06", 99.6, 100)]
ST = copy.deepcopy(FIX)
ST["spools"] = {s["id"]: s for s in SPOOLS}
ST["spool_binding"] = {"0_0": "41", "0_3": "23", "1_0": "33", "1_1": "32", "1_2": "38", "1_3": "45", "h2": "39"}
while len(ST["aces"]) < 2:
    a = copy.deepcopy(ST["aces"][0]); a["idx"] = len(ST["aces"]); ST["aces"].append(a)
for a in ST["aces"]:
    for s in a["slots"]: s["state"] = "ready"; s["source"] = "override"
ST["aces"][0]["slots"][1]["state"] = "empty"; ST["aces"][0]["slots"][2]["state"] = "empty"

# ---------------------------------------------------------------- 1. Python
macros, overs, state = [], [], copy.deepcopy(ST)
class FakeU1:
    def __init__(self, host): pass
    def state(self, timeout=None): return copy.deepcopy(state)
    def macro(self, name, args, timeout=None): macros.append((name, dict(args)))
    def set_override(self, *a): overs.append(a)
mb.MultiAce = FakeU1
pc = mb.AcePanelController(); posts = []; pc._post = posts.append; pc._refresh = lambda: None
def run(m, wait=0.4):
    macros.clear(); overs.clear(); posts.clear(); pc.on_message(dict(m, command="spool")); time.sleep(wait)
    d = [x for x in posts if x.get("command") == "done"]
    return d[-1] if d else {}
d = run({"op": "add", "color": "#12AB34", "material": "petg", "brand": "SUN;LU", "label": 'Vert "test"', "weight": "750"})
check(macros == [("ACE_SPOOL_ADD", {"MATERIAL": "PETG", "COLOR": "12AB34", "VENDOR": "SUNLU", "LABEL": "Vert test", "WEIGHT": 750})] and d.get("ok"), "ajout au stock : ACE_SPOOL_ADD sans voie, valeurs nettoyées %s" % macros)
d = run({"op": "add", "color": "rouge", "material": "PLA"})
check(not macros and d.get("ok") is False, "ajout : couleur invalide refusée")
d = run({"op": "add", "color": "#ffffff", "weight": "99999"})
check(not macros and d.get("ok") is False, "ajout : poids hors limites refusé")
d = run({"op": "save", "id": "31", "label": "Rouge Polymaker", "weight": 430})
check(macros == [("ACE_SPOOL_SET", {"ID": "31", "LABEL": "Rouge Polymaker", "WEIGHT": 430})] and d.get("ok") and "#31" in d.get("text", ""), "nom + poids : un seul ACE_SPOOL_SET, voie pas touchée")
d = run({"op": "save", "id": "31", "weight": "12.6"})
check(macros == [("ACE_SPOOL_SET", {"ID": "31", "WEIGHT": 13})], "poids seul, arrondi")
d = run({"op": "save", "id": "31", "label": "  "})
check(not macros and d.get("ok") is False, "nom vide refusé")
d = run({"op": "save", "id": "999", "weight": 5})
check(not macros and d.get("ok") is False and "#999" in d.get("text", ""), "bobine absente de la table : rien envoyé, message clair")
d = run({"op": "save", "id": "31", "lane": "0_1"})
check(overs == [(0, 1, "PLA", "Polymaker", "Basic", "#e02020")] and macros == [("ACE_SPOOL_ASSIGN", {"ACE": 0, "SLOT": 1, "ID": "31"}), ("MULTIACE_REFRESH_OVERRIDES", {})] and d.get("ok"),
      "poser une bobine du stock : identité de la voie puis ACE_SPOOL_ASSIGN %s" % macros)
d = run({"op": "save", "id": "41", "lane": ""})
check(macros == [("ACE_SPOOL_ASSIGN", {"ACE": 0, "SLOT": 0}), ("MULTIACE_REFRESH_OVERRIDES", {})] and not overs, "retirer de la voie : détachée, la bobine reste dans la table")
d = run({"op": "save", "id": "41", "lane": "1_1"})
check(not [m for m in macros if m[0] == "ACE_SPOOL_ASSIGN"] and d.get("ok") is False and "ACE 1, voie 1" in d.get("text", ""), "déjà sur une voie pleine : refus expliqué, rien déplacé")
state["aces"][0]["slots"][0]["state"] = "empty"
d = run({"op": "save", "id": "41", "lane": "0_2"})
check([m for m in macros if m[0] == "ACE_SPOOL_ASSIGN"] == [("ACE_SPOOL_ASSIGN", {"ACE": 0, "SLOT": 0}), ("ACE_SPOOL_ASSIGN", {"ACE": 0, "SLOT": 2, "ID": "41"})], "ancienne voie vide : détachée puis posée ailleurs")
state = copy.deepcopy(ST)
d = run({"op": "save", "id": "41", "lane": "0_0", "weight": 600})
check(macros == [("ACE_SPOOL_SET", {"ID": "41", "WEIGHT": 600}), ("MULTIACE_REFRESH_OVERRIDES", {})], "même voie : pas de nouvel ACE_SPOOL_ASSIGN")
for bad in ({"op": "save", "id": "41", "lane": "9_9"}, {"op": "save", "id": "x"}, {"op": "delete", "id": "41"}, {"op": "save", "id": "41", "weight": "abc"}):
    run(bad, 0.2)
    check(not macros, "refusé sans rien envoyer : %s" % bad)

# ---------------------------------------------------------------- 2. panneau
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).display!=='none'}", s)
PREFS = {"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/bob_%s.html" % lang, "w").write(h if lang == "fr" else mb.i18n_page(h))
        mb._LANG["v"] = "fr"
        pg = br.new_page(viewport={"width": 360, "height": 1500}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/bob_%s.html" % lang); pg.wait_for_timeout(150)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        send(PREFS); send({"command": "state", "state": ST, "host": "127.0.0.1:1"}); pg.wait_for_timeout(250)
        txt = lambda s: pg.evaluate("s=>{var e=document.querySelector(s);return e?e.innerText:''}", s)
        groups = lambda: pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#boblist .bobg'),function(g){return [g.querySelector('h3').innerText,Array.prototype.map.call(g.querySelectorAll('.bobr'),function(r){return r.dataset.bob})]})")
        U69 = pg.query_selector("#tiles") is not None   # 0.69.0 : « Mes bobines » dans la tuile Bobines
        check((vis(pg, '[data-tile="bob"]') if U69 else vis(pg, "#bobb")) and not vis(pg, "#bobs") and not vis(pg, "#lrBob"), lang + " : bouton (tuile en 0.69) , écran fermé, pas de ligne")
        pg.click("#bobb"); pg.wait_for_timeout(150)
        check(vis(pg, "#bobs"), lang + " : « Mes bobines » s'ouvre")
        G = groups(); ids = {g[0].split(" (")[0]: g[1] for g in G}
        if lang == "fr":
            check([g[0] for g in G] == ["Noir et gris (4)", "Blanc et beige (3)", "Rouge et rose (4)", "Orange et jaune (3)", "Vert (1)", "Bleu et violet (2)", "Marron (1)"], "fr : familles de couleur dans l'ordre %s" % [g[0] for g in G])
            check(set(ids["Noir et gris"]) == {"6", "30", "41", "35"} and set(ids["Blanc et beige"]) == {"5", "23", "40"} and set(ids["Rouge et rose"]) == {"27", "31", "45", "37"}
                  and set(ids["Orange et jaune"]) == {"20", "36", "26"} and ids["Marron"] == ["33"] and set(ids["Bleu et violet"]) == {"38", "39"}, "fr : chaque bobine dans sa famille %s" % ids)
            row = lambda i: txt('#boblist .bobr[data-bob="%s"]' % i)
            check("Noir · PLA 09" in row("41") and "ACE 1, voie 1" in row("41") and "T1" in row("41") and "652 g" in row("41"), "fr : nom de couleur + nom, voie, tête servie, poids (%r)" % row("41"))
            check("en stock" in row("31") and "presque vide" in row("23") and "presque vide" in row("33") and "presque vide" not in row("31"), "fr : en stock, presque vide sous 60 g")
            check("sans nom" in row("38") and "même nom que #41" in row("30") and "même nom que #30" in row("41") and "?" in row("36"), "fr : sans nom, même nom, poids inconnu")
            check("chargeur U1" in row("39") and "T3" in row("39"), "fr : bobine posée sur un chargeur de la U1 (%r)" % row("39"))
            pg.screenshot(path="/home/claude/prive/test/shots/bobines_couleur.png", full_page=True)
            pg.click('#bobsort [data-bs="place"]'); pg.wait_for_timeout(100); G2 = groups()
            check([g[0].split(" (")[0] for g in G2] == ["ACE 1", "ACE 2", "Sur les chargeurs de la U1", "En stock"] and G2[0][1] == ["41", "23"] and G2[1][1] == ["33", "32", "38", "45"], "fr : par emplacement, voies dans l'ordre %s" % G2[:2])
            pg.click('#bobsort [data-bs="weight"]'); pg.wait_for_timeout(100); G3 = groups()
            check(len(G3) == 1 and G3[0][1][:3] == ["23", "27", "20"] and G3[0][1][-1] == "36", "fr : par poids restant, inconnu à la fin %s" % G3[0][1][:4])
            pg.click('#bobsort [data-bs="color"]')
            pg.click('#bobfil [data-bf="low"]'); pg.wait_for_timeout(100)
            check(sorted(sum([g[1] for g in groups()], [])) == sorted(["23", "27", "20", "33", "40"]), "fr : filtre « Presque vides »")
            pg.click('#bobfil [data-bf="m:PETG"]'); pg.wait_for_timeout(100)
            check(sorted(sum([g[1] for g in groups()], [])) == ["20", "5", "6"], "fr : filtre matière PETG")
            pg.click('#bobfil [data-bf="in"]'); pg.wait_for_timeout(100)
            check(sorted(sum([g[1] for g in groups()], [])) == sorted(["41", "23", "33", "32", "38", "45"]), "fr : filtre « Dans les ACE »")
            pg.click('#bobfil [data-bf="all"]'); pg.wait_for_timeout(100)
            # fiche d'une bobine
            pg.click('#boblist .bobr[data-bob="31"]'); pg.wait_for_timeout(100)
            check(vis(pg, "#bob_l") and pg.input_value("#bob_l") == "PLA 10" and pg.input_value("#bob_w") == "472" and pg.input_value("#bob_v") == "", "fr : fiche : nom, poids, voie « En stock »")
            send({"command": "state", "state": ST, "host": "127.0.0.1:1"}); pg.wait_for_timeout(150)
            check(vis(pg, "#bob_l"), "fr : la fiche ouverte survit à un rafraîchissement de la U1")
            pg.fill("#bob_l", "Rouge Polymaker"); pg.fill("#bob_w", "430"); pg.select_option("#bob_v", "0_1"); n0 = len(pg.evaluate("window.__p"))
            pg.click("#bob_ok"); pg.wait_for_timeout(100)
            sent = pg.evaluate("window.__p")[n0:]
            check(sent == [{"command": "spool", "op": "save", "id": "31", "label": "Rouge Polymaker", "weight": 430, "lane": "0_1"}] and not vis(pg, "#bob_l"), "fr : Enregistrer → un message avec ce qui a changé %s" % sent)
            send({"command": "done", "ok": True, "text": "Bobine #31 mise à jour."}); pg.wait_for_timeout(100)
            check("Bobine #31 mise à jour" in txt("#bobmsg"), "fr : le résultat s'affiche dans l'écran")
            pg.click('#boblist .bobr[data-bob="41"]'); pg.wait_for_timeout(100)
            check(pg.input_value("#bob_v") == "0_0" and "PA" in txt('.bobe[data-form="41"]'), "fr : fiche d'une bobine posée : sa voie")
            n0 = len(pg.evaluate("window.__p")); pg.click("#bob_ok"); pg.wait_for_timeout(100)
            check(pg.evaluate("window.__p")[n0:] == [], "fr : rien de changé → rien d'envoyé")
            pg.click('#boblist .bobr[data-bob="41"]'); pg.fill("#bob_l", ""); n0 = len(pg.evaluate("window.__p")); pg.click("#bob_ok"); pg.wait_for_timeout(100)
            check(pg.evaluate("window.__p")[n0:] == [] and "nom" in txt("#bobmsg").lower() and vis(pg, "#bob_l"), "fr : nom vidé → refusé, la fiche reste ouverte")
            pg.select_option("#bob_v", ""); pg.fill("#bob_l", "PLA 09"); n0 = len(pg.evaluate("window.__p")); pg.click("#bob_ok"); pg.wait_for_timeout(100)
            check(pg.evaluate("window.__p")[n0:] == [{"command": "spool", "op": "save", "id": "41", "lane": ""}], "fr : « En stock » → retirer de la voie")
            pg.click('#boblist .bobr[data-bob="39"]'); pg.wait_for_timeout(100)
            check(pg.evaluate("()=>document.getElementById('bob_v').disabled"), "fr : bobine sur un chargeur : voie non modifiable ici")
            pg.keyboard.press("Escape"); pg.wait_for_timeout(100)
            check(not vis(pg, "#bob_l") and vis(pg, "#bobs"), "fr : Échap ferme la fiche d'abord")
            # ajout
            pg.click("#bobadd"); pg.wait_for_timeout(100)
            check(vis(pg, "#bn_l"), "fr : « + Ajouter » ouvre le formulaire")
            pg.screenshot(path="/home/claude/prive/test/shots/bobines_ajout.png")
            pg.fill("#bn_l", "PLA 18"); pg.fill("#bn_b", "SUNLU"); pg.fill("#bn_w", "20000"); n0 = len(pg.evaluate("window.__p")); pg.click("#bn_ok"); pg.wait_for_timeout(100)
            # 0.70.0 : la relecture du panneau (« refresh ») peut tomber pendant ces deux clics : on l'ignore
            check([m for m in pg.evaluate("window.__p")[n0:] if m.get("command") != "refresh"] == [] and vis(pg, "#bn_l"), "fr : poids impossible → refusé")
            pg.fill("#bn_w", "750"); pg.click("#bn_ok"); pg.wait_for_timeout(100)
            check([m for m in pg.evaluate("window.__p")[n0:] if m.get("command") != "refresh"] == [{"command": "spool", "op": "add", "color": "#ffffff", "material": "PLA", "brand": "SUNLU", "label": "PLA 18", "weight": 750}], "fr : Ajouter → message %s" % pg.evaluate("window.__p")[n0:])
            pg.keyboard.press("Escape"); pg.wait_for_timeout(100)
            check(not vis(pg, "#bobs"), "fr : Échap ferme « Mes bobines »")
            # mode simple : la ligne
            send(dict(PREFS, ui_light=True)); pg.wait_for_timeout(150)
            if U69:                                          # 0.69.0 : plus de mode simple : la tuile
                pg.click('[data-tile="bob"]'); pg.wait_for_timeout(100)
            else:
                check(vis(pg, "#lrBob"), "fr : mode simple : ligne « Mes bobines »")
                pg.click("#lrBob"); pg.wait_for_timeout(100)
            check(vis(pg, "#bobs"), "fr : la ligne ouvre l'écran")
            st2 = copy.deepcopy(ST); st2.pop("spools"); st2.pop("spool_binding")
            pg.click("#bobx"); send({"command": "state", "state": st2, "host": "127.0.0.1:1"}); pg.click("#lrBob"); pg.wait_for_timeout(100)
            check("ne tient pas de table" in txt("#boblist"), "fr : multiACE sans table des bobines : message clair")
        else:
            body = txt("#bobs")
            fr = [w for w in ("Mes bobines", "Ajouter", "Noir", "Blanc", "Rouge", "Marron", "en stock", "presque vide", "sans nom", "même nom", "Par ", "Toutes", "voie", "Presque", "chargeur", "estimation") if w in body]
            check(not fr, lang + " : pas de français dans l'écran %s" % fr)
            pg.click('#boblist .bobr[data-bob="31"]'); pg.wait_for_timeout(100)
            form = txt('.bobe[data-form="31"]') + pg.evaluate("()=>document.getElementById('bob_v').innerText")
            fr = [w for w in ("Nom", "Poids", "Voie", "Enregistrer", "Annuler", "En stock", "Bobine", "mémorisé", "remplace") if w in form]
            check(not fr, lang + " : pas de français dans la fiche %s" % fr)
            if lang == "en":
                check([g[0].split(" (")[0] for g in G][:3] == ["Black and grey", "White and beige", "Red and pink"] and "almost empty" in body and "no name" in body, "en : familles et alertes en anglais")
                pg.screenshot(path="/home/claude/prive/test/shots/bobines_en.png", full_page=True)
        check(not errs, lang + " : sans erreur JS %s" % errs)
        pg.close()
    br.close()
print("ÉCHECS : %d" % fails); sys.exit(1 if fails else 0)
