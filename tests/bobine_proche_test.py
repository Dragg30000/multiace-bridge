"""0.59.0 : placement pas à pas avec une bobine jaune et une bobine or (bobine_proche.py). Aucune vraie U1.
1. head_place avec le vrai rapprochement de couleurs de la U1 (multiACE 1.94 et 1.97, où « Gold » et « Yellow » sont
   des noms voisins) : chaque bobine va au filament de la couleur la plus proche ; la 0.58.2 se trompait (comparée) ;
2. scénario complet (vrai code de la U1, fausse U1, mode tête) : plan « Moins de mélange » où la voie de l'or a la bobine
   jaune : la 0.58.2 la disait en place, maintenant le Doré est à déplacer et le Jaune à sortir ;
3. fenêtre dans Chrome : gestes du pas à pas (« Doré », de la bonne voie), noms de couleur « Doré » / « Jaune » dans les
   trois pages, en quatre langues."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, json, os, re, sys, time
exec(open("/home/claude/prive/test/head_scenario.py").read())
from playwright.sync_api import sync_playwright

fails = 0
def check(c_, m):
    global fails
    print(("PASS " if c_ else "FAIL ") + m, flush=True)
    fails += 0 if c_ else 1

OLD_FILE = os.environ.get("MB_OLD", "/home/claude/prive/_old/multiace_bridge_v0.58.2_prive.py")
mbo = None
if os.path.exists(OLD_FILE):
    spo = importlib.util.spec_from_file_location("mb_old", OLD_FILE); mbo = importlib.util.module_from_spec(spo); spo.loader.exec_module(mbo)

import subprocess
def _git_src(ref):
    def gs(p):
        try:
            return subprocess.check_output(["git", "-C", "/home/claude/src/multiACE", "show", "%s:multiace/%s" % (ref, p)],
                                           stderr=subprocess.DEVNULL).decode()
        except subprocess.CalledProcessError:
            return None
    out = {k: gs(p) for k, p in (("postprocess", "tools/post_process_virtual_toolheads.py"),
                                 ("core", "web/backend/preflight_core.py"), ("swap_cost", "tools/swap_cost.py"))}
    return {k: v for k, v in out.items() if v is not None}

def load_u1(ref):
    out = {}
    for k, v in _git_src(ref).items():
        p = os.path.join(S, "%s_%s.py" % (k, ref.replace(".", "_")))
        open(p, "w").write(v)
        spx = importlib.util.spec_from_file_location("%s_%s" % (k, ref.replace(".", "_")), p)
        m = importlib.util.module_from_spec(spx); spx.loader.exec_module(m); out[k] = m
    return out["postprocess"], out["core"]

def rep_of(cols, mapping, live):
    return {"slicer_colors": [{"t": t, "hex": h, "material": "PLA"} for t, h in cols],
            "live_slots": [{"ace": a, "slot": s, "color": c, "material": "PLA"} for a, s, c in live],
            "targets": [], "plans": {"loadout": {"feasible": True, "mapping": []},
                                     "optimize": {"feasible": True, "mapping": [
                                         {"t": t, "kind": "ace", "ace": a, "slot": s, "head": a + 2, "tier": tier}
                                         for t, a, s, tier in mapping]}}}

def rows(mod, pp, core, rep):
    return {(r["t"], r["ace"], r["slot"]): (r["ok"], (r.get("src") or {}).get("ace"), (r.get("src") or {}).get("slot"))
            for r in mod.head_place(pp, core, rep)["optimize"]}

GOLD, YEL = "#d4af37", "#f7d959"
for ref in ("v1.94", "v1.97"):
    pp_, core_ = load_u1(ref)
    check(pp_._find_color_match([{"color": YEL[1:]}], GOLD[1:], False, 30)[1] == "name_canon",
          "%s : pour le code de la U1, l'or et le jaune sont des noms voisins (name_canon)" % ref)
    # filament 1 or, filament 2 jaune, à poser en voies 1 et 2 ; bobine jaune en voie 3, or en voie 4
    r1 = rep_of([(0, GOLD), (1, YEL)], [(0, 0, 0, "planned"), (1, 0, 1, "planned")], [(0, 2, YEL), (0, 3, GOLD)])
    got = rows(mb, pp_, core_, r1)
    check(got == {(0, 0, 0): (False, 0, 3), (1, 0, 1): (False, 0, 2)},
          "%s : l'or vient de la voie 4 (bobine or), le jaune de la voie 3 : %s" % (ref, got))
    if mbo:
        old = rows(mbo, pp_, core_, r1)
        check(old == {(0, 0, 0): (False, 0, 2), (1, 0, 1): (False, 0, 3)}, "%s : la 0.58.2 les inversait (bug de Tommy) : %s" % (ref, old))
    # voie de l'or occupée par la bobine jaune, bobine or ailleurs : pas « en place »
    r2 = rep_of([(0, GOLD)], [(0, 0, 0, "planned")], [(0, 0, YEL), (0, 3, GOLD)])
    got = rows(mb, pp_, core_, r2)
    check(got == {(0, 0, 0): (False, 0, 3)}, "%s : voie de l'or avec la bobine jaune : à remplacer par la bobine or : %s" % (ref, got))
    if mbo:
        check(rows(mbo, pp_, core_, r2) == {(0, 0, 0): (True, None, None)}, "%s : la 0.58.2 la disait en place" % ref)
    # seule une bobine jaune : acceptée pour l'or, comme la U1 le fait
    r3 = rep_of([(0, GOLD)], [(0, 0, 0, "planned")], [(0, 2, YEL)])
    check(rows(mb, pp_, core_, r3) == {(0, 0, 0): (False, 0, 2)}, "%s : pas de bobine or : la jaune reste acceptée (comme la U1)" % ref)
    # deux bobines jaunes pareilles, l'une déjà dans la bonne voie : rien à déplacer
    r4 = rep_of([(1, YEL)], [(1, 0, 1, "planned")], [(0, 0, YEL), (0, 1, YEL)])
    check(rows(mb, pp_, core_, r4) == {(1, 0, 1): (True, None, None)}, "%s : bobine déjà dans sa voie gardée" % ref)
    # copies (deux voies pour le jaune) : une bobine chacune ; l'or garde la sienne
    r5 = rep_of([(0, GOLD), (1, YEL)], [(1, 0, 1, "planned"), (1, 1, 1, "copy"), (0, 1, 0, "planned")],
                [(0, 2, YEL), (0, 3, YEL), (1, 0, GOLD)])
    got = rows(mb, pp_, core_, r5)
    srcs = sorted([got[(1, 0, 1)][1:], got[(1, 1, 1)][1:]])
    check(srcs == [(0, 2), (0, 3)] and got[(0, 1, 0)] == (True, None, None), "%s : copies du jaune : une bobine chacune %s" % (ref, got))
    # autre matière : jamais
    r6 = rep_of([(0, GOLD)], [(0, 0, 0, "planned")], [(0, 2, GOLD)])
    r6["live_slots"][0]["material"] = "PETG"
    check(rows(mb, pp_, core_, r6) == {(0, 0, 0): (False, None, None)}, "%s : bobine or en PETG : pas pour un filament PLA" % ref)

# ---------------------------------------------------------------- 2. scénario complet : mode tête, vrai code de la U1
g2 = g + ".or.gcode"
with open("/tmp/g/real.gcode", "rb") as fi, open(g2, "wb") as fo:
    for line in fi:
        if line.startswith(b"; filament_colour = "):
            line = line.replace(b"#DE4343FF", b"#D4AF37FF")         # filament 3 : rouge -> or
        fo.write(line)
LIVE_OR = [P(0, 0, YEL), P(0, 1, GOLD), P(0, 2, "#009639"), P(1, 0, "#eff0f1"), P(1, 1, "#e02020"), P(1, 2, "#ff8da1")]
d = run(LIVE_OR, head_ctx(), LOAD_H2, path=g2)
rep = d.get("report") or {}
pl = ((rep.get("_h") or {}).get("place") or {}).get("color") or []
gold = [r for r in pl if r["t"] == 2]
check(rep.get("head_mode") and gold and gold[0]["kind"] == "ace" and (gold[0]["ace"], gold[0]["slot"]) == (0, 0)
      and gold[0]["ok"] is False and gold[0]["src"] == {"ace": 0, "slot": 1, "color": GOLD} and gold[0]["have"] == YEL,
      "plan « Moins de mélange » : l'or va en ACE 1 voie 1 (bobine jaune dedans) : à prendre en voie 2 (bobine or) : %s" % gold)
if mbo:
    pp_, core_, _ = mb.u1_code(c)
    og = [r for r in mbo.head_place(pp_, core_, rep)["color"] if r["t"] == 2]
    check(og and og[0]["ok"] is True, "la 0.58.2 disait l'or « en place » avec la bobine jaune")
d["view"] = "pro"

# ---------------------------------------------------------------- 3. fenêtre et noms de couleur dans Chrome
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
def page(src_page, nm, lang, dd=None):
    mb._LANG["v"] = lang
    h = src_page.replace("<head>", "<head>" + FAKE, 1)
    if dd is not None:
        h = h.replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(h if lang == "fr" else mb.i18n_page(h))
    return "file:///home/claude/testdata/%s.html" % nm
HEX = {"#d4af37": "Doré", "#daa520": "Doré", "#c9a227": "Doré", "#e4bd68": "Doré", "#b8860b": "Doré", "#cfb53b": "Doré",
       "#f7d959": "Jaune", "#ffe600": "Jaune", "#ffd700": "Jaune", "#ffff00": "Jaune", "#f6d44a": "Jaune", "#f4ee2a": "Jaune",
       "#ff8c00": "Orange", "#ffa500": "Orange", "#8b7500": "Kaki", "#f5deb3": "Pêche", "#927968": "Marron", "#e02020": "Rouge"}
GOLDW = {"fr": "Doré", "en": "Gold", "de": "Gold", "zh": "金色"}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    # noms : même fonction dans la fenêtre d'impression, le panneau et la liste des G-code
    for nm, src_page, dd in (("fenêtre", mb.U1_PAGE, d), ("panneau", mb.PANEL.replace("__VERSION__", mb.VERSION), None),
                             ("liste des G-code", mb.HIST_PAGE.replace("__VERSION__", mb.VERSION), None)):
        pg = br.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(page(src_page, "or_noms", "fr", dd)); pg.wait_for_timeout(200)
        body = src_page[src_page.index("function cname(h){"):]
        depth, end = 0, None
        for i_, ch in enumerate(body):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = i_ + 1
                    break
        body = body[:end]
        got = pg.evaluate("""([b,hs])=>{var col=function(c){return c},rgb=function(h){h=String(h).replace('#','');return [parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)]};
          var f=new Function('rgb','return '+b.replace(/^function cname/,'function'))(rgb);var o={};hs.forEach(function(h){o[h]=f(h)});return o}""", [body, list(HEX)])
        bad = {h: (got.get(h), w) for h, w in HEX.items() if got.get(h) != w}
        check(not bad and not errs, "%s : noms de couleur : or « Doré », jaunes vifs « Jaune », le reste comme avant %s %s" % (nm, bad, errs[:1]))
        pg.close()
    for lang in ("fr", "en", "de", "zh"):
        pg = br.new_page(viewport={"width": 1220, "height": 1300}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(page(mb.U1_PAGE, "or_" + lang, lang, d)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(200)
        pg.click('.pr[data-plan="color"]'); pg.wait_for_timeout(250)
        st = re.sub(r"\s+", " ", pg.inner_text(".steps")) if pg.locator(".steps").count() else ""
        names = pg.evaluate("""()=>{var o={};document.querySelectorAll('#pmap [data-sp]').forEach(function(s){var c=s.closest('.slot');var n=c&&c.querySelector('.nm');if(n)o[s.dataset.sp]=n.textContent});return o}""")
        gw = GOLDW[lang]
        if lang == "fr":
            check("Doré ACE 1, voie 2" in st and "Sors d’abord le Jaune" in st,
                  "fr : gestes : le Doré pris en ACE 1 voie 2, « Sors d'abord le Jaune » : %s" % st[:260])
        else:
            check(gw in st and not re.search(r"Doré|Jaune|voie", st), "%s : gestes traduits (%s) : %s" % (lang, gw, st[:200]))
        check(names.get("0_0") == gw or gw in json.dumps(names, ensure_ascii=False), "%s : carte : %s" % (lang, names))
        check(not errs, "%s : pas d'erreur JS %s" % (lang, errs[:2]))
        if lang == "fr":
            pg.screenshot(path="/home/claude/prive/test/shots/v0590_or_jaune_fr.png", full_page=True)
            pg.click("#place"); pg.wait_for_timeout(250)
            cur = re.sub(r"\s+", " ", pg.inner_text(".cur")) if pg.locator(".cur").count() else ""
            check("Doré" in cur, "pas à pas : geste en cours : %s" % cur[:200])
        pg.close()
    br.close()

mb._LANG["v"] = "fr"
srv.shutdown()
print("ÉCHECS :", fails)
sys.exit(1 if fails else 0)
