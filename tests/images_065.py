"""0.65.0 : image de présentation « sécurité » (README, presentation\\0.65\\), anglais et français : le panneau avec
« Arrêt d'urgence » armé et l'encadré « Redémarrer le firmware », l'écran « Erreurs de la U1 », et la fenêtre
« Tout voir » avec « Supprimer ». Sortie : test/shots/images_065/."""
import copy, json, os, re, sys
exec(open("/home/claude/prive/test/bobines_test.py").read().split("# ---------------------------------------------------------------- 1. Python")[0])
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = "/home/claude/prive/test/shots/images_065"; os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/testdata", exist_ok=True)
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(m)},onMessage:function(f){window.__h.push(f)}};</script>"""
PREFS = {"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True}
ERR = [{"t": 1796316300, "msg": "Move out of range: 300.000 10.000 5.000 [0.000]"}, {"t": 1796312100, "msg": "Heater extruder2 not heating at expected rate"}, {"t": 1796301200, "msg": "Must home axis first: 120.000 80.000 10.000 [0.000]"}]
ROWS = [{"file": "Spider_68mm_PLA_1h13m.gcode", "name": "Spider_68mm_PLA_1h13m", "runs": 2, "exists": True, "thumb": False},
        {"file": "Benchy_PETG_42m.gcode", "name": "Benchy_PETG_42m", "runs": 1, "exists": True, "thumb": False},
        {"file": "Logo_4_couleurs_2h05m.gcode", "name": "Logo_4_couleurs_2h05m", "runs": 0, "exists": True, "thumb": False}]
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("en", "fr"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/im65_%s.html" % lang, "w").write(h if lang == "fr" else mb.i18n_page(h))
        hw = mb.HIST_PAGE.replace("__VERSION__", mb.VERSION); hw = (hw if lang == "fr" else mb.i18n_page(hw)).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/im65_hw_%s.html" % lang, "w").write(hw); mb._LANG["v"] = "fr"
        ims = []
        for case in ("stop", "errors"):
            pg = br.new_page(viewport={"width": 360, "height": 760}, device_scale_factor=2)
            pg.goto("file:///home/claude/testdata/im65_%s.html" % lang); pg.wait_for_timeout(150)
            send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
            send(PREFS); send({"command": "state", "state": ST, "host": "127.0.0.1:1"}); pg.wait_for_timeout(250)
            if case == "stop":
                pg.evaluate("()=>{document.getElementById('esbox').hidden=false}"); pg.click("#es"); pg.wait_for_timeout(100)
                pg.evaluate("()=>document.getElementById('secb').scrollIntoView({block:'center'})"); pg.wait_for_timeout(100)
            else:
                pg.click("#erb"); send({"command": "errors", "items": ERR, "klippy": {"state": "ready"}}); pg.wait_for_timeout(150)
            pg.screenshot(path="/tmp/_s.png"); ims.append(Image.open("/tmp/_s.png").copy()); pg.close()
        pg = br.new_page(viewport={"width": 640, "height": 380}, device_scale_factor=2)
        pg.goto("file:///home/claude/testdata/im65_hw_%s.html" % lang); pg.wait_for_timeout(150)
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"command": "hist", "rows": ROWS, "host": "127.0.0.1:1", "base": 1, "printer": "", "busy": False}); pg.wait_for_timeout(300)
        pg.click('[data-gdel="Benchy_PETG_42m.gcode"]'); pg.wait_for_timeout(100)
        pg.screenshot(path="/tmp/_w.png"); win = Image.open("/tmp/_w.png").copy(); pg.close()
        pad = 40; top = pad * 3 + sum(i.width for i in ims); W = max(top, win.width + 2 * pad); H = pad * 3 + ims[0].height + win.height
        out = Image.new("RGB", (W, H), (28, 29, 32)); x = (W - top) // 2 + pad
        for i in ims: out.paste(i.convert("RGB"), (x, pad)); x += i.width + pad
        out.paste(win.convert("RGB"), ((W - win.width) // 2, pad * 2 + ims[0].height))
        p = os.path.join(OUT, "safety_0.65_%s.jpg" % lang); out.save(p, "JPEG", quality=88, optimize=True, progressive=True); print(p, out.size, os.path.getsize(p))
    br.close()
