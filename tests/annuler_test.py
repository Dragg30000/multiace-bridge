"""0.69.8 : bouton « ✕ Annuler » pendant l'envoi, et une U1 lente n'est plus une « mauvaise adresse » (annuler_envoi.py).
Aucune vraie U1 : fausse U1 locale servant le vrai code de multiACE, pages dans Chrome.
1. send_gcode : annulé avant d'envoyer (rien ne part), au milieu (connexion coupée, la U1 n'a qu'un morceau, pas de
   réponse attendue), sans annulation (inchangé) ;
2. fenêtre (Python) : « Annuler » pendant la préparation (Lancer / Envoyer sans lancer / Mettre en file) : rien n'est
   envoyé (ni fichier, ni préférences de lancement, ni file) ; pendant l'envoi : coupé, message, puis un nouvel envoi
   marche ; « Annuler » hors envoi ignoré ;
3. panneau (Python) : U1 déjà vue puis lente ou muette → « répond lentement » sans encadré de l'adresse pendant une
   minute ; jamais vue, ou plus d'une minute → comme avant ; pas de lecture pendant que la fenêtre envoie à cette U1 ;
4. pages (fr / en) : bouton visible pendant la préparation et l'envoi, caché une fois tout parti, clic → {a:"cancel"},
   textes « Annulation… », boutons rendus à la fin ; panneau : voyant orange, message une seule fois, encadré de
   l'adresse seulement pour une vraie erreur."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, json, os, re, socket, sys, tempfile, threading, time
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

# ---------------------------------------------------------------- 1. send_gcode
class Slow:
    """Faux Moonraker : lit le corps lentement ; note combien d'octets sont arrivés et si la connexion a été coupée."""
    def __init__(s):
        s.sock = socket.socket(); s.sock.bind(("127.0.0.1", 0)); s.sock.listen(4); s.log = []
        threading.Thread(target=s.loop, daemon=True).start()
    def loop(s):
        while True:
            c, _ = s.sock.accept(); threading.Thread(target=s.one, args=(c,), daemon=True).start()
    def one(s, c):
        f = c.makefile("rb"); hd = b""
        while not hd.endswith(b"\r\n\r\n"):
            b = f.read(1)
            if not b: break
            hd += b
        n = int(re.search(rb"Content-Length: (\d+)", hd, re.I).group(1)); got = 0
        while got < n:
            b = f.read1(1 << 16) if hasattr(f, "read1") else f.read(1 << 16)
            if not b: break
            got += len(b); time.sleep(0.0005)
        s.log.append({"n": n, "got": got})
        if got == n:
            body = b'{"result": {"print_started": true}}'
            c.sendall(b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n%s" % (len(body), body))
        c.close()
SL = Slow(); shost = "127.0.0.1:%d" % SL.sock.getsockname()[1]; sc = mb.MultiAce(shost)
big = tempfile.mktemp(suffix=".gcode")
with open(big, "w") as fh:
    for i in range(400000):
        fh.write("G1 X%d.%03d Y%d E0.0123 ; ligne de test %d\n" % (i % 250, i % 997, (i * 7) % 250, i))
size = os.path.getsize(big)
ev = threading.Event(); ev.set()
try:
    sc.send_gcode(big, "a.gcode", endpoint="moonraker", start=True, progress=lambda d, t: None, cancel=ev); check(False, "x")
except mb.SendCancelled:
    time.sleep(0.3)
    check(not SL.log or SL.log[-1]["got"] == 0, "annulé avant : rien du fichier n'est parti (%s)" % SL.log[-1:])
ev = threading.Event(); seen = []
def prog(d, t):
    seen.append(d)
    if d >= t * 0.3: ev.set()
try:
    sc.send_gcode(big, "b.gcode", endpoint="moonraker", start=True, progress=prog, cancel=ev); check(False, "y")
except mb.SendCancelled:
    check(wait(lambda: len(SL.log) >= 2) and 0 < SL.log[-1]["got"] < SL.log[-1]["n"] and seen[-1] < size,
          "annulé au milieu : connexion coupée, la U1 n'a reçu que %d Mo sur %d, pas de réponse attendue"
          % (SL.log[-1]["got"] // 10**6, SL.log[-1]["n"] // 10**6))
res = sc.send_gcode(big, "c.gcode", endpoint="moonraker", start=True, progress=lambda d, t: None, cancel=threading.Event())
check(wait(lambda: len(SL.log) >= 3) and SL.log[-1]["got"] == SL.log[-1]["n"] and mb.print_started(res),
      "sans annulation : tout part, réponse lue (comme avant)")
res = sc.send_gcode(big, "d.gcode", endpoint="moonraker", progress=None)
check(wait(lambda: len(SL.log) >= 4) and SL.log[-1]["got"] == SL.log[-1]["n"], "appel d'avant (sans cancel) : inchangé")

# ---------------------------------------------------------------- 2. fenêtre (Python), données du vrai code de la U1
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
SRC.clear(); SRC.update(_git_src("v1.94")); LIVE.clear(); LIVE.update(LIVE_NOW); mb._u1code.update(sha=None)
W.window = None; sent.clear()
W.start(g, "real.gcode", host, delay=0)
for _ in range(200):
    time.sleep(0.25)
    if sent and sent[-1].get("report"):
        break
d94 = copy.deepcopy(sent[-1])
check(bool(d94.get("report")), "données de la fenêtre calculées par le code de la U1 1.94")
plan = next(k for k in ("slicer", "optimize", "layer") if (d94["report"]["plans"].get(k) or {}).get("feasible"))
replies = []
W._reply = lambda ok_, text, final=False, step=None: replies.append((ok_, text, final))
_prep0 = mb.u1_prepare
def prep_then_cancel(*a, **k):
    r = _prep0(*a, **k); W.on_message({"a": "cancel"}); return r
mb.u1_prepare = prep_then_cancel
CANCEL_TXT = "Envoi annulé : rien n'a été lancé sur la U1."
for how in ("print", "upload", "queue"):
    UP.clear(); replies.clear(); W._busy = True; W._cancel.clear()
    W._print(plan, {"bed": True, "flow": False, "cam": False}, None, how)
    W._busy = False
    check(replies and replies[-1][:2] == (True, CANCEL_TXT) and not UP,
          "« %s », annulé pendant la préparation : rien envoyé à la U1 (%s), message %r" % (how, [p for p, _ in UP], replies[-1:]))
mb.u1_prepare = _prep0
W._cancel.clear(); W.on_message({"a": "cancel"})
check(not W._cancel.is_set(), "« Annuler » hors envoi : ignoré")
# pendant l'envoi : Moonraker lent, coupé à 30 %
_post0 = H.do_POST; CUT = {}
def _post_slow(self):
    if self.path == "/server/files/upload":
        n = int(self.headers.get("Content-Length") or 0); got = 0
        while got < n:
            b = self.rfile.read1(min(1 << 18, n - got)) if hasattr(self.rfile, "read1") else self.rfile.read(min(1 << 18, n - got))
            if not b: break
            got += len(b)
        if got < n:
            CUT.update(got=got, n=n); return
        UP.append((self.path, b"(complet)"))
        return self._j(201, {"result": {"print_started": True}})
    return _post0(self)
H.do_POST = _post_slow
st0 = mb.load_settings(); st0["host"] = host; mb.save_settings(st0)
class FakePanel:
    def __init__(s): s.posts = []
    def post(s, d): s.posts.append(json.loads(json.dumps(d)))
    def is_open(s): return True
ap = mb.AcePanelController(); FP = FakePanel(); ap.panel = FP
_up0 = type(W)._up
def up_spy(done, total):
    _up0(W, done, total)
    if done >= total * 0.3 and not W._cancel.is_set():
        CUT["sending"] = mb.uploading_to(host); CUT["other"] = mb.uploading_to("10.9.9.9:80")
        FP.posts.clear(); ap.on_message({"command": "refresh"}); wait(lambda: FP.posts, 5)
        CUT["panel"] = list(FP.posts)
        W.on_message({"a": "cancel"})
W._up = up_spy
UP.clear(); replies.clear(); W._busy = True; W._cancel.clear()
W._print(plan, {"bed": True, "flow": False, "cam": False}, None, "print")
W._busy = False
check(replies and replies[-1][:2] == (True, CANCEL_TXT) and wait(lambda: CUT.get("n")) and 0 < CUT["got"] < CUT["n"] and not [p_ for p_, _ in UP if p_ == "/server/files/upload"],
      "« Lancer », annulé pendant l'envoi : coupé à %s Mo sur %s, la U1 n'a pas le fichier, message %r"
      % (CUT.get("got", 0) // 10**6, CUT.get("n", 0) // 10**6, replies[-1:]))
check(CUT.get("sending") is True and CUT.get("other") is False, "pendant l'envoi : uploading_to vrai pour cette U1 seulement")
check(CUT.get("panel") and CUT["panel"][-1] == {"command": "state", "slow": True, "sending": True, "host": host},
      "panneau pendant l'envoi : pas de lecture de la U1, « envoi en cours » %s" % CUT.get("panel"))
check(not mb.uploading_to(host), "envoi fini : le panneau relit la U1")
del W._up
UP.clear(); replies.clear(); W._busy = True; W._cancel.clear()        # nouvel envoi (on_message remet à zéro)
W._print(plan, {"bed": True, "flow": False, "cam": False}, None, "print")
W._busy = False
check(replies and replies[-1][0] and replies[-1][1].startswith("Impression lancée") and UP and UP[-1][1] == b"(complet)",
      "nouvel envoi après une annulation : tout part, « %s »" % (replies[-1][1][:40] if replies else None))
# on_message « print » remet l'annulation à zéro
W._cancel.set(); _pb = W._print_busy; W._print_busy = lambda *a: None
W.on_message({"a": "print", "plan": plan, "bed": True, "flow": False, "cam": False, "soft": True, "unload": None})
W._print_busy = _pb; W._busy = False
check(not W._cancel.is_set(), "nouvel envoi par la fenêtre : annulation remise à zéro")
H.do_POST = _post0

# ---------------------------------------------------------------- 3. panneau : U1 lente ≠ mauvaise adresse
E = lambda t: mb.MultiAceError("U1 injoignable a 192.168.1.96 (%s)" % t)
h = "192.168.1.96"; mb._CONTACT.clear()
m = mb.state_error(h, E("timed out"))
check(m.get("unreachable") is True and not m.get("slow"), "jamais vue : comme avant (hors ligne + adresse)")
mb.contact_ok(h)
m1 = mb.state_error(h, E("timed out")); m2 = mb.state_error(h, E("[Errno 111] Connection refused"))
check(m1 == {"command": "state", "slow": True, "host": h, "error": "La U1 met du temps à répondre (Wi-Fi faible ou U1 occupée) : nouvel essai automatique."}
      and m2.get("slow") and "redémarrage" in m2["error"] and "unreachable" not in m1 and "unreachable" not in m2,
      "déjà vue puis lente ou muette : « répond lentement », pas d'encadré de l'adresse")
m3 = mb.state_error(h, mb.MultiAceError("Klipper n'est pas prêt sur la U1"))
check(not m3.get("slow") and m3.get("unreachable") is False, "autre erreur : inchangée")
mb._CONTACT[h]["since"] = time.time() - 61
m4 = mb.state_error(h, E("timed out"))
check(m4.get("unreachable") is True and not m4.get("slow"), "plus d'une minute sans réponse : hors ligne + adresse (U1 qui a changé d'adresse)")
mb.contact_ok(h)
check(mb.state_error(h, E("timed out")).get("slow"), "elle répond de nouveau : le compte repart de zéro")
# panneau réel : réponse → contact noté ; U1 muette ensuite → lente
mb._CONTACT.clear(); FP.posts.clear(); ap.on_message({"command": "refresh"})
check(wait(lambda: [x for x in FP.posts if x.get("command") == "state"]) and mb._CONTACT.get(host, {}).get("ok"),
      "panneau : réponse de la U1 notée")
srv.shutdown(); srv.server_close(); time.sleep(0.2)
FP.posts.clear(); ap.on_message({"command": "refresh"})
check(wait(lambda: [x for x in FP.posts if x.get("command") == "state"], 30)
      and [x for x in FP.posts if x.get("command") == "state"][-1].get("slow") is True,
      "panneau : U1 qui ne répond plus juste après : « répond lentement » %s" % [x for x in FP.posts if x.get("command") == "state"][-1:])

# ---------------------------------------------------------------- 4. pages
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True)
def url(html, dd, nm, lang):
    mb._LANG["v"] = lang
    h_ = html.replace("<head>", "<head>" + FAKE, 1)
    if dd is not None:
        h_ = h_.replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(h_ if lang == "fr" else mb.i18n_page(h_))
    mb._LANG["v"] = "fr"
    return "file:///home/claude/testdata/%s.html" % nm
TX = {"fr": {"x": "✕ Annuler", "prep": "Annulation : la préparation se termine, rien ne sera envoyé", "up": "Annulation de l’envoi…",
             "send": "Envoi sur la U1", "slow": "répond lentement", "sending": "envoi en cours"},
      "en": {"x": "✕ Cancel", "prep": "Cancelling: preparation is finishing, nothing will be sent", "up": "Cancelling the upload…",
             "send": "Sending to the U1", "slow": "slow to answer", "sending": "sending"}}
READ = """()=>{var x=document.getElementById('sendx'),p=document.getElementById('sendp'),go=document.getElementById('go');
  return {x:x?{hidden:x.hidden,txt:x.textContent,vis:!!x.offsetParent}:null,p:p?p.querySelector('.sl span').textContent:null,
          go:go?go.disabled:null,msg:(document.querySelector('.bar .msg')||{}).textContent||null}}"""
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en"):
        t = TX[lang]
        pg = br.new_page(viewport={"width": 1220, "height": 900}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        dd = copy.deepcopy(d94); dd["view"] = "pro"
        pg.goto(url(mb.U1_PAGE, dd, "annuler_win_" + lang, lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        pg.evaluate("window.__p.length=0"); pg.click("#go"); pg.wait_for_timeout(150)
        r0 = pg.evaluate(READ)
        check(r0["x"] and not r0["x"]["hidden"] and r0["x"]["vis"] and r0["x"]["txt"] == t["x"] and r0["go"] is True,
              lang + " : préparation : bouton « %s » visible à côté de la barre" % (r0["x"] or {}).get("txt"))
        if lang == "fr":
            pg.locator(".bar").screenshot(path="/home/claude/prive/test/shots/v0698_annuler_prep_fr.png")
        pg.click("#sendx"); pg.wait_for_timeout(120)
        r1 = pg.evaluate(READ); cx = [m_ for m_ in pg.evaluate("window.__p") if m_.get("a") == "cancel"]
        check(len(cx) == 1 and r1["x"]["hidden"] and r1["p"] == t["prep"], lang + " : clic → {a:'cancel'}, bouton caché, « %s »" % r1["p"])
        send({"type": "step", "stage": "upload", "done": 2 * 10**6, "total": 14 * 10**6}); pg.wait_for_timeout(120)
        r2 = pg.evaluate(READ)
        check(r2["x"]["hidden"] and r2["p"] == t["up"], lang + " : puis l'envoi : « %s »" % r2["p"])
        send({"type": "done", "ok": True, "text": CANCEL_TXT, "final": False}); pg.wait_for_timeout(150)
        r3 = pg.evaluate(READ)
        check(r3["x"] is None and r3["go"] is False and r3["msg"] and not errs, lang + " : fin : boutons rendus, message %r" % r3["msg"])
        pg.evaluate("window.__p.length=0"); pg.click("#go"); pg.wait_for_timeout(120)
        send({"type": "step", "stage": "upload", "done": 4 * 10**6, "total": 14 * 10**6}); pg.wait_for_timeout(700)
        r4 = pg.evaluate(READ)
        check(r4["x"] and not r4["x"]["hidden"] and r4["p"] == t["send"], lang + " : nouvel envoi : bouton là pendant l'envoi (%s)" % r4["p"])
        if lang == "fr":
            pg.locator(".bar").screenshot(path="/home/claude/prive/test/shots/v0698_annuler_envoi_fr.png")
        send({"type": "step", "stage": "upload", "done": 14 * 10**6, "total": 14 * 10**6}); pg.wait_for_timeout(700)
        r5 = pg.evaluate(READ)
        check(r5["x"]["hidden"] and not pg.evaluate("window.__p").count({"a": "cancel"}), lang + " : tout est parti : bouton caché (« %s »)" % r5["p"])
        check(not errs, lang + " : fenêtre sans erreur JS %s" % errs[:2])
        pg.close()
        # panneau
        pg = br.new_page(viewport={"width": 340, "height": 900}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url(mb.PANEL.replace("__VERSION__", mb.VERSION), None, "annuler_panel_" + lang, lang)); pg.wait_for_timeout(150)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        send({"command": "prefs", "host": "192.168.1.96", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
        send({"command": "state", "state": {"display_index_base": 1, "mode": "multi", "printer_state": "ready", "aces": [], "toolheads": []}, "host": "192.168.1.96"})
        PR_ = """()=>({led:document.getElementById('led').className,st:document.getElementById('st').textContent,
          msg:document.getElementById('msg').textContent,box:!document.getElementById('hostbox').hidden})"""
        send({"command": "state", "slow": True, "host": "192.168.1.96", "error": "La U1 met du temps à répondre (Wi-Fi faible ou U1 occupée) : nouvel essai automatique."})
        pg.wait_for_timeout(80); a = pg.evaluate(PR_)
        check(a["led"] == "led warn" and a["st"] == t["slow"] and not a["box"] and a["msg"].startswith("La U1 met du temps" if lang == "fr" else "The U1 is slow"),
              lang + " : panneau : U1 lente : voyant orange « %s », message, pas d'encadré de l'adresse" % a["st"])
        if lang == "fr":
            pg.screenshot(path="/home/claude/prive/test/shots/v0698_panneau_lent_fr.png", clip={"x": 0, "y": 0, "width": 340, "height": 260})
        pg.evaluate("document.getElementById('msg').textContent='autre'")
        send({"command": "state", "slow": True, "host": "192.168.1.96", "error": "La U1 met du temps à répondre (Wi-Fi faible ou U1 occupée) : nouvel essai automatique."})
        pg.wait_for_timeout(80); b = pg.evaluate(PR_)
        check(b["msg"] == "autre", lang + " : même message : dit une seule fois")
        send({"command": "state", "slow": True, "sending": True, "host": "192.168.1.96"}); pg.wait_for_timeout(80); c_ = pg.evaluate(PR_)
        check(c_["led"] == "led warn" and c_["st"] == t["sending"] and c_["msg"] == "autre" and not c_["box"], lang + " : envoi en cours : « %s », rien d'autre" % c_["st"])
        send({"command": "state", "error": "U1 injoignable a 192.168.1.96 (timed out)", "unreachable": True, "host": "192.168.1.96"}); pg.wait_for_timeout(80)
        d_ = pg.evaluate(PR_)
        check(d_["led"] == "led bad" and d_["box"], lang + " : vraie erreur (plus d'une minute) : hors ligne + encadré de l'adresse, comme avant")
        check(not errs, lang + " : panneau sans erreur JS %s" % errs[:2])
        pg.close()
    br.close()

SRC.clear(); SRC.update(SRC_NOW); LIVE.clear(); LIVE.update(LIVE_NOW)
print("ÉCHECS :", fails)
sys.exit(1 if fails else 0)
