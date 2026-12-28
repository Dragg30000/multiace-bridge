"""0.72.1 : « Mes bobines » avec Spoolman (bobines_spoolman.py).
1. Python : fausse table multiACE qui se comporte comme ace_spool.py (une bobine Spoolman déliée quitte la table, un slot plein
   refuse) + faux Spoolman HTTP qui n'accepte que GET : stock, repli par multiACE, poser, déplacer, retirer, refus.
2. Panneau : source affichée, anciennes bobines masquées, stock complet, fiche fermée, liste d'un slot, mode local inchangé, 7 langues."""
exec(open("/home/claude/prive/test/compat069.py").read())
import copy, http.server, importlib.util, json, os, sys, tempfile, threading, time, types
S0 = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0)))
sp = importlib.util.spec_from_file_location("mb", "/home/claude/prive/multiace_bridge_any.py"); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True); fails += 0 if c else 1

def smspool(i, name, mat, col, ven, left, net=1000, **k):
    return dict({"id": i, "remaining_weight": left, "archived": False, "filament": {"name": name, "material": mat, "color_hex": col, "weight": net, "vendor": {"name": ven}}}, **k)
STOCK = [smspool(1, "PLA 10", "PLA", "E02020", "Polymaker", 700.4), smspool(2, "Transparent", "PETG", "F0F0F0", "Generic", 491), smspool(3, "PLA 09", "PLA", "000000", "Elegoo", 604),
         smspool(4, "PLA 08", "PLA", "F5E6C8", "Elegoo", 40), smspool(9, "Rangée", "PLA", "00FF00", "X", 5, archived=True), smspool(12, "Arc-en-ciel", "PLA", None, "Eryone", None)]
STOCK[5]["filament"]["multi_color_hexes"] = "FF0000,00FF00"
verbs = []
class H(http.server.BaseHTTPRequestHandler):
    def _r(self):
        verbs.append((self.command, self.path))
        b = json.dumps(STOCK if self.path == "/api/v1/spool" else {"value": '"EUR"'}).encode()
        self.send_response(200 if self.command == "GET" else 500); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = _r
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
SMURL = "http://127.0.0.1:%d" % srv.server_port

def row(i, sm, mat, col, ven, label, g):
    return {"id": str(i), "material": mat, "color": col, "vendor": ven, "subtype": "Basic", "spoolman_id": sm, "label": label, "sku": "", "used_mm": 0.0, "weight_g": g, "weight_initial_g": 1000}
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
ST = copy.deepcopy(FIX)
while len(ST["aces"]) < 2:
    a = copy.deepcopy(ST["aces"][0]); a["idx"] = len(ST["aces"]); ST["aces"].append(a)
for a in ST["aces"]:
    for s in a["slots"]: s["state"] = "ready"; s["source"] = "override"; s.setdefault("color", "#ffffff"); s.setdefault("material", "PLA")
ST.update(printer_state="standby", spool_mode="spoolman", spoolman_url=SMURL)
ST["spools"] = {"17": row(17, "", "PETG", "F0F0F0", "Generic", "Transparent", 491), "31": row(31, "", "PLA", "E02020", "Polymaker", "PLA 10", 345),
                "49": row(49, "2", "PETG", "F0F0F0", "Generic", "Transparent", 480), "50": row(50, "", "PLA", "111111", "Local", "Locale posée", 300)}
ST["spool_binding"] = {"0_1": "49", "1_0": "50"}

# ------------------------------------------------ fausse U1 (règles d'ace_spool.py)
state, log = copy.deepcopy(ST), []
class U1:
    def __init__(self, host): pass
    def state(self, timeout=None): return copy.deepcopy(state)
    def get_json(self, path, timeout=None):
        log.append(("GET", path))
        if path.startswith("/spoolman/search"):
            return {"rows": [{"spoolman_id": str(x["id"]), "name": x["filament"]["name"], "vendor": "V", "material": "PLA", "color": "ABCDEF", "weight_g": 10.0} for x in STOCK if not x["archived"]]}
        return {}
    def post_json(self, path, v, timeout=None):
        log.append(("POST", path, v)); assert path == "/spoolman/adopt"
        x = next((x for x in STOCK if str(x["id"]) == v["spoolman_id"]), None)
        if not x: raise mb.MultiAceError("HTTP 404")
        i = max(int(k) for k in state["spools"]) + 1
        f = x["filament"]; state["spools"][str(i)] = row(i, str(x["id"]), f["material"], f["color_hex"] or "", f["vendor"]["name"], f["name"], x["remaining_weight"])
        return {"ok": True, "id": str(i)}
    def set_override(self, *a): log.append(("OV",) + a)
    def clear_override(self, *a): log.append(("CLR",) + a)
    def macro(self, name, a, timeout=None):
        log.append((name, dict(a))); B, S = state["spool_binding"], state["spools"]
        def drop(sid):
            if S.get(sid, {}).get("spoolman_id") and sid not in B.values(): S.pop(sid)
        if name == "ACE_SPOOL_ASSIGN":
            k = "%d_%d" % (a["ACE"], a["SLOT"])
            if not a.get("ID"):
                old = B.pop(k, None)
                if old: drop(old)
                return
            if a["ID"] not in S: raise mb.MultiAceError("No spool #%s in the table" % a["ID"])
            for kk, v in list(B.items()):
                if v == a["ID"] and kk != k:
                    x, y = map(int, kk.split("_"))
                    if state["aces"][x]["slots"][y]["state"] != "empty": raise mb.MultiAceError("bound elsewhere")
                    B.pop(kk)
            old = B.get(k); B[k] = a["ID"]
            if old and old != a["ID"]: drop(old)
mb.MultiAce = U1
mb.effective_host = lambda *a, **k: "u1.test"
pc = mb.AcePanelController(); posts = []; pc._post = posts.append; pc._refresh = lambda: None
def reset(**k):
    global state
    state = copy.deepcopy(ST); state.update(k); mb._SPOOLMAN.clear()
def run(m, wait=0.35):
    log.clear(); posts.clear(); pc.on_message(m); time.sleep(wait)
    d = [x for x in posts if x.get("command") == "done"]; return d[-1] if d else {}
bound = lambda k: state["spools"].get(state["spool_binding"].get(k), {}).get("spoolman_id")

run({"command": "sm_stock"}); p = next((x for x in posts if x["command"] == "sm_stock"), {})
R = {r["id"]: r for r in p.get("rows") or []}
check(set(R) == {"1", "2", "3", "4", "12"} and R["1"] == {"id": "1", "label": "PLA 10", "vendor": "Polymaker", "material": "PLA", "color": "E02020", "weight_g": 700.4, "weight_initial_g": 1000.0} and p["cut"] is False, "stock lu dans Spoolman, archivée écartée")
check(R["12"]["color"] == "FF0000" and R["12"]["weight_g"] is None, "bobine multicolore : première couleur ; poids inconnu gardé inconnu")
reset(spoolman_url="http://127.0.0.1:9"); run({"command": "sm_stock"}, 0.8); p = posts[-1]
check(len(p["rows"]) == 5 and ("GET", "/spoolman/search?q=") in log, "Spoolman injoignable depuis le PC : lu par multiACE")
_g = U1.get_json; U1.get_json = lambda self, *a, **k: (_ for _ in ()).throw(mb.MultiAceError("non")); mb._SPOOLMAN.clear(); run({"command": "sm_stock"}, 0.8)
check(posts[-1]["rows"] is None, "aucun des deux : dit, sans fausse liste"); U1.get_json = _g
reset(spool_mode="local"); run({"command": "sm_stock"}); check(not posts, "mode local : Spoolman pas lu")
opened = []; mb.open_browser = opened.append; reset()
for pg_ in ("", "create", "show/12", "../x", "show/1?x"): run({"command": "sm_open", "page": pg_}, 0.15)
check(opened == [SMURL + "/", SMURL + "/spool/create", SMURL + "/spool/show/12"], "« Ouvrir Spoolman » : pages connues seulement %s" % opened)

d = run({"command": "spool", "op": "add", "color": "#123456", "material": "PLA", "weight": 100})
check(d.get("ok") is False and "Spoolman" in d["text"] and not [x for x in log if x[0].startswith("ACE")], "ajout refusé en mode Spoolman (sinon bobine invisible)")
d = run({"command": "spool", "op": "save", "id": "49", "weight": 100}); check(d.get("ok") is False and not [x for x in log if x[0].startswith("ACE")], "poids d'une bobine Spoolman : refusé")
d = run({"command": "spool", "op": "save", "id": "sm1", "lane": "0_2"})
check(d.get("ok") and bound("0_2") == "1" and ("OV", 0, 2, "PLA", "Polymaker", "Basic", "#e02020") in log, "poser une bobine du stock Spoolman : reprise par multiACE puis liée")
check("17" in state["spools"] and "31" in state["spools"], "bobines locales toujours dans la table")
d = run({"command": "spool", "op": "save", "id": "49", "lane": "0_3"}); check(d.get("ok") is False and bound("0_1") == "2" and "SM2" in d["text"], "slot d'origine encore plein : refus clair, rien déplacé (%s)" % d.get("text"))
state["aces"][0]["slots"][1]["state"] = "empty"
d = run({"command": "spool", "op": "save", "id": "49", "lane": "0_3"}); check(d.get("ok") and bound("0_3") == "2" and "0_1" not in state["spool_binding"], "slot d'origine vide : bobine déplacée sans quitter la table")
d = run({"command": "spool", "op": "save", "id": "49", "lane": ""}); check(d.get("ok") and "0_3" not in state["spool_binding"], "remise en stock")
d = run({"command": "spool", "op": "save", "id": "sm77", "lane": "0_3"}); check(d.get("ok") is False, "bobine disparue de Spoolman : échec dit")

E = {"command": "edit", "ace": 0, "slot": 0, "color": "#112233", "material": "PLA", "brand": "B", "subtype": "", "weight": "300", "apply_spool": True}
reset(); d = run(dict(E, spool="sm3")); check(d.get("ok") and bound("0_0") == "3" and not [x for x in log if x[0] == "ACE_SPOOL_SET"], "fiche d'un slot : bobine du stock Spoolman choisie")
for v in ("new", "copy:49", "17"):
    reset(); d = run(dict(E, spool=v)); check(d.get("ok") is False and "0_0" not in state["spool_binding"] and not [x for x in log if x[0] == "ACE_SPOOL_ADD"], "fiche d'un slot : « %s » refusé" % v)
reset(); d = run(dict(E, spool=None, label="Nom")); check(d.get("ok") and not [x for x in log if x[0] == "ACE_SPOOL_ADD"], "nom sans bobine : pas de bobine locale créée")
d = run(dict(E, slot=1, spool="49")); check(d.get("ok") and not [x for x in log if x[0] == "ACE_SPOOL_SET"] and bound("0_1") == "2", "bobine Spoolman déjà posée : étiquette seule, table intacte")
d = run(dict(E, ace=1, spool="50")); check([x for x in log if x[0] == "ACE_SPOOL_SET"][0][1]["WEIGHT"] == 300, "bobine locale posée : toujours modifiable")
d = run(dict(E, slot=1, spool="")); check("0_1" not in state["spool_binding"], "détacher : fait")

# « C'est fait » puis « Revenir en arrière »
class W: 
    def post(self, m): posts.append(m)
def moved(full):
    reset(); state["aces"][0]["slots"][1]["state"] = "ready" if full else "empty"
    w = mb.U1PreflightWindow.__new__(mb.U1PreflightWindow); w.job = {"host": "u1.test", "path": "x"}; w._lock = threading.Lock(); w._undo = []; w._undoing = False; w.window = W()
    w.load = {"ident": {"0_1": {"spool": "49", "source": "override", "color": "#f0f0f0", "material": "PETG"}}}; w._reply = lambda ok, t, step=None: posts.append({"ok": ok, "text": t})
    posts.clear(); w._moved({"step": 1, "from_ace": 0, "from_slot": 1, "to_ace": 1, "to_slot": 2}); return w
for full in (False, True):
    w = moved(full); check(posts and posts[-1].get("ok") and bound("1_2") == "2" and "0_1" not in state["spool_binding"], "« C'est fait » (ancien slot %s) : bobine Spoolman suivie %s" % ("plein" if full else "vide", posts[-1]))
    w._undo_last(); check(bound("0_1") == "2" and "1_2" not in state["spool_binding"], "… puis « Revenir en arrière »")

check([x["mem"] for x in mb.fill_spools(ST) if x["key"] == "0_1"] == ["sm:2"], "« Remplir Préparer » : choix gardé par numéro Spoolman")
check(all(v[0] == "GET" for v in verbs) and verbs, "Spoolman : que des lectures")

# ---------------------------------------------------------------- panneau
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
SRC = open("/home/claude/prive/test/bobines_test.py").read()
exec(next(l for l in SRC.splitlines() if l.startswith("PREFS")))
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);return !!(e&&e.offsetParent!==null)||!!(e&&getComputedStyle(e).position==='fixed'&&!e.hidden)}", s)
ROWS = list(R.values())
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh", "es", "it", "ja"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        f = tempfile.mktemp(suffix=".html"); open(f, "w").write(mb.i18n_page(h) if lang != "fr" or not os.environ.get("MB_NO_TERMS") else h)
        mb._LANG["v"] = "fr"
        pg = br.new_page(viewport={"width": 400, "height": 1100}, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file://" + f); pg.wait_for_timeout(150)
        send = lambda m: (pg.evaluate("m=>window.__h.forEach(f=>f(m))", m), pg.wait_for_timeout(150))
        txt = lambda s: pg.evaluate("s=>{var e=document.querySelector(s);return e?e.innerText:''}", s)
        rows = lambda: pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#boblist .bobr'),r=>r.dataset.bob)")
        cmds = lambda c: [m for m in pg.evaluate("window.__p") if m.get("command") == c]
        send(PREFS); send({"command": "state", "state": ST, "host": "127.0.0.1:1"}); pg.click("#bobb"); pg.wait_for_timeout(150)
        check(len(cmds("sm_stock")) == 1 and set(rows()) == {"49", "50"}, lang + " : stock demandé une fois ; en attendant, bobines posées seulement")
        send({"command": "sm_stock", "rows": ROWS, "cut": False, "host": "127.0.0.1:1"})
        check(set(rows()) == {"49", "50", "sm1", "sm3", "sm4", "sm12"}, lang + " : tout le stock, sans anciennes ni doublon %s" % rows())
        head = txt("#bobsrc"); body = txt("#bobs")
        pg.screenshot(path="/home/claude/prive/test/shots/bobines_spoolman_%s.png" % lang)
        if lang == "fr":
            check("Source : Spoolman" in head and "2" in head.split("supprimé")[1], "source dite, 2 anciennes masquées (%r)" % head)
            r = lambda i: txt('#boblist .bobr[data-bob="%s"]' % i)
            check("491 g" in r("49") and "SM2" in r("49") and "même nom" not in r("49"), "poids de Spoolman, numéro SM, plus de faux doublon %r" % r("49"))
            check("pas dans Spoolman" in r("50") and "presque vide" in r("sm4") and "Ajouter dans Spoolman" in txt("#bobadd"), "locale posée signalée, presque vide, bouton d'ajout")
            pg.click('.bobr[data-bob="sm1"]'); pg.wait_for_timeout(80)
            check(not vis(pg, "#bob_l") and not vis(pg, "#bob_w"), "fiche Spoolman : ni nom ni poids à saisir")
            pg.screenshot(path="/home/claude/prive/test/shots/bobines_spoolman_fiche.png")
            pg.select_option("#bob_v", "0_2"); pg.click("#bob_ok"); pg.wait_for_timeout(80)
            check(cmds("spool") == [{"command": "spool", "op": "save", "id": "sm1", "lane": "0_2"}], "poser : un message")
            pg.click("#bobadd"); pg.click("#bobsrc [data-smo]"); pg.wait_for_timeout(80)
            check([m["page"] for m in cmds("sm_open")] == ["create", ""] and not vis(pg, "#bn_l"), "Ajouter et Ouvrir : page de Spoolman, pas de formulaire local")
            send({"command": "sm_stock", "rows": None, "cut": False, "host": "127.0.0.1:1"})
            check("ne répond pas" in txt("#bobsrc") and set(rows()) == {"49", "50"}, "Spoolman muet : dit, bobines connues seulement")
            send({"command": "sm_stock", "rows": ROWS, "cut": True, "host": "127.0.0.1:1"}); check("50 bobines au plus" in txt("#bobsrc"), "liste coupée : dit")
            pg.click("#bobx")
            # fiche d'un slot
            pg.evaluate("()=>{var e=document.querySelector('[data-pk=\"s:0:1\"]')||document.querySelector('[data-pk]');e.click()}"); pg.wait_for_timeout(150)
            if not pg.query_selector(".ed"):
                b = pg.query_selector('[data-ed="0_1"]'); b and b.click(); pg.wait_for_timeout(150)
            ids = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#e_splist .spo'),o=>o.dataset.v+(o.dataset.no?'!':''))")
            check({"sm1", "sm3", "sm4", "sm12", "49"} <= set(ids) and "50!" in ids and "17" not in ids and "new" not in ids and not [i for i in ids if i.startswith("copy")], "fiche d'un slot : stock Spoolman, sans copie ni bobine locale %s" % ids)
            check(pg.evaluate("()=>document.getElementById('e_w').disabled&&document.getElementById('e_n').disabled&&!document.getElementById('e_new')&&!document.getElementById('e_sp')") and pg.input_value("#e_w") == "491", "fiche d'un slot : nom et poids fermés, poids de Spoolman")
            pg.evaluate("()=>document.querySelector('#e_splist .spo[data-v=\"sm3\"]').click()"); pg.evaluate("()=>document.getElementById('e_ok').click()"); pg.wait_for_timeout(80)
            check(cmds("edit") and cmds("edit")[-1]["spool"] == "sm3" and cmds("edit")[-1]["color"] == "#000000", "choisir puis enregistrer : %s" % cmds("edit"))
            # mode local et multiACE sans spool_mode : comme avant
            for mode in ("local", None):
                s2 = copy.deepcopy(ST); s2["spool_mode"] = mode
                if mode is None: s2.pop("spool_mode")
                send({"command": "state", "state": s2, "host": "127.0.0.1:1"}); pg.click("#bobb"); pg.wait_for_timeout(100)
                check(set(rows()) == {"17", "31", "49", "50"} and "table de multiACE" in txt("#bobsrc") and txt("#bobadd").strip() == "+ Ajouter", "mode %s : liste de multiACE comme avant" % mode)
                pg.click("#bobx")
        else:
            pg.click('.bobr[data-bob="sm1"]'); pg.wait_for_timeout(80); allt = body + txt("#boblist")
            left = [w for w in ("Source :", "Ouvrir", "Ajouter", "viennent", "Anciennes", "pas dans", "Modifier", "Bobine Spoolman", "Enregistrer", "même nom") if w in allt and not (w == "Source :")]
            check(not left, lang + " : pas de français %s" % left)
        check(not errs, lang + " : sans erreur JS %s" % errs); pg.close()
    br.close()
print("ÉCHECS : %d" % fails); sys.exit(1 if fails else 0)
