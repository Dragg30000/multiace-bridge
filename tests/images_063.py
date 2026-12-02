"""0.63.0 : images de la présentation (README GitHub, dossier presentation\\0.63\\), anglais et français :
- welcome_0.63 : écran « Bienvenue » (choix Simple / Complet, animation), à côté du panneau en mode Simple et Complet ;
- window_simple_0.63 : la fenêtre d'impression en mode Simple (3 colonnes, carte des bobines, disposition proposée) ;
- clicks_0.63 : clic sur une tête (bobine de la tête), sur une bobine (charger / décharger), sur un ACE (séchage) ;
- use_colour_0.63 : alerte « couleur différente » avec « Utiliser Blanc (ACE 2, voie 1) ».
Sortie : /home/claude/prive/test/shots/images_063/."""
import copy, json, os, re, sys
exec(open("/home/claude/prive/test/ideal_test.py").read().split("seen_map = False")[0])
from PIL import Image
OUT = "/home/claude/prive/test/shots/images_063"; os.makedirs(OUT, exist_ok=True)
BG = (28, 29, 32)
def jpg(im, name, q=88):
    p = os.path.join(OUT, name); im.convert("RGB").save(p, "JPEG", quality=q, optimize=True, progressive=True); print(p, im.size, os.path.getsize(p))
def side(ims, pad=24, top=True):
    W = pad * (len(ims) + 1) + sum(i.width for i in ims); H = pad * 2 + max(i.height for i in ims)
    out = Image.new("RGB", (W, H), BG); x = pad
    for i in ims:
        out.paste(i.convert("RGB"), (x, pad)); x += i.width + pad
    return out
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
PREFS = {"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True}
def shot(pg, sel=None, name="x"):
    p = "/tmp/_im_%s.png" % name
    (pg.locator(sel) if sel else pg).screenshot(path=p) if sel else pg.screenshot(path=p, full_page=True)
    return Image.open(p)
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("en", "fr"):
        # ---- panneau : Bienvenue, Simple, Complet
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/im_panel_%s.html" % lang, "w").write(h if lang == "fr" else mb.i18n_page(h))
        mb._LANG["v"] = "fr"
        ims = []
        for case in ("acc", "simple", "complet"):
            pg = br.new_page(viewport={"width": 340, "height": 860}, device_scale_factor=2)
            pg.goto("file:///home/claude/testdata/im_panel_%s.html" % lang); pg.wait_for_timeout(150)
            send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
            send(dict(PREFS, ui_light=(case == "simple"), mode_ask=(case == "acc"))); send({"command": "state", "state": FIX, "host": "127.0.0.1:1"})
            pg.wait_for_timeout(5200 if case == "acc" else 400)
            pg.screenshot(path="/tmp/_p.png"); ims.append(Image.open("/tmp/_p.png").copy()); pg.close()
        w_ = side(ims, pad=40); jpg(w_.crop((0, 0, w_.width, 1440)), "welcome_0.63_%s.jpg" % lang)
        # ---- fenêtre en mode Simple (mode tête)
        d = copy.deepcopy(d_head); d["view"] = "pro"; d["ui_light"] = True
        pg = br.new_page(viewport={"width": 1220, "height": 1640}, device_scale_factor=1.5)
        pg.goto(url(d, "im_w_%s" % lang, lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(300)
        others = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('.pr[data-plan]:not(.off)'),function(e){return e.dataset.plan})")
        im = shot(pg, None, "w"); jpg(im.crop((0, 0, im.width, 1700)), "window_simple_0.63_%s.jpg" % lang)
        # ---- clics : tête, bobine, ACE (une page par menu)
        parts = []
        for sel, pop in (('#pmap .head[data-h="3"]', "#hpop"), ('#pmap .spw[data-sp="1_1"]', "#spop"), ("#pmap .an[data-ace]", "#apop")):
            p2 = br.new_page(viewport={"width": 700, "height": 1500}, device_scale_factor=1.5)
            p2.goto(url(d, "im_w_%s" % lang, lang)); p2.wait_for_selector(".pr[data-plan]", timeout=8000); p2.wait_for_timeout(300)
            if pop == "#hpop": sel = '#pmap .head[data-h="2"]'
            els = p2.query_selector_all(sel); (els[-1] if pop == "#spop" else els[0]).click(); p2.wait_for_timeout(300)
            r = p2.evaluate("""q=>{var a=document.getElementById('pmap').getBoundingClientRect(),e=document.querySelector(q);if(!e)return null;var b=e.getBoundingClientRect();
                return [Math.min(a.left,b.left)-12,Math.min(a.top,b.top)+window.scrollY-12,Math.max(a.right,b.right)+12,Math.max(a.bottom,b.bottom)+window.scrollY+12]}""", pop)
            print("   ", pop, r)
            if r:
                p2.screenshot(path="/tmp/_c.png", full_page=True); im2 = Image.open("/tmp/_c.png").copy()
                parts.append(im2.crop(tuple(int(max(0, v) * 1.5) for v in r)))
            p2.close()
        if parts:
            hh = 1150; jpg(side([p.crop((0, 0, p.width, min(p.height, hh))) for p in parts], pad=30), "clicks_0.63_%s.jpg" % lang)
        # ---- alerte « couleur différente » + « Utiliser … »
        T = {x["id"]: x for x in d["report"]["targets"]}
        pg.evaluate("""p=>{var e=document.querySelectorAll('#pmap .head[data-h]');for(var i=0;i<e.length;i++){e[i].dispatchEvent(new MouseEvent('click',{bubbles:true}));
            var b=document.querySelector('#hpop .hpl div[data-ch="'+p[0]+'"][data-v="'+p[1]+'"]');if(b){b.dispatchEvent(new MouseEvent('click',{bubbles:true}));return true}}return false}""", ["3", "slot-1-1"])
        pg.wait_for_timeout(300)
        if pg.query_selector(".cwarn"):
            pg.evaluate("()=>window.scrollTo(0,0)"); jpg(shot(pg, ".cwarn", "cw"), "use_colour_0.63_%s.jpg" % lang, 92)
        pg.close()
    br.close()
