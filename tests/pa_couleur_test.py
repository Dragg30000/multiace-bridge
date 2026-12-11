"""0.69.5 : « Calibrer le débit » vert si la bobine a déjà un PA pour la buse de sa tête, rouge sinon (pa_couleur.py).
1. Python : pa_keys_cached (clés par tête, cache de 2 minutes, {} si illisible) ; ajoutées à l'état du panneau.
2. Chrome (fr, en) : vert / rouge / sans couleur (buse inconnue avec un PA) / gris sans bobine ; bulle ; « Confirmer ? »
   en ambre ; menu du clic droit en couleur ; une seule clé de multiACE pour toutes les têtes."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, inspect, json, os, sys, tempfile, types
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

# ---------------------------------------------------------------- 1. Python
calls = []
P0 = mb.pa_keys
mb.pa_keys = lambda client, state: (calls.append(1), {0: "0.4_standard", 1: "0.4_high_flow", 2: None})[1]
k1 = mb.pa_keys_cached("h1", None, {}); k2 = mb.pa_keys_cached("h1", None, {})
check(k1 == {"0": "0.4_standard", "1": "0.4_high_flow"} and k2 == k1 and len(calls) == 1, "clés par tête, lues une fois (cache) %s" % k1)
mb._PAK["h1"] = (mb._PAK["h1"][0] - 200, k1); mb.pa_keys_cached("h1", None, {})
check(len(calls) == 2, "relues après 2 minutes")
mb.pa_keys = lambda client, state: 1 / 0
check(mb.pa_keys_cached("h2", None, {}) == {}, "illisible : {}")
mb.pa_keys = P0
check('state["bridge_pa_keys"] = pa_keys_cached(host, client, state)' in inspect.getsource(mb.AcePanelController._refresh), "ajoutées à l'état envoyé au panneau")

# ---------------------------------------------------------------- 2. Chrome
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
FX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json")); FX["printer_state"] = "standby"
for h in FX["toolheads"]: h.update({"filament_detected": False, "ace": None, "slot": None})
FX["spools"]["1"]["pa_matrix"] = {"0.4_standard": 0.032}
FX["spools"]["3"]["pa_matrix"] = {"0.4_high_flow": 0.021}
FX["spool_binding"] = {"0_0": "1", "0_2": "3"}       # 0_1 : pas de bobine de la table
FX["bridge_pa_keys"] = {"0": "0.4_standard", "1": "0.4_standard", "2": "0.4_standard", "3": "0.4_standard"}
def head_of(pg):
    return pg.evaluate("(function(){var b=document.querySelector('#sheet button[data-act=calpa]');return b?+b.dataset.head:null})()")
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en"):
        mb._LANG["v"] = lang
        open("/tmp/pac_%s.html" % lang, "w").write(mb.i18n_page(mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)))
        mb._LANG["v"] = "fr"
        pg = br.new_page(viewport={"width": 380, "height": 1100}); er = []; pg.on("pageerror", lambda e: er.append(str(e)))
        pg.goto("file:///tmp/pac_%s.html" % lang); pg.wait_for_timeout(150)
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
        def state(st):
            pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "state", "state": st, "host": "127.0.0.1:1"}); pg.wait_for_timeout(200)
        def card(pk):
            if pg.evaluate("(function(){var e=document.querySelector('#sheet .ed');return e?'s:'+e.dataset.ace+':'+e.dataset.slot:null})()") != pk:
                pg.click('#map [data-pk="%s"]' % pk); pg.wait_for_timeout(200)
            return pg.evaluate("""(function(){var b=document.querySelector('#sheet button[data-act=calpa]');if(!b)return null;var c=getComputedStyle(b);
              return {cls:b.className,dis:b.disabled,col:c.color,bd:c.borderColor,t:b.title}})()""")
        L = (lambda fr, en: fr if lang == "fr" else en)
        state(FX)
        g = card("s:0:0")
        check(g and "paok" in g["cls"] and g["col"] == "rgb(60, 207, 108)" and g["t"].startswith(L("Calibrer le débit\nDéjà calibrée pour cette buse : PA 0.0320. ", "Calibrate flow\nAlready calibrated for this nozzle: PA 0.0320. ")),
              lang + " : PA pour la buse de la tête : vert, bulle « déjà calibrée » (%s)" % (g and g["t"][:80]))
        if lang == "fr":
            pg.locator("#sheet").screenshot(path="/home/claude/prive/test/shots/v0695_vert_fr.png")
        r = card("s:0:2")
        check(r and "pano" in r["cls"] and r["col"] == "rgb(255, 107, 98)" and L("Pas encore calibrée pour cette buse. ", "Not calibrated yet for this nozzle. ") in r["t"],
              lang + " : PA pour une autre buse seulement : rouge (%s)" % (r and r["t"][:70]))
        if lang == "fr":
            pg.locator("#sheet").screenshot(path="/home/claude/prive/test/shots/v0695_rouge_fr.png")
        n = card("s:0:1")
        check(n and n["dis"] and "paok" not in n["cls"] and "pano" not in n["cls"], lang + " : sans bobine de la table : gris, désactivé, sans couleur")
        # « Confirmer ? » en ambre
        card("s:0:0"); b = pg.locator("#sheet button[data-act=calpa]"); b.click(); pg.wait_for_timeout(60)
        arm = pg.evaluate("(function(){var b=document.querySelector('#sheet button[data-act=calpa]');return [b.className,getComputedStyle(b).backgroundColor,b.innerText.trim()]})()")
        check("arm" in arm[0] and arm[1] not in ("rgba(60, 207, 108, 0.08)",) and arm[2] == L("Confirmer ?", "Confirm?"), lang + " : premier clic : « Confirmer ? » sans le vert %s" % arm)
        pg.keyboard.press("Escape"); pg.mouse.click(5, 5); pg.wait_for_timeout(50)
        # menu du clic droit
        pg.click('#map [data-pk="s:0:2"]', button="right"); pg.wait_for_timeout(200)
        mi = pg.evaluate("(function(){var x=Array.prototype.filter.call(document.querySelectorAll('#ctxm .ctxi'),function(b){return b.classList.contains('pano')||b.classList.contains('paok')})[0];return x?[x.className,getComputedStyle(x,'::before').backgroundColor]:null})()")
        check(mi and "pano" in mi[0] and mi[1] == "rgb(255, 107, 98)", lang + " : menu du clic droit : logo rouge %s" % (mi,))
        pg.keyboard.press("Escape")
        # buse inconnue
        F2 = copy.deepcopy(FX); F2.pop("bridge_pa_keys"); F2["nozzle_keys"] = ["0.4_standard", "0.4_high_flow"]
        state(F2)
        u = card("s:0:0")
        check(u and "paok" not in u["cls"] and "pano" not in u["cls"] and not u["t"].startswith(L("Calibrer le débit\nDéjà", "Calibrate flow\nAlready")),
              lang + " : buse de la tête inconnue, bobine avec un PA : sans couleur")
        F3 = copy.deepcopy(F2); F3["spools"]["1"]["pa_matrix"] = {}
        state(F3)
        u = card("s:0:0")
        check(u and "pano" in u["cls"], lang + " : buse inconnue, bobine sans aucun PA : rouge")
        F4 = copy.deepcopy(F2); F4["nozzle_keys"] = ["0.4_high_flow"]
        state(F4)
        r4 = card("s:0:2"); g4 = card("s:0:0")
        check(r4 and "paok" in r4["cls"] and g4 and "pano" in g4["cls"], lang + " : une seule clé de multiACE pour toutes les têtes : utilisée")
        check(not er, lang + " : pas d'erreur JS %s" % er[:2]); pg.close()
    br.close()
print("ÉCHECS : %d" % fails)
