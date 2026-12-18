"""0.70.3 : « Avant de trancher » et « Dernières impressions » se déplient en vue réduite et en mode Simple (depli_compact.py).
Capture de Tommy (18/12) : « Avant de trancher 2 » en vue réduite, flèche ▸ puis ▾, rien dessous : « ça ne se déplie pas ».
Panneau dans Chrome (faux OrcaSlicer) :
1. vue réduite : carte repliée au départ, un clic la déplie VRAIMENT (contenu visible), un autre la replie ; rien gardé dans les réglages ;
2. mode Simple (qui active aussi la vue réduite) : pareil ;
3. mode normal : comme avant (repli gardé dans les réglages) ; passer en vue réduite puis revenir garde le choix du mode normal ;
4. « Dernières impressions » (tuile) : pareil ;
5. 7 langues : pas d'erreur JS ; captures."""
import importlib.util, json, os, sys, tempfile, types
S0 = tempfile.mkdtemp()
class Cap:
    def __init__(self): self.posted = []
    def post_message(self, m): self.posted.append(m)
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=Cap),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0)))
MB = os.environ.get("MB_FILE", "/home/claude/prive/multiace_bridge_any.py")
sp = importlib.util.spec_from_file_location("mb", MB); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
from playwright.sync_api import sync_playwright
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""

def slot(i, col, mat="PLA"):
    if not col: return {"idx": i, "state": "empty", "color": None, "material": "", "source": "empty"}
    return {"idx": i, "state": "ready", "color": col, "material": mat, "source": "rfid"}
ST = {"display_index_base": 1, "mode": "multi", "printer_state": "ready",
      "aces": [{"idx": 0, "connected": True, "humidity": 40, "temp": 26, "dryer": {"status": "stop"},
                "slots": [slot(0, None), slot(1, None), slot(2, "#D8CFC0"), slot(3, "#6B4226")]},
               {"idx": 1, "connected": True, "humidity": 30, "temp": 26, "dryer": {"status": "stop"},
                "slots": [slot(0, None), slot(1, "#3A3A3A", "PETG"), slot(2, "#123C9C"), slot(3, "#B02020")]}],
      "toolheads": [{"idx": 0, "filament_detected": False, "ace": None, "slot": None},
                    {"idx": 1, "filament_detected": True, "ace": 1, "slot": 1, "color": "#3A3A3A", "material": "PETG"},
                    {"idx": 2, "filament_detected": True, "ace": 1, "slot": 2, "color": "#123C9C", "material": "PLA"},
                    {"idx": 3, "filament_detected": False, "ace": None, "slot": None}]}
real = ["Standard", "Standard", "Haut débit", "Standard"]     # T3 : buse Haut débit → « Buse à régler » + Noir absent = 2
# le projet du dragon : Bleu foncé + Noir (absent des ACE) → 2 choses à voir, comme sur la capture
PREP = dict(mb.slicing_advice(ST, real, ["#123C9C", "#000000"], ["Standard", "Standard"]), real=real, real_src="u1", manual=["", "", "", ""])
HIST = {"rows": [], "busy": False}
VIS = "(s)=>{var e=document.querySelector(s);return !!(e&&e.offsetParent&&e.getBoundingClientRect().height>0)}"
FOLDED = "(s)=>{var e=document.querySelector(s);return e?e.classList.contains('folded'):null}"
CHEV = "(s)=>{var e=document.querySelector(s+' .chev');return e?getComputedStyle(e).transform:null}"
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)

def page(br, lang, compact=False):
    mb._LANG["v"] = lang
    html = mb.i18n_page(mb.PANEL.replace("__VERSION__", mb.VERSION)).replace("<head>", "<head>" + FAKE, 1)
    path = "/home/claude/testdata/depli_%s.html" % lang; open(path, "w").write(html)
    mb._LANG["v"] = "fr"
    pg = br.new_page(viewport={"width": 380, "height": 1400}); err = []
    pg.on("pageerror", lambda e: err.append(str(e)))
    pg.goto("file://" + path); pg.wait_for_timeout(200)
    send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
    send({"command": "prefs", "host": "x", "screen": "off", "camera": "off", "compact": compact, "auto_home": True, "folds": {}, "prep_pos": "bottom"})
    send({"command": "state", "state": ST, "prep": PREP, "printer": "U1", "hist": HIST}); pg.wait_for_timeout(200)
    return pg, send, err
PF = lambda pg: [m for m in pg.evaluate("window.__p") if m.get("command") == "prefs_set" and "fold" in m]

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    # ---- 1. vue réduite (bouton « Réduire ») : la situation de Tommy
    pg, send, err = page(br, "fr", compact=True)
    check(pg.evaluate("document.body.classList.contains('compact')") and pg.evaluate(VIS, "#prep .ah") and "Avant de trancher" in pg.inner_text("#prep .ah")
          and pg.inner_text("#prep .ah .cnt") == "2", "vue réduite (réglage d'avant la 0.69.0, bouton caché) : carte « Avant de trancher 2 » en bas, comme sur la capture")
    check(pg.evaluate(FOLDED, "#prep .box") is True and not pg.evaluate(VIS, "#prep .pbody"), "vue réduite : repliée au départ (flèche ▸)")
    pg.screenshot(path="/home/claude/prive/test/shots/v0703_avant_replie.png", clip=pg.locator("#prep").bounding_box())
    pg.click("#prep .ah h2"); pg.wait_for_timeout(120)
    txt = pg.inner_text("#prep .pbody") if pg.evaluate(VIS, "#prep .pbody") else ""
    check(pg.evaluate(FOLDED, "#prep .box") is False and pg.evaluate(VIS, "#prep .pbody") and "Noir" in txt and "Buse à régler" in txt,
          "vue réduite : un clic la DÉPLIE vraiment, le contenu se voit (%r)" % txt[:80])
    bb = pg.locator("#prep").bounding_box()
    pg.screenshot(path="/home/claude/prive/test/shots/v0703_avant_deplie.png", clip=bb)
    check(bb["height"] > 120 and not PF(pg), "… la carte grandit (%d px) ; rien n'est gardé dans les réglages" % bb["height"])
    send({"command": "state", "state": ST, "prep": PREP, "printer": "U1", "hist": HIST}); pg.wait_for_timeout(150)
    check(pg.evaluate(VIS, "#prep .pbody"), "… reste dépliée quand le panneau se met à jour")
    pg.click("#prep details.pf summary"); pg.wait_for_timeout(100)
    check(pg.evaluate("document.querySelector('#prep details.pf').open"), "… « Détail par filament » s'ouvre dedans")
    pg.click("#prep .ah h2"); pg.wait_for_timeout(100)
    check(pg.evaluate(FOLDED, "#prep .box") is True and not pg.evaluate(VIS, "#prep .pbody") and not PF(pg), "vue réduite : un 2e clic la replie")
    pg.click("#prep .ah [data-pmv]"); pg.wait_for_timeout(100)
    check(pg.evaluate("document.getElementById('prepTop').contains(document.getElementById('prep'))") and pg.evaluate(FOLDED, "#prep .box") is True,
          "« ↑ en haut » marche toujours (et ne déplie pas)")
    # « Dernières impressions »
    if pg.query_selector('[data-tile="hist"]:not(.on)'):
        pg.click('[data-tile="hist"]'); pg.wait_for_timeout(100)
    check(pg.evaluate(FOLDED, "#hist .box") is True, "vue réduite : « Dernières impressions » repliée au départ")
    pg.click("#hist .ah h2"); pg.wait_for_timeout(120)
    check(pg.evaluate(FOLDED, "#hist .box") is False and pg.evaluate(VIS, "#hist .pbody") and not PF(pg), "vue réduite : « Dernières impressions » se déplie vraiment")
    # ---- 3. retour au mode normal : le choix du mode normal revient
    pg.evaluate("document.getElementById('cmp').click()"); pg.wait_for_timeout(150)
    check(not pg.evaluate("document.body.classList.contains('compact')") and pg.evaluate(FOLDED, "#prep .box") is False and pg.evaluate(VIS, "#prep .pbody"),
          "mode normal (« Agrandir ») : carte dépliée comme avant (jamais repliée dans ce mode)")
    pg.click("#prep .ah h2"); pg.wait_for_timeout(100)
    check(pg.evaluate(FOLDED, "#prep .box") is True and not pg.evaluate(VIS, "#prep .pbody") and PF(pg)[-1] == {"command": "prefs_set", "fold": {"k": "prep", "on": True}},
          "mode normal : repliée et gardée dans les réglages, comme avant")
    pg.evaluate("document.getElementById('cmp').click()"); pg.wait_for_timeout(120)
    check(pg.evaluate(FOLDED, "#prep .box") is True, "repasser en vue réduite : repliée")
    pg.click("#prep .ah h2"); pg.wait_for_timeout(100)
    check(pg.evaluate(VIS, "#prep .pbody") and PF(pg)[-1]["fold"]["on"] is True, "… se déplie, sans changer le choix du mode normal")
    pg.evaluate("document.getElementById('cmp').click()"); pg.wait_for_timeout(120)
    check(pg.evaluate(FOLDED, "#prep .box") is True and not pg.evaluate(VIS, "#prep .pbody"), "retour au mode normal : repliée (son choix gardé)")
    check(not err, "fr : pas d'erreur JS %s" % err[:2])
    pg.close()
    # ---- 2. mode Simple
    pg, send, err = page(br, "fr", compact=False)
    pg.evaluate("document.querySelector('#ltg [data-lt=\"1\"]').click()"); pg.wait_for_timeout(150)     # mode Simple : bouton caché depuis la 0.69.0
    check(pg.evaluate("document.body.classList.contains('light') && document.body.classList.contains('compact')"), "mode Simple activé (vue réduite comprise)")
    if pg.query_selector('[data-tile="prep"]:not(.on)'):
        pg.click('[data-tile="prep"]')
    check(pg.evaluate(FOLDED, "#prep .box") is True, "mode Simple : « Avant de trancher » repliée au départ")
    pg.click("#prep .ah h2"); pg.wait_for_timeout(120)
    check(pg.evaluate(VIS, "#prep .pbody") and "Buse à régler" in pg.inner_text("#prep .pbody"), "mode Simple : un clic la déplie vraiment")
    pg.evaluate("document.querySelector('#ltg [data-lt=\"0\"]').click()"); pg.wait_for_timeout(150)
    check(not pg.evaluate("document.body.classList.contains('compact')") and pg.evaluate(VIS, "#prep .pbody"), "retour au mode Complet : dépliée (choix du mode normal)")
    check(not err, "mode Simple : pas d'erreur JS %s" % err[:2])
    pg.close()
    # ---- 5. langues
    for lang in ("en", "de", "zh", "es", "it", "ja"):
        pg, send, err = page(br, lang, compact=True)
        pg.click("#prep .ah h2"); pg.wait_for_timeout(120)
        check(pg.evaluate(VIS, "#prep .pbody") and not err, lang + " : vue réduite, la carte se déplie (%r) %s" % (pg.inner_text("#prep .ah")[:30].replace("\n", " "), err[:1]))
        pg.close()
    br.close()
print("\n%d échec(s)" % fails)
sys.exit(1 if fails else 0)
