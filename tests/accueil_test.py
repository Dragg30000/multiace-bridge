"""0.62.0 : écran « Bienvenue » (accueil.py) et nom « Simple ».
1. Python : réglage mode_seen (aucun par défaut), « mode_ask » envoyé au panneau tant que le choix n'est pas fait pour
   cette version, gardé par prefs_set (mode_seen: true → la version du plugin) ; une autre version redemande ;
2. panneau dans Chrome : écran ouvert si mode_ask, animation qui alterne Complet / Simple, « Simple » → mode simple
   gardé et écran fermé ; « Complet » ; « Garder le mode actuel » et Échap ; pas d'écran sans mode_ask ; mouvements
   réduits : pas d'animation ; anglais, allemand ; bouton du haut « Simple | Complet »."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import importlib.util, json, os, re, sys, tempfile, types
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

# 1. Python
check(mb.load_settings().get("mode_seen") is None, "mode_seen : aucun par défaut")
pc = mb.AcePanelController(); posts = []; pc._post = posts.append; pc._refresh = lambda: None
mb.probe_network = lambda *a, **k: None
def prefs():
    posts.clear()
    try:
        pc.on_message({"command": "prefs_get"})
    except Exception as e:
        print("   (prefs_get :", e, ")")
    p = [x for x in posts if x.get("command") == "prefs"]
    return p[-1] if p else {}
check(prefs().get("mode_ask") is True, "nouvelle version : écran demandé (mode_ask)")
pc.on_message({"command": "prefs_set", "ui_light": True, "mode_seen": True})
st = mb.load_settings()
check(st["mode_seen"] == mb.VERSION and st["ui_light"] is True, "choix gardé : mode simple, vu pour %s" % st["mode_seen"])
check(prefs().get("mode_ask") is False, "même version : plus d'écran")
pc.on_message({"command": "prefs_set", "mode_seen": "0.1"})
check(mb.load_settings()["mode_seen"] == mb.VERSION, "mode_seen : seulement « true » accepté")
st["mode_seen"] = "0.61.3"; mb.save_settings(st)
check(prefs().get("mode_ask") is True, "version suivante : l'écran revient une fois")

# 2. panneau
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0}", s)
PREFS = {"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/acc_%s.html" % lang, "w").write(h if lang == "fr" else mb.i18n_page(h))
        mb._LANG["v"] = "fr"
        for case in ("simple", "complet", "garder", "echap"):
            pg = br.new_page(viewport={"width": 340, "height": 1000}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto("file:///home/claude/testdata/acc_%s.html" % lang); pg.wait_for_timeout(150)
            send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
            send(dict(PREFS, ui_light=False, mode_ask=True)); send({"command": "state", "state": FIX, "host": "127.0.0.1:1"}); pg.wait_for_timeout(300)
            tag = "%s/%s" % (lang, case)
            if case == "simple":
                t = pg.inner_text("#acct")
                want = {"fr": "Bienvenue dans multiACE Bridge ", "en": "Welcome to multiACE Bridge ", "de": "Willkommen bei multiACE Bridge "}[lang] + mb.VERSION
                check(vis(pg, "#acc") and t == want, tag + " : écran ouvert (« %s »)" % t)
                btns = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#acc [data-acc] b'),function(e){return e.textContent})")
                check(btns == {"fr": ["Simple", "Complet"], "en": ["Simple", "Full"], "de": ["Einfach", "Voll"]}[lang], tag + " : choix %s" % btns)
                c0 = pg.evaluate("()=>document.getElementById('accvid').className")
                pg.wait_for_timeout(1500); c1 = pg.evaluate("()=>document.getElementById('accvid').className")
                pg.wait_for_timeout(2600); c2 = pg.evaluate("()=>document.getElementById('accvid').className")
                check(c0 == "accv c" and c1 == "accv s" and c2 == "accv c", tag + " : animation Complet → Simple → Complet (%s, %s, %s)" % (c0, c1, c2))
                pg.wait_for_timeout(600); pg.click("#accre"); pg.wait_for_timeout(150)
                r0 = pg.evaluate("()=>document.getElementById('accvid').className")
                pg.wait_for_timeout(2700); r1 = pg.evaluate("()=>document.getElementById('accvid').className")
                check(r0 == "accv s" and r1 == "accv c", tag + " : « Revoir l'animation » change tout de suite (%s puis %s)" % (r0, r1))
                pg.wait_for_timeout(700)
                cap = pg.evaluate("()=>Array.prototype.filter.call(document.querySelectorAll('.mkcap span'),function(e){return getComputedStyle(e).opacity>0.5}).map(function(e){return e.textContent})")
                check(len(cap) == 1, tag + " : une légende à la fois %s" % cap)
                if lang == "fr":
                    pg.screenshot(path="/home/claude/prive/test/shots/v0620_accueil_fr.png", full_page=True)
                txt = pg.inner_text("#acc")
                if lang != "fr":
                    check(not re.search(r"Bienvenue|Choisis|Garder le mode|Revoir", txt), tag + " : pas de mot français")
                pg.click('#acc [data-acc="1"]'); pg.wait_for_timeout(200)
                ps = [m for m in pg.evaluate("window.__p") if m.get("command") == "prefs_set" and "mode_seen" in m]
                check(not vis(pg, "#acc") and pg.evaluate("()=>document.body.classList.contains('light')") and ps and ps[-1] == {"command": "prefs_set", "ui_light": True, "mode_seen": True},
                      tag + " : « Simple » → mode simple gardé, écran fermé (%s)" % (ps[-1] if ps else None))
                top = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#ltg button'),function(b){return b.textContent})")
                check(top == {"fr": ["Simple", "Complet"], "en": ["Simple", "Full"], "de": ["Einfach", "Voll"]}[lang], tag + " : bouton du haut %s" % top)
            elif case == "complet":
                pg.click('#acc [data-acc="0"]'); pg.wait_for_timeout(200)
                ps = [m for m in pg.evaluate("window.__p") if m.get("command") == "prefs_set" and "mode_seen" in m]
                check(not vis(pg, "#acc") and not pg.evaluate("()=>document.body.classList.contains('light')") and ps and ps[-1].get("ui_light") is False,
                      tag + " : « Complet » → mode complet gardé")
            elif case == "garder":
                pg.click("#acck"); pg.wait_for_timeout(200)
                ps = [m for m in pg.evaluate("window.__p") if m.get("command") == "prefs_set" and "mode_seen" in m]
                check(not vis(pg, "#acc") and ps and ps[-1] == {"command": "prefs_set", "mode_seen": True}, tag + " : « Garder le mode actuel » → rien ne change, plus d'écran")
            else:
                pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
                ps = [m for m in pg.evaluate("window.__p") if m.get("command") == "prefs_set" and "mode_seen" in m]
                check(not vis(pg, "#acc") and ps and ps[-1] == {"command": "prefs_set", "mode_seen": True}, tag + " : Échap → comme « Garder le mode actuel »")
            check(not errs, tag + " : sans erreur JS %s" % errs[:2])
            pg.close()
        if lang == "fr":
            pg = br.new_page(viewport={"width": 340, "height": 1000})
            pg.goto("file:///home/claude/testdata/acc_fr.html"); pg.wait_for_timeout(150)
            pg.evaluate("m=>window.__h.forEach(f=>f(m))", dict(PREFS, ui_light=True, mode_ask=False)); pg.wait_for_timeout(200)
            check(not vis(pg, "#acc") and pg.evaluate("()=>document.body.classList.contains('light')"), "fr : choix déjà fait → pas d'écran, mode simple")
            pg.close()
            ctx = br.new_context(reduced_motion="reduce", viewport={"width": 340, "height": 1000}); pg = ctx.new_page()
            pg.goto("file:///home/claude/testdata/acc_fr.html"); pg.wait_for_timeout(150)
            pg.evaluate("m=>window.__h.forEach(f=>f(m))", dict(PREFS, mode_ask=True)); pg.wait_for_timeout(4500)
            check(vis(pg, "#acc") and pg.evaluate("()=>document.getElementById('accvid').className") == "accv c", "fr : mouvements réduits → pas d'animation")
            pg.click("#accre"); pg.wait_for_timeout(200)
            check(pg.evaluate("()=>document.getElementById('accvid').className") == "accv s", "fr : mouvements réduits : « Revoir l'animation » joue quand même")
            ctx.close()
    br.close()
print("ÉCHECS :", fails)
sys.exit(1 if fails else 0)
