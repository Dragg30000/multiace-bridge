"""0.64.0 : image de présentation « Mes bobines » (README, presentation\\0.64\\), anglais et français :
la liste rangée par couleur à gauche, la fiche d'une bobine ouverte à droite. Sortie : test/shots/images_064/."""
import copy, json, os, re, sys
exec(open("/home/claude/prive/test/bobines_test.py").read().split("# ---------------------------------------------------------------- 1. Python")[0])
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = "/home/claude/prive/test/shots/images_064"; os.makedirs(OUT, exist_ok=True); os.makedirs("/home/claude/testdata", exist_ok=True)
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(m)},onMessage:function(f){window.__h.push(f)}};</script>"""
PREFS = {"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("en", "fr"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/im64_%s.html" % lang, "w").write(h if lang == "fr" else mb.i18n_page(h)); mb._LANG["v"] = "fr"
        ims = []
        for case in ("list", "form"):
            pg = br.new_page(viewport={"width": 360, "height": 1180}, device_scale_factor=2)
            pg.goto("file:///home/claude/testdata/im64_%s.html" % lang); pg.wait_for_timeout(150)
            send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
            send(PREFS); send({"command": "state", "state": ST, "host": "127.0.0.1:1"}); pg.wait_for_timeout(250)
            pg.click("#bobb"); pg.wait_for_timeout(150)
            if case == "form":
                pg.click('#bobsort [data-bs="place"]'); pg.wait_for_timeout(100)
                pg.click('#boblist .bobr[data-bob="23"]'); pg.wait_for_timeout(150)
            pg.screenshot(path="/tmp/_b.png"); ims.append(Image.open("/tmp/_b.png").copy()); pg.close()
        pad = 40; W = pad * 3 + sum(i.width for i in ims); H = pad * 2 + max(i.height for i in ims)
        out = Image.new("RGB", (W, H), (28, 29, 32)); x = pad
        for i in ims: out.paste(i.convert("RGB"), (x, pad)); x += i.width + pad
        p = os.path.join(OUT, "spools_0.64_%s.jpg" % lang); out.save(p, "JPEG", quality=88, optimize=True, progressive=True); print(p, out.size, os.path.getsize(p))
    br.close()
