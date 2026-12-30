"""0.70.4 : G-code effacé du PC après l'envoi (nettoyage_envoi.py).
Aucune vraie U1 : fausse U1 locale (u1code_test), vrai code de la U1 1.94 pour la fenêtre d'impression, pages dans Chrome.
1. clean_after_send : option décochée / cochée, copie remplacée entre-temps, copie de la fenêtre sans multiACE,
   fichier d'OrcaSlicer jamais touché ;
2. fenêtre « Preflight de la U1 » : Lancer, Envoyer sans lancer, Mettre en file, « Ouvrir dans le Preflight multiACE »,
   renvoi au Preflight (code de la U1 en échec) ; envoi raté, annulé : rien d'effacé ; nouvelle tranche pendant
   l'envoi : gardée ; deuxième envoi en cours : fichiers de travail gardés ; G-code effacé : message clair ;
3. fenêtre « U1 sans multiACE » : copie effacée (option), à la fermeture, vieilles copies ; fichier d'OrcaSlicer gardé ;
4. étape de tranchage (code de la U1 décoché) et « renvoyer le dernier G-code » ;
5. pages (7 langues) : option dans Options, message de fin traduit ; Bienvenue 0.70.4 ; rien de caché."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, hashlib, json, os, re, shutil, subprocess, sys, tempfile, threading, time, types, urllib.parse
os.environ["MB_NO_ZIP"] = "1"
src = open("/home/claude/prive/test/u1code_test.py").read()
exec(src.split('ALL = {"bed": True, "flow": True, "cam": True}')[0])
from playwright.sync_api import sync_playwright

fails = 0
def check(c_, m):
    global fails
    print(("PASS " if c_ else "FAIL ") + m, flush=True)
    fails += 0 if c_ else 1
def wait(f, t=20.0):
    end = time.time() + t
    while time.time() < end:
        if f(): return True
        time.sleep(0.05)
    return False
def md5f(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
def setopt(v):
    st = mb.load_settings(); st["delete_after_send"] = v; mb.save_settings(st)

WORK = tempfile.mkdtemp(prefix="nettoyage_")
SD = mb.storage_dir(); U1RUN = os.path.join(SD, "u1run"); LAST, META = mb.last_gcode_paths()
def work_files():
    return sorted(n for n in ("a.gcode", "b.gcode", "c.gcode") if os.path.exists(os.path.join(U1RUN, n)))
def make_work():
    os.makedirs(U1RUN, exist_ok=True)
    for n in ("a.gcode", "b.gcode", "c.gcode"):
        open(os.path.join(U1RUN, n), "w").write("; travail\n")
ORCA = os.path.join(WORK, "OrcaExport.gcode"); shutil.copy(g, ORCA)          # « fichier d'OrcaSlicer »
OMD5 = md5f(ORCA)

# ---------------------------------------------------------------- 1. clean_after_send
check("delete_after_send" in mb.SETUP_OPTS and mb.load_settings().get("delete_after_send") is False,
      "option « Effacer le G-code du PC après l'envoi » dans les réglages, décochée par défaut")
mb.keep_last_gcode(ORCA, "Dragon.gcode"); make_work(); k = mb.kept_stamp(LAST, "Dragon.gcode")
check(k is not None and k == mb.last_gcode_info()["ts"], "copie gardée reconnue (nom, taille, horodatage)")
check(mb.kept_stamp(LAST, "Autre.gcode") is None and mb.kept_stamp(g, "Dragon.gcode") == k, "autre nom : pas reconnue ; même taille ailleurs : reconnue")
r = mb.clean_after_send(k)
check(r == "" and not work_files() and os.path.exists(LAST) and os.path.exists(META), "option décochée : fichiers de travail effacés, copie gardée, pas de message")
setopt(True); make_work()
r = mb.clean_after_send(k, work=False)
check(r == " G-code effacé du PC." and not os.path.exists(LAST) and not os.path.exists(META) and work_files() == ["a.gcode", "b.gcode", "c.gcode"],
      "option cochée : copie et last.json effacés, message « G-code effacé du PC. » ; work=False : fichiers de travail gardés")
check(os.path.exists(ORCA) and md5f(ORCA) == OMD5, "fichier d'OrcaSlicer jamais touché")
mb.keep_last_gcode(ORCA, "Dragon.gcode"); k1 = mb.last_gcode_info()["ts"]; time.sleep(0.01)
mb.keep_last_gcode(g, "Nouveau.gcode")
r = mb.clean_after_send(k1)
check(r == "" and os.path.exists(LAST) and mb.last_gcode_info()["name"] == "Nouveau.gcode",
      "nouvelle tranche pendant l'envoi : la nouvelle copie n'est pas effacée")
check(mb.clean_after_send(None) == "" and os.path.exists(LAST), "copie inconnue (pas gardée au départ) : rien d'effacé")
nc = os.path.join(tempfile.gettempdir(), "multiace_bridge_noma_%d.gcode" % os.getpid()); shutil.copy(ORCA, nc)
check(mb.is_noma_copy(nc) and not mb.is_noma_copy(ORCA) and not mb.is_noma_copy(os.path.join(WORK, "multiace_bridge_noma_1.gcode")),
      "copie de la fenêtre sans multiACE reconnue seulement dans le dossier temporaire, avec son nom")
r = mb.clean_after_send(None, extra=ORCA, work=False)
check(r == "" and os.path.exists(ORCA), "fichier d'OrcaSlicer passé par erreur : pas effacé")
r = mb.clean_after_send(None, extra=nc, work=False)
check(r == " G-code effacé du PC." and not os.path.exists(nc), "copie de la fenêtre sans multiACE effacée (option)")
setopt(False)
r = mb.clean_after_send(None, extra=ORCA)
check(r == "" and os.path.exists(ORCA), "option décochée : rien d'autre que les fichiers de travail")

# ---------------------------------------------------------------- 2. fenêtre « Preflight de la U1 »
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
SRC.clear(); SRC.update(_git_src("v1.94")); LIVE.clear(); LIVE.update(LIVE_NOW); mb._u1code.update(sha=None)
class FW:
    def __init__(s): s.posts = []
    def post(s, d): s.posts.append(json.loads(json.dumps(d)))
    def is_open(s): return True
W.__dict__.pop("_reply", None)
UPS = []
_post0 = H.do_POST
def _post_count(self):
    if self.path.startswith("/server/files/upload"):
        if RF.get("refuse"):
            n = int(self.headers.get("Content-Length") or 0); self.rfile.read(n)
            return self._j(500, {"error": {"code": 500, "message": "disque plein"}})
        UPS.append(self.path)
    return _post0(self)
RF = {}
H.do_POST = _post_count
mb.origin_of = (lambda f: (lambda h: "http://" + h if h == host else f(h)))(mb.origin_of)

def new_job(name="Dragon.gcode", src_=None):
    mb.keep_last_gcode(src_ or g, name)
    sent.clear(); W.window = FW()
    W.start(LAST, name, host, delay=0)
    wait(lambda: sent and (sent[-1].get("report") or sent[-1].get("error")), 90)
    return sent[-1] if sent else {}
d0 = new_job()
check(bool(d0.get("report")), "fenêtre : rapport calculé par le code de la U1 1.94 sur la copie gardée")
plan = next(k for k in ("slicer", "optimize", "layer") if (d0["report"]["plans"].get(k) or {}).get("feasible"))
SEEN = {}
_prep0 = mb.u1_prepare
def _prep_spy(*a, **k):
    r_ = _prep0(*a, **k); SEEN["work"] = work_files(); SEEN["final"] = r_
    if SEEN.get("hook"): SEEN.pop("hook")()
    return r_
mb.u1_prepare = _prep_spy
def go(how, active=0):
    W.window = FW(); W._busy = True; W._cancel.clear(); W._upst = None; SEEN.pop("work", None); UPS.clear()
    W._active = active
    W._print_busy(plan, {"bed": True, "flow": False, "cam": False}, None, how)
    W._active = 0
    rp = [(x["ok"], x["text"]) for x in W.window.posts if x.get("type") == "done"]
    return rp[-1] if rp else (None, "")

for how in ("print", "upload", "queue"):
    setopt(False); new_job()
    ok_, t_ = go(how)
    check(ok_ is True and SEEN.get("work") and not work_files() and os.path.exists(LAST) and "effacé du PC" not in t_,
          "option décochée, « %s » : fichiers de travail %s effacés après l'envoi, copie gardée (%r)" % (how, SEEN.get("work"), t_[:60]))
    setopt(True); new_job()
    ok_, t_ = go(how)
    check(ok_ is True and UPS and not work_files() and not os.path.exists(LAST) and not os.path.exists(META)
          and " G-code effacé du PC." in t_, "option cochée, « %s » : envoyé, copie effacée, message %r" % (how, t_[-70:]))
    if how == "print":
        ok2, t2 = go("print")
        check(ok2 is False and t2 == mb.GONE_TXT and not UPS, "nouvel envoi depuis la même fenêtre : « %s », rien envoyé" % t2)
        sent.clear(); W.start(LAST, "Dragon.gcode", host, delay=0)
        check(wait(lambda: sent and sent[-1].get("error"), 20) and sent[-1]["error"] == mb.GONE_TXT, "« Recharger » : même message clair")
check(os.path.exists(ORCA) and md5f(ORCA) == OMD5, "fichier d'OrcaSlicer intact après tous les envois")

setopt(True); new_job(); RF["refuse"] = True
ok_, t_ = go("print"); RF.pop("refuse")
check(ok_ is False and os.path.exists(LAST) and work_files() and "effacé" not in t_, "envoi raté (U1 refuse) : rien d'effacé (%r)" % t_[:80])
new_job(); SEEN["hook"] = lambda: W._cancel.set()
ok_, t_ = go("print")
check(t_ == "Envoi annulé : rien n'a été lancé sur la U1." and os.path.exists(LAST) and work_files() and not UPS,
      "envoi annulé : rien d'effacé, rien envoyé")
new_job(); SEEN["hook"] = lambda: (time.sleep(0.01), mb.keep_last_gcode(ORCA, "Suivant.gcode"))
ok_, t_ = go("print")
check(ok_ is True and os.path.exists(LAST) and mb.last_gcode_info()["name"] == "Suivant.gcode" and md5f(LAST) == OMD5 and "effacé" not in t_,
      "tranche suivante faite pendant l'envoi : sa copie reste (nom %s)" % (mb.last_gcode_info() or {}).get("name"))
new_job()
ok_, t_ = go("print", active=1)
check(ok_ is True and work_files() and not os.path.exists(LAST), "autre envoi en cours dans la fenêtre : fichiers de travail gardés, copie effacée")
mb.u1_prepare = _prep0

INB = []
_open0 = mb.MultiAce._open
class _R:
    def __enter__(s): return s
    def __exit__(s, *a): return False
    def read(s): return b'{"ok": true}'
def _fake_open(self, method, path, data=None, headers=None, timeout=None):
    if path == "/preflight/inbox":
        INB.append(path); return _R()
    return _open0(self, method, path, data=data, headers=headers, timeout=timeout)
mb.MultiAce._open = _fake_open
new_job(); W.window = FW(); INB.clear()
W._to_preflight()
rp = [x for x in W.window.posts if x.get("type") == "done"]
check(INB and rp and rp[-1]["ok"] and rp[-1]["text"] == "Fichier d'origine envoyé au Preflight multiACE. G-code effacé du PC."
      and not os.path.exists(LAST), "« Ouvrir dans le Preflight multiACE » : envoyé, copie effacée (%r)" % (rp[-1]["text"] if rp else None))
W._to_preflight()
check(W.window.posts[-1]["text"] == mb.GONE_TXT and len(INB) == 1, "deuxième fois : message clair, rien envoyé")
new_job(); sent.clear(); INB.clear()
W._fallback(W.job, "Vérification : x.")
check(INB and sent and sent[-1].get("banner") and not os.path.exists(LAST), "code de la U1 en échec → Preflight de multiACE : copie effacée après l'envoi")
setopt(False); new_job(); INB.clear(); W.window = FW(); W._to_preflight()
check(os.path.exists(LAST) and W.window.posts[-1]["text"] == "Fichier d'origine envoyé au Preflight multiACE.", "option décochée : copie gardée")

# ---------------------------------------------------------------- 3. fenêtre « U1 sans multiACE »
N = mb._NOMAW; N._open = lambda: None
_uq0, _ms0 = mb.u1_query, mb.moon_script
mb.u1_query = lambda h, objs, **k: {"print_stats": {"state": "standby"}}
mb.moon_script = lambda *a, **k: None
NP = []
N._post = lambda m: NP.append(m)
old = os.path.join(tempfile.gettempdir(), "multiace_bridge_noma_99999.gcode"); open(old, "w").write("vieux")
os.utime(old, (time.time() - 13 * 3600, time.time() - 13 * 3600))
young = os.path.join(tempfile.gettempdir(), "multiace_bridge_noma_99998.gcode"); open(young, "w").write("récent")
def noma_job(name="Noma.gcode"):
    mb.keep_last_gcode(ORCA, name); N.start(ORCA, name, host); N.window = object(); return N.job["path"]     # fenêtre ouverte
p_ = noma_job()
check(mb.is_noma_copy(p_) and os.path.exists(p_) and not os.path.exists(old) and os.path.exists(young),
      "ouverture : copie de travail faite ; copie de plus de 12 h effacée, copie récente (autre OrcaSlicer) gardée")
setopt(True); NP.clear(); UPS.clear()
N._send({"a": "send", "start": False})
rs = [m for m in NP if m.get("type") == "result"]
check(rs and rs[-1]["ok"] and rs[-1]["text"].endswith(" G-code effacé du PC.") and UPS and not os.path.exists(p_) and not os.path.exists(LAST)
      and os.path.exists(ORCA), "option cochée : envoyé, copie de la fenêtre et copie gardée effacées, fichier d'OrcaSlicer gardé (%r)" % (rs[-1]["text"] if rs else None))
NP.clear(); UPS.clear(); N._send({"a": "send", "start": False})
check(NP and NP[-1]["ok"] is False and NP[-1]["text"] == mb.GONE_TXT and not UPS, "renvoyer depuis la même fenêtre : message clair")
setopt(False); p_ = noma_job(); NP.clear(); N._send({"a": "send", "start": True})
check(NP[-1]["ok"] and NP[-1]["text"] == "Impression lancée." and os.path.exists(p_) and os.path.exists(LAST), "option décochée : rien effacé à l'envoi %r" % (NP[-1:],))
N.window = object(); N._closed()
check(not os.path.exists(p_) and os.path.exists(LAST) and os.path.exists(ORCA), "fenêtre fermée : sa copie de travail effacée (copie gardée et fichier d'OrcaSlicer restent)")
p_ = noma_job(); N._busy = True; N._closed()
check(os.path.exists(p_), "fenêtre fermée pendant un envoi : copie gardée tant que l'envoi la lit")
N._busy = False; NP.clear(); N._send({"a": "send", "start": False})
check(NP[-1]["ok"] and not os.path.exists(p_), "… puis effacée à la fin de cet envoi")
setopt(True); N.job = {"path": ORCA, "name": "Orca.gcode", "host": host, "kept": None}; NP.clear()
N._send({"a": "send", "start": False}); N._closed()
check(NP[-1]["ok"] and os.path.exists(ORCA) and md5f(ORCA) == OMD5, "copie impossible (fichier d'OrcaSlicer utilisé tel quel) : jamais effacé")
RF["refuse"] = True; p_ = noma_job(); NP.clear(); N._send({"a": "send", "start": False}); RF.pop("refuse")
check(NP[-1]["ok"] is False and os.path.exists(p_) and os.path.exists(LAST), "envoi raté : rien d'effacé %r %s %s" % (NP[-1:], os.path.exists(p_), os.path.exists(LAST)))
mb.u1_query, mb.moon_script = _uq0, _ms0
for f_ in (young, p_):
    try: os.remove(f_)
    except OSError: pass

# ---------------------------------------------------------------- 4. étape de tranchage, « renvoyer le dernier G-code »
orca_ns = sys.modules["orca"]
orca_ns.ExecutionResult = types.SimpleNamespace(success=lambda *a: ("success",) + a, failure=lambda *a: ("failure",) + a, skipped=lambda *a: ("skipped",) + a)
orca_ns.PluginResult = types.SimpleNamespace(RecoverableError="R", FatalError="F")
orca_ns.slicing.Step = types.SimpleNamespace(psGCodePostProcess="pp")
_th0, _uk0 = mb.target_host, mb.u1_kind
mb.target_host = lambda ctx=None: host; mb.u1_kind = lambda h: "multiace"
st = mb.load_settings(); st["u1_code"] = False; st["popup"] = False; mb.save_settings(st)
pipe = mb.SendToPreflight(); pipe.get_config = lambda: "{}"
setopt(True); mb._recent_sends.clear(); INB.clear()
r = pipe.execute(types.SimpleNamespace(step="pp", gcode_path=ORCA, host="File", output_name="Pipe.gcode", config_value=lambda k: ""))
check(r[0] == "success" and INB and not os.path.exists(LAST) and os.path.exists(ORCA) and md5f(ORCA) == OMD5,
      "étape de tranchage (code de la U1 décoché) : envoyé au Preflight, copie effacée, fichier d'OrcaSlicer gardé %s" % (r[:2],))
RL = mb.ResendLast()
r = RL.execute()
check(r[0] == "skipped" and r[1] == mb.NOKEEP_TXT, "« renvoyer le dernier G-code » : %r" % (r[1:],))
setopt(False); mb.keep_last_gcode(ORCA, "Encore.gcode"); INB.clear(); r = RL.execute()
check(r[0] == "success" and INB and os.path.exists(LAST), "option décochée : renvoyé, copie gardée")
setopt(True); INB.clear(); r = RL.execute()
check(r[0] == "success" and INB and not os.path.exists(LAST), "option cochée : renvoyé une fois, puis copie effacée")
setopt(False); os.path.exists(LAST) or None; r = RL.execute()
check(r[0] == "skipped" and r[1] == "Aucun G-code garde pour l'instant.", "option décochée sans copie : message d'avant")
st = mb.load_settings(); st["u1_code"] = True; st["popup"] = True; mb.save_settings(st)
mb.target_host, mb.u1_kind = _th0, _uk0; mb.MultiAce._open = _open0

# ---------------------------------------------------------------- 5. pages
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
def url(html, dd, nm, lang):
    mb._LANG["v"] = lang
    h_ = html.replace("<head>", "<head>" + FAKE, 1)
    if dd is not None:
        h_ = h_.replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(mb.i18n_page(h_))
    mb._LANG["v"] = "fr"
    return "file:///home/claude/testdata/%s.html" % nm
ns = {}; exec(open("/home/claude/prive/nettoyage_envoi.py").read(), ns)
OPT = {"fr": ns["OPT_TXT"][0], "en": ns["NEXT_EN"][ns["OPT_TXT"][0]], "de": ns["NEXT_DE"][ns["OPT_TXT"][0]], "zh": ns["NEXT_ZH"][ns["OPT_TXT"][0]],
       "es": ns["NEXT_ES"][ns["OPT_TXT"][0]], "it": ns["NEXT_IT"][ns["OPT_TXT"][0]], "ja": ns["NEXT_JA"][ns["OPT_TXT"][0]]}
CL = {"fr": ns["CLEANED_TXT"], "en": ns["NEXT_EN"][ns["CLEANED_TXT"]], "de": ns["NEXT_DE"][ns["CLEANED_TXT"]], "zh": ns["NEXT_ZH"][ns["CLEANED_TXT"]],
      "es": ns["NEXT_ES"][ns["CLEANED_TXT"]], "it": ns["NEXT_IT"][ns["CLEANED_TXT"]], "ja": ns["NEXT_JA"][ns["CLEANED_TXT"]]}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh", "es", "it", "ja"):
        dd = {"lang": lang, "langs": ["auto", "fr", "en"], "u1s": [{"host": "192.168.1.20", "name": "Atelier"}],
              "opts": dict({k: True for k in mb.SETUP_OPTS}, delete_after_send=False), "camera": "off", "screen": "off", "seen": True,
              "fresh": [], "mode": "options", "sounds": {"done": "", "err": ""}, "snd_src": {"done": "fanfare", "err": "trombone"}, "watch_skip": []}
        pg = br.new_page(viewport={"width": 640, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url(mb.DEPART_PAGE.replace("__VERSION__", mb.VERSION), dd, "net_opt_" + lang, lang)); pg.wait_for_timeout(250)
        box = pg.evaluate("(()=>{var i=document.querySelector('[data-o=delete_after_send]');return i?[i.checked,i.closest('label').innerText]:null})()")
        check(box and box[0] is False and OPT[lang] in box[1] and (lang == "fr" or "g-code" in box[1].lower() and "Bridge" in box[1]),
              lang + " : option « %s » dans Options, décochée" % OPT[lang])
        if lang in ("fr", "en"):
            pg.locator("[data-o=delete_after_send]").evaluate("i=>i.closest('label').scrollIntoView()")
            pg.locator("[data-o=delete_after_send]").evaluate("i=>i.closest('label').style.outline='2px solid #22B3A5'")
            pg.locator("[data-o=delete_after_send] >> xpath=ancestor::label").screenshot(path="/home/claude/prive/test/shots/v0704_option_%s.png" % lang)
        pg.click("[data-o=delete_after_send]"); pg.evaluate("window.__p.length=0"); pg.click("#save"); pg.wait_for_timeout(100)
        sv = [m_ for m_ in pg.evaluate("window.__p") if m_.get("a") == "save"]
        check(sv and (sv[-1].get("opts") or {}).get("delete_after_send") is True, lang + " : cochée puis « Enregistrer » → delete_after_send: true")
        check(not errs, lang + " : Options sans erreur JS %s" % errs[:2])
        pg.close()
        # message de fin dans la fenêtre d'impression
        pg = br.new_page(viewport={"width": 1220, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        dw = copy.deepcopy(d0); dw["view"] = "pro"
        pg.goto(url(mb.U1_PAGE, dw, "net_win_" + lang, lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000)
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "done", "ok": True, "final": True,
                    "text": "Impression lancée avec le plan « Comme tranché ». G-code effacé du PC."}); pg.wait_for_timeout(300)
        mt = pg.evaluate("(document.querySelector('.bar .msg')||{}).textContent||''")
        check(mt.rstrip().endswith(CL[lang]) and (lang == "fr" or "effacé" not in mt), lang + " : message de fin %r" % mt[-60:])
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "done", "ok": False, "text": mb.GONE_TXT}); pg.wait_for_timeout(300)
        mt2 = pg.evaluate("(document.querySelector('.bar .msg')||{}).textContent||''")
        check(mt2 and (mt2 == mb.GONE_TXT if lang == "fr" else "effacé" not in mt2 and "OrcaSlicer" in mt2), lang + " : G-code effacé : %r" % mt2[:70])
        check(not errs, lang + " : fenêtre sans erreur JS %s" % errs[:2])
        pg.close()
    br.close()
for lang, exp in (("en", "No G-code kept: the “Delete the G-code from the PC after sending” option is on."),
                  ("de", "Kein G-Code gespeichert: Die Option „G-Code nach dem Senden vom PC löschen“ ist aktiv.")):
    mb._LANG["v"] = lang; got = mb.tr(mb.NOKEEP_TXT); mb._LANG["v"] = "fr"
    check(got == exp or (lang == "de" and "G-Code" in got and "kept" not in got), lang + " : « renvoyer le dernier G-code » traduit %r" % got)
code = open("/home/claude/prive/multiace_bridge_any.py", encoding="utf-8").read()
acc = code.split('<div id="acc" class="acc"', 1)[1][:3500]
check(mb.VERSION in ("0.70.4", "0.70.5", "0.71.0", "0.71.1", "0.71.3", "0.72.0", "0.72.1", "0.72.2") and "<li>Nouvelle option : effacer le G-code du PC après l’envoi (Options).</li>" in acc, "Bienvenue 0.70.4 : nouvelle option annoncée")
part = code.split("# --------------------------------------------------------------------------- 0.70.4 : G-code effacé du PC après l'envoi", 1)[1][:6000]
for b_ in ("b64decode", "zlib", "marshal", "exec(", "eval(", "shutil.rmtree", "subprocess"):
    check(b_ not in part, "pas de %s dans le nettoyage (rien de caché, pas d'effacement de dossier)" % b_)
check(os.path.exists(ORCA) and md5f(ORCA) == OMD5, "fin : fichier d'OrcaSlicer toujours intact")
shutil.rmtree(WORK, ignore_errors=True)
print("\n%d échec(s)" % fails)
sys.exit(1 if fails else 0)
