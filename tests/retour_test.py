"""0.53.0 : « Revenir en arrière » dans le placement des bobines.
1. Python, fausse U1 (étiquettes slot-override, bobines de la table multiACE, macros) : nouvelle bobine puis retour
   (étiquette d'avant remise, ou retirée) ; deux gestes, le plus récent annulé d'abord ; bobine déplacée puis retour
   (étiquettes des deux slots, bobines de la table) ; multiACE sans liste d'étiquettes (état lu, identité connue) ;
   bobine RFID (rien écrit, rien à remettre) ; impression en cours (refusé, rien perdu) ; plus rien à annuler après
   un autre fichier, une autre U1, la fenêtre fermée ou l'impression lancée ;
2. Chrome : bouton dans la carte du geste (placement pas à pas) : le geste redevient à faire ; dans la liste des
   gestes ; sous « Les bobines sont en place » (bobines relues) ; échec affiché ; anglais, allemand, chinois."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import http.server, importlib.util, json, os, sys, tempfile, threading, types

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

# ---------------------------------------------------------------- fausse U1
PHYS, OV, BIND, MAC, CALLS = {}, {}, {}, [], []
MODE = {"printing": False, "ovlist": True}
def state():
    aces = []
    for a in (0, 1):
        slots = []
        for s in range(4):
            p = PHYS.get((a, s))
            if not p:
                slots.append({"idx": s, "state": "empty", "source": "empty", "material": "", "brand": "", "subtype": "", "color": None})
            elif (a, s) in OV:
                o = OV[(a, s)]
                slots.append({"idx": s, "state": "ready", "source": "override", "material": o["material"], "brand": o["brand"],
                              "subtype": o["subtype"], "color": o["color"]})
            elif p.get("rfid"):
                slots.append({"idx": s, "state": "ready", "source": "rfid", "material": p["material"], "brand": "", "subtype": "", "color": p["color"]})
            else:
                slots.append({"idx": s, "state": "ready", "source": None, "material": "", "brand": "", "subtype": "", "color": None})
        aces.append({"idx": a, "slots": slots})
    return {"printer_state": "printing" if MODE["printing"] else "ready", "aces": aces, "toolheads": [], "spool_binding": dict(BIND)}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _j(self, code, obj):
        b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.endswith("/multiace/api/state"):
            return self._j(200, state())
        if self.path.endswith("/multiace/api/slot-override"):
            if not MODE["ovlist"]:
                return self._j(404, {"detail": "Not Found"})
            return self._j(200, {"overrides": {"%d_%d" % k: dict(v, ace=k[0], slot=k[1]) for k, v in OV.items()}})
        return self._j(404, {"detail": "Not Found"})
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); body = json.loads(self.rfile.read(n) or b"{}")
        if self.path.endswith("/multiace/api/slot-override"):
            OV[(body["ace"], body["slot"])] = {k: body.get(k) or "" for k in ("material", "brand", "subtype", "color")}
            CALLS.append(("set", body["ace"], body["slot"])); return self._j(200, {"ok": True})
        if self.path.endswith("/multiace/api/macro"):
            MAC.append((body["name"], body["args"]))
            if body["name"] == "ACE_SPOOL_ASSIGN":
                k = "%d_%d" % (body["args"]["ACE"], body["args"]["SLOT"])
                if body["args"].get("ID"):
                    BIND[k] = int(body["args"]["ID"])
                else:
                    BIND.pop(k, None)
            return self._j(200, {"script": "x", "result": "ok"})
        return self._j(404, {"detail": "Not Found"})
    def do_DELETE(self):
        p = self.path.split("/multiace/api/slot-override/")
        if len(p) == 2:
            a, s = (int(x) for x in p[1].split("/"))
            OV.pop((a, s), None); CALLS.append(("del", a, s)); return self._j(200, {"ok": True})
        return self._j(404, {"detail": "Not Found"})
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
HOST = "127.0.0.1:%d" % srv.server_address[1]

class FW:
    def __init__(s): s.posts = []
    def post(s, d): s.posts.append(json.loads(json.dumps(d)))
    def is_open(s): return True
    def close(s): pass
W = mb.U1PreflightWindow(); W.window = FW()
W.job = {"path": "/tmp/retour.gcode", "name": "retour.gcode", "host": HOST, "id": 1}
W.report = {"slicer_colors": [{"t": 4, "hex": "#43a047", "material": "PLA"}, {"t": 2, "hex": "#ffffff", "material": "PETG"}]}
last = lambda: W.window.posts[-1]
def reset():
    PHYS.clear(); OV.clear(); BIND.clear(); MAC.clear(); CALLS.clear(); W._undo = []; MODE.update(printing=False, ovlist=True)
ROUGE = {"material": "PLA", "brand": "Sunlu", "subtype": "Silk", "color": "#e53935"}
PETG = {"material": "PETG", "brand": "SUNLU", "subtype": "Matte", "color": "#123456"}
GRIS = {"material": "PLA", "brand": "", "subtype": "", "color": "#cccccc"}

# ---------------------------------------------------------------- 1. Python
reset()
PHYS[(0, 2)] = {"rfid": False}; OV[(0, 2)] = dict(ROUGE)          # nouvelle bobine posée, l'étiquette du rouge restait
W._newspool({"step": 4, "t": 4, "to_ace": 0, "to_slot": 2})
check(OV[(0, 2)] == {"material": "PLA", "brand": "", "subtype": "", "color": "#43a047"} and last()["type"] == "done"
      and last()["ok"] and last()["step"] == 4 and last()["undo"] == 1, "nouvelle bobine notée, un geste à annuler : %s" % last())
MAC.clear(); W._undo_last()
check(OV[(0, 2)] == ROUGE, "retour : l'étiquette d'avant est remise : %s" % OV.get((0, 2)))
check(last() == {"type": "undone", "ok": True, "step": 4, "undo": 0, "text": "Geste annulé : ACE 1 · slot 3 remis comme avant dans la U1."},
      "réponse : %s" % last())
check(MAC == [("MULTIACE_REFRESH_OVERRIDES", {})], "multiACE relit ses étiquettes : %s" % MAC)
W._undo_last()
check(last()["type"] == "undone" and not last()["ok"] and last()["text"] == "Rien à annuler.", "plus rien : « Rien à annuler. »")

reset()
PHYS[(1, 0)] = {"rfid": False}
W._newspool({"step": 0, "t": 2, "to_ace": 1, "to_slot": 0})
check(OV.get((1, 0), {}).get("color") == "#ffffff", "slot sans étiquette avant : étiquette posée")
W._undo_last()
check((1, 0) not in OV and CALLS[-1] == ("del", 1, 0), "retour : étiquette retirée (il n'y en avait pas) : %s" % CALLS[-1:])

reset()                                                            # deux gestes : le plus récent d'abord
PHYS[(0, 2)] = {"rfid": False}; OV[(0, 2)] = dict(ROUGE); PHYS[(1, 0)] = {"rfid": False}
W._newspool({"step": 0, "t": 4, "to_ace": 0, "to_slot": 2}); W._newspool({"step": 1, "t": 2, "to_ace": 1, "to_slot": 0})
check(last()["undo"] == 2, "deux gestes à annuler")
W._undo_last()
check((1, 0) not in OV and OV[(0, 2)]["color"] == "#43a047" and last()["step"] == 1 and last()["undo"] == 1, "1er retour : le 2e geste seulement")
W._undo_last()
check(OV[(0, 2)] == ROUGE and last()["step"] == 0 and last()["undo"] == 0, "2e retour : le 1er geste")

def moved_setup():
    reset()
    PHYS[(0, 0)] = {"rfid": False}                                 # bobine posée dans ACE 1 · slot 1, slot 2 vidé
    OV[(0, 1)] = dict(PETG); OV[(0, 0)] = dict(GRIS)
    BIND.update({"0_1": 5, "0_0": 7})
    W.load = {"ident": {"0_1": dict(PETG, source="override", spool="5")}}
moved_setup()
W._moved({"step": 2, "from_ace": 0, "from_slot": 1, "to_ace": 0, "to_slot": 0})
check(OV.get((0, 0)) == PETG and (0, 1) not in OV and BIND == {"0_0": 5} and last()["undo"] == 1,
      "bobine déplacée : étiquette et bobine de la table suivent (%s, %s)" % (OV, BIND))
MAC.clear(); W._undo_last()
check(OV.get((0, 0)) == GRIS and OV.get((0, 1)) == PETG, "retour : étiquettes des deux slots remises : %s" % OV)
check(BIND == {"0_0": 7, "0_1": 5}, "retour : bobines de la table remises : %s" % BIND)
check(MAC == [("ACE_SPOOL_ASSIGN", {"ACE": 0, "SLOT": 0}), ("ACE_SPOOL_ASSIGN", {"ACE": 0, "SLOT": 0, "ID": "7"}),
              ("ACE_SPOOL_ASSIGN", {"ACE": 0, "SLOT": 1, "ID": "5"}), ("MULTIACE_REFRESH_OVERRIDES", {})],
      "délier d'abord, puis relier : %s" % MAC)
check(last()["text"] == "Geste annulé : ACE 1 · slot 2 et ACE 1 · slot 1 remis comme avant dans la U1.", "message : %s" % last()["text"])

moved_setup(); MODE["ovlist"] = False                              # multiACE sans liste d'étiquettes lisible
W._moved({"step": 2, "from_ace": 0, "from_slot": 1, "to_ace": 0, "to_slot": 0})
W._undo_last()
check(OV.get((0, 0)) == GRIS and OV.get((0, 1)) == PETG and BIND == {"0_0": 7, "0_1": 5},
      "sans liste d'étiquettes : état lu et identité connue suffisent (%s)" % OV)

reset()
PHYS[(1, 3)] = {"rfid": True, "color": "#00ff00", "material": "PLA"}
W._newspool({"step": 3, "t": 4, "to_ace": 1, "to_slot": 3})
check(not CALLS and last()["ok"] and last()["undo"] == 1, "bobine RFID : rien écrit, geste quand même annulable")
MAC.clear(); W._undo_last()
check(not CALLS and not MAC and last()["ok"] and last()["text"] == "Geste annulé : ACE 2 · slot 4 remis comme avant dans la U1.",
      "retour d'une bobine RFID : rien à écrire")

reset()
PHYS[(0, 2)] = {"rfid": False}; OV[(0, 2)] = dict(ROUGE)
W._newspool({"step": 0, "t": 4, "to_ace": 0, "to_slot": 2})
MODE["printing"] = True; W._undo_last()
check(not last()["ok"] and "la U1 imprime" in last()["text"] and len(W._undo) == 1 and OV[(0, 2)]["color"] == "#43a047",
      "pendant une impression : refusé, rien perdu (%s)" % last()["text"])
MODE["printing"] = False; W._undo_last()
check(last()["ok"] and OV[(0, 2)] == ROUGE, "puis, imprimante prête : annulé")

# plus rien à annuler
def one():
    reset(); PHYS[(0, 2)] = {"rfid": False}; W._newspool({"step": 0, "t": 4, "to_ace": 0, "to_slot": 2}); return len(W._undo)
one(); W._closed()
check(W._undo == [], "fenêtre fermée : plus rien à annuler"); W.window = FW()
one(); W._reply(True, "Impression lancée", final=True)
check(W._undo == [] and last()["undo"] == 0, "impression lancée : plus rien à annuler")
W.job.pop("final", None)
n = one(); W.start(W.job["path"], W.job["name"], W.job["host"], delay=999)
check(n == 1 and len(W._undo) == 1, "bobines relues (même fichier, même U1) : le geste reste annulable")
W.start("/tmp/autre.gcode", "autre.gcode", HOST, delay=999)
check(W._undo == [], "autre fichier : plus rien à annuler")
n = one(); W.start(W.job["path"], W.job["name"], "10.9.9.9", delay=999)
check(n == 1 and W._undo == [], "autre U1 : plus rien à annuler")
src = open(FILE, encoding="utf-8").read()
check('"undo": len(self._undo)}' in src and "self._undo = []             # envoyé" in src, "nombre de gestes annulables envoyé à la fenêtre ; vidé à l'envoi")

# ---------------------------------------------------------------- 2. Chrome
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
real = ["Haut débit", "Haut débit", "Standard", "Haut débit"]
def rep(moved):
    a0, a1 = ((0, 0), (0, 3)) if moved else ((0, 1), (0, 2))
    return {"plans": {"slicer": {"feasible": True, "swaps": 6, "mapping": [{"t": 0, "slot": {"ace": 0, "slot": a0[1], "color": "#123456", "material": "PETG"}, "tier": "exact_hex"},
                                                                           {"t": 1, "slot": {"ace": 0, "slot": a1[1], "color": "#e02020", "material": "PLA"}, "tier": "exact_hex"}]},
                      "optimize": {"feasible": True, "swaps": 1, "mapping": [{"t": 0, "slot": {"ace": 0, "slot": 0, "color": "#123456"}, "tier": "planned"},
                                                                              {"t": 1, "slot": {"ace": 0, "slot": 3, "color": "#e02020"}, "tier": "planned"}]}},
            "slicer_colors": [{"t": 0, "hex": "#123456"}, {"t": 1, "hex": "#e02020"}],
            "live_slots": [{"ace": 0, "slot": a0[1], "color": "#123456", "material": "PETG"}, {"ace": 0, "slot": a1[1], "color": "#e02020", "material": "PLA"}], "num_aces": 1}
def data(moved=False, undo=0):
    return {"name": "x.gcode", "report": rep(moved), "labels": mb.PLAN_LABELS, "prefs": {}, "info": {"sliced": [], "grams": [], "order": []},
            "load": {"slots": {}, "real": real, "dia": "0.4"}, "can_force": True, "can_queue": True, "undo": undo}
def page(nm, d):
    open("/home/claude/testdata/%s.html" % nm, "w").write(mb.i18n_page(mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(d))))
    return "file:///home/claude/testdata/%s.html" % nm
sent = lambda pg: [m for m in pg.evaluate("window.__p") if m.get("a") not in ("watch",)]
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = br.new_page(viewport={"width": 1100, "height": 1300}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    snd = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
    pg.goto(page("retour_fr", data())); pg.wait_for_timeout(200)
    pg.click("input[value=optimize]"); pg.wait_for_timeout(60)
    check(pg.locator("#undo").count() == 0, "rien de fait : pas de bouton « Revenir en arrière »")
    pg.click("#place"); pg.wait_for_timeout(80)
    check("1 / 2" in pg.inner_text(".prog") and pg.locator("#undo").count() == 0, "placement pas à pas : geste 1 / 2, pas de bouton")
    pg.locator(".cur [data-mv]").click(); m0 = sent(pg)[-1]
    snd({"type": "done", "ok": True, "text": "Bobine notée dans ACE 1 · slot 1.", "step": m0["step"], "undo": 1}); pg.wait_for_timeout(80)
    check("2 / 2" in pg.inner_text(".prog") and pg.locator(".cur #undo").count() == 1 and pg.inner_text("#undo") == "Revenir en arrière",
          "geste 1 fait : bouton « Revenir en arrière » dans la carte du geste 2")
    pg.screenshot(path="/home/claude/prive/test/shots/v053_retour_fr.png")
    pg.evaluate("window.__p.length=0"); pg.click("#undo"); pg.wait_for_timeout(60)
    check(sent(pg) == [{"a": "undo"}] and pg.is_disabled(".cur [data-mv]"), "clic : retour demandé, boutons bloqués pendant ce temps")
    snd({"type": "undone", "ok": True, "text": "Geste annulé : ACE 1 · slot 2 et ACE 1 · slot 1 remis comme avant dans la U1.", "step": m0["step"], "undo": 0})
    pg.wait_for_timeout(80)
    check("1 / 2" in pg.inner_text(".prog") and pg.locator("#undo").count() == 0 and "Geste annulé" in pg.inner_text(".bar")
          and not pg.is_disabled(".cur [data-mv]"), "le geste 1 redevient à faire, message affiché")
    check(sent(pg) == [{"a": "undo"}], "pas de relecture : la fenêtre avait le geste coché")
    pg.locator(".cur [data-mv]").click(); s0 = sent(pg)[-1]["step"]
    snd({"type": "done", "ok": True, "text": "ok", "step": s0, "undo": 1}); pg.wait_for_timeout(60)
    pg.evaluate("window.__p.length=0"); pg.click("#undo"); pg.wait_for_timeout(40)
    snd({"type": "undone", "ok": False, "text": "Échec : la U1 imprime", "step": None, "undo": 1}); pg.wait_for_timeout(60)
    check("2 / 2" in pg.inner_text(".prog") and "la U1 imprime" in pg.inner_text(".bar") and pg.locator("#undo").count() == 1
          and not pg.is_disabled("#undo"), "échec : message, le geste reste fait, on peut réessayer")
    pg.locator(".cur [data-mv]").click(); s1 = sent(pg)[-1]["step"]
    snd({"type": "done", "ok": True, "text": "ok", "step": s1, "undo": 2}); pg.wait_for_timeout(80)
    check(sent(pg)[-1] == {"a": "reload"}, "dernier geste fait : bobines relues (comme avant)")
    snd({"type": "data", "data": data(moved=True, undo=2)}); pg.wait_for_timeout(120)
    check("Les bobines sont en place" in pg.inner_text("body") and pg.locator(".ready #undo").count() == 1,
          "bobines en place : « Revenir en arrière » reste possible")
    pg.evaluate("window.__p.length=0"); pg.click("#undo"); pg.wait_for_timeout(40)
    snd({"type": "undone", "ok": True, "text": "Geste annulé : ACE 1 · slot 3 et ACE 1 · slot 4 remis comme avant dans la U1.", "step": s1, "undo": 1})
    pg.wait_for_timeout(80)
    check(sent(pg) == [{"a": "undo"}, {"a": "reload"}], "geste plus coché dans la fenêtre : bobines relues : %s" % sent(pg))
    snd({"type": "data", "data": data(moved=False, undo=1)}); pg.wait_for_timeout(120)
    pg.click("input[value=optimize]"); pg.wait_for_timeout(60)
    check(pg.locator(".steps #undo").count() == 1 and pg.locator("[data-mv]").count() == 2, "liste des gestes : bouton en tête")
    check(not errs, "aucune erreur JS : %s" % errs)
    pg.close()
    for lang, want in (("en", "Back one move"), ("de", "Einen Handgriff zurück"), ("zh", "退回上一步")):
        mb._LANG["v"] = lang
        pg = br.new_page(viewport={"width": 1100, "height": 1300}); e2 = []; pg.on("pageerror", lambda e: e2.append(str(e)))
        pg.goto(page("retour_" + lang, data(undo=1))); pg.wait_for_timeout(250)
        pg.click("input[value=optimize]"); pg.wait_for_timeout(60); pg.click("#place"); pg.wait_for_timeout(120)
        tip = pg.get_attribute("#undo", "title") or ""
        check(pg.inner_text("#undo") == want and tip and "C’est fait" not in tip and "«" not in tip, lang + " : bouton « %s », infobulle : %s" % (pg.inner_text("#undo"), tip))
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "undone", "ok": True, "step": None, "undo": 0,
                                                       "text": "Geste annulé : ACE 1 · slot 2 et ACE 1 · slot 1 remis comme avant dans la U1."})
        pg.wait_for_timeout(120)
        bar = pg.inner_text(".bar")
        check("Geste" not in bar and "remis" not in bar and "2" in bar, lang + " : message traduit : %s" % bar.split("\n")[0])
        if lang == "en":
            pg.screenshot(path="/home/claude/prive/test/shots/v053_retour_en.png")
        check(not e2, lang + " : aucune erreur JS : %s" % e2)
        pg.close()
    br.close()
mb._LANG["v"] = "fr"
srv.shutdown()
print("TOUT OK" if not fails else "%d ÉCHEC(S)" % fails)
