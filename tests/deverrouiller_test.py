"""0.72.2 (deverrouiller.py, ticket 73) : bouton « Déverrouiller » de la fiche d'une bobine verrouillée dans multiACE.
Fausse U1 qui garde ses verrous (comme cmd_ACE_SET_EJECT_LOCK), vrai panneau dans Chromium relié au vrai code Python."""
import copy, importlib.util, json, os, sys, tempfile, threading, time, types, http.server
SRC = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/prive/multiace_bridge_any.py"
SHOTS = os.environ.get("SHOTS")
S0 = tempfile.mkdtemp()
ui = types.SimpleNamespace(NotificationLevel=types.SimpleNamespace(RegularNotificationLevel="R", WarningNotificationLevel="W"),
                           push_notification=lambda *a: None)
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0), ui=ui))
sp = importlib.util.spec_from_file_location("mb", SRC); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
from playwright.sync_api import sync_playwright
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1

FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
FIX["printer_state"] = "ready"
U = {"lock": {"0_1", "0_3"}, "sent": [], "ps": "ready", "fail": False}
FIX["aces"][0]["slots"][3].update(state="empty", source="empty", material="", color="")
def state():
    s = copy.deepcopy(FIX); s["printer_state"] = U["ps"]
    if U["lock"] is not None: s["eject_lock"] = sorted(U["lock"])
    return s
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def j(self, o, code=200):
        b = json.dumps(o).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        self.j(state() if self.path.split("?")[0].endswith("/api/state") else {"error": "no"}, 200 if "/api/state" in self.path else 404)
    def do_POST(self):
        m = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        if not self.path.endswith("/api/macro"): return self.j({"error": "no"}, 404)
        U["sent"].append((m["name"], m["args"]))
        if U["fail"]: return self.j({"detail": "Unknown command"}, 500)
        if m["name"] == "ACE_SET_EJECT_LOCK":
            k = "%d_%d" % (m["args"]["ACE"], m["args"]["SLOT"])
            (U["lock"].add if m["args"].get("LOCK", 1) else U["lock"].discard)(k)
        self.j({"ok": True})
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
HOST = "127.0.0.1:%d" % srv.server_port
st = mb.load_settings(); st["host"] = HOST; mb.save_settings(st)
mb.effective_host = lambda: HOST
P = mb._PANEL
posts = []
P._post = lambda d: posts.append(json.loads(json.dumps(d)))
def wait_for(pred, t=8):
    end = time.time() + t
    while time.time() < end:
        if pred(): return True
        time.sleep(0.05)
    return False
done = lambda: [p for p in posts if p.get("command") == "done"]

# 1. Python : valeurs douteuses ignorées
for bad in ({}, {"ace": "x", "slot": 1}, {"ace": 0, "slot": 9}, {"ace": -1, "slot": 0}, {"ace": 0, "slot": None}):
    P.on_message(dict({"command": "unlock"}, **bad))
time.sleep(0.4)
check(not U["sent"], "valeurs douteuses : rien envoyé")

# 2. panneau
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
BTN = '#sheet button[data-act="unlock"]'
WORDS = {"fr": ("Déverrouiller", "Verrouillée contre l’éjection dans multiACE."), "en": ("Unlock", "Locked against eject in multiACE."),
         "de": ("Entsperren", "In multiACE gegen Auswerfen gesperrt."), "zh": ("解锁", "已在 multiACE 中锁定退料。"),
         "es": ("Desbloquear", "Bloqueada contra la expulsión en multiACE."), "it": ("Sblocca", "Bloccata contro l’espulsione in multiACE."),
         "ja": ("ロック解除", "multiACE で排出ロック中。")}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang, (word, line) in WORDS.items():
        mb._LANG["v"] = lang
        U.update(lock={"0_1", "0_3"}, ps="ready", fail=False); U["sent"].clear(); posts.clear()
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        f = os.path.join(S0, lang + ".html"); open(f, "w", encoding="utf-8").write(mb.i18n_page(h))
        pg = br.new_page(viewport={"width": 340, "height": 900}, device_scale_factor=2); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file://" + f); pg.wait_for_timeout(150)
        send = lambda m: (pg.evaluate("m=>window.__h.forEach(f=>f(m))", m), pg.wait_for_timeout(120))
        show = lambda: send({"command": "state", "state": state(), "host": HOST})
        pick = lambda k: (pg.click('#map [data-sp="%s"]' % k), pg.wait_for_timeout(120))
        send({"command": "prefs", "host": HOST, "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
        show(); pick("0_0")
        check(pg.locator(BTN).count() == 0, lang + " : bobine sans verrou : pas de bouton")
        pick("0_1")
        check(pg.locator(BTN).count() == 1 and pg.inner_text(BTN).strip() == word and line in pg.inner_text("#sheet .ulk"), "%s : bobine verrouillée : « %s », « %s »" % (lang, line, word))
        fit = pg.evaluate("()=>{var u=document.querySelector('.ulk'),b=u.querySelector('button').getBoundingClientRect(),r=u.getBoundingClientRect();return b.right<=r.right+1&&document.documentElement.scrollWidth<=innerWidth}")
        check(fit, lang + " : tient dans le panneau")
        if SHOTS and lang in ("fr", "es"): pg.screenshot(path=os.path.join(SHOTS, "deverrouiller_%s.png" % lang))
        pg.evaluate("window.__p=[]"); pg.click(BTN); pg.wait_for_timeout(80)
        check(not [m for m in pg.evaluate("window.__p") if m.get("command") == "unlock"], lang + " : premier clic : à confirmer")
        pg.click(BTN); pg.wait_for_timeout(80)
        ms = [m for m in pg.evaluate("window.__p") if m.get("command") == "unlock"]
        check(ms == [{"command": "unlock", "ace": 0, "slot": 1}], lang + " : second clic : %s" % ms)
        P.on_message(ms[0] if ms else {})
        check(wait_for(done) and U["sent"] == [("ACE_SET_EJECT_LOCK", {"ACE": 0, "SLOT": 1, "LOCK": 0})] and done()[-1]["ok"], "%s : une seule commande, aucune éjection (%s) « %s »" % (lang, U["sent"], mb.tr(done()[-1]["text"]) if done() else None))
        check(U["lock"] == {"0_3"}, lang + " : verrou enlevé, l'autre gardé")
        if done(): send(done()[-1])
        show()
        check(pg.locator(BTN).count() == 0 and pg.locator('#map [data-sp="0_1"] .ejl').count() == 0 and pg.locator('#map [data-sp="0_3"] .ejl').count() == 1, lang + " : cadenas et bouton partis, l'autre cadenas reste")
        pick("0_3")
        check(pg.locator(BTN).count() == 1, lang + " : slot vide verrouillé : bouton aussi")
        U["ps"] = "printing"; show()
        check(pg.locator(BTN).is_enabled(), lang + " : permis pendant une impression (rien ne bouge)")
        U["lock"] = None; U["ps"] = "ready"; show()
        check(pg.locator(BTN).count() == 0 and not errs, "%s : ancien multiACE sans verrou : pas de bouton %s" % (lang, errs[:1]))
        pg.close()
    br.close()
mb._LANG["v"] = "fr"

# 3. pendant une impression, puis refus de la U1
U.update(lock={"1_2"}, ps="printing"); U["sent"].clear(); posts.clear()
P.on_message({"command": "unlock", "ace": 1, "slot": 2})
check(wait_for(done) and done()[-1]["ok"] and U["lock"] == set(), "pendant une impression : verrou enlevé")
U.update(lock={"1_2"}, ps="ready", fail=True); posts.clear()
P.on_message({"command": "unlock", "ace": 1, "slot": 2})
check(wait_for(done) and not done()[-1]["ok"], "la U1 refuse : dit dans le panneau (%s)" % (done() and done()[-1]["text"]))
srv.shutdown()
print("ÉCHECS :", fails)
sys.exit(1 if fails else 0)
