"""0.70.2 : envoi compressé vers la U1 (.ufp) (envoi_zip.py).
Aucune vraie U1 : fausse U1 locale ; le dézippage est fait par le VRAI metadata.py du Moonraker de la U1
(firmware multiACE 2.00 + paxx12, copié dans test/u1_moonraker/), pages dans Chrome.
1. make_ufp sur un vrai export de 100 Mo : zip lisible, « /3D/model.gcode », contenu identique, ×3 au moins, durée ;
2. metadata.py de la U1 (comme Moonraker : -p -f -u) : sort exactement le G-code, enlève le .ufp ;
3. send_gcode vers une fausse Moonraker (dézippe avec extract_ufp de la U1, métadonnées) : envoyer sans lancer,
   lancer, file multiACE, U1 qui refuse le .ufp, dézippage raté, option décochée, petit fichier, fichier qui ne se
   compresse pas, MB_NO_ZIP, Preflight (inbox) inchangé, annulation pendant la compression et pendant l'envoi,
   U1 injoignable (un seul essai), dossiers temporaires effacés ;
4. fenêtre d'impression (Python, vrai code de la U1 1.94) : « Lancer », « Envoyer sans lancer », « Mettre en file » :
   .ufp envoyé, G-code dézippé identique au fichier préparé, étapes zip puis envoi avec la taille d'origine ;
5. pages (7 langues) : textes de la barre (compression, envoi compressé, décompression, sans compression),
   « Annuler » pendant la compression ; option dans Options ; écran Bienvenue 0.70.2."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, hashlib, importlib.util as _ilu, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time, urllib.parse, zipfile
os.environ.pop("MB_NO_ZIP", None)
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
def tmpdirs():
    return {d for d in os.listdir(tempfile.gettempdir()) if d.startswith("mb_ufp_")}

U1MD = "/home/claude/prive/test/u1_moonraker/metadata.py"     # metadata.py du Moonraker de la U1 (firmware 2.00)
_spec = _ilu.spec_from_file_location("u1md", U1MD); u1md = _ilu.module_from_spec(_spec); _spec.loader.exec_module(u1md)
WORK = tempfile.mkdtemp(prefix="ziptest_")

# ---------------------------------------------------------------- 1. make_ufp
REAL = "/tmp/g/real.gcode"
ufp = os.path.join(WORK, "real.ufp")
t0 = time.time(); prog = []
zs = mb.make_ufp(REAL, ufp, progress=lambda d, t: prog.append((d, t)))
dt = time.time() - t0
size = os.path.getsize(REAL)
with zipfile.ZipFile(ufp) as zf:
    names = zf.namelist(); info = zf.getinfo("/3D/model.gcode"); bad = zf.testzip()
    h = hashlib.md5()
    with zf.open("/3D/model.gcode") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
check(names == ["/3D/model.gcode"] and info.compress_type == zipfile.ZIP_DEFLATED and bad is None,
      "zip lisible : un seul fichier « /3D/model.gcode », deflate, sans erreur de CRC")
check(h.hexdigest() == md5f(REAL) and info.file_size == size, "contenu identique à l'export (%d octets)" % size)
check(zs == os.path.getsize(ufp) and size / zs >= 3.0, "export %.1f Mo → .ufp %.1f Mo (×%.1f)" % (size / 1e6, zs / 1e6, size / zs))
check(dt < 20, "compression en %.1f s (2 cœurs lents ici)" % dt)
check(prog and prog[-1] == (size, size) and all(prog[i][0] < prog[i + 1][0] for i in range(len(prog) - 1)) and len(prog) >= 90,
      "avancement de la compression : %d étapes, jusqu'à 100 %%" % len(prog))

# ---------------------------------------------------------------- 2. metadata.py de la U1
gdir = os.path.join(WORK, "gcodes_md"); os.makedirs(gdir)
u2 = os.path.join(WORK, "copie.ufp"); shutil.copy(ufp, u2)
r = subprocess.run([sys.executable, U1MD, "-p", gdir, "-f", "Dragon.gcode", "-u", u2], capture_output=True, text=True, timeout=600)
out = os.path.join(gdir, "Dragon.gcode")
try:
    md = json.loads(r.stdout.strip() or "{}")
except ValueError:
    md = {}
check(r.returncode == 0 and os.path.isfile(out) and md5f(out) == md5f(REAL), "metadata.py de la U1 (-u) : G-code sorti identique à l'export")
check(not os.path.exists(u2) and md.get("file") == "Dragon.gcode" and (md.get("metadata") or {}).get("size") == size,
      "metadata.py de la U1 : .ufp effacé, métadonnées lues (taille %s)" % (md.get("metadata") or {}).get("size"))
check((md.get("metadata") or {}).get("slicer") is not None or (md.get("metadata") or {}).get("estimated_time") is not None,
      "métadonnées du trancheur lues dans le G-code dézippé (%s)" % {k: (md.get("metadata") or {}).get(k) for k in ("slicer", "estimated_time")})

# ---------------------------------------------------------------- 3. send_gcode, fausse Moonraker
GC = os.path.join(WORK, "mr_gcodes"); os.makedirs(GC)
MR = {"mode": "ok", "ups": [], "meta": [], "printing": None}
class MRH(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _j(self, code, obj):
        b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith("/server/files/metadata?filename="):
            rel = urllib.parse.unquote(self.path.split("=", 1)[1]); MR["meta"].append(rel)
            p = os.path.join(GC, rel)
            if os.path.isfile(p):
                return self._j(200, {"result": {"size": os.path.getsize(p), "filename": rel}})
            return self._j(404, {"error": {"code": 404, "message": "Metadata not available for <%s>" % rel}})
        self._j(404, {})
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); got = bytearray()
        while len(got) < n:
            b = self.rfile.read(min(1 << 20, n - len(got)))
            if not b: break
            got += b
        if len(got) < n:
            MR["ups"].append({"cut": True, "got": len(got), "n": n}); return
        body = bytes(got); bd = self.headers["Content-Type"].split("boundary=")[1].encode()
        fields, fname = {}, None
        for part in body.split(b"--" + bd)[1:-1]:
            hdr, val = part.split(b"\r\n\r\n", 1); hd = hdr.decode()
            k = hd.split('name="')[1].split('"')[0]
            if 'filename="' in hd: fname = hd.split('filename="')[1].split('"')[0]
            fields[k] = val[:-2]
        data = fields.get("file", b""); folder = fields.get("path", b"").decode()
        MR["ups"].append({"name": fname, "folder": folder, "print": fields.get("print") == b"true", "n": len(data), "magic": data[:2]})
        ext = os.path.splitext(fname)[1].lower()
        if ext == ".ufp" and MR["mode"] == "refuse":
            return self._j(400, {"error": {"code": 400, "message": "Invalid file extension"}})
        rel = (folder + "/" if folder else "") + (os.path.splitext(fname)[0] + ".gcode" if ext == ".ufp" else fname)
        dest = os.path.join(GC, rel); os.makedirs(os.path.dirname(dest), exist_ok=True)
        if ext == ".ufp":
            tmpu = os.path.join(WORK, "moonraker.upload-%d.mru" % len(MR["ups"])); open(tmpu, "wb").write(data)
            if MR["mode"] != "noextract":
                try:
                    u1md.extract_ufp(tmpu, dest)        # le code de la U1
                except SystemExit:
                    pass
        else:
            open(dest, "wb").write(data)
        started = bool(fields.get("print") == b"true" and os.path.isfile(dest) and MR["printing"] is None)
        if started: MR["printing"] = rel
        return self._j(201, {"result": {"item": {"path": rel, "root": "gcodes"}, "print_started": started, "print_queued": False,
                                        "action": "create_file"}})
msrv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), MRH); threading.Thread(target=msrv.serve_forever, daemon=True).start()
mhost = "127.0.0.1:%d" % msrv.server_address[1]; MC = mb.MultiAce(mhost)
mb.origin_of = (lambda f: (lambda h: "http://" + h if h == mhost else f(h)))(mb.origin_of)
part = os.path.join(WORK, "partie.gcode")
with open(REAL, "rb") as fi, open(part, "wb") as fo:
    fo.write(fi.read(24 * 10**6))
PSZ, PMD = os.path.getsize(part), md5f(part)
def reset(mode="ok"):
    MR.update(mode=mode, printing=None); MR["ups"].clear(); MR["meta"].clear(); mb._UFP_BAD.clear()
    shutil.rmtree(GC, ignore_errors=True); os.makedirs(GC)
d0 = tmpdirs()

reset(); P = []
res = MC.send_gcode(part, "Dragon.gcode", endpoint="moonraker", progress=lambda d, t, i=None: P.append((d, t, i)))
u = MR["ups"]
check(len(u) == 1 and u[0]["name"] == "Dragon.ufp" and u[0]["magic"] == b"PK" and u[0]["n"] < PSZ / 3,
      "envoyer sans lancer : un seul envoi « Dragon.ufp », %.1f Mo au lieu de %.1f" % (u[0]["n"] / 1e6 if u else 0, PSZ / 1e6))
check(os.path.isfile(os.path.join(GC, "Dragon.gcode")) and md5f(os.path.join(GC, "Dragon.gcode")) == PMD and MR["meta"] == ["Dragon.gcode"],
      "sur la U1 : « Dragon.gcode » identique au fichier préparé, taille vérifiée par les métadonnées")
zp = [p for p in P if (p[2] or {}).get("stage") == "zip"]; upp = [p for p in P if (p[2] or {}).get("raw")]
check(zp and zp[-1][:2] == (PSZ, PSZ) and upp and all(p[2]["raw"] == PSZ for p in upp) and upp[-1][0] == upp[-1][1] < PSZ / 3
      and P.index(zp[-1]) < P.index(upp[0]), "avancement : compression jusqu'au bout, puis envoi compressé (taille d'origine donnée)")
check(((res or {}).get("result") or {}).get("item", {}).get("path") == "Dragon.gcode", "réponse de Moonraker rendue telle quelle")

reset(); res = MC.send_gcode(part, "Dragon.gcode", endpoint="moonraker", start=True, progress=None)
check(len(MR["ups"]) == 1 and MR["ups"][0]["print"] and MR["printing"] == "Dragon.gcode" and not MR["meta"] and mb.print_started(res),
      "lancer : .ufp avec print=true, la U1 imprime le G-code dézippé, pas de vérification en plus")

reset(); res = MC.send_gcode(part, "abc_Dragon.gcode", endpoint="moonraker", folder="multiace_queue", progress=None)
check(len(MR["ups"]) == 1 and MR["ups"][0]["folder"] == "multiace_queue" and md5f(os.path.join(GC, "multiace_queue", "abc_Dragon.gcode")) == PMD
      and res["result"]["item"]["path"] == "multiace_queue/abc_Dragon.gcode", "file multiACE : dézippé dans multiace_queue/")

reset("refuse"); P = []
res = MC.send_gcode(part, "Dragon.gcode", endpoint="moonraker", start=True, progress=lambda d, t, i=None: P.append((d, t, i)))
u = MR["ups"]
check([x["name"] for x in u] == ["Dragon.ufp", "Dragon.gcode"] and u[1]["n"] == PSZ and MR["printing"] == "Dragon.gcode" and mb.print_started(res),
      "U1 qui refuse le .ufp (HTTP 400) : envoi normal tout de suite, impression lancée")
check(any((p[2] or {}).get("plain") for p in P) and mhost in mb._UFP_BAD, "… barre « sans compression », U1 retenue")
MR["ups"].clear(); MR["printing"] = None
MC.send_gcode(part, "Dragon2.gcode", endpoint="moonraker", progress=None)
check([x["name"] for x in MR["ups"]] == ["Dragon2.gcode"], "envoi suivant vers cette U1 : normal, sans essayer le .ufp")
mb._UFP_BAD[mhost] = time.time() - mb.UFP_RETRY - 1; MR["mode"] = "ok"; MR["ups"].clear()
MC.send_gcode(part, "Dragon3.gcode", endpoint="moonraker", progress=None)
check([x["name"] for x in MR["ups"]] == ["Dragon3.ufp"], "1 h après : le .ufp est réessayé")

reset("noextract")
res = MC.send_gcode(part, "Dragon.gcode", endpoint="moonraker", start=True, progress=None)
check([x["name"] for x in MR["ups"]] == ["Dragon.ufp", "Dragon.gcode"] and MR["meta"] == ["Dragon.gcode"] and md5f(os.path.join(GC, "Dragon.gcode")) == PMD
      and MR["printing"] == "Dragon.gcode" and mb.print_started(res), "dézippage raté (pas lancé, pas de fichier) : envoi normal, impression lancée")
reset("noextract")
MC.send_gcode(part, "Dragon.gcode", endpoint="moonraker", progress=None)
check([x["name"] for x in MR["ups"]] == ["Dragon.ufp", "Dragon.gcode"] and md5f(os.path.join(GC, "Dragon.gcode")) == PMD,
      "dézippage raté, envoyer sans lancer : envoi normal")
reset()
_trunc = {"n": 0}
def _half(rel, *a, **k):
    _trunc["n"] += 1; return PSZ - 1                     # fichier dézippé pas en entier
_rs0 = mb.MultiAce.remote_size; mb.MultiAce.remote_size = lambda self, rel, *a, **k: _half(rel)
MC.send_gcode(part, "Dragon.gcode", endpoint="moonraker", progress=None)
mb.MultiAce.remote_size = _rs0
check([x["name"] for x in MR["ups"]] == ["Dragon.ufp", "Dragon.gcode"] and _trunc["n"] == 1, "taille différente sur la U1 : envoi normal")

reset(); st = mb.load_settings(); st["zip_upload"] = False; mb.save_settings(st)
MC.send_gcode(part, "Dragon.gcode", endpoint="moonraker", progress=None)
check([x["name"] for x in MR["ups"]] == ["Dragon.gcode"] and mb.load_settings()["zip_upload"] is False, "option « Envoi compressé » décochée : envoi normal")
st = mb.load_settings(); st["zip_upload"] = True; mb.save_settings(st)
check(mb.load_settings()["zip_upload"] is True and "zip_upload" in mb.SETUP_OPTS, "option gardée dans les réglages, cochée par défaut")
small = os.path.join(WORK, "petit.gcode"); open(small, "wb").write(open(part, "rb").read(1 << 20))
reset(); MC.send_gcode(small, "Petit.gcode", endpoint="moonraker", progress=None)
check([x["name"] for x in MR["ups"]] == ["Petit.gcode"], "fichier de 1 Mo : envoi normal")
rnd = os.path.join(WORK, "hasard.gcode"); open(rnd, "wb").write(os.urandom(3 << 20))
reset(); MC.send_gcode(rnd, "Hasard.gcode", endpoint="moonraker", progress=None)
check([x["name"] for x in MR["ups"]] == ["Hasard.gcode"], "fichier qui ne se compresse pas : envoi normal")
os.environ["MB_NO_ZIP"] = "1"; reset(); MC.send_gcode(part, "Dragon.gcode", endpoint="moonraker", progress=None); os.environ.pop("MB_NO_ZIP")
check([x["name"] for x in MR["ups"]] == ["Dragon.gcode"], "MB_NO_ZIP=1 (suites d'avant) : envoi normal")
INB = []
_open0 = mb.MultiAce._open
class _R:
    def __init__(s, data): s.data = data
    def __enter__(s): return s
    def __exit__(s, *a): return False
    def read(s): return b'{"ok": true}'
def _fake_open(self, method, path, data=None, headers=None, timeout=None):
    INB.append((path, b"".join(data) if data is not None and not isinstance(data, bytes) else data)); return _R(None)
mb.MultiAce._open = _fake_open
MC.send_gcode(part, "Dragon.gcode")
mb.MultiAce._open = _open0
check(INB and INB[0][0] == "/preflight/inbox" and b'filename="Dragon.gcode"' in INB[0][1][:600] and b"PK" not in INB[0][1][250:260],
      "Preflight de multiACE (inbox) : G-code envoyé tel quel")
# annulation
reset(); cx = threading.Event()
try:
    MC.send_gcode(part, "Dragon.gcode", endpoint="moonraker", cancel=cx,
                  progress=lambda d, t, i=None: cx.set() if (i or {}).get("stage") == "zip" and d >= 2 << 20 else None)
    check(False, "annulé pendant la compression")
except mb.SendCancelled:
    check(not MR["ups"], "annulé pendant la compression : rien n'est envoyé")
reset(); cx = threading.Event()
try:
    MC.send_gcode(part, "Dragon.gcode", endpoint="moonraker", cancel=cx,
                  progress=lambda d, t, i=None: cx.set() if (i or {}).get("raw") and d >= 2 << 20 else None)
    check(False, "annulé pendant l'envoi")
except mb.SendCancelled:
    check(wait(lambda: MR["ups"], 5) and MR["ups"][0].get("cut") and len(MR["ups"]) == 1 and not os.listdir(GC),
          "annulé pendant l'envoi : connexion coupée, pas de second envoi, rien sur la U1")
s_ = socket.socket(); s_.bind(("127.0.0.1", 0)); dead = "127.0.0.1:%d" % s_.getsockname()[1]; s_.close()
mb.origin_of = (lambda f: (lambda h: "http://" + h if h == dead else f(h)))(mb.origin_of)
t0 = time.time()
try:
    mb.MultiAce(dead).send_gcode(part, "Dragon.gcode", endpoint="moonraker", progress=None)
    check(False, "U1 injoignable")
except mb.MultiAceError as e:
    check(dead not in mb._UFP_BAD and "impossible" in str(e), "U1 injoignable : erreur comme avant, pas de second envoi, U1 pas retenue (%s)" % e)
check(tmpdirs() == d0, "dossiers temporaires du .ufp effacés à chaque fois")

# ---------------------------------------------------------------- 4. fenêtre d'impression, vrai code de la U1 1.94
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
U1GC = os.path.join(WORK, "u1_gcodes"); os.makedirs(U1GC); U1UP = []
_post0, _get0 = H.do_POST, H.do_GET
def _post_ufp(self):
    if self.path == "/server/files/upload":
        n = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(n)
        bd = self.headers["Content-Type"].split("boundary=")[1].encode(); fields, fname = {}, None
        for p_ in body.split(b"--" + bd)[1:-1]:
            hdr, val = p_.split(b"\r\n\r\n", 1); hd = hdr.decode(); k = hd.split('name="')[1].split('"')[0]
            if 'filename="' in hd: fname = hd.split('filename="')[1].split('"')[0]
            fields[k] = val[:-2]
        folder = fields.get("path", b"").decode(); ext = os.path.splitext(fname)[1].lower()
        rel = (folder + "/" if folder else "") + (os.path.splitext(fname)[0] + ".gcode" if ext == ".ufp" else fname)
        dest = os.path.join(U1GC, rel); os.makedirs(os.path.dirname(dest), exist_ok=True)
        U1UP.append({"name": fname, "folder": folder, "print": fields.get("print") == b"true", "n": len(fields.get("file", b""))})
        if ext == ".ufp":
            tu = os.path.join(WORK, "w%d.mru" % len(U1UP)); open(tu, "wb").write(fields["file"]); u1md.extract_ufp(tu, dest)
        else:
            open(dest, "wb").write(fields["file"])
        return self._j(201, {"result": {"item": {"path": rel, "root": "gcodes"}, "print_started": fields.get("print") == b"true",
                                        "print_queued": False, "action": "create_file"}})
    return _post0(self)
def _get_meta(self):
    if self.path.startswith("/server/files/metadata?filename="):
        rel = urllib.parse.unquote(self.path.split("=", 1)[1]); p_ = os.path.join(U1GC, rel)
        return self._j(200, {"result": {"size": os.path.getsize(p_)}}) if os.path.isfile(p_) else self._j(404, {})
    return _get0(self)
H.do_POST, H.do_GET = _post_ufp, _get_meta
mb.origin_of = (lambda f: (lambda h: "http://" + h if h == host else f(h)))(mb.origin_of)
class FW:
    def __init__(s): s.posts = []
    def post(s, d): s.posts.append(json.loads(json.dumps(d)))
W.window = None; sent.clear()
W.start(g, "real.gcode", host, delay=0)
for _ in range(240):
    time.sleep(0.25)
    if sent and sent[-1].get("report"):
        break
d94 = copy.deepcopy(sent[-1])
check(bool(d94.get("report")), "fenêtre : rapport calculé par le code de la U1 1.94")
plan = next(k for k in ("slicer", "optimize", "layer") if (d94["report"]["plans"].get(k) or {}).get("feasible"))
W.__dict__.pop("_reply", None)                 # le vrai _reply (il ajoute la durée de l'envoi)
FINAL = {}
_prep0 = mb.u1_prepare
def _prep_keep(*a, **k):
    r_ = _prep0(*a, **k); FINAL["p"] = r_; FINAL["md5"] = md5f(r_); FINAL["n"] = os.path.getsize(r_); return r_
mb.u1_prepare = _prep_keep
for how in ("print", "upload", "queue"):
    U1UP.clear(); W.window = FW(); W._busy = True; W._cancel.clear(); FINAL.clear(); W._upst = None
    W._print(plan, {"bed": True, "flow": False, "cam": False}, None, how)
    W._busy = False
    replies = [(x["ok"], x["text"], x.get("final")) for x in W.window.posts if x.get("type") == "done"]
    up = [x for x in U1UP]
    gpath = os.path.join(U1GC, up[0]["folder"] + "/" if up and up[0]["folder"] else "", os.path.splitext(up[0]["name"])[0] + ".gcode") if up else ""
    steps = [x for x in W.window.posts if x.get("type") == "step"]
    zs_ = [x for x in steps if x.get("stage") == "zip"]; us_ = [x for x in steps if x.get("stage") == "upload" and x.get("raw")]
    check(len(up) == 1 and up[0]["name"].endswith(".ufp") and up[0]["n"] < FINAL.get("n", 0) / 3 and (up[0]["print"] == (how == "print"))
          and (up[0]["folder"] == ("multiace_queue" if how == "queue" else "")),
          "« %s » : un seul envoi .ufp (%.1f Mo pour %.1f Mo)" % (how, (up[0]["n"] if up else 0) / 1e6, FINAL.get("n", 0) / 1e6))
    check(up and os.path.isfile(gpath) and md5f(gpath) == FINAL.get("md5"), "« %s » : G-code dézippé par le code de la U1 = fichier préparé" % how)
    check(zs_ and us_ and steps.index(zs_[-1]) < steps.index(us_[0]) and all(x["raw"] == FINAL.get("n") for x in us_)
          and us_[-1]["done"] == us_[-1]["total"], "« %s » : barre : compression, puis envoi compressé jusqu'au bout" % how)
    check(replies and replies[-1][0] is True and "annul" not in replies[-1][1].lower(), "« %s » : réponse %r" % (how, replies[-1][1][:90] if replies else None))
    check(replies and re.search(r"Envoi compressé : \d+ Mo en \d+ s \(\d+,\d\d Mo/s\), \d+ Mo sur la U1\.$", replies[-1][1])
          and all(x.get("sp") is True for x in us_), "« %s » : durée de l'envoi à la fin du message (%r), vitesse dans la barre" % (how, replies[-1][1][-70:] if replies else None))
mb.u1_prepare = _prep0
W.window = FW(); W._stage = None
W._up(10, 20, {"stage": "zip"})
check(W._stage == "zip" and W.window.posts[-1] == {"type": "step", "stage": "zip", "done": 10, "total": 20, "est": None},
      "étape « zip » envoyée à la page ; le panneau continue de lire la U1 pendant la compression (pas « upload »)")
W._step_t = 0; W._up(5, 29, {"raw": 98}); W._step_t = 0; W._up(5, 98, {"plain": True}); W._step_t = 0; W._up(1, 2)
check(W.window.posts[-3]["raw"] == 98 and W.window.posts[-2]["plain"] is True and "raw" not in W.window.posts[-1] and W._stage == "upload",
      "envoi : taille d'origine, « sans compression », appel d'avant inchangé")
U = {"t0": 0.0, "t1": 112.0, "d0": 0, "total": 28 * 10**6, "raw": 99 * 10**6}
check(mb.upload_summary(U) == "Envoi compressé : 28 Mo en 1 min 52 s (0,25 Mo/s), 99 Mo sur la U1.", "résumé : %r" % mb.upload_summary(U))
check(mb.upload_summary(dict(U, raw=None, t1=45.0, total=10**7)) == "Envoi : 10 Mo en 45 s (0,22 Mo/s).", "résumé sans compression : %r" % mb.upload_summary(dict(U, raw=None, t1=45.0, total=10**7)))
check(abs(float(mb.upload_summary(dict(U, d0=7 * 10**6, t1=84.0)).split("(")[1].split(" ")[0].replace(",", ".")) - 0.25) < 0.005,
      "résumé : le premier morceau (avant le premier avancement) est compté dans la durée")
mb._LANG["v"] = "en"; en_ = mb.upload_summary(U); mb._LANG["v"] = "fr"
check(en_ == "Compressed upload: 28 MB in 1 min 52 s (0.25 MB/s), 99 MB on the U1.", "résumé en anglais : %r" % en_)
check(mb.fmt_dur(3) == "3 s" and mb.fmt_dur(60) == "1 min 00 s" and mb.fmt_dur(3725) == "62 min 05 s", "durées : 3 s, 1 min 00 s, 62 min 05 s")
W._upst = None; W.window = FW(); rp = []
W._up(1 << 20, 3 << 20, {"raw": 9 << 20}); time.sleep(0.3); W._step_t = 0; W._up(3 << 20, 3 << 20, {"raw": 9 << 20})
W._reply(True, "Impression lancée avec Comme chargé.", final=True)
t1_ = W.window.posts[-1]["text"]
W._reply(True, "Autre message.")
check(t1_.startswith("Impression lancée avec Comme chargé. Envoi compressé : 3 Mo en ") and t1_.endswith("Mo sur la U1.") and W.window.posts[-1]["text"] == "Autre message.",
      "message de fin : durée ajoutée une seule fois (%r)" % t1_)
W._upst = None; W._up(1 << 20, 3 << 20); W._up(3 << 20, 3 << 20); W._reply(True, "Envoi annulé : rien n'a été lancé sur la U1.")
check(W.window.posts[-1]["text"] == "Envoi annulé : rien n'a été lancé sur la U1.", "annulation : pas de durée")
st = mb.load_settings(); st["upload_stats"] = False; mb.save_settings(st)
W._upst = None; W._step_t = 0; W._up(1 << 20, 3 << 20); W._step_t = 0; W._up(3 << 20, 3 << 20); sp_ = W.window.posts[-1].get("sp"); W._reply(True, "Impression lancée avec X.", final=True)
check(W.window.posts[-1]["text"] == "Impression lancée avec X." and sp_ is None and mb.load_settings()["upload_stats"] is False,
      "option « Temps et vitesse de l'envoi » décochée : ni vitesse dans la barre, ni durée à la fin")
st = mb.load_settings(); st["upload_stats"] = True; mb.save_settings(st)
check("upload_stats" in mb.SETUP_OPTS and mb.load_settings()["upload_stats"] is True, "option gardée, cochée par défaut")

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
ns = {}; exec(open("/home/claude/prive/envoi_zip.py").read(), ns); NEWK = ns["T"]
TX = {"fr": ["Compression du fichier pour l’envoi", "Envoi compressé sur la U1 (98 → 29 Mo)", "La U1 décompresse le fichier et démarre l’impression",
             "Envoi sur la U1 (sans compression)", "Annulation de l’envoi…", "La U1 décompresse et enregistre le fichier"],
      "en": ["Compressing the file for sending", "Compressed upload to the U1 (98 → 29 MB)", "The U1 unpacks the file and starts the print",
             "Upload to the U1 (uncompressed)", "Cancelling the upload…", "The U1 unpacks and saves the file"]}
READ = """()=>{var x=document.getElementById('sendx'),p=document.getElementById('sendp');
  return {x:x?{hidden:x.hidden,vis:!!x.offsetParent}:null,p:p?p.querySelector('.sl span').textContent:null,n:p?p.querySelector('.sl .n').textContent:null}}"""
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh", "es", "it", "ja"):
        pg = br.new_page(viewport={"width": 1220, "height": 900}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        dd = copy.deepcopy(d94); dd["view"] = "pro"
        pg.goto(url(mb.U1_PAGE, dd, "zip_win_" + lang, lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        pg.evaluate("window.__p.length=0"); pg.click("#go"); pg.wait_for_timeout(150)
        send({"type": "step", "stage": "zip", "done": 40 * 10**6, "total": 98 * 10**6}); pg.wait_for_timeout(600)
        r1 = pg.evaluate(READ)
        send({"type": "step", "stage": "upload", "done": 10 * 10**6, "total": 29 * 10**6, "raw": 98 * 10**6}); pg.wait_for_timeout(600)
        r2 = pg.evaluate(READ)
        if lang in ("fr", "en"):
            pg.locator(".bar").screenshot(path="/home/claude/prive/test/shots/v0702_envoi_zip_%s.png" % lang)
        send({"type": "step", "stage": "upload", "done": 29 * 10**6, "total": 29 * 10**6, "raw": 98 * 10**6}); pg.wait_for_timeout(600)
        r3 = pg.evaluate(READ)
        send({"type": "step", "stage": "upload", "done": 10 * 10**6, "total": 98 * 10**6, "plain": True}); pg.wait_for_timeout(600)
        r4 = pg.evaluate(READ)
        send({"type": "step", "stage": "upload", "done": 12 * 10**6, "total": 98 * 10**6, "plain": True}); pg.wait_for_timeout(300)
        r4b = pg.evaluate(READ)
        stepT = pg.evaluate("Date.now()")
        send({"type": "step", "stage": "zip", "done": 98 * 10**6, "total": 98 * 10**6}); pg.wait_for_timeout(100)
        send({"type": "step", "stage": "upload", "done": 1 * 10**6, "total": 28 * 10**6, "raw": 98 * 10**6, "sp": True}); pg.wait_for_timeout(2300)
        send({"type": "step", "stage": "upload", "done": 10 * 10**6, "total": 28 * 10**6, "raw": 98 * 10**6, "sp": True}); pg.wait_for_timeout(600)
        r6 = pg.evaluate(READ)
        sp_ok = {"fr": r"^10 / 28 Mo · 35 % · \d+,\d\d Mo/s · reste \d+ s$", "en": r"^10 / 28 MB · 35 % · \d+\.\d\d MB/s · \d+ s left$",
                 "de": r"^10 / 28 MB · 35 % · \d+,\d\d MB/s · noch \d+ s$", "zh": r"^10 / 28 MB · 35 % · \d+\.\d\d MB/s · 剩余 \d+ s$",
                 "es": r"^10 / 28 MB · 35 % · \d+,\d\d MB/s · faltan \d+ s$", "it": r"^10 / 28 MB · 35 % · \d+,\d\d MB/s · mancano \d+ s$",
                 "ja": r"^10 / 28 MB · 35 % · \d+\.\d\d MB/s · 残り \d+ s$"}[lang]
        check(re.match(sp_ok, r6["n"] or "") and "Mo/s" not in r4b["n"] and "MB/s" not in r4b["n"], lang + " : vitesse et temps restant « %s » (pas sans l'option)" % r6["n"])
        txts = [r1["p"], r2["p"], r3["p"], r4["p"]]
        if lang in TX:
            t = TX[lang]
            check(txts == t[:4], lang + " : barre %s" % txts)
        else:
            check(len(set(txts)) == 4 and not [k for k in NEWK if k.replace("%d", "") in " ".join(txts)] and "98" in r2["p"] and "29" in r2["p"],
                  lang + " : barre traduite %s" % txts)
        check(r1["n"].startswith("40 / 98 ") and "40 %" in r1["n"] and r2["n"].startswith("10 / 29 "), lang + " : chiffres « %s », « %s »" % (r1["n"], r2["n"]))
        check(r1["x"] and not r1["x"]["hidden"] and r1["x"]["vis"] and r2["x"] and not r2["x"]["hidden"] and r3["x"]["hidden"],
              lang + " : « Annuler » pendant la compression et l'envoi, caché une fois tout parti")
        send({"type": "done", "ok": True, "text": "x", "final": False}); pg.wait_for_timeout(150)
        pg.evaluate("window.__p.length=0"); pg.click("#go"); pg.wait_for_timeout(120)
        send({"type": "step", "stage": "zip", "done": 10, "total": 98}); pg.wait_for_timeout(200)
        pg.click("#sendx"); pg.wait_for_timeout(150)
        r5 = pg.evaluate(READ)
        check([m_ for m_ in pg.evaluate("window.__p") if m_.get("a") == "cancel"] and r5["x"]["hidden"]
              and (r5["p"] == TX[lang][4] if lang in TX else r5["p"] != TX["fr"][4]), lang + " : « Annuler » pendant la compression → %r" % r5["p"])
        send({"type": "done", "ok": True, "final": True,
              "text": "Impression lancée avec Comme chargé. Envoi compressé : 28 Mo en 1 min 52 s (0,25 Mo/s), 99 Mo sur la U1."}); pg.wait_for_timeout(300)
        mt = pg.evaluate("(document.querySelector('.bar .msg')||{}).textContent||''")
        exp_ = {"fr": "Envoi compressé : 28 Mo en 1 min 52 s (0,25 Mo/s), 99 Mo sur la U1.", "en": "Compressed upload: 28 MB in 1 min 52 s (0,25 MB/s), 99 MB on the U1.",
                "de": "Komprimierter Versand: 28 MB in 1 min 52 s (0,25 MB/s), 99 MB auf der U1."}.get(lang)
        check((exp_ in mt) if exp_ else ("Envoi compressé" not in mt and "28 MB" in mt and "99 MB" in mt), lang + " : message de fin : %r" % mt[-90:])
        check(not errs, lang + " : fenêtre sans erreur JS %s" % errs[:2])
        pg.close()
    # Options et Bienvenue
    for lang in ("fr", "en", "de"):
        dd = {"lang": lang, "langs": ["auto", "fr", "en"], "u1s": [{"host": "192.168.1.20", "name": "Atelier"}],
              "opts": {k: True for k in mb.SETUP_OPTS}, "camera": "off", "screen": "off", "seen": True, "fresh": [], "mode": "options",
              "sounds": {"done": "", "err": ""}, "snd_src": {"done": "fanfare", "err": "trombone"}, "watch_skip": []}
        pg = br.new_page(viewport={"width": 640, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url(mb.DEPART_PAGE.replace("__VERSION__", mb.VERSION), dd, "zip_opt_" + lang, lang)); pg.wait_for_timeout(250)
        box = pg.evaluate("(()=>{var i=document.querySelector('[data-o=zip_upload]');return i?[i.checked,i.closest('label').innerText]:null})()")
        exp = {"fr": "Envoi compressé (plus rapide)", "en": "Compressed upload (faster)", "de": "Komprimierter Versand (schneller)"}[lang]
        check(box and box[0] is True and exp in box[1], lang + " : option « %s » dans Options, cochée" % exp)
        box2 = pg.evaluate("(()=>{var i=document.querySelector('[data-o=upload_stats]');return i?[i.checked,i.closest('label').innerText]:null})()")
        exp2 = {"fr": "Temps et vitesse de l’envoi", "en": "Upload time and speed", "de": "Dauer und Geschwindigkeit des Versands"}[lang]
        check(box2 and box2[0] is True and exp2 in box2[1], lang + " : option « %s » dans Options, cochée" % exp2)
        pg.click("[data-o=zip_upload]"); pg.evaluate("window.__p.length=0"); pg.click("#save"); pg.wait_for_timeout(100)
        sv = [m_ for m_ in pg.evaluate("window.__p") if m_.get("a") == "save"]
        check(sv and (sv[-1].get("opts") or {}).get("zip_upload") is False and (sv[-1].get("opts") or {}).get("upload_stats") is True,
              lang + " : décochée puis « Enregistrer » → zip_upload: false (upload_stats reste true)")
        check(not errs, lang + " : Options sans erreur JS %s" % errs[:2])
        pg.close()
    br.close()
code = open("/home/claude/prive/multiace_bridge_any.py", encoding="utf-8").read()
acc = code.split('<div id="acc" class="acc"', 1)[1][:3000]
check(mb.VERSION in ("0.70.2", "0.70.3", "0.70.4", "0.70.5", "0.71.0", "0.71.1", "0.71.3", "0.72.0", "0.72.1", "0.72.2") and "Nouveau : envoi plus rapide, sons rigolos, alertes et plusieurs U1" in acc
      and "<li>Envoi compressé : le fichier part 3 à 4 fois plus vite sur le Wi-Fi de la U1.</li>" in acc, "Bienvenue 0.70.2 : envoi plus rapide annoncé")
for b_ in ("b64decode", "zlib", "marshal"):
    check(b_ not in code.split("# ---- 0.70.2 : envoi compressé", 1)[1][:6000], "pas de %s dans l'envoi compressé (rien de caché)" % b_)
shutil.rmtree(WORK, ignore_errors=True)
print("\n%d échec(s)" % fails)
sys.exit(1 if fails else 0)
