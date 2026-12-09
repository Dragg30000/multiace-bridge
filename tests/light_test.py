"""0.61.0 : mode light (light.py).
1. Python : réglage « light » (faux par défaut), gardé par le panneau (prefs_set) et par la fenêtre (a = light),
   envoyé au panneau (prefs) et à la fenêtre ;
2. panneau dans Chrome : « Light » → mode light (icônes cachées, carte réduite, lignes Plateau / Caméra et écran /
   Réglages), « Complet » → retour, réglage envoyé ; caméra et écran depuis la ligne ; anglais ;
3. fenêtre dans Chrome (mode tête, vrai code multiACE) : « Mode light » → trois colonnes Bobines, Plan, Options, seul
   le plan choisi, « Autres plans » ; « Mode complet » → retour ; ouverte en mode light si le réglage l'est ; l'envoi
   marche toujours ; anglais."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, importlib.util, json, os, re, sys, tempfile, time, types
LED = []

S0 = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0)))
FILE = "/home/claude/prive/multiace_bridge_any.py"
sp = importlib.util.spec_from_file_location("mb", FILE); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1

# ---------------------------------------------------------------- 1. Python
check(mb.load_settings()["ui_light"] is False, "réglage « light » faux par défaut")
pc = mb.AcePanelController(); posts = []; pc._post = posts.append; pc._refresh = lambda: None
pc.on_message({"command": "prefs_set", "ui_light": True})
check(mb.load_settings()["ui_light"] is True, "panneau : « light » gardé")
pc.on_message({"command": "prefs_set", "ui_light": "oui"})
check(mb.load_settings()["ui_light"] is True, "valeur illisible ignorée")
mb.probe_network = lambda *a, **k: None
try:
    pc.on_message({"command": "prefs_get"})
except Exception as e:
    print("   (prefs_get :", e, ")")
pr = [p for p in posts if p.get("command") == "prefs"]
check(pr and pr[-1].get("ui_light") is True, "panneau : réglage envoyé avec les autres (prefs)")
W = mb.U1PreflightWindow(); W.job = {"path": "/tmp/g.gcode", "name": "g.gcode", "host": "127.0.0.1:1", "id": 1}
W._light = lambda on: LED.append(on)
W.on_message({"a": "light", "on": True}); time.sleep(0.1)
check(LED == [True] and mb.load_settings()["ui_light"] is True, "« light » reste la lumière de la U1, sans toucher au mode light")
W.on_message({"a": "ui_light", "on": False})
check(mb.load_settings()["ui_light"] is False, "fenêtre : « Mode complet » gardé")
W.on_message({"a": "ui_light", "on": 1})
check(mb.load_settings()["ui_light"] is False, "fenêtre : valeur illisible ignorée")
W.on_message({"a": "ui_light", "on": True})
check(mb.load_settings()["ui_light"] is True, "fenêtre : « Mode light » gardé")
check('"ui_light": load_settings().get("ui_light") is True' in open(FILE).read(), "fenêtre : réglage envoyé à l'ouverture")
sent_w = []; W.window = None
class _FW:
    def is_open(self): return True
    def post(self, m): sent_w.append(m)
W.window = _FW(); W._send({"name": "x"})
check(sent_w and sent_w[-1]["data"].get("ui_light") is True, "fenêtre : le mode part avec chaque envoi de données")
W.window = None
st = mb.load_settings(); st["ui_light"] = False; mb.save_settings(st)

# ---------------------------------------------------------------- 2. panneau
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).display!=='none'}", s)
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/light_panel_%s.html" % lang, "w").write(h if lang == "fr" else mb.i18n_page(h))
        pg = br.new_page(viewport={"width": 340, "height": 1100}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/light_panel_%s.html" % lang); pg.wait_for_timeout(150)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        prefs = {"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True}
        send(prefs); send({"command": "state", "state": FIX, "host": "127.0.0.1:1"}); pg.wait_for_timeout(200)
        light = lambda: pg.evaluate("()=>document.body.classList.contains('light')")
        check(not light() and vis(pg, '#ltg [data-lt="1"]') and not vis(pg, '#ltg [data-lt="0"]') and vis(pg, "#cam") and not vis(pg, "#lrBed"),
              lang + " : mode complet par défaut, petit bouton « Light », icônes là, pas de lignes")
        pg.click('#ltg [data-lt="1"]'); pg.wait_for_timeout(200)
        sent = [m for m in pg.evaluate("window.__p") if m.get("command") == "prefs_set" and "ui_light" in m]
        check(light() and sent and sent[-1]["ui_light"] is True, lang + " : « Light » → mode light, réglage envoyé")
        check(not any(vis(pg, "#" + i) for i in ("pgb", "cam", "scr", "cmp", "hd")) and vis(pg, "#opt") and vis(pg, "#rf"),
              lang + " : icônes progression / caméra / écran / réduire / masquer cachées, Options et Actualiser là")
        check(pg.evaluate("()=>document.body.classList.contains('compact')") and not vis(pg, "#bedRow") and vis(pg, "#lrBed") and vis(pg, "#lrCam") and vis(pg, "#lrOpt"),
              lang + " : carte réduite, plateau replié, lignes Plateau / Caméra et écran / Réglages")
        txt = re.sub(r"\s+", " ", pg.inner_text("body"))
        want = ("Plateau : calibrer, descendre", "Complet") if lang == "fr" else ("Bed: calibrate, lower", "Full")
        check(all(w in txt for w in want), lang + " : textes %s" % (want,))
        pg.click("#lrBed"); pg.wait_for_timeout(100)
        check(vis(pg, "#bedRow") and vis(pg, "#bedDown"), lang + " : « Plateau » déplie calibration et descente")
        pg.click("#lrCam"); pg.wait_for_timeout(100)
        c0 = pg.inner_text("#lrC"); pg.click("#lrC"); pg.wait_for_timeout(150); c1 = pg.inner_text("#lrC")
        cams = [m for m in pg.evaluate("window.__p") if m.get("command") == "prefs_set" and m.get("camera")]
        check(c0 == ("Caméra : masquée" if lang == "fr" else "Camera: hidden") and c1 == ("Caméra : en haut" if lang == "fr" else "Camera: at the top")
              and cams and cams[-1]["camera"] == "top", lang + " : caméra depuis la ligne (%s → %s)" % (c0, c1))
        pg.click("#lrC"); pg.click("#lrC"); pg.wait_for_timeout(100)
        if lang == "fr":
            pg.screenshot(path="/home/claude/prive/test/shots/v0610_light_panneau_fr.png", full_page=True)
        pg.click("#lrOpt"); pg.wait_for_timeout(150)
        so = [m for m in pg.evaluate("window.__p") if m.get("command") == "setup_open"]
        check(so and so[-1].get("mode") == "options", lang + " : « Réglages » ouvre la fenêtre des options")
        pg.click('#ltg [data-lt="0"]'); pg.wait_for_timeout(200)
        sent = [m for m in pg.evaluate("window.__p") if m.get("command") == "prefs_set" and "ui_light" in m]
        check(not light() and sent[-1]["ui_light"] is False and vis(pg, "#cam") and not pg.evaluate("()=>document.body.classList.contains('compact')")
              and not vis(pg, "#lrBed") and vis(pg, "#bedRow"), lang + " : « Complet » → retour au panneau d'avant")
        send(dict(prefs, ui_light=True)); pg.wait_for_timeout(150)
        check(light() and pg.evaluate("()=>document.querySelector('#ltg [data-lt=\"1\"]').classList.contains('on')"), lang + " : ouvert en mode light si le réglage l'est")
        send(dict(prefs, ui_light=True, compact=True)); pg.click('#ltg [data-lt="0"]'); pg.wait_for_timeout(150)
        check(pg.evaluate("()=>document.body.classList.contains('compact')"), lang + " : « Réduire » choisi avant : gardé en revenant en mode complet")
        check(not errs, lang + " : panneau sans erreur JS %s" % errs[:2])
        pg.close()

    # ------------------------------------------------------------ 3. fenêtre
    HS = {"__name__": "light"}
    exec(open("/home/claude/prive/test/head_scenario.py").read(), HS)
    d = HS["run"](HS["LIVE_H2"], HS["head_ctx"](), HS["LOAD_H2"])
    d["view"] = "pro"
    for lang in ("fr", "en"):
        mb._LANG["v"] = lang
        def url(dd, nm):
            h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
            open("/home/claude/testdata/%s.html" % nm, "w").write(h if lang == "fr" else mb.i18n_page(h))
            return "file:///home/claude/testdata/%s.html" % nm
        pg = br.new_page(viewport={"width": 1220, "height": 1300}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url(d, "light_win_" + lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(200)
        ncol = lambda: pg.evaluate("()=>document.querySelectorAll('#app .body > .col').length")
        check(ncol() == 2 and not pg.query_selector(".body.l3") and pg.inner_text("#glight") == ("Mode simple" if lang == "fr" else "Simple mode"),
              lang + " : fenêtre d'avant par défaut, bouton « Mode light »")
        pg.click("#glight"); pg.wait_for_timeout(250)
        ls = [m for m in pg.evaluate("window.__p") if m.get("a") == "ui_light"]
        cols = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#app .body > .col'),function(c){var r=c.getBoundingClientRect();return [Math.round(r.x),Math.round(r.width),(c.querySelector('h2')||{}).textContent||'',!!c.querySelector('#pmap'),!!c.querySelector('.plans'),!!c.querySelector('.start'),!!c.querySelector('.fin')]})")
        check(ls and ls[-1]["on"] is True and len(cols) == 3, lang + " : « Mode light » → trois colonnes, réglage envoyé (%s)" % [c[:3] for c in cols])
        if len(cols) == 3:
            check(cols[0][3] and cols[1][4] and cols[2][5] and cols[2][6] and cols[0][0] < cols[1][0] < cols[2][0] and min(c[1] for c in cols) > 260,
                  lang + " : 1 Bobines (carte), 2 Plan, 3 Options (Au départ, À la fin), côte à côte")
            check(cols[0][2].startswith("1") and cols[1][2].startswith("2") and cols[2][2].startswith("3"), lang + " : colonnes numérotées 1, 2, 3")
        shown = pg.evaluate("()=>Array.prototype.filter.call(document.querySelectorAll('.plans .pr'),function(e){return e.getBoundingClientRect().height>0}).map(function(e){return e.dataset.plan})")
        on = pg.evaluate("()=>(document.querySelector('.pr.on')||{dataset:{}}).dataset.plan")
        n_all = pg.evaluate("()=>document.querySelectorAll('.plans .pr').length")
        check(shown == [on] and n_all > 1, lang + " : seul le plan choisi (%s sur %d)" % (shown, n_all))
        check(not vis(pg, ".pr.on .ribw") and not vis(pg, ".force") and not vis(pg, ".pr.on .pd"), lang + " : sans barres d'échanges, explications ni « Choisir les bobines »")
        pg.click("#mo"); pg.wait_for_timeout(100)
        if pg.evaluate("()=>{var b=document.getElementById('up');return !!b&&!b.disabled}"):
            pg.click("#up"); pg.wait_for_timeout(200)
            ups = [m for m in pg.evaluate("window.__p") if m.get("a") == "upload"]
            check(ups and ups[-1].get("plan") == on, lang + " : l'envoi marche en mode light (%s)" % on)
        else:
            check(False, lang + " : « Envoyer sans lancer » indisponible pour le plan %s" % on)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(80)
        if pg.evaluate("()=>{var m=document.querySelector('#up');return !!m&&m.getBoundingClientRect().height>0}"):
            pg.click("#mo"); pg.wait_for_timeout(80)
        pg.click("#lmore"); pg.wait_for_timeout(120)
        shown2 = pg.evaluate("()=>Array.prototype.filter.call(document.querySelectorAll('.plans .pr'),function(e){return e.getBoundingClientRect().height>0}).length")
        check(shown2 == n_all, lang + " : « Autres plans » les montre (%d)" % shown2)
        other = pg.evaluate("()=>{var e=document.querySelector('.plans .pr:not(.on):not(.off)');return e?e.dataset.plan:null}")
        if other:
            pg.locator('.pr[data-plan="%s"]' % other).dispatch_event("click"); pg.wait_for_timeout(250)
            check(ncol() == 3 and pg.evaluate("()=>(document.querySelector('.pr.on')||{dataset:{}}).dataset.plan") == other,
                  lang + " : choisir un autre plan garde le mode light (%s)" % other)
        if lang == "fr":
            pg.screenshot(path="/home/claude/prive/test/shots/v0610_light_fenetre_fr.png", full_page=True)
        ov = pg.evaluate("()=>{var p=document.querySelector('.pr.on'),n=p.querySelector('.nm'),d=p.children[1];return n&&d?n.getBoundingClientRect().right<=d.getBoundingClientRect().left+1:true}")
        check(ov and pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), lang + " : nom du plan et durée ne se chevauchent pas, rien ne déborde")
        pg.click("#glight"); pg.wait_for_timeout(250)
        ls = [m for m in pg.evaluate("window.__p") if m.get("a") == "ui_light"]
        check(ncol() == 2 and ls[-1]["on"] is False and pg.inner_text("#glight") == ("Mode simple" if lang == "fr" else "Simple mode"),
              lang + " : « Mode complet » → fenêtre d'avant")
        d2 = dict(d, ui_light=True)
        pg.goto(url(d2, "light_win2_" + lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(200)
        check(ncol() == 3 and pg.inner_text("#glight") == ("Mode complet" if lang == "fr" else "Full mode"), lang + " : ouverte en mode light si le réglage l'est")
        # 0.62.3 : fenêtre ouverte sans rapport (pas de mode dans les premières données), puis le rapport arrive avec le mode
        pg.goto(url({"name": d["name"], "banner": "Analyse…"}, "light_win3_" + lang)); pg.wait_for_timeout(300)
        pg.evaluate("d=>window.__h.forEach(f=>f({type:'data',data:d}))", d2); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(200)
        check(ncol() == 3, lang + " : rapport arrivé après l'ouverture : la fenêtre passe en mode simple")
        check(pg.query_selector("#gguide") is None, lang + " : mode guidé désactivé (défaut) : pas de bouton « Mode guidé »")
        pg.goto(url(dict(d2, guide_on=True), "light_win4_" + lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(200)
        pg.click("#gguide"); pg.wait_for_timeout(250)
        check(not pg.query_selector(".body.l3") and pg.query_selector("#glight") is None, lang + " : le mode guidé n'est pas touché")
        if lang == "en":
            body = pg.inner_text("body")
            check(not re.search(r"Mode simple|Mode complet|Autres plans", body), "en : pas de mot français du mode light")
        check(not errs, lang + " : fenêtre sans erreur JS %s" % errs[:2])
        pg.close()
    br.close()
mb._LANG["v"] = "fr"
print("ÉCHECS :", fails)
sys.exit(1 if fails else 0)
