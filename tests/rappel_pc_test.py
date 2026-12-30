"""0.57.1 : rappel « PC allumé » (rappel_pc.py) et extinction de la U1 de la 0.57.0 retirée. Aucune U1.
Vérifie : plus rien de l'extinction (suivi, commande, cases, compte à rebours, « À la fin » comme en 0.56.0) ; le rappel
en orange, traduit, sans débordement à 320 et 280 px : options du panneau (sous le garde-fou), file du panneau (quand
des actions attendent), séchage de plus de 10 h (au choix de la durée, sous la barre, info-bulle), réglages de départ
(sous le garde-fou seulement)."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import sys, types, tempfile, importlib.util, json, os, re, time
S = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object), slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object), base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S)))
SRC = "/home/claude/prive/multiace_bridge_any.py"
sp = importlib.util.spec_from_file_location("mb", SRC); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
from playwright.sync_api import sync_playwright
FAILS = []


def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


src = open(SRC, encoding="utf-8").read()
check(mb.VERSION in ("0.57.1", "0.57.2", "0.58.0", "0.58.1", "0.58.2", "0.59.0", "0.59.1", "0.60.0", "0.61.0", "0.61.1", "0.61.2", "0.61.3", "0.62.0", "0.62.1", "0.62.2", "0.62.3", "0.62.4", "0.63.0", "0.64.0", "0.64.1", "0.65.0", "0.65.1", "0.65.2", "0.66.0", "0.67.0", "0.67.1", "0.67.2", "0.67.3", "0.67.4", "0.67.5", "0.67.6", "0.67.7", "0.67.8", "0.67.9", "0.67.10", "0.67.11", "0.68.0", "0.68.1", "0.69.0", "0.69.1", "0.69.2", "0.69.3", "0.69.4", "0.69.5", "0.69.6", "0.69.7", "0.69.8", "0.70.0", "0.70.1", "0.70.2", "0.70.3", "0.70.4", "0.70.5", "0.71.0", "0.71.1", "0.71.3", "0.72.0", "0.72.1", "0.72.2"), "version %s" % mb.VERSION)
gone = [k for k in ("class OffTimer", "/machine/shutdown", "machine_shutdown", "Éteindre la U1", "Extinction de la U1", "offEnd",
                    'prefs["off"]', "off_arm", "off_cancel", 'id="offTop"', "data-off", "OFF_DELAY") if k in src]
check(not gone and not hasattr(mb, "_OFF"), "extinction de la U1 retirée : rien ne reste %s" % gone)
check('function endHTML(rows){var uh=usedHeads(rows);if(!uh.length)return "";var sel=endSel(uh);' in mb.U1_PAGE
      and "endoff" not in mb.U1_PAGE and "cbo" not in mb.U1_PAGE, "fenêtre d'impression : « À la fin » comme en 0.56.0")

PC = {"fr": "Le PC doit rester allumé (pas en veille) avec OrcaSlicer ouvert.",
      "en": "The PC must stay on (not asleep) with OrcaSlicer open.",
      "de": "Der PC muss eingeschaltet bleiben (kein Standby), mit geöffnetem OrcaSlicer.",
      "zh": "电脑需保持开机（不要休眠），并保持 OrcaSlicer 打开。"}
QUEUE = {"fr": "Les actions suivantes partent depuis ce PC : il doit rester allumé (pas en veille) avec OrcaSlicer ouvert.",
         "en": "The next actions are sent from this PC: it must stay on (not asleep) with OrcaSlicer open.",
         "de": "Die nächsten Aktionen werden von diesem PC gesendet: Er muss eingeschaltet bleiben (kein Standby), mit geöffnetem OrcaSlicer.",
         "zh": "后续操作由这台电脑发送：电脑需保持开机（不要休眠），并保持 OrcaSlicer 打开。"}
DRY1 = {"fr": "Plus de 10 h : l’ACE sèche par cycles de 10 h, relancés par le plugin.",
        "en": "Over 10 h: the ACE dries in 10 h cycles, restarted by the plugin.",
        "de": "Mehr als 10 h: Der ACE trocknet in Zyklen von 10 h, vom Plugin neu gestartet.",
        "zh": "超过 10 小时：ACE 按 10 小时为一个周期干燥，由插件重新启动。"}
TIP = {"fr": "tant que le PC reste allumé (pas en veille) avec OrcaSlicer ouvert.", "en": "as long as the PC stays on (not asleep) with OrcaSlicer open.",
       "de": "solange der PC eingeschaltet bleibt (kein Standby) und OrcaSlicer geöffnet ist.", "zh": "只要电脑保持开机（不要休眠）且 OrcaSlicer 开着"}
AMBER = "rgb(240, 167, 60)"
FRENCH = re.compile(r"\b(veille|allumé|actions suivantes|relancés|[Ss]échage|Garde OrcaSlicer)\b")
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
STATE = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json")); STATE["printer_state"] = "ready"
HP = "192.168.1.50"
PROG = {"state": "printing", "file": "PocketPal_multiACE.gcode", "p": 0.42, "elapsed": 3600, "layer": 40, "layers": 120}
QI = [{"id": 1, "label": "Chargement T1 ← ACE 1 slot 1", "status": "en cours", "name": "ACE_LOAD_HEAD", "args": {}, "u1": ""},
      {"id": 2, "label": "Déchargement T2", "status": "attente", "name": "ACE_UNLOAD_HEAD", "args": {}, "u1": ""}]

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/rappel_%s.html" % lang, "w").write(mb.i18n_page(h))
        for width in (320, 280):
            tag = "%s %d px" % (lang, width)
            pg = br.new_page(viewport={"width": width, "height": 1700}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto("file:///home/claude/testdata/rappel_%s.html" % lang); pg.wait_for_timeout(150)
            send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
            send({"command": "prefs", "host": HP, "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True, "ace_guard": True})
            # carte d'impression : plus de case d'extinction
            send({"command": "state", "state": dict(STATE, printer_state="printing"), "host": HP, "prog": PROG}); pg.wait_for_timeout(250)
            check(pg.locator("#progTop.prog .pgf").count() == 1 and pg.locator("#progTop input").count() == 0 and pg.locator("#progTop .pcn").count() == 0,
                  "%s : carte d'impression sans case d'extinction" % tag)
            # options : rappel sous le garde-fou
            g = pg.evaluate("""()=>{var n=document.querySelector('#optsCard #gf').closest('label').nextElementSibling;
                return [n.className,n.textContent,getComputedStyle(n).color]}""")
            check(g == ["pcn", PC[lang], AMBER], "%s : options : rappel en orange sous le garde-fou %s" % (tag, g[:2]))
            check(pg.locator("#optsCard .pcn").count() == 1, "%s : options : un seul rappel (garde-fou)" % tag)
            if width == 320:
                pg.evaluate("document.getElementById('optsCard').hidden=false"); pg.wait_for_timeout(80)
                bb = pg.locator("#optsCard").bounding_box()
                over = pg.evaluate("(()=>{var c=document.getElementById('optsCard');return c.scrollWidth>c.clientWidth+1})()")
                check(not over, "%s : options : rien ne déborde" % tag)
                pg.screenshot(path="/home/claude/prive/test/shots/v0571_pc_options_%s.png" % lang,
                              clip={"x": 0, "y": max(0, bb["y"] - 4), "width": width, "height": bb["height"] + 8}, full_page=True)
                pg.evaluate("document.getElementById('optsCard').hidden=true")
            # file du panneau
            send({"command": "state", "state": STATE, "host": HP}); pg.wait_for_timeout(150)
            send({"command": "queue", "items": QI, "paused": False}); pg.wait_for_timeout(100)
            q = pg.evaluate("""()=>{var n=document.querySelector('#queue .pcn');var q=document.getElementById('queue');
                return n?[n.textContent,getComputedStyle(n).color,q.scrollWidth>q.clientWidth+1]:null}""")
            check(q and q[0] == QUEUE[lang] and q[1] == AMBER and not q[2], "%s : file avec une action qui attend : rappel %r" % (tag, q and q[0][:50]))
            if width == 320:
                bb = pg.locator("#queue").bounding_box()
                pg.screenshot(path="/home/claude/prive/test/shots/v0571_pc_file_%s.png" % lang,
                              clip={"x": 0, "y": max(0, bb["y"] - 4), "width": width, "height": bb["height"] + 8}, full_page=True)
            send({"command": "queue", "items": QI[:1], "paused": False}); pg.wait_for_timeout(100)
            check(pg.locator("#queue .pcn").count() == 0, "%s : une seule action, déjà partie : pas de rappel" % tag)
            send({"command": "queue", "items": [], "paused": False}); pg.wait_for_timeout(80)
            # séchage de plus de 10 h : choix de la durée
            pg.click('[data-dry="0"]'); pg.wait_for_timeout(100)
            check(pg.locator(".dryrow .dnote").count() == 0, "%s : séchage de 4 h : pas de note" % tag)
            pg.select_option('select[data-dd="0"]', "1440"); pg.wait_for_timeout(120)
            notes = pg.evaluate("[].map.call(document.querySelectorAll('.dryrow .dnote'),function(e){return [e.className,e.textContent,getComputedStyle(e).color]})")
            check(len(notes) == 2 and notes[0][:2] == ["dnote", DRY1[lang]] and notes[1] == ["dnote pcn", PC[lang], AMBER],
                  "%s : séchage de 24 h choisi : note des cycles puis rappel en orange" % tag)
            check(not pg.evaluate("(()=>{var r=document.querySelector('.dryrow');return r.scrollWidth>r.clientWidth+1})()"), "%s : rien ne déborde" % tag)
            if width == 320:
                bb = pg.locator('.tray[data-ace="0"]').bounding_box()
                pg.screenshot(path="/home/claude/prive/test/shots/v0571_pc_sechage_%s.png" % lang,
                              clip={"x": 0, "y": max(0, bb["y"] - 4), "width": width, "height": bb["height"] + 8}, full_page=True)
            # séchage long en cours : sous la barre et dans l'info-bulle
            now = time.time()
            send({"command": "state", "state": STATE, "host": HP, "dry": {"0": {"temp": 50, "start": now - 3600, "end": now + 30 * 3600, "paused": False}}})
            pg.wait_for_timeout(200)
            tip = pg.get_attribute('.tray[data-ace="0"] .drying', "title") or ""
            n = pg.evaluate("""()=>{var n=document.querySelector('.tray[data-ace="0"] > .pcn');return n?[n.textContent,getComputedStyle(n).color]:null}""")
            check(n == [PC[lang], AMBER] and TIP[lang] in tip, "%s : séchage long en cours : rappel sous la barre et dans l'info-bulle" % tag)
            if lang != "fr":
                t = pg.inner_text("body") + " " + tip
                bad = [m.group(0) for m in FRENCH.finditer(t)]
                check(not bad, "%s : traduit (%s)" % (tag, bad[:4]))
            check(not errs, "%s : aucune erreur JS %s" % (tag, errs[:1]))
            pg.close()

        # réglages de départ : rappel sous le garde-fou seulement
        BASE = {"langs": ["auto", "fr", "en", "de", "zh"], "u1s": [{"host": HP, "name": "Atelier"}],
                "opts": {"u1_code": True, "auto_pipeline": True, "progress": True, "ace_guard": True, "auto_home": True, "auto_panel": True},
                "camera": "bottom", "screen": "off", "seen": True, "fresh": [], "lang": lang}
        h = mb.DEPART_PAGE.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(BASE).replace("</", "<\\/"))
        open("/home/claude/testdata/rappel_dep_%s.html" % lang, "w").write(mb.i18n_page(h))
        pg = br.new_page(viewport={"width": 760, "height": 1100}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/rappel_dep_%s.html" % lang); pg.wait_for_timeout(300)
        pcs = pg.evaluate("[].map.call(document.querySelectorAll('.opt small.pcn'),function(e){return [e.closest('label').querySelector('input').dataset.o,e.textContent,getComputedStyle(e).color]})")
        check(pcs == [["ace_guard", PC[lang], AMBER], ["notify", PC[lang], AMBER]], "%s réglages de départ : rappel sous le garde-fou et les notifications (0.68.0) seulement %s" % (lang, pcs))
        if lang == "fr":
            bb = pg.locator('label.opt:has(input[data-o="ace_guard"])').bounding_box()
            pg.screenshot(path="/home/claude/prive/test/shots/v0571_pc_depart_fr.png",
                          clip={"x": max(0, bb["x"] - 8), "y": max(0, bb["y"] - 6), "width": bb["width"] + 16, "height": bb["height"] + 12},
                          full_page=True)     # 0.70.2 : une option de plus au-dessus, la case peut sortir de l'écran
        check(not errs, "%s réglages de départ : aucune erreur JS %s" % (lang, errs[:1]))
        pg.close()
    br.close()
mb._LANG["v"] = "fr"
print("RAPPEL_PC", "FAIL" if FAILS else "OK", len(FAILS))
sys.exit(1 if FAILS else 0)
