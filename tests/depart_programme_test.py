"""0.72.0 : départ à une heure choisie (depart_programme.py) et Spoolman (spoolman.py), avec le vrai code de multiACE et le vrai export."""
exec(open("/home/claude/prive/test/compat069.py").read())
import copy, http.server, json, os, re, shutil, sys, threading, time
exec(open("/home/claude/prive/test/restauration_test.py").read().split("# ---------------------------------------------------------------- 1.")[0])
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True); fails += 0 if c else 1
# 1. heure
now = time.time()
def bad(v):
    try: mb.sched_clean(v); return False
    except ValueError: return True
check(mb.sched_clean(None) is None and mb.sched_clean(now + 3600) == now + 3600, "heure dans 1 h acceptée ; rien demandé : rien")
check(bad(now - 5) and bad(now + 90000) and bad("07:00") and bad(True) and bad(float("nan")), "heure passée, trop loin ou illisible : refusée")
check(mb.sched_wait("Depart prevu 07:00 - 5h10") == ("07:00", 18600) and mb.sched_wait("Printing") is None, "message de la U1 relu")
# 2. fichier (code de la U1)
for v in ("v1.99", "v1.97"):
    use(v); rep, live, sha = mb.u1_report(c, full, "real.gcode"); sig = mb._signature(live)
    base = text(mb.u1_prepare(c, full, "real.gcode", "slicer", dict(PREFS), sig))
    at = time.time() + 7200
    f = shutil.copy(mb.u1_prepare(c, full, "real.gcode", "slicer", dict(PREFS, start_at=at), sig), g + ".dep.gcode"); out = text(f)
    a, b = out.find(mb.SCHED_MARK + " : debut"), out.find(mb.SCHED_MARK + " : fin")
    head = [l for l in out[:a].splitlines() if l.strip() and not l.lstrip().startswith(";")]
    blk = [l.split(';')[0].strip() if i else l for i, l in enumerate(out[a:b].splitlines())]
    dw = sum(int(l[4:]) for l in blk if l.startswith("G4 P")) / 1000.0
    check(0 < a < b and not head and out.count(mb.SCHED_MARK) == 2, v + " : attente avant la première commande, une seule fois")
    check(blk[1] == "TURN_OFF_HEATERS" and 7100 < dw < 7210 and all(l == "G4 P5000" or l.startswith("M117 Depart prevu " + mb.sched_hm(at)) for l in blk[2:-1]) and blk[-1] == "M117 Depart", v + " : chauffe coupée, pauses de 5 s, %d s au total" % dw)
    strip = lambda t: re.sub(r"^; multiACE (original|restore).*$", "", t, flags=re.M)
    rest = out[:a] + out[b:].split("\n", 1)[1]
    cmds = lambda t: [l.split(";")[0].strip() for l in t.splitlines() if l.split(";")[0].strip()]
    check(cmds(rest) == cmds(base), v + " : le reste du fichier est identique à un départ normal")
    check(mb.gcode_facts(f)["processed"], v + " : fichier toujours reconnu comme préparé")
    if v == "v1.99":
        check(mb._RESTORE["ok"] is True and mb._u1code["pp"].restore_original_to_file(f, g + ".back.gcode")[0] and text(g + ".back.gcode") == FULL, "export retrouvé à l'identique, sans l'attente")
out = text(mb.u1_prepare(c, full, "real.gcode", "slicer", dict(PREFS, start_at=time.time() + 1), sig))
check(mb.SCHED_MARK not in out, "heure arrivée pendant la préparation : pas d'attente")
check(re.search(r"_depart-\d\dh\d\d\.gcode$", mb.sched_name("a.gcode", {"start_at": now})) and mb.sched_name("a.gcode", {}) == "a.gcode", "heure dans le nom du fichier")
check(mb.upload_estimate(10**8) == 0 and (mb.upload_learn(20, 10**8), mb.upload_estimate(5 * 10**7))[1] == 10.0, "durée d'envoi apprise")
# 3. fenêtre -> plugin
W = mb.U1PreflightWindow() if hasattr(mb, "U1PreflightWindow") else None
W.job = {"path": full, "name": "real.gcode", "host": "x"}; W.report = {}; got = []; rp = []
W._print_busy = lambda *a: got.append(a); W._reply = lambda ok, t, **k: rp.append((ok, t))
W.on_message({"a": "print", "plan": "slicer", "start_at": now - 100}); time.sleep(.2)
check(not got and rp and not rp[0][0] and "Rien n’a été lancé" in rp[0][1], "heure passée : rien n'est lancé")
W.on_message({"a": "print", "plan": "slicer", "start_at": now + 5000}); time.sleep(.2)
check(got and got[-1][1].get("start_at") == now + 5000 and "start_at" not in W.prefs, "heure transmise, pas gardée pour la fois suivante")
W.on_message({"a": "upload", "plan": "slicer", "start_at": now + 5000}); W.on_message({"a": "print", "plan": "slicer"}); time.sleep(.2)
check(all("start_at" not in x[1] for x in got[1:]), "envoi sans lancer et départ normal : pas d'attente")
# 4. avancement, 5. Spoolman : fausses U1 et Spoolman
SM = {"up": True, "reqs": []}
SP = [{"id": 5, "remaining_weight": 412.4, "price": 20.0, "initial_weight": 1000, "filament": {"name": "Rouge", "price": 99, "weight": 500, "vendor": {"name": "Sunlu"}}},
      {"id": 6, "remaining_weight": 3.0, "filament": {"name": "Vert", "weight": 1000}}, {"id": 8, "remaining_weight": 900, "filament": {"name": "Bleu", "price": 25, "weight": 1000}}]
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        SM["reqs"].append(("GET", self.path)); code, o = 200, None
        if self.path.startswith("/printer/objects/query"): o = {"result": {"status": {"print_stats": {"state": "printing", "filename": "z.gcode", "print_duration": 0}, "display_status": {"progress": 0, "message": SM.get("msg")}, "virtual_sdcard": {"progress": 0}}}}
        elif not SM["up"]: code = 500
        elif self.path == "/api/v1/spool": o = SP
        elif self.path == "/api/v1/setting/currency": o = {"value": '"EUR"', "is_set": True, "type": "string"}
        else: code = 404
        b = json.dumps(o).encode(); self.send_response(code); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def _w(self): SM["reqs"].append((self.command, self.path)); self.send_response(500); self.end_headers()
    do_POST = do_PATCH = do_PUT = do_DELETE = _w
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
A = "127.0.0.1:%d" % srv.server_port
o0 = mb.origin_of; mb.origin_of = lambda h: "http://" + h; fe = mb.file_estimate; mb.file_estimate = lambda *a, **k: 3600
cl = type("C", (), {"host": A})()
SM["msg"] = "Depart prevu 07:00 - 5h10"; p = mb.print_progress(cl); check(p.get("sched") == "07:00" and p["est"] == 3600 + 18600, "avancement : départ prévu, fin avec l'attente")
SM["msg"] = "Depart"; p = mb.print_progress(cl); check("sched" not in p and p["est"] == 3600, "avancement normal une fois partie")
mb.origin_of, mb.file_estimate = o0, fe
st = {"spoolman_url": "http://%s/" % A, "spool_mode": "spoolman", "spools": {"1": {"spoolman_id": "5"}, "2": {"spoolman_id": 6}, "3": {}, "4": {"spoolman_id": "8"}}, "spool_binding": {"0_0": 1, "0_1": 2, "0_2": 3, "h1": 4}}
v = mb.spoolman_view(st)
check(v["ok"] and v["cur"] == "EUR" and set(v["slots"]) == {"0_0", "0_1"} and v["slots"]["0_0"] == {"id": "5", "left": 412.4, "ppg": 0.02, "name": "Sunlu Rouge"} and v["slots"]["0_1"]["ppg"] is None, "Spoolman : reste et prix au gramme %s" % v)
mb.spoolman_view(st); check(sum(1 for x in SM["reqs"] if x[1] == "/api/v1/spool") == 1, "liste gardée 1 min")
check(mb.spoolman_view(dict(st, spool_mode="local")) is None and mb.spoolman_view(dict(st, spoolman_url="")) is None and mb.spoolman_view({}) is None, "pas réglé ou mode local : rien")
check([mb.spoolman_base({"spoolman_url": u}) for u in ("192.168.1.2:7912", "ftp://x", "http://a:b@x", "http://x/?q=1")] == ["http://192.168.1.2:7912", "", "", ""], "adresses vérifiées")
mb._SPOOLMAN.clear(); SM["up"] = False; check(mb.spoolman_view(st) == {"ok": False, "slots": {}, "cur": ""}, "Spoolman en panne : dit, pas d'erreur")
check(all(x[0] == "GET" for x in SM["reqs"]), "lecture seule : que des GET")
# 6. fenêtre
from playwright.sync_api import sync_playwright
exec(open("/home/claude/prive/test/conseil_scenario.py").read().split("# cas 1")[0])
d0 = run([P(0, 0, "#f4f4f4"), P(0, 1, "#ffd23f"), P(0, 2, "#2e9e4f"), P(0, 3, "#9e9e9e")], [0], "depart.gcode")
d0["view"] = "pro"; d0["load"] = dict(d0.get("load") or {}); d0["load"]["sm"] = {"ok": True, "cur": "EUR", "slots": {"0_%d" % i: {"id": str(i), "left": 412.4 if i else 0.5, "ppg": 0.02 if i != 2 else None, "name": "Sunlu %d" % i} for i in range(4)}}
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
def url(dd, nm, lang="fr"):
    mb._LANG["v"] = lang; h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(h if lang == "fr" else mb.i18n_page(h)); mb._LANG["v"] = "fr"; return "file:///home/claude/testdata/%s.html" % nm
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    def op(dd, nm, lang="fr"):
        pg = br.new_page(viewport={"width": 1220, "height": 1700}); pg.errs = []; pg.on("pageerror", lambda e: pg.errs.append(str(e)))
        pg.goto(url(dd, nm, lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(250); return pg
    pg = op(d0, "depart_fr")
    check(pg.inner_text("#go") == "Lancer l’impression" and not pg.query_selector("#scht"), "case décochée par défaut : départ normal")
    t = pg.inner_text(".smw"); check("Coût total" in t and "il manque" in t and "prix non noté" in t and "€" in t, "bloc Spoolman : reste, manque, prix, total")
    check("≈" in pg.inner_text(".hd") and "€" in pg.inner_text(".hd"), "coût dans l'en-tête")
    pg.evaluate("document.getElementById('schx').click()"); pg.wait_for_timeout(100)
    hm = time.strftime("%H:%M", time.localtime(time.time() + 7200)); pg.fill("#scht", hm); pg.evaluate("document.getElementById('scht').dispatchEvent(new Event('change'))"); pg.wait_for_timeout(150)
    check(pg.inner_text("#go") == "Programmer le départ" and hm in pg.inner_text("#schd") and "le pc peut être éteint" in pg.inner_text(".schw").lower(), "case cochée : heure, conditions, bouton « Programmer le départ »")
    pg.screenshot(path="/home/claude/prive/test/shots/depart_fr.png", full_page=True)
    pg.click("#go"); pg.wait_for_timeout(200); m = pg.evaluate("window.__p.filter(x=>x.a==='print').pop()")
    check(abs(m["start_at"] - (time.time() + 7200)) < 70, "heure envoyée avec l'impression")
    pg.evaluate("window.__orca_on_message({type:'done',ok:true,final:true,text:'x'})"); pg.wait_for_timeout(100); check("Départ programmé" in pg.inner_text("#m3ov"), "fin de l'envoi : « Départ programmé ! »")
    check(not pg.errs, "pas d'erreur JS %s" % pg.errs[:2])
    d1 = copy.deepcopy(d0); d1["load"]["sm"] = None; pg = op(d1, "depart_sans")
    pg.click("#go"); pg.wait_for_timeout(150); m = pg.evaluate("window.__p.filter(x=>x.a==='print').pop()"); check(not pg.query_selector(".smw") and "start_at" not in m, "sans Spoolman ni heure : comme avant")
    d1["load"]["sm"] = {"ok": False, "slots": {}, "cur": ""}; pg = op(d1, "depart_panne"); check("Spoolman ne répond pas" in pg.inner_text("body"), "Spoolman en panne : une ligne")
    for lg, w in (("en", ("Schedule the start", "Total cost")), ("de", ("Start planen", "Gesamtkosten")), ("es", ("Programar el inicio", "Coste total"))):
        pg = op(d0, "depart_" + lg, lg); pg.evaluate("document.getElementById('schx').click()"); pg.wait_for_timeout(200); t = pg.inner_text("body")
        z = pg.inner_text(".schw") + pg.inner_text(".smw"); check(all(x in t for x in w) and not re.search(r"bobine |éteint|Coût|Départ|manque|après", z), "langue " + lg)
    br.close()
print("ECHECS", fails); sys.exit(1 if fails else 0)
