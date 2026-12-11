"""0.59.1 : un seul nom par filament, « filament inconnu » au lieu de « Gris », et en mode tête le plan des bobines
choisies à la main (noms.py). Aucune vraie U1.
1. u1_name_hex avec le vrai code de la U1 (1.94 et 1.97) : « Gray » -> #808080 ; sans table de noms ou sans rapport : rien ;
2. scénario mode tête (vrai code de la U1, fausse U1) : filament 1 en marron grisé (#927968), que la U1 appelle « Gray » ;
3. fenêtre dans Chrome, quatre langues : « Marron (« Gray » pour la U1) » dans les bobines choisies à la main, les autres
   filaments sans parenthèses ; une bobine choisie à la main fait passer sur « Comme chargé », « Revenir au choix de la
   U1 » ou « Automatique » ramène au plan d'avant ;
4. panneau dans Chrome, quatre langues, état d'exemple de multiACE (T2 avec du filament sans couleur ni voie) : « inconnu »
   au lieu de « Gris », fiche « filament inconnu », « T2 a déjà un filament inconnu. » sur une bobine de sa voie."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, json, os, re, sys, time, types
exec(open("/home/claude/prive/test/head_scenario.py").read())
from playwright.sync_api import sync_playwright

fails = 0
def check(c_, m):
    global fails
    print(("PASS " if c_ else "FAIL ") + m, flush=True)
    fails += 0 if c_ else 1

import subprocess
def load_pp(ref):
    src = subprocess.check_output(["git", "-C", "/home/claude/src/multiACE", "show",
                                   "%s:multiace/tools/post_process_virtual_toolheads.py" % ref], stderr=subprocess.DEVNULL).decode()
    p = os.path.join(S, "pp_noms_%s.py" % ref.replace(".", "_"))
    open(p, "w").write(src)
    spx = importlib.util.spec_from_file_location("pp_noms_%s" % ref.replace(".", "_"), p)
    m = importlib.util.module_from_spec(spx); spx.loader.exec_module(m)
    return m

# ---------------------------------------------------------------- 1. couleur du nom de la U1
BROWN, GREEN = "#927968", "#61c680"
for ref in ("v1.94", "v1.97"):
    pp_ = load_pp(ref)
    nb, ng = pp_.approx_color_name(BROWN), pp_.approx_color_name(GREEN)
    rep = {"slicer_colors": [{"t": 0, "hex": BROWN, "name": nb}, {"t": 1, "hex": GREEN, "name": ng}, {"t": 2, "hex": "#000000"}]}
    mb.u1_name_hex(pp_, rep)
    tab = {n.lower(): "#%02x%02x%02x" % rgb for n, rgb in pp_._NAMED_COLORS}
    sc = rep["slicer_colors"]
    check(nb == "Gray" and sc[0].get("name_hex") == "#808080" and sc[1].get("name_hex") == tab[ng.lower()] and "name_hex" not in sc[2],
          "%s : la U1 appelle %s « %s » (#808080 dans sa table), %s « %s » (%s)" % (ref, BROWN, nb, GREEN, ng, sc[1].get("name_hex")))
rep = {"slicer_colors": [{"t": 0, "hex": BROWN, "name": "Gray"}]}
mb.u1_name_hex(types.SimpleNamespace(), rep)
mb.u1_name_hex(pp_, None); mb.u1_name_hex(pp_, {"slicer_colors": None})
check("name_hex" not in rep["slicer_colors"][0], "code de la U1 sans table de noms, ou pas de rapport : rien, pas d'erreur")

# ---------------------------------------------------------------- 2. scénario mode tête
g3 = g + ".noms.gcode"
with open("/tmp/g/real.gcode", "rb") as fi, open(g3, "wb") as fo:
    for line in fi:
        if line.startswith(b"; filament_colour = "):
            line = line.replace(b"#000000FF", BROWN.upper().encode() + b"FF", 1)     # filament 1 : noir -> marron grisé
        fo.write(line)
d = run(LIVE_H2, head_ctx(), LOAD_H2, path=g3)
rep = d.get("report") or {}
sc = {c["t"]: c for c in rep.get("slicer_colors") or []}
check(rep.get("head_mode") and sc.get(0, {}).get("name") == "Gray" and sc[0].get("name_hex") == "#808080",
      "rapport de la U1 en mode tête : filament 1 « %s », couleur du nom %s" % (sc.get(0, {}).get("name"), sc.get(0, {}).get("name_hex")))
d["view"] = "pro"

# ---------------------------------------------------------------- 3. fenêtre dans Chrome
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
def page(src_page, nm, lang, dd=None):
    mb._LANG["v"] = lang
    h = src_page.replace("<head>", "<head>" + FAKE, 1)
    if dd is not None:
        h = h.replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(h if lang == "fr" else mb.i18n_page(h))
    return "file:///home/claude/testdata/%s.html" % nm
BR = {"fr": "(« Gray » pour la U1)", "en": "(“Gray” for the U1)", "de": "(„Gray“ für die U1)", "zh": "（U1 称为“Gray”）"}
UNK = {"fr": ("inconnu", "filament inconnu", "T2 a déjà un filament inconnu."),
       "en": ("unknown", "unknown filament", "T2 already holds an unknown filament."),
       "de": ("unbekannt", "unbekanntes Filament", "T2 hat schon ein unbekanntes Filament."),
       "zh": ("未知", "未知耗材", "T2 已装有未知耗材")}
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
if "ne reconnaît plus" in mb.PANEL:     # 0.60.0 : message plus clair pour une tête « inconnu » (tete_inconnue.py)
    UNK = {"fr": ("inconnu", "filament inconnu", "T2 a un filament que la U1 ne reconnaît plus, sans doute cette bobine. Décharge puis recharge la tête pour que la U1 la reconnaisse."),
           "en": ("unknown", "unknown filament", "T2 holds a filament the U1 no longer recognises, probably this spool. Unload then reload the head so the U1 recognises it."),
           "de": ("unbekannt", "unbekanntes Filament", "T2 hat ein Filament, das die U1 nicht mehr erkennt, wahrscheinlich diese Spule. Entlade den Kopf und lade ihn neu, damit die U1 ihn erkennt."),
           "zh": ("未知", "未知耗材", "很可能是这个料盘")}
on_plan = lambda pg: pg.evaluate("()=>{var e=document.querySelector('.pr.on');return e?e.dataset.plan:null}")
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh"):
        pg = br.new_page(viewport={"width": 1220, "height": 1300}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(page(mb.U1_PAGE, "noms_" + lang, lang, d)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(200)
        pg.click("#fo"); pg.wait_for_timeout(200)
        rows = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('.ftab .frow .fi'),function(e){return e.textContent})")
        withb = [r for r in rows if BR[lang] in r]
        check(len(withb) == 1 and withb[0].startswith("Filament 1") and len(rows) >= 2,
              "%s : un seul nom par filament, celui de la U1 entre parenthèses pour le filament 1 seulement : %s" % (lang, [r[:60] for r in rows]))
        if lang == "fr":
            check(rows and rows[0].startswith("Filament 1 Marron (« Gray » pour la U1)"), "fr : « Filament 1 Marron (« Gray » pour la U1) » : %s" % rows[:1])
            chip = pg.evaluate("()=>{var e=document.querySelector('.fils [title]');return e?e.title:''}")
            check(chip.startswith("Marron (« Gray » pour la U1)"), "fr : bulle de l'en-tête : %s" % chip[:80])
            plans = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('.pr[data-plan]:not(.off)'),function(e){return e.dataset.plan})")
            other = [p for p in plans if p != "loadout"]
            check("loadout" in plans and other, "plans possibles : %s" % plans)
            if other:
                pg.click('.pr[data-plan="%s"]' % other[0]); pg.wait_for_timeout(150)
                check(on_plan(pg) == other[0], "plan « %s » choisi" % other[0])
                pg.click('.pk[data-pk="0"]'); pg.wait_for_timeout(150)
                opt = pg.locator('[data-ch="0"]:not([data-v=""])')
                check(opt.count() > 0, "bobines proposées pour le filament 1 : %d" % opt.count())
                opt.first.click(); pg.wait_for_timeout(200)
                check(on_plan(pg) == "loadout", "bobine choisie à la main : la fenêtre passe sur « Comme chargé » (%s)" % on_plan(pg))
                pg.screenshot(path="/home/claude/prive/test/shots/v0591_noms_fr.png", full_page=True)
                pg.click("#unforce"); pg.wait_for_timeout(200)
                check(on_plan(pg) == other[0], "« Revenir au choix de la U1 » : retour au plan « %s » (%s)" % (other[0], on_plan(pg)))
                pg.click('.pk[data-pk="0"]'); pg.wait_for_timeout(120); pg.locator('[data-ch="0"]:not([data-v=""])').first.click(); pg.wait_for_timeout(150)
                pg.click('.pk[data-pk="0"]'); pg.wait_for_timeout(120); pg.click('[data-ch="0"][data-v=""]'); pg.wait_for_timeout(200)
                check(on_plan(pg) == other[0], "« Automatique » pour la seule bobine choisie : retour au plan « %s » (%s)" % (other[0], on_plan(pg)))
                pg.click('.pr[data-plan="loadout"]'); pg.wait_for_timeout(120)
                pg.click('.pk[data-pk="0"]'); pg.wait_for_timeout(120); pg.locator('[data-ch="0"]:not([data-v=""])').first.click(); pg.wait_for_timeout(150)
                pg.click("#unforce"); pg.wait_for_timeout(150)
                check(on_plan(pg) == "loadout", "« Comme chargé » choisi par toi avant : il reste choisi (%s)" % on_plan(pg))
        check(not errs, "%s : pas d'erreur JS %s" % (lang, errs[:2]))
        pg.close()
    # ------------------------------------------------------------ 4. panneau
    for lang in ("fr", "en", "de", "zh"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/noms_panel_%s.html" % lang, "w").write(h if lang == "fr" else mb.i18n_page(h))
        pg = br.new_page(viewport={"width": 340, "height": 900}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/noms_panel_%s.html" % lang); pg.wait_for_timeout(150)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        send({"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
        send({"command": "state", "state": FIX, "host": "127.0.0.1:1"}); pg.wait_for_timeout(200)
        hf = pg.evaluate("()=>{var o={};document.querySelectorAll('#map .head').forEach(function(e){var f=e.querySelector('.hf');o[e.dataset.h]=f?f.textContent:null});return o}")
        u0, uf, uh = UNK[lang]
        check(hf.get("1") == u0 and hf.get("0") not in (u0, None) and not any("Gris" in (v or "") or "Gray" in (v or "") for v in hf.values()),
              "%s : têtes : T2 « %s », T1 « %s », plus de « Gris » (%s)" % (lang, hf.get("1"), hf.get("0"), hf))
        pg.click('#map [data-pk="s:0:1"]'); pg.wait_for_timeout(150)
        sh = re.sub(r"\s+", " ", pg.inner_text("#sheet"))
        check(uh in sh, "%s : bobine de la voie de T2 : « %s » (%s)" % (lang, uh, sh[:140]))
        if 'data-act="unload" data-head="\'+hh+' in mb.PANEL or "Décharger T'+n(hh)" in mb.PANEL:   # 0.62.3 : tête « inconnu » : Décharger, pas Échanger
            bt = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#sheet .btns button[data-act]'),function(b){return b.dataset.act})")
            check("unload" in bt and "swap" not in bt and "load" not in bt, lang + " : tête « inconnu » : « Décharger », pas « Échanger » (%s)" % bt)
        if "ne reconnaît plus" in mb.PANEL:   # deux bobines vers T2 (2e ACE) : plus de « sans doute cette bobine »
            import copy as _cp
            f2 = _cp.deepcopy(FIX); a2 = _cp.deepcopy(FIX["aces"][0]); a2["idx"] = 1; f2["aces"].append(a2)
            send({"command": "state", "state": f2, "host": "127.0.0.1:1"}); pg.wait_for_timeout(200)
            pg.wait_for_timeout(500); pg.click('#map [data-pk="s:0:1"]'); pg.wait_for_timeout(500); pg.click('#map [data-pk="s:0:1"]'); pg.wait_for_timeout(150)   # 0.69.4 : deux clics rapprochés = double-clic
            sh2 = re.sub(r"\s+", " ", pg.inner_text("#sheet"))
            hd2 = pg.evaluate("()=>{var p=document.querySelector('#map [data-pk=\"s:1:1\"]');return !!p}")
            if lang == "fr":
                check(("ne reconnaît plus." in sh2 and "sans doute" not in sh2) or not hd2,
                      "fr : deux bobines vers T2 : pas de « sans doute cette bobine » (%s)" % sh2[:160])
            send({"command": "state", "state": FIX, "host": "127.0.0.1:1"}); pg.wait_for_timeout(200)
        pg.click('#map [data-pk="h:1"]'); pg.wait_for_timeout(150)
        sh = re.sub(r"\s+", " ", pg.inner_text("#sheet .sh .t"))
        check(uf in sh, "%s : fiche de T2 : « %s » (%s)" % (lang, uf, sh[:80]))
        if lang == "fr":
            pg.click('#map [data-pk="h:1"]'); pg.wait_for_timeout(100)
            top = pg.evaluate("()=>document.querySelector('#map').getBoundingClientRect().top+scrollY")
            pg.screenshot(path="/home/claude/prive/test/shots/v0591_inconnu_fr.png", clip={"x": 0, "y": max(0, top - 20), "width": 340, "height": 260})
        check(not errs, "%s : panneau sans erreur JS %s" % (lang, errs[:2]))
        pg.close()
    br.close()

mb._LANG["v"] = "fr"
srv.shutdown()
print("ÉCHECS :", fails)
sys.exit(1 if fails else 0)
