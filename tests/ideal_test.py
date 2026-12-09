"""0.61.3 : « Disposition idéale » sous la carte (ideal.py), vrai code multiACE (fausse U1), mode multi et mode tête,
mode complet et mode light :
- le plan affiché n'est pas l'Optimisé (toutes les voies) → « Disposition idéale » : petite carte avec les gestes
  numérotés et « Choisir cette disposition », ou « déjà dans la disposition idéale » ;
- la calculer ne change ni le plan choisi ni la portée (rien envoyé) ;
- « Choisir cette disposition » → plan Optimisé, portée « Toutes les voies » envoyée si la U1 en a deux, la carte du
  haut montre la disposition (« Placer pas à pas ») et la section disparaît ;
- pas de section avec le plan Optimisé déjà affiché, en mode guidé, avec des bobines imposées ; anglais."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, json, os, re, sys
exec(open("/home/claude/prive/test/conseil_scenario.py").read())      # mb, d_cas2 (mode multi)
HS = {"__name__": "id"}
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
def url(dd, nm, lang="fr"):
    mb._LANG["v"] = lang
    h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(h if lang == "fr" else mb.i18n_page(h))
    mb._LANG["v"] = "fr"
    return "file:///home/claude/testdata/%s.html" % nm
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0}", s)
on = lambda pg: pg.evaluate("()=>(document.querySelector('.pr.on')||{dataset:{}}).dataset.plan")
seen_map = False
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for nm, d0 in (("multi", d_cas2), ("tete", d_head)):
        two = bool((d0.get("report") or {}).get("head_mode") and (d0.get("report") or {}).get("plans_reorder"))
        opt_ok = bool((((d0.get("report") or {}).get("plans") or {}).get("optimize") or {}).get("feasible"))
        print("   %s : deux portées=%s, Optimisé faisable=%s" % (nm, two, opt_ok))
        for light in ((False,) if "function uniCols(" in mb.U1_PAGE else (False, True)):   # 0.69.0 : plus de mode light
            for lang in (("fr", "en") if light else ("fr",)):
                tag = "%s/%s/%s" % (nm, "light" if light else "complet", lang)
                d = copy.deepcopy(d0); d["view"] = "pro"; d["ui_light"] = light
                pg = br.new_page(viewport={"width": 1220, "height": 1600}); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.goto(url(d, "id_%s_%d_%s" % (nm, light, lang), lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(200)
                if two:     # portée « Bobines chargées » d'abord (comme sur la capture de Tommy)
                    if pg.query_selector('[data-scope="reorder"]'):
                        pg.locator('[data-scope="reorder"]').dispatch_event("click"); pg.wait_for_timeout(200)
                plans = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('.pr[data-plan]:not(.off)'),function(e){return e.dataset.plan})")
                other = [k for k in plans if k != "optimize"]
                if on(pg) == "optimize" and other and not two:
                    pg.locator('.pr[data-plan="%s"]' % other[0]).dispatch_event("click"); pg.wait_for_timeout(200)
                k0 = on(pg); n0 = len(pg.evaluate("window.__p"))
                U2 = pg.query_selector(".body.u2") is not None          # 0.69.0 : « Maintenant | Proposée par la U1 »
                if U2 and pg.query_selector(".useg:not([hidden])"):
                    pg.click('[data-uv="u1"]'); pg.wait_for_timeout(150)
                box = pg.evaluate("()=>{var b=document.getElementById('pideal');return b?b.innerText:null}")
                check(box is not None, tag + " : emplacement sous la carte")
                title = ("Disposition proposée par la U1" if lang == "fr" else "Layout proposed by the U1")
                check(box and (title in box or (U2 and (("Proposée par la U1" if lang == "fr" else "Proposed by the U1") in pg.inner_text(".useg")))), tag + " : « %s » affichée (plan %s)" % (title, k0))
                check(on(pg) == k0 and not [m for m in pg.evaluate("window.__p")[n0:] if m.get("a") == "scope"], tag + " : la calculer ne change ni le plan ni la portée")
                if U2 and pg.query_selector("#pidmap"):
                    bpos = vis(pg, "#pidmap") and not vis(pg, "#pmap")
                    check(bpos, tag + " : à la place de la carte des bobines (« Proposée par la U1 »)")
                elif not U2:
                    bpos = pg.evaluate("()=>{var a=document.getElementById('pideal'),m=document.getElementById('pmap');return a&&m?a.getBoundingClientRect().top>m.getBoundingClientRect().bottom:false}")
                    check(bpos, tag + " : sous la carte des bobines")
                has_map = pg.query_selector("#pidmap .spw") is not None
                if has_map:
                    seen_map = True
                    nums = pg.evaluate("()=>document.querySelectorAll('#pidmap .badge').length")
                    check(nums > 0 and vis(pg, "#idgo"), tag + " : petite carte avec %d geste(s) numéroté(s), « Choisir cette disposition »" % nums)
                    if light and lang == "fr":
                        pg.screenshot(path="/home/claude/prive/test/shots/v0613_ideal_%s_fr.png" % nm, full_page=True)
                    if lang == "en":
                        t = pg.inner_text("#pideal")
                        check("Choose this layout" in t and "Disposition" not in t, tag + " : en anglais")
                    pg.click("#idgo"); pg.wait_for_timeout(300)
                    sc = [m for m in pg.evaluate("window.__p") if m.get("a") == "scope"]
                    check(on(pg) == "optimize" and (not two or (sc and sc[-1]["v"] == "all")), tag + " : « Choisir cette disposition » → Optimisé%s" % (", toutes les voies" if two else ""))
                    check(pg.query_selector("#place") is not None and not pg.evaluate("()=>(document.getElementById('pideal')||{}).innerText||''"),
                          tag + " : la carte du haut montre la disposition (« Placer pas à pas »), section retirée")
                    if light:
                        check(vis(pg, "#lplace"), tag + " : mode light : « Placer pas à pas » en haut")
                elif box:
                    check(("déjà dans la disposition" in box) or ("ne trouve pas" in box) or lang == "en", tag + " : pas de carte : dit pourquoi (%s)" % box[:80])
                check(not errs, tag + " : sans erreur JS %s" % errs[:2])
                pg.close()
        # 0.62.3 : mode tête, bobine imposée par un clic sur une tête : la disposition idéale reste proposée
        if ((d0.get("report") or {}).get("_h") or {}).get("can_force") and (d0.get("report") or {}).get("head_mode"):
            d = copy.deepcopy(d0); d["view"] = "pro"; d["ui_light"] = True
            pg = br.new_page(viewport={"width": 1220, "height": 1600}); pg.goto(url(d, "id_f_" + nm)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(200)
            had = pg.query_selector("#idgo") is not None
            pg.click("#pmap .head[data-h] .hf:not(.vide)"); pg.wait_for_timeout(200)
            if pg.query_selector("#gdlist"):      # 0.67.11 : le clic choisit le filament ; « Liste des bobines » ouvre la fiche
                pg.click("#gdlist"); pg.wait_for_timeout(200)
            o = pg.query_selector('#hpop .hpl div[data-v]:not([data-v=""]):not(.sel)')
            if o and had:
                o.click(); pg.wait_for_timeout(300)
                check(vis(pg, "#unforce") and pg.query_selector("#idgo") is not None, nm + " : bobine imposée : disposition idéale toujours proposée")
                pg.click("#idgo"); pg.wait_for_timeout(300)
                check(on(pg) == "optimize" and pg.query_selector("#unforce") is None, nm + " : la choisir retire les bobines imposées, plan Optimisé")
            pg.close()
        # mode guidé : rien
        d = copy.deepcopy(d0); d["view"] = "guide"
        pg = br.new_page(viewport={"width": 1220, "height": 1200}); pg.goto(url(d, "id_g_" + nm)); pg.wait_for_timeout(500)
        check(not pg.evaluate("()=>(document.getElementById('pideal')||{}).innerText||''"), nm + " : mode guidé, pas de disposition idéale")
        pg.close()
    check(seen_map, "au moins un scénario montre la petite carte de la disposition idéale")
    br.close()
print("ÉCHECS :", fails)
sys.exit(1 if fails else 0)
