"""0.55.0 : à l'étape « Placer » du mode guidé, la carte joue les gestes l'un après l'autre avant de commencer.
1. Mode multi, en français (horloge de la page tenue par le test) :
   - en arrivant à l'étape, geste 1 : flèche de déplacement qui se trace (pointe ajoutée à la fin du tracé), la bobine
     glisse de sa voie à la voie d'arrivée et s'y pose, sa voie de départ s'efface ; geste surligné dans la liste,
     « Geste 1 / 3 », « Pause » ;
   - geste 2 : la bobine du geste 1 est à sa place (✓), flèche verte, la nouvelle bobine descend dans sa voie ;
   - geste 3 : flèches verte et orange, le Vert sort le long de la flèche orange, le Blanc descend après ;
   - « Après les gestes » : les bobines du plan, plus de flèche ni de geste surligné, « Revoir les gestes » ;
   - « Revoir les gestes » rejoue depuis le geste 1 ; « Pause » arrête, « Reprendre » repart du même geste ;
   - les données qui reviennent de la U1 (même plan) ne relancent pas l'animation ; une autre étape l'arrête ; revenir
     à « Placer » la rejoue ; un geste fait (placement pas à pas) : elle ne joue plus que les gestes restants ;
   - placement pas à pas : même carte qu'avant (fonction placeSpec), flèche du geste 1 ; toujours « Décharger T… »
     quand une tête est chargée depuis la voie à vider (bobine à déplacer ou à sortir), rien pour une voie vide.
2. Mouvements réduits : rien ne bouge seul (« Voir les gestes »), pas de tracé ni de bobine qui glisse, un geste à la
   fois au bouton.
3. Anglais, allemand, chinois : textes de l'animation traduits.
4. Mode tête (vrai code multiACE, 2 ACE + 2 chargeurs latéraux) : l'étape « Placer » du guide joue ses gestes
   (chargeur latéral compris), sans erreur JavaScript."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import importlib.util, json, math, os, sys, tempfile, types

S = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S)))
FILE = "/home/claude/prive/multiace_bridge_any.py"
sp = importlib.util.spec_from_file_location("mb", FILE); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1

src = open(FILE, encoding="utf-8").read()
check("function placeSpec(LAY,cur,done)" in src and "drawAny(document.getElementById(\"pmap\"),placeSpec(LAY,cur,S.done))" in src
      and "function gAnim(LAY)" in src and "gAnim(LAY);hdSync()" in src, "carte du placement en fonction, animation du guide branchée")

from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
real = ["Haut débit", "Haut débit", "Standard", "Haut débit"]
def sl(a, s, c, mat="PLA"): return {"ace": a, "slot": s, "color": c, "material": mat}
# geste 1 : Bleu foncé ACE 1 v1 -> ACE 2 v1 ; geste 2 : Jaune neuf -> ACE 1 v3 (vide) ; geste 3 : Blanc neuf -> ACE 1 v2 (Vert à sortir)
def rep():
    return {"plans": {"slicer": {"feasible": True, "swaps": 6, "mapping": [
                {"t": 0, "slot": sl(0, 0, "#123456", "PETG"), "tier": "exact_hex"}, {"t": 1, "slot": sl(0, 3, "#e02020"), "tier": "exact_hex"},
                {"t": 2, "slot": None, "tier": "none"}, {"t": 3, "slot": None, "tier": "none"}]},
              "optimize": {"feasible": True, "swaps": 1, "mapping": [
                {"t": 0, "slot": sl(1, 0, "#123456", "PETG"), "tier": "planned"}, {"t": 1, "slot": sl(0, 3, "#e02020"), "tier": "planned"},
                {"t": 2, "slot": sl(0, 2, "#ffcc00"), "tier": "planned"}, {"t": 3, "slot": sl(0, 1, "#f5f5f5"), "tier": "planned"}]}},
            "slicer_colors": [{"t": 0, "hex": "#123456"}, {"t": 1, "hex": "#e02020"}, {"t": 2, "hex": "#ffcc00", "material": "PLA"},
                              {"t": 3, "hex": "#f5f5f5", "material": "PLA"}],
            "live_slots": [sl(0, 0, "#123456", "PETG"), sl(0, 1, "#2e7d32"), sl(0, 3, "#e02020")], "num_aces": 2}
def data(view="guide"):
    return {"name": "x.gcode", "report": rep(), "labels": mb.PLAN_LABELS, "prefs": {}, "info": {"sliced": [], "grams": [], "order": []},
            "load": {"slots": {}, "real": real, "dia": "0.4"}, "can_force": True, "can_queue": True, "undo": 0, "view": view}
def page(nm, d, en=True):
    h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(d).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(mb.i18n_page(h) if en else h)
    return "file:///home/claude/testdata/%s.html" % nm
STATE = """()=>{var el=document.getElementById('gamap');if(!el)return null;var sp=function(x){var e=x.closest('[data-sp]');return e?e.getAttribute('data-sp'):null};
  return {cap:document.getElementById('gacap').textContent,btn:document.getElementById('gaplay').textContent,
    play:[].map.call(document.querySelectorAll('.gst li.play'),function(li){return +li.getAttribute('data-gi')}),
    ar:[].map.call(el.querySelectorAll('svg.arrows path.ar'),function(p){return p.getAttribute('class').split(' ')[1]}),
    mk:[].map.call(el.querySelectorAll('svg.arrows path.ar'),function(p){return !!p.getAttribute('marker-end')}),
    draw:el.querySelectorAll('svg.arrows path.gadraw').length,
    gh:[].map.call(el.querySelectorAll('.gagh'),function(g){return g.getAttribute('class').split(' ')[1]}),
    fade:[].map.call(el.querySelectorAll('.gafade'),sp),
    ok:[].map.call(el.querySelectorAll('.badge.done'),sp),
    here:[].map.call(el.querySelectorAll('.tg.here'),function(t){return t.closest('.slot').querySelector('[data-sp]').getAttribute('data-sp')}),
    sp:[].map.call(el.querySelectorAll('[data-sp]'),function(e){return e.getAttribute('data-sp')+':'+(e.querySelector('svg circle[fill^="#"]')?'x':'-')})}}"""
GHOST = """([k,t])=>{var el=document.getElementById('gamap'),sv=el.querySelector('svg.arrows');if(!sv)return null;sv.pauseAnimations();sv.setCurrentTime(t);
  var g=el.querySelector('.gagh.'+k);if(!g)return null;var m=g.getCTM(),R=sv.getCTM();return {x:m.e-R.e,y:m.f-R.f}}"""
def box(pg, key):
    return pg.evaluate("""k=>{var R=document.getElementById('gamap').getBoundingClientRect(),e=document.querySelector('#gamap [data-sp="'+k+'"]');
      if(!e)return null;var r=e.getBoundingClientRect();return {cx:r.left-R.left+r.width/2,cy:r.top-R.top+r.height/2,t:r.top-R.top}}""", key)
def near(p, q, d=3):
    return p is not None and q is not None and math.hypot(p["x"] - q["cx"], p["y"] - q["cy"]) < d
def open_guide(br, nm, d, reduced=False, en=True):
    kw = {"viewport": {"width": 1220, "height": 900}}
    if reduced:
        kw["reduced_motion"] = "reduce"
    pg = br.new_page(**kw); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.clock.install()
    pg.goto(page(nm, d, en)); pg.wait_for_timeout(200)
    pg.clock.pause_at(pg.evaluate("Date.now()") + 50)
    return pg, errs
def tick(pg, ms=2400):
    pg.clock.run_for(ms); pg.wait_for_timeout(30)

with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    # ------------------------------------------------------------ 1. mode multi, français
    pg, errs = open_guide(br, "gestes_fr", data(), en=False)
    snd = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
    pg.click('[data-gplan="optimize"]'); tick(pg, 50); pg.click('[data-gstep="place"]'); tick(pg, 50)
    s = pg.evaluate(STATE)
    check(s is not None and pg.locator(".gplay .gpl ul.gst").count() == 1 and pg.locator(".gplay .gam #gamap").count() == 1,
          "étape Placer : la liste des gestes et, à côté, la carte qui les joue")
    check(s and s["cap"] == "Geste 1 / 3" and s["btn"] == "Pause" and s["play"] == [0], "geste 1 joué, surligné dans la liste : %s" % s)
    check(s and s["ar"] == ["mv"] and s["draw"] == 2 and s["mk"] == [False] and s["gh"] == ["mv"] and s["fade"] == ["0_0"] and s["here"] == ["1_0"],
          "geste 1 : la flèche se trace (sans sa pointe), la bobine glisse, sa voie s'efface, « pose-la ici » : %s" % s)
    a, b = box(pg, "0_0"), box(pg, "1_0")
    g0, g1, g2 = pg.evaluate(GHOST, ["mv", 0.16]), pg.evaluate(GHOST, ["mv", 0.75]), pg.evaluate(GHOST, ["mv", 1.4])
    check(near(g0, a, 6) and not near(g1, a, 15) and not near(g1, b, 15) and near(g2, b),
          "la bobine part de sa voie, passe entre les deux et se pose dans la voie d'arrivée : %s %s %s / %s %s" % (g0, g1, g2, a, b))
    pg.wait_for_timeout(150); tick(pg, 600)
    check(pg.evaluate(STATE)["mk"] == [True], "pointe de la flèche ajoutée à la fin du tracé")
    pg.screenshot(path="/home/claude/prive/test/shots/v0550_gestes_1_fr.png")
    tick(pg, 1800)
    s = pg.evaluate(STATE)
    check(s["cap"] == "Geste 2 / 3" and s["play"] == [1] and s["ar"] == ["in"] and s["gh"] == ["in"] and "1_0" in s["ok"] and s["here"] == ["0_2"]
          and "0_0:-" in s["sp"], "geste 2 : bobine 1 posée (✓, sa voie vide), flèche verte, la nouvelle bobine descend : %s" % s)
    t = box(pg, "0_2"); g = pg.evaluate(GHOST, ["in", 1.2])
    check(near(g, t), "la nouvelle bobine finit au milieu de sa voie : %s / %s" % (g, t))
    tick(pg)
    s = pg.evaluate(STATE)
    check(s["cap"] == "Geste 3 / 3" and s["play"] == [2] and sorted(s["ar"]) == ["in", "out"] and sorted(s["gh"]) == ["in", "out"] and s["fade"] == ["0_1"],
          "geste 3 : flèches verte et orange, le Vert sort, le Blanc descend : %s" % s)
    go, gi = pg.evaluate(GHOST, ["out", 0.5]), pg.evaluate(GHOST, ["in", 1.4])
    t = box(pg, "0_1")
    st = pg.evaluate("""()=>['out','in'].map(function(k){var g=document.querySelector('#gamap .gagh.'+k);return g?+g.getAttribute('data-at'):null})""")
    check(go is not None and go["x"] > t["cx"] + 5 and go["y"] > t["cy"] + 5 and near(gi, t) and None not in st and st[1] - st[0] > 0.4,
          "le Vert part d'abord (en bas à droite), puis le Blanc descend dans la voie : %s %s %s / %s" % (go, gi, st, t))
    pg.screenshot(path="/home/claude/prive/test/shots/v0550_gestes_3_fr.png")
    tick(pg)
    s = pg.evaluate(STATE)
    check(s["cap"] == "Après les gestes" and s["btn"] == "Revoir les gestes" and s["play"] == [] and s["ar"] == [] and s["gh"] == []
          and sorted(s["ok"]) == ["0_1", "0_2", "1_0"] and "0_0:-" in s["sp"], "« Après les gestes » : les bobines du plan, « Revoir les gestes » : %s" % s)
    pg.screenshot(path="/home/claude/prive/test/shots/v0550_gestes_fin_fr.png")
    tick(pg, 6000)
    check(pg.evaluate(STATE)["cap"] == "Après les gestes", "une seule fois : elle s'arrête sur les bobines du plan")
    pg.click("#gaplay"); tick(pg, 30)
    s = pg.evaluate(STATE)
    check(s["cap"] == "Geste 1 / 3" and s["btn"] == "Pause" and s["gh"] == ["mv"], "« Revoir les gestes » : rejoue depuis le geste 1")
    tick(pg)
    pg.click("#gaplay"); tick(pg, 30)
    s = pg.evaluate(STATE)
    check(s["cap"] == "Geste 2 / 3" and s["btn"] == "Reprendre", "« Pause » : arrêtée au geste 2, bouton « Reprendre »")
    tick(pg, 7000)
    check(pg.evaluate(STATE)["cap"] == "Geste 2 / 3", "en pause, rien ne bouge")
    snd({"type": "data", "data": data()}); tick(pg, 30)
    s = pg.evaluate(STATE)
    check(s["cap"] == "Geste 2 / 3" and s["btn"] == "Reprendre" and s["play"] == [1], "données de la U1 (même plan) : l'animation reste où elle est : %s" % s)
    pg.click("#gaplay"); tick(pg, 30)
    check(pg.evaluate(STATE)["btn"] == "Pause", "« Reprendre » : elle repart")
    tick(pg)
    check(pg.evaluate(STATE)["cap"] == "Geste 3 / 3", "… au geste suivant")
    pg.click('[data-gstep="opts"]'); tick(pg, 30)
    check(pg.locator("#gamap").count() == 0, "autre étape : plus d'animation")
    tick(pg, 9000)
    pg.click('[data-gstep="place"]'); tick(pg, 30)
    s = pg.evaluate(STATE)
    check(s["cap"] == "Geste 1 / 3" and s["btn"] == "Pause" and s["gh"] == ["mv"], "de retour à « Placer » : elle se rejoue depuis le geste 1")
    # placement pas à pas : même carte qu'avant
    pg.click("#place"); tick(pg, 50)
    A = pg.evaluate("[].map.call(document.querySelectorAll('#pmap svg.arrows path.ar'),function(p){return p.getAttribute('class')})")
    check(A == ["ar mv"] and pg.locator("#pmap .gagh").count() == 0 and "pose-la ici" in pg.inner_text('#pmap .slot:has([data-sp="1_0"])'),
          "placement pas à pas : la carte du geste 1, comme avant, sans animation : %s" % A)
    pg.locator(".cur [data-mv]").click(); m = pg.evaluate("window.__p")[-1]
    snd({"type": "done", "ok": True, "text": "Bobine notée", "step": m["step"], "undo": 1}); tick(pg, 50)
    check(pg.evaluate("[].map.call(document.querySelectorAll('#pmap svg.arrows path.ar'),function(p){return p.getAttribute('class')})") == ["ar in"],
          "geste 1 fait : la carte du pas à pas passe au geste 2")
    pg.click("#back"); tick(pg, 50)
    if pg.locator('[data-gstep="place"]').count():
        pg.click('[data-gstep="place"]'); tick(pg, 50)
    s = pg.evaluate(STATE)
    check(s and s["cap"] == "Geste 1 / 2" and s["play"] == [1] and "1_0" in s["ok"] and s["gh"] == ["in"],
          "un geste fait : l'animation ne joue plus que les 2 gestes restants : %s" % s)
    check(not errs, "mode multi : aucune erreur JS : %s" % errs)
    pg.close()

    # ------------------------------------------------------------ 1 b. déchargement dans le pas à pas (question de Tommy)
    # T1 chargée depuis ACE 1 v1 (le Bleu foncé à déplacer, geste 1), T2 depuis ACE 1 v2 (le Vert à sortir, geste 3)
    dl = data(); dl["load"]["heads"] = [{"idx": 0, "ace": 0, "slot": 0, "loaded": True, "manual": False},
                                        {"idx": 1, "ace": 0, "slot": 1, "loaded": True, "manual": False},
                                        {"idx": 2, "ace": None, "slot": None, "loaded": False, "manual": False},
                                        {"idx": 3, "ace": 0, "slot": 3, "loaded": True, "manual": False}]
    pg, errs = open_guide(br, "gestes_dech", dl, en=False)
    snd = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
    pg.click('[data-gplan="optimize"]'); tick(pg, 50); pg.click('[data-gstep="place"]'); tick(pg, 50); pg.click("#place"); tick(pg, 50)
    cur = pg.inner_text(".cur")
    check(pg.locator('.cur [data-unl="0"]').count() == 1 and "Décharger T1" in cur and "T1 est chargée depuis cette voie" in cur
          and pg.locator('.cur button.go[data-unl="0"]').count() == 1 and pg.locator(".cur button.sm[data-mv]").count() == 1,
          "geste 1 (bobine à déplacer, T1 chargée depuis sa voie) : « Décharger T1 » d'abord, « C'est fait » en second")
    pg.click('.cur [data-unl="0"]'); tick(pg, 50)
    check(pg.evaluate("window.__p")[-1].get("a") == "unload" and "Déchargement de T1 demandé" in pg.inner_text(".cur")
          and pg.locator(".cur button.go[data-mv]").count() == 1, "« Décharger T1 » : demandé au panneau, « C'est fait » redevient le bouton principal")
    for i in range(2):
        pg.locator(".cur [data-mv],.cur [data-nw]").click(); m = pg.evaluate("window.__p")[-1]
        snd({"type": "done", "ok": True, "text": "Bobine notée", "step": m["step"], "undo": i + 1}); tick(pg, 50)
        if i == 0:
            check(pg.locator(".cur [data-unl]").count() == 0, "geste 2 (nouvelle bobine, voie vide) : rien à décharger, pas de bouton")
    cur = pg.inner_text(".cur")
    check(pg.locator('.cur [data-unl="1"]').count() == 1 and "Décharger T2" in cur and "Sors d’abord le Vert" in cur,
          "geste 3 (le Vert à sortir, T2 chargée depuis sa voie) : « Décharger T2 »")
    check(not errs, "déchargement : aucune erreur JS : %s" % errs)
    pg.close()

    # ------------------------------------------------------------ 2. mouvements réduits
    pg, errs = open_guide(br, "gestes_rm", data(), reduced=True, en=False)
    pg.click('[data-gplan="optimize"]'); tick(pg, 50); pg.click('[data-gstep="place"]'); tick(pg, 50)
    s = pg.evaluate(STATE)
    check(s["cap"] == "Geste 1 / 3" and s["btn"] == "Voir les gestes" and s["ar"] == ["mv"] and s["gh"] == [] and s["draw"] == 0 and s["fade"] == [],
          "mouvements réduits : geste 1 montré tel quel, sans tracé ni bobine qui glisse, « Voir les gestes » : %s" % s)
    tick(pg, 9000)
    check(pg.evaluate(STATE)["cap"] == "Geste 1 / 3", "mouvements réduits : rien ne bouge seul")
    pg.click("#gaplay"); tick(pg, 30)
    check(pg.evaluate(STATE)["btn"] == "Pause", "« Voir les gestes » : les gestes défilent")
    tick(pg)
    s = pg.evaluate(STATE)
    check(s["cap"] == "Geste 2 / 3" and s["gh"] == [] and s["draw"] == 0, "… un par un, sans mouvement : %s" % s)
    check(not errs, "mouvements réduits : aucune erreur JS : %s" % errs)
    pg.close()

    # ------------------------------------------------------------ 3. langues
    for lang, cap1, b1, cap_end, b_end, b_rm in (("en", "Move 1 / 3", "Pause", "After the moves", "Replay the moves", "Show the moves"),
                                                 ("de", "Handgriff 1 / 3", "Pause", "Nach den Handgriffen", "Handgriffe noch einmal zeigen", "Handgriffe zeigen"),
                                                 ("zh", "步骤 1 / 3", "暂停", "完成这些步骤后", "重新查看步骤", "查看步骤")):
        mb._LANG["v"] = lang
        pg, errs = open_guide(br, "gestes_" + lang, data())
        pg.click('[data-gplan="optimize"]'); tick(pg, 50); pg.click('[data-gstep="place"]'); tick(pg, 50)
        s1 = pg.evaluate(STATE); tick(pg); pg.click("#gaplay"); tick(pg, 30)
        s2 = pg.evaluate(STATE); pg.click("#gaplay"); tick(pg, 30); tick(pg); tick(pg)
        s3 = pg.evaluate(STATE)
        check(s1["cap"] == cap1 and s1["btn"] == b1 and s2["btn"] in ("Resume", "Fortsetzen", "继续") and s3["cap"] == cap_end and s3["btn"] == b_end,
              "%s : « %s », « %s », « %s », « %s », « %s »" % (lang, s1["cap"], s1["btn"], s2["btn"], s3["cap"], s3["btn"]))
        if lang == "en":
            pg.click("#gaplay"); tick(pg, 2400); tick(pg, 150); pg.wait_for_timeout(700)
            pg.screenshot(path="/home/claude/prive/test/shots/v0550_gestes_2_en.png")
        pg.close()
        pg, e2 = open_guide(br, "gestes_rm_" + lang, data(), reduced=True)
        pg.click('[data-gplan="optimize"]'); tick(pg, 50); pg.click('[data-gstep="place"]'); tick(pg, 50)
        check(pg.evaluate(STATE)["btn"] == b_rm, "%s : « %s » (mouvements réduits)" % (lang, b_rm))
        check(not errs and not e2, "%s : aucune erreur JS : %s %s" % (lang, errs, e2))
        pg.close()
    mb._LANG["v"] = "fr"
    br.close()

# ------------------------------------------------------------ 4. mode tête (vrai code multiACE)
HS = {"__name__": "gestes_tete"}
exec(open("/home/claude/prive/test/head_scenario.py").read(), HS)
dh = HS["run"](HS["LIVE_H2"], HS["head_ctx"](), HS["LOAD_H2"])
dh["view"] = "guide"
check(bool((dh.get("report") or {}).get("head_mode")), "mode tête : rapport de la U1")
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg, errs = open_guide(br, "gestes_tete", dh, en=False)
    if pg.locator('[data-scope="all"]').count():
        pg.click('[data-scope="all"]'); tick(pg, 50)
    pg.click('[data-gplan="optimize"]'); tick(pg, 50)
    check(pg.locator('[data-gstep="place"]').count() == 1, "mode tête, plan optimisé : étape « Placer » dans le guide")
    pg.click('[data-gstep="place"]'); tick(pg, 50)
    seen, kinds, n = [], set(), 0
    s = pg.evaluate(STATE)
    n = int(s["cap"].split("/")[-1]) if s and "/" in s["cap"] else 0
    for i in range(n):
        s = pg.evaluate(STATE); seen.append(s["cap"]); kinds.update(s["ar"])
        if i == 0:
            pg.screenshot(path="/home/claude/prive/test/shots/v0550_gestes_tete_fr.png")
        if not s["ar"] or s["play"] != [s["play"][0]] if s["play"] else True:
            check(False, "mode tête, geste %d : flèche et geste surligné : %s" % (i + 1, s))
        tick(pg)
    s = pg.evaluate(STATE)
    check(n >= 3 and seen == ["Geste %d / %d" % (i + 1, n) for i in range(n)] and s["cap"] == "Après les gestes" and "mv" in kinds and "out" in kinds
          and "in" in kinds, "mode tête : %d gestes joués (déplacement, chargeur latéral, bobine qui sort), puis les bobines du plan : %s %s" % (n, seen, sorted(kinds)))
    check(pg.locator('#gamap [data-sp^="f_"]').count() >= 1, "mode tête : la carte a les chargeurs latéraux")
    check(not errs, "mode tête : aucune erreur JS : %s" % errs)
    br.close()
print("TOUT OK" if not fails else "%d ÉCHEC(S)" % fails)
