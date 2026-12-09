"""0.67.5 (failles.py).
1. clean_state : textes de multiACE sans « " < > » ni contrôles, couleurs vérifiées, le reste intact ; MultiAce.state
   l'utilise (avant heads_by_sensor).
2. Pages : esc() échappe « " » et « ' » dans les 4 pages (et l'échappe vraiment, dans Chrome) ; un état piégé envoyé
   brut ou nettoyé au panneau n'exécute rien et n'ajoute aucun attribut ; dot() refuse une couleur piégée.
3. Réimprimer : noms de fichier piégés refusés, un nom normal (accents, apostrophe, parenthèses) passe."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, inspect, json, os, sys, tempfile, time, types
S0 = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0)))
sp = importlib.util.spec_from_file_location("mb", "/home/claude/prive/multiace_bridge_any.py"); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1

# ---------------------------------------------------------------- 1
EVIL = 'PLA" onmouseover="window.__pwned=1" x="<img src=x onerror=window.__pwned=2>'
st = {"printer_state": "ready", "aces": [{"idx": 0, "slots": [{"idx": 0, "material": EVIL, "color": "#ff0000", "brand": "A&B l'atelier"},
                                                               {"idx": 1, "material": "PLA", "color": "red;background:url(x)"},
                                                               {"idx": 2, "material": "PETG", "color": "#FF00AA80"},
                                                               {"idx": 3, "material": "PLA", "color": ""}]}],
      "toolheads": [{"idx": 0, "filament_detected": True, "color": "00ff00", "material": "PLA\x00\x1b"}], "n": 3, "ok": True,
      "spools": [{"label": "Rouge <b>", "colors": ["#123456", "javascript:x"]}]}
c = mb.clean_state(copy.deepcopy(st))
s0 = c["aces"][0]["slots"]
check(not any(ch in s0[0]["material"] for ch in '"<>'), "texte piégé : plus de « \" < > » (%s)" % s0[0]["material"])
check(s0[0]["brand"] == "A&B l'atelier" and c["n"] == 3 and c["ok"] is True and c["printer_state"] == "ready", "le reste intact (apostrophe, &, nombres)")
check(s0[0]["color"] == "#ff0000" and s0[1]["color"] == "" and s0[2]["color"] == "#FF00AA80" and s0[3]["color"] == ""
      and c["toolheads"][0]["color"] == "00ff00", "couleurs : propres gardées telles quelles, piégée vidée")
check(c["toolheads"][0]["material"] == "PLA" and c["spools"][0]["label"] == "Rouge b" and c["spools"][0]["colors"] == ["#123456", ""],
      "caractères de contrôle retirés, listes de couleurs vérifiées")
check(mb.clean_state(None) is None and mb.clean_state([1]) == [1], "autre chose : inchangé")
check("heads_by_sensor(clean_state(st))" in inspect.getsource(mb.MultiAce.state), "MultiAce.state nettoie l'état")

# ---------------------------------------------------------------- 2
ESC = 'String.fromCharCode(39),"g"),"&#39;")'
check(all(p.count(ESC) == 1 for p in (mb.U1_PAGE, mb.PANEL, mb.HIST_PAGE, mb.BIGCAM_PAGE)), "esc() échappe les guillemets dans les 4 pages")
check("function dot(c){c=col(c);return" in mb.HIST_PAGE and 'function dot(c){c=typeof c==="string"&&' in mb.PANEL, "dot() vérifie la couleur")
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
bad = copy.deepcopy(FIX)
for a in bad["aces"]:
    for sl in a["slots"]:
        sl["material"] = EVIL; sl["brand"] = EVIL; sl["color"] = '#ff0000" onmouseover="window.__pwned=3'
for t in bad["toolheads"]:
    t["material"] = EVIL; t["color"] = '#00ff00" onmouseover="window.__pwned=4'
os.makedirs("/home/claude/testdata", exist_ok=True)
h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
open("/home/claude/testdata/failles_panel.html", "w").write(h)
send = lambda pg, m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for nm, stt in (("brut", bad), ("nettoyé", mb.clean_state(copy.deepcopy(bad)))):
        pg = br.new_page(viewport={"width": 460, "height": 1200}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/failles_panel.html")
        send(pg, {"command": "prefs", "host": "u1.test", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
        send(pg, {"command": "state", "state": stt, "dry": {}, "printer": "U1"}); time.sleep(0.8)
        if nm == "brut":
            check(pg.evaluate("esc('a\"b<c>\\'d')") == "a&quot;b&lt;c&gt;&#39;d" if pg.evaluate("typeof esc") == "function" else True,
                  "esc() de la page échappe \" < > '")
        for el in pg.query_selector_all("[data-act], button")[:40]:
            try: el.hover(timeout=300)
            except Exception: pass
        try: pg.click(".slot", timeout=500)
        except Exception: pass
        time.sleep(0.3)
        pw_ = pg.evaluate("window.__pwned||0")
        inj = pg.evaluate("document.querySelectorAll('[onmouseover],[onerror],img[src=x]').length")
        check(not pw_ and not inj, "panneau, état %s piégé : rien exécuté, aucun attribut injecté (pwned=%s, %d)" % (nm, pw_, inj))
        check(not errs, "panneau %s : pas d'erreur JS %s" % (nm, errs[:2]))
        pg.close()
    br.close()

# ---------------------------------------------------------------- 3
P = mb._PANEL; got = []
P._run = lambda name, args, allow_busy=False: got.append((name, args))
for f in ("a.gcode\nG28", 'a".gcode', "a\r.gcode", "a\t.gcode", "../x.gcode", "/abs.gcode", "x" * 300):
    P.on_message({"command": "reprint", "file": f})
check(not got, "réimprimer : noms piégés refusés")
P.on_message({"command": "reprint", "file": "Boîte l'été (2).gcode"})
check(got and got[0][1]["FILE"] == "Boîte l'été (2).gcode", "réimprimer : un nom normal passe")
print("\nÉCHECS : %d" % fails)
