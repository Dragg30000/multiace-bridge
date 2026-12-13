"""0.69.7 : calibration (PA) visible d'un coup d'œil dans la fenêtre d'impression (pa_vu.py). Aucune vraie U1.
Fenêtre dans Chrome (données du vrai code de la U1, comme pa_depart_test), en fr / en / de / ja :
- « Débit (PA) au départ » : à côté de chaque tête chargée au départ, pastille verte « ✓ Calibrée » si la bobine de sa
  voie a un PA pour la buse de la tête, rouge « ✗ Pas calibrée » sinon (bobine sans PA, PA d'une autre buse, pas de
  bobine liée) ; bulle ; couleurs ; texte du dessous inchangé (« PA mémorisé » en vert) ;
- bobines qui arrivent pendant l'impression : même pastille, « Calibrer avant » gardé ;
- liste repliée (« Débit (PA) au départ » décoché) : rangée « ● T1 ✓ / ● T2 ✗ » sous le titre, cachée quand c'est déplié ;
- captures fr / en avec une tête calibrée et une autre pas (dépliée et repliée)."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, json, os, re, sys
src = open("/home/claude/prive/test/u1code_test.py").read()
exec(src.split('ALL = {"bed": True, "flow": True, "cam": True}')[0])
from playwright.sync_api import sync_playwright

fails = 0
def check(c_, m):
    global fails
    print(("PASS " if c_ else "FAIL ") + m, flush=True)
    fails += 0 if c_ else 1

FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True)
def url(dd, nm, lang):
    mb._LANG["v"] = lang
    h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(h if lang == "fr" else mb.i18n_page(h))
    mb._LANG["v"] = "fr"
    return "file:///home/claude/testdata/%s.html" % nm

import subprocess, time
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
# données de la fenêtre calculées par le vrai code de la U1 (multiACE 1.94), comme pa_depart_test
SRC.clear(); SRC.update(_git_src("v1.94")); LIVE.clear(); LIVE.update(LIVE_NOW); mb._u1code.update(sha=None)
W.window = None; sent.clear()
W.start(g, "real.gcode", host, delay=0)
for _ in range(200):
    time.sleep(0.25)
    if sent and sent[-1].get("report"):
        break
d94 = copy.deepcopy(sent[-1])
check(bool(d94.get("report")), "données de la fenêtre calculées par le code de la U1 1.94")
lanes = ["%d_%d" % (s_["ace"], s_["slot"]) for s_ in d94["report"]["live_slots"]]
print("voies :", lanes)
# 1re voie : PA pour la buse ; 2e : bobine sans PA ; 3e : PA d'une autre buse (haut débit) ; 4e : pas de bobine ; ensuite alterné
def mixed():
    out = {}
    for i, k in enumerate(lanes):
        r = i % 4
        if r == 0:
            out[k] = {"spool": str(10 + i), "grams": 500, "pa": {"0.4_standard": 0.0186}}
        elif r == 1:
            out[k] = {"spool": str(10 + i), "grams": 500, "pa": {}}
        elif r == 2:
            out[k] = {"spool": str(10 + i), "grams": 500, "pa": {"0.4_high_flow": 0.021}}
    return out
CASES = {"tout": {k: {"spool": "12", "grams": 500, "pa": {"0.4_standard": 0.028}} for k in lanes},
         "rien": {k: {"spool": "44", "grams": 500, "pa": {}} for k in lanes},
         "melange": mixed()}
PILL = {"fr": ("✓ Calibrée", "✗ Pas calibrée"), "en": ("✓ Calibrated", "✗ Not calibrated"),
        "de": ("✓ Kalibriert", "✗ Nicht kalibriert"), "ja": ("✓ 校正済み", "✗ 未校正")}
TIP = {"fr": ("Déjà calibrée pour cette buse : PA ", "Pas encore calibrée pour cette buse."),
       "en": ("Already calibrated for this nozzle: PA ", "Not calibrated yet for this nozzle.")}
GREEN, RED = "rgb(60, 207, 108)", "rgb(255, 107, 98)"
READ = """()=>{var out={heads:[],arr:[]};
  document.querySelectorAll('.start .fh').forEach(function(e){var l=e.closest('label'),p=l.querySelector('.pav'),s=l.querySelector('small'),g=s&&s.querySelector('.pagr');
    out.heads.push({h:+e.dataset.h,pill:p?p.textContent:null,cls:p?p.className:null,tip:p?p.title:null,col:p?getComputedStyle(p).color:null,
      small:s?s.textContent:null,smallcol:g?getComputedStyle(g).color:null,inlabel:!!(p&&p.closest('span')&&!p.closest('small'))})});
  document.querySelectorAll('.start .sub .row.fog').forEach(function(r){var p=r.querySelector('.pav');
    out.arr.push({txt:r.textContent,pill:p?p.textContent:null,cls:p?p.className:null,col:p?getComputedStyle(p).color:null,pre:!!r.querySelector('[data-pre]')})});
  return out}"""
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "ja"):
        for case, slots in CASES.items():
            dd = copy.deepcopy(d94); dd["view"] = "pro"
            dd["prefs"] = {"bed": True, "zone": True, "flow": True, "cam": False, "soft": True, "unload": None}
            dd["load"]["slots"] = slots; dd["load"]["dia"] = "0.4"; dd["load"]["real"] = ["Standard"] * 4
            pg = br.new_page(viewport={"width": 1220, "height": 1700}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(url(dd, "pavu_%s_%s" % (case, lang), lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(150)
            r = pg.evaluate(READ)
            ok_t, no_t = PILL[lang]
            H = r["heads"]
            good = bool(H) and not errs
            for x in H:
                done = x["small"] is not None and re.search(r"0\.0(186|280)$", x["small"]) is not None
                good = good and x["inlabel"] and x["pill"] == (ok_t if done else no_t) and x["cls"] == ("pav ok" if done else "pav no") \
                    and x["col"] == (GREEN if done else RED) and (not done or x["smallcol"] == GREEN)
                if lang in TIP:
                    good = good and x["tip"].startswith(TIP[lang][0 if done else 1]) and (not done or re.search(r"0\.0(186|280)\.$", x["tip"].strip()))
            pills = [x["pill"] for x in H]
            if case == "tout":
                good = good and all(p == ok_t for p in pills)
            elif case == "rien":
                good = good and all(p == no_t for p in pills)
            else:
                good = good and ok_t in pills and no_t in pills
            check(good, "%s : %s : têtes chargées au départ : %s" % (lang, case, [(x["h"] + 1, x["pill"], x["small"]) for x in H]))
            A = r["arr"]
            ga = not errs
            for a in A:
                done = a["pill"] == ok_t
                ga = ga and a["pill"] in (ok_t, no_t) and a["col"] == (GREEN if done else RED) and ("pas de PA mémorisé" not in a["txt"])
            if case == "tout":
                ga = ga and all(a["pill"] == ok_t and re.search(r"0\.0280", a["txt"]) for a in A)
            if case == "rien":
                ga = ga and all(a["pill"] == no_t and a["pre"] for a in A)
            check(ga, "%s : %s : bobines qui arrivent pendant l'impression (%d) : %s" % (lang, case, len(A), [a["pill"] for a in A]))
            if case == "melange" and lang in ("fr", "en"):
                pg.locator(".start:not(.fin)").screenshot(path="/home/claude/prive/test/shots/v0697_pa_vu_%s.png" % lang)
            pg.close()
    # liste repliée : « Débit (PA) au départ » décoché
    SUMR = """()=>{var g=document.querySelector('#flow').closest('.og>div'),r=g.querySelector('.pasum'),sub=g.querySelector(':scope>.sub');
      return {uoff:g.classList.contains('uoff'),shown:!!(r&&r.offsetParent),subshown:!!(sub&&sub.offsetParent),
        chips:r?Array.prototype.map.call(r.querySelectorAll('.pac'),function(c){return {t:c.textContent,cls:c.className,col:getComputedStyle(c).color,tip:c.title,dot:!!c.querySelector('.fd')}}):[]}}"""
    for lang in ("fr", "en", "de", "ja"):
        ok_t, no_t = PILL[lang]
        dd = copy.deepcopy(d94); dd["view"] = "pro"
        dd["prefs"] = {"bed": True, "zone": True, "flow": False, "cam": False, "soft": True, "unload": None}
        dd["load"]["slots"] = CASES["melange"]; dd["load"]["dia"] = "0.4"; dd["load"]["real"] = ["Standard"] * 4
        pg = br.new_page(viewport={"width": 1220, "height": 1700}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url(dd, "pavu_replie_%s" % lang, lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(150)
        q = pg.evaluate(SUMR)
        pg.check("#flow", force=True); pg.wait_for_timeout(120)
        r = pg.evaluate(READ); q2 = pg.evaluate(SUMR)
        want = [("T%d %s" % (x["h"] + 1, "✓" if x["pill"] == ok_t else "✗"), x["pill"] == ok_t, 0) for x in sorted(r["heads"], key=lambda x: x["h"])] + \
               [(None, a["pill"] == ok_t, 1) for a in r["arr"]]
        got = q["chips"]
        good = q["uoff"] and q["shown"] and not q["subshown"] and len(got) == len(want) and not errs
        for c, (t, done, la) in zip(got, want):
            good = good and c["dot"] and c["cls"] == ("pac ok" if done else "pac no") + (" la" if la else "") and c["col"] == (GREEN if done else RED) \
                and (c["t"] == t if not la else re.fullmatch(r"→T[1-4] [✓✗]", c["t"]) is not None) and c["t"].endswith("✓" if done else "✗")
            if lang in TIP:
                good = good and c["tip"].startswith(TIP[lang][0 if done else 1])
        good = good and any(c["t"].endswith("✓") for c in got) and any(c["t"].endswith("✗") for c in got)
        check(good, "%s : liste repliée : une pastille par tête (T1 à T4) puis par bobine qui arrive (→) : %s" % (lang, [c["t"] for c in got]))
        check(not q2["uoff"] and not q2["shown"] and q2["subshown"] and r["heads"], "%s : case cochée : liste dépliée, rangée cachée" % lang)
        if lang in ("fr", "en"):
            pg.uncheck("#flow", force=True); pg.wait_for_timeout(120)
            pg.locator(".start:not(.fin)").screenshot(path="/home/claude/prive/test/shots/v0697_pa_vu_replie_%s.png" % lang)
        pg.close()
    # sans bobine liée : pastille rouge, et l'ambre du dessous reste
    dd = copy.deepcopy(d94); dd["view"] = "pro"
    dd["prefs"] = {"bed": False, "zone": True, "flow": True, "cam": False, "soft": True, "unload": None}
    dd["load"]["slots"] = {}; dd["load"]["dia"] = "0.4"; dd["load"]["real"] = ["Standard"] * 4
    pg = br.new_page(viewport={"width": 1220, "height": 1700}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(url(dd, "pavu_vide_fr", "fr")); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(150)
    r = pg.evaluate(READ)
    check(r["heads"] and all(x["pill"] == "✗ Pas calibrée" and x["small"] == "aucune bobine liée à la voie : le PA mesuré ne sera pas gardé" for x in r["heads"])
          and all(a["pill"] == "✗ Pas calibrée" and "(aucune bobine associée à la voie)" in a["txt"] and not a["pre"] for a in r["arr"]) and not errs,
          "pas de bobine liée : pastille rouge, ambre gardé : %s" % [(x["pill"], x["small"]) for x in r["heads"]])
    pg.close()
    br.close()

SRC.clear(); SRC.update(SRC_NOW); LIVE.clear(); LIVE.update(LIVE_NOW)
srv.shutdown()
print("ÉCHECS :", fails)
sys.exit(1 if fails else 0)
