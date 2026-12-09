"""0.54.1 : une flèche sur la carte pour chaque geste en cours du placement pas à pas, et la liste des gestes
dans l'étape « Placer » du mode guidé.
1. Mode multi (données de la fenêtre) : bobine déplacée (flèche de voie à voie, comme avant) ; nouvelle bobine dans une
   voie vide (flèche verte qui descend dans « pose-la ici ») ; nouvelle bobine dans une voie occupée (flèche verte qui
   entre, flèche orange qui sort, plus de numéro sur cette voie) ; numéros des gestes suivants gardés ;
2. Mode tête (vrai code multiACE, 2 ACE + 2 chargeurs latéraux) : déplacement + bobine à sortir (flèche orange par le
   bas, voie plus haute, traits des têtes toujours au milieu de la bobine) ; bobine prise sur un chargeur latéral (flèche
   depuis le chargeur) ; chargeur latéral à charger (flèche qui entre, flèche orange pour la bobine qu'il avait) ;
3. Mode guidé : étape « Placer » avec les gestes dans l'ordre et la flèche « → », gestes faits cochés ; anglais,
   allemand, chinois ; aucune erreur JavaScript."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import importlib.util, json, os, re, sys, tempfile, types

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
check("function curArrows(" in src and 'arrows:curArrows(cur>=0?steps[cur]:null)' in src and "function gList(" in src,
      "flèches de chaque geste et liste du guide dans la page")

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
def data(view="pro"):
    return {"name": "x.gcode", "report": rep(), "labels": mb.PLAN_LABELS, "prefs": {}, "info": {"sliced": [], "grams": [], "order": []},
            "load": {"slots": {}, "real": real, "dia": "0.4"}, "can_force": True, "can_queue": True, "undo": 0, "view": view}
def page(nm, d, en=True):
    h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(d).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(mb.i18n_page(h) if en else h)
    return "file:///home/claude/testdata/%s.html" % nm
NUM = re.compile(r"-?\d+(?:\.\d+)?(?:e-?\d+)?")
def arrows(pg):
    """flèches de la carte : {genre: [liste de nombres du tracé]}"""
    o = {}
    for k, d in pg.eval_on_selector_all("#pmap svg.arrows path.ar", "a=>a.map(p=>[p.getAttribute('class'),p.getAttribute('d')])"):
        o.setdefault(k.split()[1], []).append([float(x) for x in NUM.findall(d)])
    return o
def spool(pg, key):
    """centre, haut et bas de la bobine (repère de la carte)"""
    return pg.evaluate("""k=>{var R=document.getElementById('pmap').getBoundingClientRect(),e=document.querySelector('#pmap [data-sp="'+k+'"]');
      if(!e)return null;var r=e.getBoundingClientRect();return {cx:r.left-R.left+r.width/2,cy:r.top-R.top+r.height/2,t:r.top-R.top,b:r.bottom-R.top,l:r.left-R.left,r:r.right-R.left}}""", key)
def done(pg, snd, i):
    pg.locator(".cur [data-mv],.cur [data-nw]").click(); m = pg.evaluate("window.__p")[-1]
    snd({"type": "done", "ok": True, "text": "Bobine notée", "step": m["step"], "undo": i + 1}); pg.wait_for_timeout(100)
    return m

with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    # ------------------------------------------------------------ 1. mode multi
    pg = br.new_page(viewport={"width": 1100, "height": 1000}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    snd = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
    pg.goto(page("fleches_multi", data(), en=False)); pg.wait_for_timeout(250)
    pg.click("input[value=optimize]"); pg.wait_for_timeout(80); pg.click("#place"); pg.wait_for_timeout(150)
    A = arrows(pg)
    check(len(A.get("mv", [])) == 1 and not A.get("in") and not A.get("out"), "geste 1 (déplacement) : une flèche de voie à voie, comme avant : %s" % list(A))
    check(pg.locator('#pmap [data-sp="0_1"] .badge').inner_text() == "3", "voie à vider plus tard : son numéro de geste (3) reste")
    done(pg, snd, 0)
    A = arrows(pg); t = spool(pg, "0_2")
    ok = len(A.get("in", [])) == 1 and not A.get("mv") and not A.get("out")
    if ok:
        x1, y1, x2, y2 = A["in"][0]
        ok = abs(x1 - t["cx"]) < 1 and abs(x2 - t["cx"]) < 1 and y1 < y2 < t["t"] and t["t"] - y2 < 9
    check(ok and "pose-la ici" in pg.inner_text('#pmap .slot:has([data-sp="0_2"])'),
          "geste 2 (nouvelle bobine, voie vide) : flèche verte qui descend dans « pose-la ici » : %s / %s" % (A, t))
    pg.screenshot(path="/home/claude/prive/test/shots/v0541_fleche_entre_fr.png")
    done(pg, snd, 1)
    A = arrows(pg); t = spool(pg, "0_1")
    ok = len(A.get("in", [])) == 1 and len(A.get("out", [])) == 1 and not A.get("mv")
    if ok:
        px, py, qx, qy = A["out"][0]
        ok = abs(A["in"][0][0] - t["cx"]) < 1 and t["cx"] < px < qx and t["cy"] < py < qy
    check(ok, "geste 3 (nouvelle bobine, Vert à sortir) : flèche verte qui entre, orange qui sort en bas à droite : %s" % A)
    check(pg.locator('#pmap [data-sp="0_1"] .badge').count() == 0 and "à sortir" in pg.inner_text('#pmap .slot:has([data-sp="0_1"])'),
          "voie du geste en cours : plus de numéro, « à sortir » reste")
    pg.screenshot(path="/home/claude/prive/test/shots/v0541_fleches_sortir_fr.png")
    done(pg, snd, 2)
    check(pg.evaluate("window.__p")[-1]["a"] == "reload" and pg.locator("#pmap svg.arrows").count() == 0, "tout placé : plus de flèche")
    check(not errs, "mode multi : aucune erreur JS : %s" % errs)
    pg.close()

    # ------------------------------------------------------------ 3. mode guidé : étape « Placer »
    for lang, words, fr_left in (("fr", ("pose une bobine", "Sors d’abord le Vert"), None),
                                 ("en", ("put a spool", "First take out the Green"), "pose une bobine"),
                                 ("de", (), "pose une bobine"), ("zh", (), "pose une bobine")):
        mb._LANG["v"] = lang
        pg = br.new_page(viewport={"width": 1100, "height": 900}); e2 = []; pg.on("pageerror", lambda e: e2.append(str(e)))
        snd = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        pg.goto(page("fleches_guide_" + lang, data("guide"))); pg.wait_for_timeout(250)
        pg.click('[data-gplan="optimize"]'); pg.wait_for_timeout(100); pg.click('[data-gstep="place"]'); pg.wait_for_timeout(120)
        rows = pg.locator(".gbody ul.gst li")
        txt = pg.inner_text(".gbody ul.gst")
        check(rows.count() == 3 and pg.locator(".gbody ul.gst li .sx svg.arw").count() == 3 and pg.locator(".gbody ul.gst button").count() == 0
              and [pg.inner_text(".gbody ul.gst li:nth-child(%d) .sn" % (i + 1)) for i in range(3)] == ["1", "2", "3"]
              and pg.locator(".gbody #place").count() == 1 and all(w in txt for w in words) and (fr_left is None or fr_left not in txt),
              "%s : étape Placer, 3 gestes dans l'ordre avec la flèche « → », sans bouton, puis « Placer pas à pas »" % lang)
        if lang == "fr":
            pg.screenshot(path="/home/claude/prive/test/shots/v0541_guide_gestes_fr.png", full_page=True)
            pg.click("#place"); pg.wait_for_timeout(120); done(pg, snd, 0)
            pg.click("#back"); pg.wait_for_timeout(120)
            if pg.locator('[data-gstep="place"]').count():
                pg.click('[data-gstep="place"]'); pg.wait_for_timeout(100)
            first = pg.locator(".gbody ul.gst li").first
            check("done" in (first.get_attribute("class") or "") and first.locator(".sn").inner_text() == "✓" and "fait" in first.inner_text(),
                  "geste fait : coché dans la liste du guide")
        check(not e2, "%s : aucune erreur JS : %s" % (lang, e2))
        pg.close()
    mb._LANG["v"] = "fr"
    br.close()

# ------------------------------------------------------------ 2. mode tête (vrai code multiACE)
HS = {"__name__": "fleches_tete"}
exec(open("/home/claude/prive/test/head_scenario.py").read(), HS)
dh = HS["run"](HS["LIVE_H2"], HS["head_ctx"](), HS["LOAD_H2"])
dh["view"] = "pro"
check(bool((dh.get("report") or {}).get("head_mode")), "mode tête : rapport de la U1")
def lines_at(pg, y):
    return pg.evaluate("""y=>Array.prototype.filter.call(document.querySelectorAll('#pmap svg.paths line'),function(l){
      return Math.abs(+l.getAttribute('y1')-y)<1&&Math.abs(+l.getAttribute('y2')-y)<1}).length""", y)
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = br.new_page(viewport={"width": 1220, "height": 1100}); e3 = []; pg.on("pageerror", lambda e: e3.append(str(e)))
    snd = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
    pg.goto(page("fleches_tete", dh, en=False)); pg.wait_for_timeout(400)
    pg.click('.pr[data-plan="optimize"]'); pg.wait_for_timeout(200)
    st = pg.inner_text(".steps")
    check("Sors d’abord le Rouge" in st and "il est dans le chargeur latéral de T2" in st and "chargeur latéral de T1" in st,
          "Optimisé : déplacement avec bobine à sortir, bobine du chargeur de T2, chargeur de T1 à charger")
    pg.click("#place"); pg.wait_for_timeout(250)
    # geste 1 : Blanc ACE 2 v1 -> ACE 1 v2, Rouge à sortir
    A = arrows(pg); t = spool(pg, "0_1")
    ok = len(A.get("mv", [])) == 1 and len(A.get("out", [])) == 1 and not A.get("in")
    if ok:
        x1, y1, x2, y2 = A["out"][0]
        ok = abs(x1 - t["cx"]) < 1 and abs(x2 - t["cx"]) < 1 and t["b"] < y1 < y2
    check(ok, "geste 1 : flèche de déplacement et flèche orange qui sort par le bas : %s" % A)
    check(pg.locator('#pmap .slot.flx:has([data-sp="0_1"])').count() == 1 and pg.locator("#pmap .slot.flx").count() == 1
          and lines_at(pg, t["cy"]) >= 1, "voie du geste plus haute, trait de la tête toujours au milieu de la bobine")
    mv = A["mv"][0]; t2 = spool(pg, "1_0")
    check(mv[-1] < t["cy"] and mv[-2] > t["cx"] - 2, "la flèche arrive en biais par le haut, pas par la droite (nom de la bobine)")
    pg.screenshot(path="/home/claude/prive/test/shots/v0541_fleches_tete1_fr.png")
    done(pg, snd, 0); done(pg, snd, 1)
    # geste 3 : Noir, pris sur le chargeur latéral de T2 -> ACE 1 v1, Jaune à sortir
    A = arrows(pg); f = spool(pg, "f_1"); t = spool(pg, "0_0")
    ok = len(A.get("mv", [])) == 1 and len(A.get("out", [])) == 1 and not A.get("in")
    if ok:
        sx, sy = A["mv"][0][0], A["mv"][0][1]
        ok = f["l"] < sx < f["r"] + 8 and sy > f["cy"] and abs(A["out"][0][0] - t["cx"]) < 1
    check(ok, "geste 3 : flèche depuis le chargeur latéral de T2 (par le bas), flèche orange pour le Jaune : %s" % A)
    pg.screenshot(path="/home/claude/prive/test/shots/v0541_fleches_tete3_fr.png")
    done(pg, snd, 2)
    # geste 4 : chargeur latéral de T1 : Jaune à charger, Blanc à retirer
    A = arrows(pg); f = spool(pg, "f_0")
    ok = len(A.get("in", [])) == 1 and len(A.get("out", [])) == 1 and not A.get("mv")
    if ok:
        ok = abs(A["in"][0][0] - f["cx"]) < 1 and A["in"][0][3] < f["t"] and abs(A["out"][0][0] - f["cx"]) < 1 and A["out"][0][1] > f["b"]
    check(ok and "charge-la ici" in pg.inner_text('#pmap .slot:has([data-sp="f_0"])'),
          "geste 4 : flèche qui entre dans le chargeur « charge-la ici », orange pour le Blanc qu'il avait : %s" % A)
    pg.screenshot(path="/home/claude/prive/test/shots/v0541_fleches_tete4_fr.png")
    check(not e3, "mode tête : aucune erreur JS : %s" % e3)
    br.close()
print("TOUT OK" if not fails else "%d ÉCHEC(S)" % fails)
