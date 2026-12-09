"""0.61.1 : clic sur une tête de la carte pour choisir sa bobine (tetes_clic.py), vrai code multiACE (fausse U1).
Mode multi (cas 2 de conseil_scenario) et mode tête (head_scenario), en mode complet et en mode light :
- clic sur une tête → « Bobine de Tn » sous la carte, un bloc par filament imprimé sur cette tête, « Automatique »
  coché, bobines possibles (même couleur d'abord) ;
- choisir une bobine → imposée (comme « Choisir les bobines moi-même »), menu refermé, envoyée avec « forced » ;
  « Automatique » → retour au choix de la U1 ; « Fermer » ; clavier (Entrée) ;
- pas de menu en mode guidé ; mode light : « Placer pas à pas » en haut de la colonne Bobines si un plan le demande ;
- anglais."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, json, os, re, sys
exec(open("/home/claude/prive/test/conseil_scenario.py").read())      # mb, d_cas2 (mode multi)
HS = {"__name__": "tc"}
exec(open("/home/claude/prive/test/head_scenario.py").read(), HS)
d_head = HS["run"](HS["LIVE_H2"], HS["head_ctx"](), HS["LOAD_H2"])
from playwright.sync_api import sync_playwright
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
def url(dd, nm, lang):
    mb._LANG["v"] = lang
    h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(h if lang == "fr" else mb.i18n_page(h))
    mb._LANG["v"] = "fr"
    return "file:///home/claude/testdata/%s.html" % nm
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0}", s)
def openHead(pg, h, wait=150):      # 0.67.11 : un clic sur une tête choisit son filament (glisser_bobine) ; « Liste des bobines » ouvre la fiche
    if vis(pg, "#gdx"):
        pg.click("#gdx"); pg.wait_for_timeout(wait)
    pg.click('#pmap .head[data-h="%d"]' % h); pg.wait_for_timeout(wait)
    if vis(pg, "#gdlist"):
        pg.click("#gdlist"); pg.wait_for_timeout(wait)

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for nm, d0 in (("multi", d_cas2), ("tete", d_head)):
        can = d0.get("can_force") if nm == "multi" else ((d0.get("report") or {}).get("_h") or {}).get("can_force")
        print("   %s : can_force=%s" % (nm, can))
        for light in ((False,) if "function uniCols(" in mb.U1_PAGE else (False, True)):   # 0.69.0 : plus de mode light
            for lang in (("fr", "en") if not light else ("fr",)):
                tag = "%s/%s/%s" % (nm, "light" if light else "complet", lang)
                d = copy.deepcopy(d0); d["view"] = "pro"; d["ui_light"] = light
                pg = br.new_page(viewport={"width": 1220, "height": 1500}); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.goto(url(d, "tc_%s_%s_%d" % (nm, lang, light), lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(200)
                heads = pg.evaluate("()=>Array.prototype.filter.call(document.querySelectorAll('#pmap .head[data-h]'),function(e){var f=e.querySelector('.hf');return f&&!f.classList.contains('vide')}).map(function(e){return +e.dataset.h})")
                if not can:
                    check(not pg.query_selector("#pmap.hpk"), tag + " : U1 sans bobines imposées → têtes pas cliquables")
                    pg.close(); continue
                check(bool(heads) and pg.query_selector("#pmap.hpk") is not None, tag + " : têtes cliquables (%s)" % sorted(set(heads)))
                h = heads[0]
                openHead(pg, h, 200)
                blocks = pg.evaluate("()=>document.querySelectorAll('#hpop .hpf').length")
                title = pg.inner_text("#hpop .hph b") if vis(pg, "#hpop") else ""
                check(vis(pg, "#hpop") and blocks >= 1 and title == (("Bobine de T%d" if lang == "fr" else "Spool for T%d") % (h + 1)),
                      tag + " : clic sur T%d → « %s », %d filament(s)" % (h + 1, title, blocks))
                check(pg.evaluate("()=>document.querySelector('#pmap .head.hsel')!==null"), tag + " : tête choisie surlignée")
                first = pg.evaluate("()=>{var e=document.querySelector('#hpop .hpl div[data-ch]');return e?[e.dataset.ch,e.dataset.v,e.classList.contains('sel')]:null}")
                check(first and first[1] == "" and first[2], tag + " : « Automatique » en premier, coché")
                opt = pg.evaluate("()=>{var e=document.querySelector('#hpop .hpl div[data-ch][data-v]:not([data-v=\"\"]):not(.sel)');return e?[e.dataset.ch,e.dataset.v,e.textContent]:null}")
                sameFirst = pg.evaluate("""()=>Array.prototype.every.call(document.querySelectorAll('#hpop .hpl'),function(l){var it=[].slice.call(l.querySelectorAll('div[data-v]:not([data-v=""])')),seen=false,ok=true;
                    it.forEach(function(e){var s=!!e.querySelector('.hpc');if(!s)seen=true;else if(seen)ok=false});return ok})""")
                check(sameFirst, tag + " : bobines de la même couleur d'abord")
                if not opt:
                    check(False, tag + " : aucune bobine à choisir"); pg.close(); continue
                pg.click('#hpop .hpl div[data-ch="%s"][data-v="%s"]' % (opt[0], opt[1])); pg.wait_for_timeout(250)
                chg = pg.evaluate("()=>document.querySelectorAll('.tag.man').length+document.querySelectorAll('.pk.changed').length")
                check(not vis(pg, "#hpop"), tag + " : menu refermé après le choix")
                if nm == "tete":
                    check(pg.evaluate("()=>(document.querySelector('.pr.on')||{dataset:{}}).dataset.plan") == "loadout", tag + " : mode tête → plan « Comme chargé »")
                openHead(pg, h)
                sel = pg.evaluate("()=>{var e=document.querySelector('#hpop .hpl div.sel[data-ch=\"%s\"]');return e?e.dataset.v:null}" % opt[0])
                check(sel == opt[1], tag + " : la bobine choisie est cochée en rouvrant")
                if light:
                    pg.screenshot(path="/home/claude/prive/test/shots/v0611_tete_%s_light_fr.png" % nm, full_page=True)
                if light:   # 0.62.1 : mode simple, bobine imposée → « Revenir au choix de la U1 » visible, pas « Choisir les bobines moi-même »
                    check(vis(pg, "#unforce") and not vis(pg, "#fo"), tag + " : « Revenir au choix de la U1 » visible en mode simple")
                pg.click('#hpop .hpl div[data-ch="%s"][data-v=""]' % opt[0]); pg.wait_for_timeout(200)
                openHead(pg, h)
                sel2 = pg.evaluate("()=>{var e=document.querySelector('#hpop .hpl div.sel[data-ch=\"%s\"]');return e?e.dataset.v:null}" % opt[0])
                check(sel2 == "", tag + " : « Automatique » → choix de la U1")
                pg.click("#hpx"); pg.wait_for_timeout(100)
                openHead(pg, h, 120); pg.click("#hpx"); pg.wait_for_timeout(120)
                check(not vis(pg, "#hpop"), tag + " : « Fermer »")
                pg.focus('#pmap .head[data-h="%d"]' % h); pg.keyboard.press("Enter"); pg.wait_for_timeout(150)
                check(vis(pg, "#gdban") or vis(pg, "#hpop"), tag + " : au clavier (Entrée)")
                if vis(pg, "#gdlist"):
                    pg.click("#gdlist"); pg.wait_for_timeout(150)
                check(vis(pg, "#hpop"), tag + " : au clavier, puis « Liste des bobines »")
                pg.click('#pmap .head[data-h="%d"]' % h); pg.wait_for_timeout(120)
                check(not vis(pg, "#hpop"), tag + " : reclic sur la tête → refermé")
                openHead(pg, h, 120)
                pg.click('#hpop .hpl div[data-ch="%s"][data-v="%s"]' % (opt[0], opt[1])); pg.wait_for_timeout(200)
                pg.click("#mo"); pg.wait_for_timeout(100)
                if pg.evaluate("()=>{var b=document.getElementById('up');return !!b&&!b.disabled}"):
                    pg.click("#up"); pg.wait_for_timeout(200)
                    up = [m for m in pg.evaluate("window.__p") if m.get("a") == "upload"]
                    check(up and str((up[-1].get("forced") or {}).get(opt[0]) if isinstance(up[-1].get("forced"), dict) else up[-1].get("forced")) and
                          json.dumps(up[-1].get("forced"), sort_keys=True).find(str(opt[1])) >= 0, tag + " : envoyée avec la bobine imposée (%s)" % (up[-1].get("forced") if up else None))
                else:
                    pg.keyboard.press("Escape")
                if lang == "en":
                    check("Bobine de" not in pg.inner_text("body") and "même couleur" not in pg.inner_text("body"), tag + " : pas de mot français")
                check(not errs, tag + " : sans erreur JS %s" % errs[:2])
                pg.close()
        # mode guidé : pas de menu de tête
        d = copy.deepcopy(d0); d["view"] = "guide"
        pg = br.new_page(viewport={"width": 1220, "height": 1200}); pg.goto(url(d, "tc_g_" + nm, "fr")); pg.wait_for_timeout(500)
        check(pg.query_selector("#pmap.hpk") is None, nm + " : mode guidé, pas de menu de tête")
        pg.close()

    # 0.61.2 : clic sur une bobine (charger / décharger) et sur « ACE n » (séchage), mode complet et light
    for nm, d0 in (("multi", d_cas2), ("tete", d_head)):
        for light in ((False,) if "function uniCols(" in mb.U1_PAGE else (False, True)):   # 0.69.0 : plus de mode light
            tag = "%s/%s" % (nm, "light" if light else "complet")
            d = copy.deepcopy(d0); d["view"] = "pro"; d["ui_light"] = light
            pg = br.new_page(viewport={"width": 1220, "height": 1500}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(url(d, "tcs_%s_%d" % (nm, light), "fr")); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(200)
            heads = d0.get("load", {}).get("heads") or []
            loaded = [x for x in heads if x.get("loaded") and not x.get("manual") and x.get("ace") is not None]
            lanes = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#pmap .spw[data-sp]'),function(e){return e.dataset.sp}).filter(function(k){return /^\\d+_\\d+$/.test(k)})")
            liv = {"%d_%d" % (x["ace"], x["slot"]) for x in (d0.get("report") or {}).get("live_slots") or []}
            check(bool(lanes) and pg.query_selector("#pmap.spk") is not None, tag + " : bobines cliquables (%d)" % len(lanes))
            # une bobine chargée -> Décharger
            if loaded:
                k = "%d_%d" % (loaded[0]["ace"], loaded[0]["slot"])
                if k in lanes:
                    pg.click('#pmap .spw[data-sp="%s"]' % k); pg.wait_for_timeout(200)
                    check(vis(pg, "#spop") and vis(pg, "#spu") and not pg.query_selector("#spl"), tag + " : bobine chargée %s → « Décharger T%d »" % (k, loaded[0]["idx"] + 1))
                    pg.click("#spu"); pg.wait_for_timeout(150)
                    un = [m for m in pg.evaluate("window.__p") if m.get("a") == "unload"]
                    check(un and un[-1].get("head") == loaded[0]["idx"] and "file du panneau" in pg.inner_text("#spop"), tag + " : déchargement demandé (%s)" % (un[-1] if un else None))
                    pg.click("#spx"); pg.wait_for_timeout(100)
            # une bobine pas chargée -> Charger sur Tn
            onk = {"%d_%d" % (x["ace"], x["slot"]) for x in loaded}
            free = [k for k in lanes if k in liv and k not in onk]
            got = None
            for k in free:
                pg.click('#pmap .spw[data-sp="%s"]' % k); pg.wait_for_timeout(150)
                if pg.query_selector("#spl"):
                    got = k; break
                pg.click('#pmap .spw[data-sp="%s"]' % k); pg.wait_for_timeout(100)
            check(got is not None, tag + " : une bobine pas chargée propose « Charger sur T… » (%s)" % got)
            if got:
                txt = pg.inner_text("#spl"); pg.click("#spl"); pg.wait_for_timeout(150)
                ld = [m for m in pg.evaluate("window.__p") if m.get("a") == "load"]
                a_, s_ = map(int, got.split("_"))
                check(ld and ld[-1].get("ace") == a_ and ld[-1].get("slot") == s_ and txt == "Charger sur T%d" % (ld[-1]["head"] + 1),
                      tag + " : « %s » → chargement demandé (%s)" % (txt, ld[-1] if ld else None))
                # 0.62.1 : nouvel état de la U1 → « Demandé… » effacé, le bouton revient
                pg.evaluate("d=>window.__h.forEach(f=>f({type:'data',data:d}))", dict(copy.deepcopy(d), auto=True)); pg.wait_for_timeout(300)
                if not pg.query_selector("#spop"):
                    pg.click('#pmap .spw[data-sp="%s"]' % got); pg.wait_for_timeout(150)
                check(pg.query_selector("#spl") is not None or pg.query_selector("#spu") is not None, tag + " : nouvel état de la U1 → « Demandé » effacé, bouton revenu")
                if light and nm == "multi":
                    pg.screenshot(path="/home/claude/prive/test/shots/v0612_bobine_fr.png", full_page=True)
                pg.click("#spx"); pg.wait_for_timeout(100)
            # voie vide
            empt = [k for k in lanes if k not in liv]
            if empt:
                pg.click('#pmap .spw[data-sp="%s"]' % empt[0]); pg.wait_for_timeout(120)
                check("Pas de bobine dans cette voie." in pg.inner_text("#spop") and not pg.query_selector("#spl"), tag + " : voie vide → rien à charger")
                pg.click("#spx"); pg.wait_for_timeout(100)
            # 0.62.4 : tête « inconnu » : comme le panneau, « Décharger », pas « Charger »
            if got and (d0.get("load") or {}).get("heads"):
                a_, s_ = map(int, got.split("_"))
                hh_ = [m for m in pg.evaluate("window.__p") if m.get("a") == "load"][-1]["head"]
                du = copy.deepcopy(d); du["auto"] = True
                for x in du["load"]["heads"]:
                    if x["idx"] == hh_:
                        x.update(loaded=True, manual=False, ace=None, slot=None)
                pg.evaluate("d=>window.__h.forEach(f=>f({type:'data',data:d}))", du); pg.wait_for_timeout(300)
                if not pg.query_selector("#spop"):
                    pg.click('#pmap .spw[data-sp="%s"]' % got); pg.wait_for_timeout(150)
                check(pg.query_selector("#spu") is not None and not pg.query_selector("#spl") and "ne reconnaît plus" in pg.inner_text("#spop"),
                      tag + " : tête « inconnu » → « Décharger T%d », pas « Charger »" % (hh_ + 1))
                pg.click("#spx"); pg.wait_for_timeout(100)
            # séchage
            aces = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#pmap .an[data-ace]'),function(e){return +e.dataset.ace})")
            check(bool(aces) and pg.query_selector("#pmap.apk") is not None, tag + " : « ACE n » cliquables %s" % aces)
            if aces:
                n = aces[-1]
                pg.click('#pmap .an[data-ace="%d"]' % n); pg.wait_for_timeout(150)
                check(vis(pg, "#apop") and pg.inner_text("#apop .hph b") == "Séchage de l’ACE %d" % (n + 1), tag + " : clic sur ACE %d → séchage" % (n + 1))
                pg.select_option("#adt", "50"); pg.select_option("#add", "1440"); pg.wait_for_timeout(150)
                check("Le PC doit rester allumé" in pg.inner_text("#apop"), tag + " : plus de 10 h → « Le PC doit rester allumé » dit")
                if light and nm == "multi":
                    pg.screenshot(path="/home/claude/prive/test/shots/v0612_sechage_fr.png", full_page=True)
                pg.click("#ads"); pg.wait_for_timeout(150)
                dr = [m for m in pg.evaluate("window.__p") if m.get("a") == "dry"]
                check(dr and dr[-1] == {"a": "dry", "ace": n, "temp": 50, "duration": 1440} and "demandé au panneau" in pg.inner_text("#apop"),
                      tag + " : « Lancer le séchage » → %s" % (dr[-1] if dr else None))
                pg.click("#apx"); pg.wait_for_timeout(100)
                pg.click('#pmap .an[data-ace="%d"]' % n); pg.wait_for_timeout(120)
                pg.click('#pmap .an[data-ace="%d"]' % n); pg.wait_for_timeout(120)
                check(not vis(pg, "#apop"), tag + " : reclic sur ACE → refermé")
            if light:
                has_place = pg.query_selector("#place") is not None
                check(has_place or vis(pg, ".lnone"), tag + " : pas à pas proposé, ou « rien à poser à la main » dit")
            check(not errs, tag + " : sans erreur JS %s" % errs[:2])
            pg.close()

    # mode light : « Placer pas à pas » en haut de la colonne Bobines quand le plan le demande
    found = "function uniCols(" in mb.U1_PAGE          # 0.69.0 : plus de mode light (le pas à pas : ideal_test, gestes_test)
    for nm, d0 in (() if found else (("multi", d_cas2), ("tete", d_head))):
        d = copy.deepcopy(d0); d["view"] = "pro"; d["ui_light"] = True
        pg = br.new_page(viewport={"width": 1220, "height": 1500}); pg.goto(url(d, "tc_p_" + nm, "fr")); pg.wait_for_selector(".pr[data-plan]", timeout=8000)
        for k in pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('.pr[data-plan]:not(.off)'),function(e){return e.dataset.plan})"):
            pg.locator('.pr[data-plan="%s"]' % k).dispatch_event("click"); pg.wait_for_timeout(200)
            if pg.query_selector("#place"):
                found = True
                top = pg.evaluate("()=>{var a=document.getElementById('lplace'),m=document.getElementById('pmap');return a&&m?a.getBoundingClientRect().top<m.getBoundingClientRect().top:false}")
                check(top and vis(pg, "#lplace"), "%s/%s : « Placer pas à pas » au-dessus de la carte" % (nm, k))
                pg.click("#lplace"); pg.wait_for_timeout(250)
                check(pg.query_selector(".plh") is not None, "%s/%s : il ouvre le placement pas à pas" % (nm, k))
                pg.screenshot(path="/home/claude/prive/test/shots/v0611_pas_a_pas_%s_fr.png" % nm, full_page=True)
                break
        if not found and pg.query_selector("#idgo"):      # U1 à deux portées : le pas à pas passe par « Disposition idéale »
            check("La disposition proposée par la U1, plus bas" in pg.inner_text(".lnone"), nm + " : « rien à poser » renvoie à la disposition idéale")
            pg.click("#idgo"); pg.wait_for_timeout(300)
            if pg.query_selector("#lplace"):
                found = True
                check(vis(pg, "#lplace") and vis(pg, ".scope"), nm + " : disposition idéale → « Placer pas à pas » en haut, choix de la portée visible pour revenir")
                pg.click("#lplace"); pg.wait_for_timeout(250)
                check(pg.query_selector(".plh") is not None, nm + " : il ouvre le placement pas à pas")
        pg.close()
        if found:
            break
    check(found, "un plan qui demande de poser des bobines a été trouvé")
    br.close()
# côté Python : décharger, sécher, arrêter (par le panneau)
runs, pm = [], []
mb._PANEL._run = lambda name, args, allow_busy=False: runs.append((name, args))
_om = mb._PANEL.on_message
mb._PANEL.on_message = lambda m: pm.append(m)
W.job = {"path": "/tmp/g.gcode", "name": "g.gcode", "host": "127.0.0.1:1", "id": 1}
W.on_message({"a": "unload", "head": 2})
W.on_message({"a": "unload", "head": "x"}); W.on_message({"a": "unload", "head": 9})
check(runs == [("ACE_UNLOAD_HEAD", {"HEAD": 2})], "Python : « Décharger T3 » → ACE_UNLOAD_HEAD par la file du panneau (%s)" % runs)
W.on_message({"a": "dry", "ace": 1, "temp": 50, "duration": 1440}); W.on_message({"a": "stopdry", "ace": 1})
check([m.get("command") for m in pm] == ["dry", "stopdry"] and pm[0]["ace"] == 1 and pm[0]["temp"] == 50 and pm[0]["duration"] == 1440,
      "Python : séchage et arrêt passés au panneau (%s)" % pm)
mb._PANEL.on_message = _om
print("ÉCHECS :", fails)
sys.exit(1 if fails else 0)
