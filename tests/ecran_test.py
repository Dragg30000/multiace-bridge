"""0.54.0 : fenêtres à la taille de l'écran, ascenseur bien visible.
1. Python : taille des fenêtres selon la zone de travail de l'écran (lue sous Windows) : grand écran = taille d'avant,
   petit écran ou échelle d'affichage élevée = réduite, écran illisible = taille d'avant ; utilisée par les fenêtres ;
2. Chrome : fenêtre d'impression (avancée et guidée) et fenêtre Options dans une petite fenêtre : bouton « ↓ Fais
   défiler pour voir la suite » au-dessus de la barre du bas, un clic descend, caché en bas de page et quand tout
   tient ; ascenseur stylé ; anglais."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import importlib.util, json, os, sys, tempfile, types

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

# ---------------------------------------------------------------- 1. taille des fenêtres
check(mb._work_area() is None, "hors Windows : écran non lu")
wa0 = mb._work_area
for area, want, what in ((None, (1220, 900), "écran illisible : taille d'avant"),
                         ((1920, 1040), (1220, 900), "grand écran (1920 × 1080, 100 %) : taille d'avant"),
                         ((1536, 824), (1220, 741), "1920 × 1080 à 125 % : moins haute"),
                         ((1280, 688), (1203, 619), "1920 × 1080 à 150 % : plus petite"),
                         ((1366, 728), (1220, 655), "portable 1366 × 768"),
                         ((300, 200), (1220, 900), "valeurs absurdes : taille d'avant")):
    mb._work_area = (lambda a: (lambda: a))(area)
    check(mb.fit_window(1220, 900) == want, "%s : %s" % (what, mb.fit_window(1220, 900)))
mb._work_area = lambda: (1280, 688)
check(mb.fit_window(640, 820) == (640, 619), "fenêtre Options sur petit écran : %s" % (mb.fit_window(640, 820),))
check(mb.fit_window(460, 860) == (460, 619), "panneau multiACE : largeur gardée, moins haut : %s" % (mb.fit_window(460, 860),))
mb._work_area = lambda: (500, 380)
check(mb.fit_window(1220, 900) == (480, 360) and mb.fit_window(460, 300) == (460, 300), "tout petit écran : pas en dessous de 480 × 360, jamais plus grand que demandé")
mb._work_area = lambda: (_ for _ in ()).throw(OSError("x"))
check(mb.fit_window(1220, 900) == (1220, 900), "erreur de lecture : taille d'avant")
mb._work_area = wa0
src = open(FILE, encoding="utf-8").read()
check(src.count("width=fit_window(") == (5 if "class NomaPrintWindow" in src else 4), "fenêtres d'impression, Options, Preflight et panneau multiACE à la taille de l'écran")   # 0.69.0 : + fenêtre sans multiACE

# ---------------------------------------------------------------- 2. Chrome
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
real = ["Haut débit", "Haut débit", "Standard", "Haut débit"]
REP = {"plans": {"slicer": {"feasible": True, "swaps": 6, "estimate": {"total_s": 7200, "purge": {"g": 9}},
                            "mapping": [{"t": 0, "slot": {"ace": 0, "slot": 1, "color": "#123456", "material": "PETG"}, "tier": "exact_hex"},
                                        {"t": 1, "slot": {"ace": 0, "slot": 2, "color": "#e02020", "material": "PLA"}, "tier": "exact_hex"}]},
                 "optimize": {"feasible": True, "swaps": 1, "estimate": {"total_s": 5400, "purge": {"g": 2}},
                              "mapping": [{"t": 0, "slot": {"ace": 0, "slot": 0, "color": "#123456"}, "tier": "planned"},
                                          {"t": 1, "slot": {"ace": 0, "slot": 3, "color": "#e02020"}, "tier": "planned"}]}},
       "slicer_colors": [{"t": 0, "hex": "#123456"}, {"t": 1, "hex": "#e02020"}],
       "live_slots": [{"ace": 0, "slot": 1, "color": "#123456", "material": "PETG"}, {"ace": 0, "slot": 2, "color": "#e02020", "material": "PLA"}], "num_aces": 1}
def data(view):
    return {"name": "x.gcode", "report": json.loads(json.dumps(REP)), "labels": mb.PLAN_LABELS, "prefs": {}, "info": {"sliced": [], "grams": [], "order": []},
            "load": {"slots": {}, "real": real, "dia": "0.4"}, "can_force": True, "can_queue": True, "undo": 0, "view": view}
def page(html, nm, d=None):
    h = html.replace("<head>", "<head>" + FAKE, 1)
    if d is not None:
        h = h.replace("__DATA__", json.dumps(d).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(mb.i18n_page(h))
    return "file:///home/claude/testdata/%s.html" % nm
hint = lambda pg: pg.evaluate("(()=>{var e=document.getElementById('mhint');return e&&!e.hidden?[e.innerText,e.getBoundingClientRect().bottom,(document.querySelector('.bar')||{}).getBoundingClientRect?document.querySelector('.bar').getBoundingClientRect().top:null]:null})()")
check("::-webkit-scrollbar-thumb" in mb.U1_PAGE and "::-webkit-scrollbar-thumb" in mb.DEPART_PAGE, "ascenseur stylé dans les deux fenêtres")
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for view in ("pro", "guide"):
        pg = br.new_page(viewport={"width": 1100, "height": 520}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(page(mb.U1_PAGE, "ecran_" + view, data(view))); pg.wait_for_timeout(300)
        if view == "guide":
            pg.click('[data-gplan="optimize"]'); pg.wait_for_timeout(100); pg.click("#gnext"); pg.wait_for_timeout(200)
        h = hint(pg)
        check(h and h[0] == "↓ Fais défiler pour voir la suite" and h[2] is not None and h[1] <= h[2],
              view + " : page plus haute que la fenêtre : « Fais défiler » au-dessus de la barre : %s" % (h,))
        if view == "pro":
            pg.screenshot(path="/home/claude/prive/test/shots/v054_defiler_fr.png")
        y0 = pg.evaluate("window.pageYOffset"); pg.click("#mhint"); pg.wait_for_timeout(700)
        check(pg.evaluate("window.pageYOffset") > y0 + 100, view + " : un clic descend")
        pg.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(250)
        check(hint(pg) is None, view + " : en bas de la page : caché")
        pg.set_viewport_size({"width": 1100, "height": 2400}); pg.wait_for_timeout(250)
        check(hint(pg) is None, view + " : tout tient dans la fenêtre : pas de bouton")
        check(not errs, view + " : aucune erreur JS : %s" % errs)
        pg.close()
    # fenêtre Options (réglages de départ)
    BASE = {"langs": ["auto", "fr", "en", "de", "zh"], "u1s": [{"host": "192.168.1.50", "name": "Atelier"}],
            "opts": {"u1_code": True, "auto_pipeline": True, "progress": True, "ace_guard": True, "auto_home": True, "auto_panel": True},
            "camera": "off", "screen": "off", "seen": True, "fresh": [], "lang": "fr", "mode": "options", "pipe": None}
    pg = br.new_page(viewport={"width": 640, "height": 520}); e2 = []; pg.on("pageerror", lambda e: e2.append(str(e)))
    pg.goto(page(mb.DEPART_PAGE.replace("__VERSION__", mb.VERSION), "ecran_options", BASE)); pg.wait_for_timeout(300)
    h = hint(pg)
    check(h and h[0] == "↓ Fais défiler pour voir la suite" and h[1] <= h[2], "fenêtre Options trop haute : « Fais défiler » au-dessus de la barre : %s" % (h,))
    pg.screenshot(path="/home/claude/prive/test/shots/v054_defiler_options_fr.png")
    pg.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(250)
    check(hint(pg) is None, "fenêtre Options en bas : caché")
    check(not e2, "fenêtre Options : aucune erreur JS : %s" % e2)
    pg.close()
    mb._LANG["v"] = "en"
    pg = br.new_page(viewport={"width": 1100, "height": 520}); e3 = []; pg.on("pageerror", lambda e: e3.append(str(e)))
    pg.goto(page(mb.U1_PAGE, "ecran_en", data("pro"))); pg.wait_for_timeout(300)
    h = hint(pg)
    check(h and h[0] == "↓ Scroll down to see more", "anglais : %s" % (h,))
    check(not e3, "anglais : aucune erreur JS : %s" % e3)
    pg.close()
    mb._LANG["v"] = "fr"
    br.close()
print("TOUT OK" if not fails else "%d ÉCHEC(S)" % fails)
