"""0.59.0 : multiACE 1.97 (multiace197.py), en simulation : vrai code de la U1 (tag v1.97, puis v1.94) servi par une
fausse U1 qui garde les choix de la fenêtre d'envoi (/api/send-prefs). Aucune vraie U1.
Vérifie : cases « Au départ » lues sur la U1 (pas tant qu'elle a les valeurs de départ de multiACE, pas pour
« Recharger » ni les relectures) et enregistrées à l'envoi ; « Ne pas déplacer les bobines verrouillées » (réglage
gardé sur la U1, plans recalculés) ; cadenas sur les voies verrouillées ; « non définie » pour une voie occupée sans
matière connue ; alerte de sous-type différent quand les deux sont connus ; rien de nouveau sur une U1 1.94 ; la
fenêtre et le panneau dans Chrome, en 4 langues, et le mode guidé."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, json, os, re, sys, time
src = open("/home/claude/prive/test/u1code_test.py").read()
exec(src.split('ALL = {"bed": True, "flow": True, "cam": True}')[0])
from playwright.sync_api import sync_playwright

fails = 0
def check(c_, m):
    global fails
    print(("PASS " if c_ else "FAIL ") + m)
    fails += 0 if c_ else 1

# ---------------------------------------------------------------- fausse U1 : send-prefs et état des ACE (1.97)
SP = {"on": False, "v": None}
STATE = {"v": None}
_get0, _post0 = H.do_GET, H.do_POST
def _do_get(self):
    if self.path.endswith("/send-prefs"):
        return self._j(200, SP["v"]) if SP["on"] else self._j(404, {"detail": "Not Found"})
    if self.path.endswith("/state") and STATE["v"] is not None:
        return self._j(200, STATE["v"])
    return _get0(self)
def _do_post(self):
    if self.path.endswith("/send-prefs"):
        n = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(n)
        UP.append((self.path, body))
        if not SP["on"]:
            return self._j(404, {"detail": "Not Found"})
        for k, v in json.loads(body or b"{}").items():
            if v is not None:
                SP["v"][k] = v
        return self._j(200, SP["v"])
    return _post0(self)
H.do_GET, H.do_POST = _do_get, _do_post
SP_DEFAULT = {"bed_mesh": False, "camera": False, "flow_cal": False, "after_print": "none", "keep_locked": True}

def sl(i, mat, col, sub="", src_="override", state="ready"):
    return {"idx": i, "state": state, "material": mat, "color": col, "subtype": sub, "source": src_, "brand": "Generic"}
STATE97 = {"printer_state": "ready", "toolheads": [], "eject_lock": ["0_1"],
           "aces": [{"idx": 0, "connected": True, "slots": [sl(0, "PLA", "#eff0f1"), sl(1, "PLA", "#000000", "Matte"),
                                                             sl(2, "PLA", "#e02020"), sl(3, "PLA", "#009639", "SnapSpeed")]},
                    {"idx": 1, "connected": True, "slots": [sl(0, "", "", src_="unknown"), sl(1, "PLA", "#f7d959", "Matte"),
                                                             sl(2, "PLA", "#927968"), sl(3, "PLA", "#ff8da1")]}]}
SUBS = {(0, 1): "Matte", (0, 3): "SnapSpeed", (1, 1): "Matte"}
LIVE97 = copy.deepcopy(LIVE_NOW)
for s_ in LIVE97["live_slots"]:
    s_["subtype"] = SUBS.get((s_["ace"], s_["slot"]), "")
LIVE97["head_ctx"] = {"mode": "multi", "eject_lock": ["0_1"], "keep_locked": True, "unset_slots": [{"ace": 1, "slot": 0}],
                      "empty_slots": [{"ace": 1, "slot": 0}][:0]}

def use(ref, live=None, state=None, sp=None):
    SRC.clear(); SRC.update(_git_src(ref)); LIVE.clear(); LIVE.update(copy.deepcopy(live or LIVE_NOW)); mb._u1code.update(sha=None)
    STATE["v"] = copy.deepcopy(state) if state else None
    SP["on"] = sp is not None; SP["v"] = dict(sp) if sp is not None else None

# G-code d'essai : filament 1 tranché avec un profil « Silk » (sous-type connu), filament 5 « SnapSpeed » (comme sa bobine)
g97 = g + ".97.gcode"
with open("/tmp/g/real.gcode", "rb") as fi, open(g97, "wb") as fo:
    for line in fi:
        if line.startswith(b"; filament_settings_id = "):
            line = line.replace(b'"Elegoo PLA @System"', b'"Generic PLA Silk @U1"')
        fo.write(line)

def open_win(path, adopt=False, quiet=False):
    sent.clear(); W.window = None
    W.start(path, "real.gcode", host, delay=0, adopt=adopt, quiet=quiet)
    for _ in range(240):
        time.sleep(0.25)
        if sent and sent[-1].get("report"):
            break
    return sent[-1] if sent else {}

def posted_prefs():
    return [json.loads(b) for p, b in UP if p.endswith("/send-prefs")]

# ---------------------------------------------------------------- 1. côté plugin, multiACE 1.97
src_ = open(mb.__file__, encoding="utf-8").read()
check("_U1PF.start(last_gcode_paths()[0], name, host, adopt=True)" in src_ and 'self.start(job["path"], job["name"], h, delay=0, adopt=True)' in src_,
      "nouvel export et autre U1 : la fenêtre reprend les cases gardées par la U1 (adopt) ; « Recharger » non")
check(mb.sp_prefs(None) is None and mb.sp_prefs(dict(SP_DEFAULT)) is None
      and mb.sp_prefs(dict(SP_DEFAULT, camera=True)) == {"bed": False, "cam": True, "flow": False}
      and mb.sp_prefs(dict(SP_DEFAULT, after_print="unload")) == {"bed": False, "cam": False, "flow": False}
      and mb.sp_prefs(dict(SP_DEFAULT, keep_locked=False)) == {"bed": False, "cam": False, "flow": False},
      "cases de la U1 : rien tant qu'elle a les valeurs de départ de multiACE (jamais choisies), sinon les siennes")

use("v1.97", LIVE97, STATE97, SP_DEFAULT)
W.prefs = {"bed": True, "zone": True, "flow": False, "cam": False, "soft": True, "unload": None}
d97 = open_win(g97, adopt=True)
m7 = d97.get("m197") or {}
check(d97.get("report") and d97.get("sp") == SP_DEFAULT and W.prefs["bed"] is True and d97["prefs"]["bed"] is True,
      "1.97, U1 aux valeurs de départ : la fenêtre garde ses cases (calibration du plateau cochée)")
check(m7.get("lock") == ["0_1"] and m7.get("keep") is True and m7.get("unset") == ["1_0"],
      "1.97 : voie verrouillée %s, réglage « ne pas déplacer » %s, voie non définie %s" % (m7.get("lock"), m7.get("keep"), m7.get("unset")))
check(m7.get("sub") == {"0_1": {"label": "Matte", "key": "matte"}, "0_3": {"label": "SnapSpeed", "key": "snapspeed"},
                        "1_1": {"label": "Matte", "key": "matte"}},
      "1.97 : sous-type des bobines, clé du code de la U1 : %s" % m7.get("sub"))
sc = {c_["t"]: c_ for c_ in d97["report"].get("slicer_colors") or []}
check(sc.get(0, {}).get("subkey") == "silk" and sc.get(0, {}).get("subtype") == "Silk" and sc.get(4, {}).get("subkey") == "snapspeed"
      and sc.get(1, {}).get("subkey") == "",
      "rapport de la U1 : sous-type des profils (filament 1 « Silk », 5 « SnapSpeed », 2 « Basic » = aucun)")
pp97 = mb._u1code["pp"]
check(mb.m197_view(LIVE97, {"ident": {"0_0": {"subtype": "Basic", "material": "PLA"}, "0_1": {"subtype": "Silk Dual", "material": "PLA"}}}, SP_DEFAULT)["sub"]
      == {"0_1": {"label": "Silk Dual", "key": "silk"}}, "sous-type : « Basic » = aucun, « Silk Dual » = silk (comme la U1)")

SP["v"] = dict(SP_DEFAULT, bed_mesh=False, camera=True, flow_cal=True)
d = open_win(g97, adopt=True)
check(W.prefs["bed"] is False and W.prefs["cam"] is True and W.prefs["flow"] is True and W.prefs["zone"] is True and W.prefs["soft"] is True
      and d["prefs"]["bed"] is False, "nouvel export : cases reprises de la U1 (plateau non, timelapse oui, débit oui), les autres gardées")
W.prefs["bed"] = True
d = open_win(g97)
check(W.prefs["bed"] is True and d["prefs"]["bed"] is True, "« Recharger » : la fenêtre ne reprend pas les cases de la U1")
W.start(g97, "real.gcode", host, delay=0, quiet=True, adopt=True)
check(W.prefs["bed"] is True, "relecture des bobines : pas de reprise non plus")

# envoi : les trois cases enregistrées sur la U1
_pb = W._print_busy
W._print_busy = lambda *a: None
UP.clear()
W.on_message({"a": "print", "plan": "loadout", "bed": True, "zone": True, "flow": False, "cam": True, "soft": True, "unload": None, "scope": "reorder"})
time.sleep(1.0); W._busy = False
check(posted_prefs() == [{"bed_mesh": True, "camera": True, "flow_cal": False}] and SP["v"]["bed_mesh"] is True and SP["v"]["camera"] is True
      and SP["v"]["after_print"] == "none" and SP["v"]["keep_locked"] is True,
      "envoi : plateau, timelapse, débit enregistrés sur la U1, le reste de la U1 inchangé : %s" % posted_prefs())
W._print_busy = _pb

# « Ne pas déplacer les bobines verrouillées »
UP.clear(); sent.clear()
W.on_message({"a": "keep_locked", "on": False})
for _ in range(240):
    time.sleep(0.25)
    if sent and sent[-1].get("report"):
        break
d = sent[-1] if sent else {}
check(posted_prefs() == [{"keep_locked": False}] and SP["v"]["keep_locked"] is False and (d.get("m197") or {}).get("keep") is False
      and any(x.get("loading") for x in sent), "case décochée : réglage enregistré sur la U1, plans recalculés (%d messages)" % len(sent))
W.on_message({"a": "keep_locked", "on": "non"}); time.sleep(0.4)
check(posted_prefs() == [{"keep_locked": False}], "valeur illisible : rien envoyé")
LIVE.update(copy.deepcopy(LIVE97)); LIVE["head_ctx"]["keep_locked"] = False
pp_, core_, _ = mb.u1_code(c)
check(core_.locked_slots(LIVE["head_ctx"], LIVE["live_slots"]) == [] and
      [x["ace"] * 4 + x["slot"] for x in core_.locked_slots(LIVE97["head_ctx"], LIVE97["live_slots"])] == [1],
      "code de la U1 : la voie verrouillée reste à sa place seulement si le réglage est coché")
SP["v"]["keep_locked"] = True
SP["on"] = True; _rep = W._reply
W._reply = lambda ok_, text, final=False: sent.append({"done": ok_, "text": text})
SP["on"] = False; sent.clear(); W.on_message({"a": "keep_locked", "on": True}); time.sleep(1.0)
check(sent and sent[-1].get("done") is False and sent[-1]["text"].startswith("Réglage non enregistré"),
      "U1 qui refuse : message, pas de recalcul : %s" % (sent[-1].get("text") if sent else ""))
SP["on"] = True

# ---------------------------------------------------------------- 2. multiACE 1.94 : rien de nouveau
use("v1.94", None, STATE97, None)
W.prefs = {"bed": True, "zone": True, "flow": False, "cam": False, "soft": True, "unload": None}
d94 = open_win(g97, adopt=True)
check(d94.get("report") and d94.get("sp") is None and d94.get("m197") == {} and W.prefs["bed"] is True,
      "1.94 (pas de send-prefs) : rien de nouveau dans la fenêtre, cases du plugin")
_pb = W._print_busy; W._print_busy = lambda *a: None; UP.clear()
W.on_message({"a": "print", "plan": "loadout", "bed": True, "zone": True, "flow": False, "cam": False, "soft": True, "unload": None})
time.sleep(0.6); W._busy = False; W._print_busy = _pb
check(posted_prefs() == [], "1.94 : rien d'enregistré sur la U1 à l'envoi")

# ---------------------------------------------------------------- 3. textes (Python)
SUB_FR = "Filament 1 : sous-type « Silk » dans le projet, la bobine choisie (ACE 1, voie 2) est « Matte ». Vérifie que c’est voulu."
EXP = {"en": "Filament 1: sub-type “Silk” in the project, the chosen spool (ACE 1, lane 2) is “Matte”. Check that this is intended.",
       "de": "Filament 1: Untertyp „Silk“ im Projekt, die gewählte Spule (ACE 1, Slot 2) ist „Matte“. Prüfe, ob das so gewollt ist.",
       "zh": None}
for lang, want in EXP.items():
    mb._LANG["v"] = lang
    got = mb.tr(SUB_FR)
    check((want is None or got == want) and not re.search(r"sous-type|projet|bobine|Vérifie", got), "%s : %s" % (lang, got))
mb._LANG["v"] = "fr"

# ---------------------------------------------------------------- 4. fenêtre d'impression dans Chrome
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
def url(dd, nm, lang):
    mb._LANG["v"] = lang
    h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(h if lang == "fr" else mb.i18n_page(h))
    return "file:///home/claude/testdata/%s.html" % nm

d97["prefs"] = {"bed": True, "zone": True, "flow": False, "cam": False, "soft": True, "unload": None}
d97["view"] = "pro"
W7 = {"fr": ("Ne pas déplacer les bobines verrouillées", "1 bobine verrouillée dans multiACE", "non définie",
             "Verrouillée contre l’éjection (multiACE) : les plans la laissent dans sa voie.", SUB_FR,
             "Plateau, débit (PA) et timelapse : choix gardés sur la U1, partagés avec le Preflight web de multiACE."),
      "en": ("Don't move locked spools", "1 spool locked in multiACE", "not set", "Locked against eject (multiACE): the plans leave it in its lane.",
             EXP["en"], "Bed, flow (PA) and time-lapse: choices kept on the U1, shared with multiACE's web Preflight."),
      "de": ("Gesperrte Spulen nicht bewegen", "1 gesperrte Spule in multiACE", "nicht gesetzt",
             "Gegen Auswerfen gesperrt (multiACE): Die Pläne lassen sie in ihrem Slot.", EXP["de"],
             "Bett, Fluss (PA) und Zeitraffer: Auswahl auf der U1 gespeichert, geteilt mit dem Web-Preflight von multiACE."),
      "zh": ("不移动已锁定的料盘", "multiACE 中有 1 个锁定的料盘", "未设置", "已锁定退料（multiACE）：方案会把它留在原槽位。", None,
             "热床、流量（PA）和延时摄影：选择保存在 U1 上，与 multiACE 网页 Preflight 共用。")}
FR_WORDS = re.compile(r"verrouill|non définie|sous-type|bobine choisie|Vérifie que|gardés sur la U1|Bobine présente")
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh"):
        kl, n1, unset, lkt, subt, spn = W7[lang]
        pg = br.new_page(viewport={"width": 1220, "height": 1700}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url(d97, "m197_" + lang, lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(150)
        box = pg.evaluate("""()=>{var k=document.getElementById('kl'),l=k&&k.closest('label');
          return {has:!!k, on:k&&k.checked, txt:l?l.querySelector('span').childNodes[0].textContent:'', small:l?l.querySelector('small').textContent:'',
            tip:l?l.title:'', before:!!(l&&l.closest('.kl')&&l.closest('.kl').nextElementSibling&&l.closest('.kl').nextElementSibling.classList.contains('ph'))}}""")
        check(box["has"] and box["on"] and box["txt"] == kl and box["small"] == n1 and box["before"],
              "%s : case « %s » cochée au-dessus des plans (%s)" % (lang, box["txt"], box["small"]))
        check(lang == "fr" or (box["tip"] and not FR_WORDS.search(box["tip"])), "%s : bulle de la case traduite : %s" % (lang, box["tip"][:80]))
        lk = pg.evaluate("""()=>Array.from(document.querySelectorAll('#pmap .ejl')).map(x=>[x.closest('[data-sp]').dataset.sp,x.title])""")
        check(lk == [["0_1", lkt]], "%s : cadenas sur ACE 1 voie 2 seulement : %s" % (lang, lk))
        un = pg.evaluate("""()=>{var s=document.querySelector('#pmap [data-sp="1_0"]');var c=s&&s.closest('.slot');var n=c&&c.querySelector('.nm');return n?[n.textContent,n.title]:null}""")
        check(un and un[0] == unset and un[1] and (lang == "fr" or not FR_WORDS.search(un[1])),
              "%s : voie occupée sans matière : « %s » (%s)" % (lang, un and un[0], un and un[1][:60]))
        al = pg.eval_on_selector_all(".alerts li span", "a=>a.map(x=>x.textContent)")
        subs = [x for x in al if ("Silk" in x and "Matte" in x)]
        check(len(subs) == 1 and (subt is None or subs[0] == subt) and not FR_WORDS.search(subs[0] if lang != "fr" else ""),
              "%s : une alerte de sous-type (filament 1 seulement) : %s" % (lang, subs))
        check(not any("SnapSpeed" in x for x in al), "%s : même sous-type (SnapSpeed) : pas d'alerte" % lang)
        st = pg.eval_on_selector_all(".start .h2s", "a=>a.map(x=>x.textContent)")
        check(spn in st, "%s : « Au départ » : %s" % (lang, st))
        check(not errs, "%s : pas d'erreur JS %s" % (lang, errs[:2]))
        ov = pg.evaluate("""()=>{var e=document.getElementById('lk'),g=document.getElementById('go');if(!e||!g)return null;var a=e.getBoundingClientRect(),b=g.getBoundingClientRect();
          return {pos:getComputedStyle(e).position,w:a.width,over:!(a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top)}}""")
        check(ov and ov["pos"] == "static" and ov["w"] > 20 and not ov["over"], "%s : bouton « Regarder la U1 » intact, à côté de « Lancer » (%s)" % (lang, ov))
        if lang in ("fr", "en"):
            pg.screenshot(path="/home/claude/prive/test/shots/v0590_multiace197_%s.png" % lang, full_page=True)
        if lang == "fr":
            # case décochée : envoyé, fenêtre en attente, cases « Au départ » non envoyées gardées au recalcul
            pg.uncheck("#bed"); pg.evaluate("window.__p.length=0"); pg.click("#kl"); pg.wait_for_timeout(80)
            check(pg.evaluate("window.__p") == [{"a": "keep_locked", "on": False}] and pg.is_disabled("#go"),
                  "clic sur la case : demande au plugin, fenêtre en attente")
            snd = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
            snd({"type": "data", "data": {"name": "real.gcode", "loading": "Préparation avec le code multiACE de la U1…"}}); pg.wait_for_timeout(60)
            nd = copy.deepcopy(d97); nd["m197"]["keep"] = False; nd["prefs"]["bed"] = True
            snd({"type": "data", "data": nd}); pg.wait_for_timeout(150)
            check(pg.is_checked("#kl") is False and pg.is_checked("#bed") is False and not pg.is_disabled("#go"),
                  "plans recalculés : case décochée, « Calibration du plateau » laissée décochée comme avant le clic")
            lk2 = pg.eval_on_selector_all("#pmap .ejl", "a=>a.map(x=>x.title)")
            check(lk2 == ["Verrouillée contre l’éjection (multiACE)"], "réglage décoché : le cadenas ne promet plus rien : %s" % lk2)
            # U1 plus ancienne : rien de nouveau
            o = copy.deepcopy(d97); o["sp"] = None; o["m197"] = {}
            snd({"type": "data", "data": o}); pg.wait_for_timeout(150)
            un2 = pg.evaluate("""()=>{var s=document.querySelector('#pmap [data-sp="1_0"]');return s?s.closest('.slot').querySelector('.nm').textContent:null}""")
            check(pg.locator("#kl").count() == 0 and pg.locator("#pmap .ejl").count() == 0 and un2 == "vide"
                  and not any("sous-type" in x for x in pg.eval_on_selector_all(".alerts li span", "a=>a.map(x=>x.textContent)"))
                  and not any("gardés sur la U1" in x for x in pg.eval_on_selector_all(".start .h2s", "a=>a.map(x=>x.textContent)")),
                  "U1 plus ancienne : ni case, ni cadenas, ni alerte, ni note ; la voie reste « vide »")
            # un seul plan : pas de case
            one = copy.deepcopy(d97)
            for k_ in list(one["report"]["plans"]):
                if k_ != "loadout":
                    one["report"]["plans"].pop(k_)
            for k_ in list((one["report"].get("plans_reorder") or {})):
                if k_ != "loadout":
                    one["report"]["plans_reorder"].pop(k_)
            snd({"type": "data", "data": one}); pg.wait_for_timeout(150)
            check(pg.locator("#kl").count() == 0 and pg.locator("#pmap .ejl").count() == 1, "un seul plan : pas de case, le cadenas reste")
        pg.close()
        # mode guidé : la case à l'étape du plan
        gd = copy.deepcopy(d97); gd["view"] = "guide"
        pg = br.new_page(viewport={"width": 1100, "height": 1300}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url(gd, "m197g_" + lang, lang)); pg.wait_for_selector(".gd", timeout=8000)
        for _ in range(4):
            if pg.locator(".gbody [data-gplan]").count():
                break
            pg.click("#gnext"); pg.wait_for_timeout(100)
        check(pg.locator(".gbody [data-gplan]").count() > 1 and pg.locator(".gbody .kl #kl").count() == 1 and not errs,
              "%s : mode guidé, étape du plan : la case est sous les plans %s" % (lang, errs[:1]))
        if lang == "fr":
            pg.screenshot(path="/home/claude/prive/test/shots/v0590_multiace197_guide_fr.png", full_page=True)
        pg.close()
        if lang == "fr":
            # 0.59.0 (temps.py) : la bande envoyée avec l'impression porte la durée estimée par la U1 pour le plan
            pg = br.new_page(viewport={"width": 1220, "height": 1700}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(url(d97, "m197s_fr", "fr")); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(150)
            pg.evaluate("window.__p.length=0"); pg.click("#go"); pg.wait_for_timeout(150)
            pm = [m for m in pg.evaluate("window.__p") if m.get("a") == "print"]
            rp = d97["report"]
            est = {round(((q.get(pm[0]["plan"]) or {}).get("estimate") or {}).get("total_s") or 0)
                   for q in (rp.get("plans") or {}, rp.get("plans_reorder") or {})} if pm else set()
            t_ = ((pm[0].get("strip") or {}).get("t")) if pm else None
            check(pm and t_ and t_ >= 60 and t_ in est and not errs,
                  "« Lancer » : la bande envoyée porte la durée estimée par la U1 pour le plan %s (%s s)" % (pm and pm[0]["plan"], t_))
            pg.close()

    # ------------------------------------------------------------ 5. panneau
    FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
    FIX["printer_state"] = "ready"
    F97 = copy.deepcopy(FIX); F97["eject_lock"] = ["0_1"]
    s3 = F97["aces"][0]["slots"][3]; s3.update(material="", color="", source="unknown", subtype="")
    P7 = {"fr": ("non définie", "Bobine présente, matière non définie : clique pour la renseigner.", "Verrouillée contre l’éjection (multiACE)"),
          "en": ("not set", "Spool present, material not set: click to set it.", "Locked against eject (multiACE)"),
          "de": ("nicht gesetzt", "Spule vorhanden, Material nicht gesetzt: klicken, um es festzulegen.", "Gegen Auswerfen gesperrt (multiACE)"),
          "zh": ("未设置", "料盘在位，但未设置材料：点击进行设置。", "已锁定退料（multiACE）")}
    for lang in ("fr", "en", "de", "zh"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/m197_panel_%s.html" % lang, "w").write(h if lang == "fr" else mb.i18n_page(h))
        for compact in (False, True):
            pg = br.new_page(viewport={"width": 340, "height": 900}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto("file:///home/claude/testdata/m197_panel_%s.html" % lang); pg.wait_for_timeout(150)
            send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
            send({"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": compact, "auto_home": True, "folds": {}, "progress": True})
            send({"command": "state", "state": F97, "host": "127.0.0.1:1"}); pg.wait_for_timeout(200)
            r = pg.evaluate("""()=>{var o={};document.querySelectorAll('#map .tray .spw').forEach(function(s){var c=s.closest('.slot'),l=s.querySelector('.ejl');
              o[s.dataset.sp]={nm:c.querySelector('.nm').textContent,tip:s.title,lk:l?l.title:null,lkw:l?l.getBoundingClientRect().width:0}});return o}""")
            un_, tip_, lkt_ = P7[lang]
            check(r.get("0_3", {}).get("nm") == un_ and r["0_3"]["tip"] == tip_, "%s%s : panneau : voie sans matière : « %s » (%s)"
                  % (lang, " compact" if compact else "", r.get("0_3", {}).get("nm"), r.get("0_3", {}).get("tip")))
            check(r.get("0_1", {}).get("lk") == lkt_ and [k for k, v in r.items() if v["lk"]] == ["0_1"],
                  "%s%s : panneau : cadenas sur la voie 2 seulement (%s, %.0f px)" % (lang, " compact" if compact else "", r.get("0_1", {}).get("lk"), r.get("0_1", {}).get("lkw", 0)))
            check(r.get("0_0", {}).get("nm") not in (un_, "vide", "empty") and not errs, "%s : les autres voies comme avant %s" % (lang, errs[:1]))
            if lang == "fr" and not compact:
                top = pg.evaluate("()=>document.querySelector('#map .tray').getBoundingClientRect().top+scrollY")
                pg.screenshot(path="/home/claude/prive/test/shots/v0590_panneau_fr.png", clip={"x": 0, "y": max(0, top - 150), "width": 340, "height": 300})
            if lang == "fr" and compact:
                old = copy.deepcopy(FIX); old["aces"][0]["slots"][3].update(material="", color="", source="unknown", subtype="")
                send({"command": "state", "state": old, "host": "127.0.0.1:1"}); pg.wait_for_timeout(150)
                r2 = pg.evaluate("""()=>{var s=document.querySelector('#map [data-sp="0_3"]');return [s.closest('.slot').querySelector('.nm').textContent,document.querySelectorAll('#map .ejl').length]}""")
                check(r2[0] != "non définie" and r2[1] == 0, "panneau, U1 plus ancienne (pas d'eject_lock) : comme avant (%s)" % r2[0])
            pg.close()
    br.close()

mb._LANG["v"] = "fr"
srv.shutdown()
print("ÉCHECS :", fails)
sys.exit(1 if fails else 0)
