"""0.67.11 : « Proposer une évolution » (evolution.py) : lien GitHub pré-rempli, navigateur, panneau (fr, en)."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import importlib.util, json, os, sys, tempfile, time, types, urllib.parse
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
q = lambda u: urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
# ---------------------------------------------------------------- 1. lien
u = mb.suggest_url("Glisser la bobine", "Pouvoir glisser\r\nla bobine sur la carte.\x07", True)
p = q(u)
check(u.startswith("https://github.com/Dragg30000/multiace-bridge/issues/new?") and p["labels"] == ["enhancement"] and p["title"] == ["Glisser la bobine"],
      "lien : page « New issue » du dépôt, étiquette enhancement, titre")
b = p["body"][0]
check("Pouvoir glisser\nla bobine sur la carte." in b and "\x07" not in b and "\r" not in b and ("multiACE Bridge %s · fr" % mb.VERSION) in b,
      "lien : idée nettoyée, version de Bridge et langue jointes")
b2 = q(mb.suggest_url("x", "idée", False))["body"][0]
check(mb.VERSION not in b2, "lien : case décochée → pas de version")
check(q(mb.suggest_url("", "seulement le texte", True))["title"] == ["Idée pour multiACE Bridge"], "lien : titre vide → titre par défaut")
check(q(mb.suggest_url("a" * 500 + "\nb", "", True))["title"][0] == "a" * 120, "lien : titre coupé à 120 caractères, sur une ligne")
long = mb.suggest_url("Long", "é" * 5000, True)
check(len(long) <= 7000 and "[…]" in q(long)["body"][0], "lien : texte très long coupé, lien ≤ 7000 caractères (%d)" % len(long))
check(mb.open_browser("javascript:alert(1)") is False and mb.open_browser("http://x") is False, "navigateur : seulement des liens https")
# ---------------------------------------------------------------- 2. commande du panneau
pc = mb.AcePanelController(); posts = []; pc._post = posts.append
opened = []
mb.open_browser = lambda url: opened.append(url) or True
mb.effective_host = lambda: ""
pc.on_message({"command": "suggest", "title": "Idée", "text": "Texte", "versions": True}); time.sleep(0.2)
check(opened and posts and posts[-1] == {"command": "suggest", "ok": True, "url": opened[-1]} and q(opened[-1])["title"] == ["Idée"],
      "panneau : navigateur ouvert sur le lien, réponse ok (même sans U1 choisie)")
mb.open_browser = lambda url: False
pc.on_message({"command": "suggest", "title": "Idée", "text": "Texte"}); time.sleep(0.2)
check(posts[-1]["ok"] is False and posts[-1]["url"].startswith("https://github.com/"), "panneau : navigateur impossible → lien renvoyé pour le copier")
# ---------------------------------------------------------------- 3. panneau (Chrome)
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).display!=='none'}", s)
PREFS = {"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/evo_%s.html" % lang, "w").write(h if lang == "fr" else mb.i18n_page(h)); mb._LANG["v"] = "fr"
        pg = br.new_page(viewport={"width": 360, "height": 1300}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/evo_%s.html" % lang); pg.wait_for_timeout(150)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        sent = lambda k: [m for m in pg.evaluate("window.__p") if m.get("command") == k]
        send(PREFS); send({"command": "state", "state": FIX, "host": "127.0.0.1:1"}); pg.wait_for_timeout(250)
        check(vis(pg, "#evb") and not vis(pg, "#evos"), lang + " : bouton « Proposer une évolution » en bas du panneau")
        pg.click("#evb"); pg.wait_for_timeout(100)
        check(vis(pg, "#evos") and pg.evaluate("document.activeElement&&document.activeElement.id") == "evtt", lang + " : fenêtre ouverte, curseur dans le titre")
        pg.click("#evgo"); pg.wait_for_timeout(100)
        check(not sent("suggest") and vis(pg, "#evmsg"), lang + " : rien d'écrit : rien envoyé, message")
        pg.fill("#evtt", "Glisser la bobine"); pg.fill("#evtx", "Sur la carte de la fenêtre."); pg.click("#evgo"); pg.wait_for_timeout(100)
        s = sent("suggest")
        check(len(s) == 1 and s[0]["title"] == "Glisser la bobine" and s[0]["text"] == "Sur la carte de la fenêtre." and s[0]["versions"] is True, lang + " : demande envoyée à Bridge")
        send({"command": "suggest", "ok": False, "url": "https://github.com/Dragg30000/multiace-bridge/issues/new?title=x"}); pg.wait_for_timeout(100)
        check(pg.evaluate("(document.querySelector('#evmsg input')||{}).value") == "https://github.com/Dragg30000/multiace-bridge/issues/new?title=x", lang + " : navigateur impossible : lien à copier")
        if lang == "fr":
            pg.locator("#evos .bobw").screenshot(path="/home/claude/prive/test/shots/evolution_fr.png")
        else:
            t = pg.inner_text("#evos")
            check("Suggest an improvement" in t and "Open on GitHub" in t and "Ouvrir" not in t and "Ton idée" not in t, "en : fenêtre traduite")
        send({"command": "suggest", "ok": True, "url": "https://github.com/x"}); pg.wait_for_timeout(100)
        check(pg.evaluate("document.querySelector('#evmsg input')") is None, lang + " : navigateur ouvert : message, pas de lien")
        pg.click("#evox"); pg.wait_for_timeout(100)
        check(not vis(pg, "#evos"), lang + " : ✕ ferme")
        check(not errs, lang + " : pas d'erreur JS %s" % errs[:2])
        pg.close()
    br.close()
for lang, tab in (("de", mb._I18N_DE), ("zh", mb._I18N_ZH)):
    check(tab.get("Proposer une évolution") and tab.get("Ouvrir sur GitHub"), "traduction " + lang)
print("ÉCHECS : %d" % fails)
