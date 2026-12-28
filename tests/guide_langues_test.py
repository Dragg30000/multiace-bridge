"""0.69.1 : tout dans la langue choisie (guide_langues.py).
Passe les écrans 0.69 (Bienvenue, panneau multi avec tuiles, caméra, séchage, fiche bobine avec recherche, mode tête,
U1 sans multiACE, fenêtre d'impression, comparaison, vue U1, fenêtre sans multiACE) en français puis dans les 6 autres
langues : aucun texte resté en français (hors noms de bobines, fichiers, matières et mots identiques dans la langue).
Puis contrôles précis : texte d'aide des <textarea>, exemples et « Type » de la fiche bobine, « Standard », ordre des
mots en japonais et chinois, buses réelles envoyées en valeur fixe (« Haut débit ») quelle que soit la langue."""
import copy, json, os, re, sys, tempfile, types, importlib.util
S0 = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0)))
HS = {"__name__": "scan"}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "head_scenario.py")).read(), HS)
mb = HS["mb"]
d = HS["run"](HS["LIVE_H2"], HS["head_ctx"](), HS["LOAD_H2"]); d["view"] = "pro"
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
for t in FIX["toolheads"]: t.pop("filament_at_extruder", None)
for k in FIX["spools"]: FIX["spools"][k]["weight_g"] = 500; FIX["spools"][k]["weight_initial_g"] = 1000
H = copy.deepcopy(FIX); H["mode"] = "head"; H["head_ace"] = {"3": 0}
H["toolheads"] = [{"idx": 0, "filament_detected": True, "feeder": True, "color": "#FFFFFF", "material": "PLA"}, {"idx": 1, "filament_detected": False},
                  {"idx": 2, "filament_detected": True, "manual": True, "color": "#000000"}, {"idx": 3, "filament_detected": True, "ace": 0, "slot": 1, "color": "#d4af37", "material": "PLA"}]
NM = {"command": "state", "noma": True, "host": "127.0.0.1:1", "heads": [{"i": 0, "loaded": True, "color": "#FF0000", "mat": "PLA", "name": "Rouge"}, {"i": 1, "loaded": False}, {"i": 2, "loaded": True, "color": "#00FF00", "mat": "PETG"}, {"i": 3, "loaded": False}]}
ND = {"name": "x.gcode", "u1n": "U1", "filaments": [{"i": i, "color": c, "type": "PLA", "vendor": "", "g": 3.0, "head": i % 4} for i, c in enumerate(["#FF0000", "#00FF00", "#0000FF", "#FFFF00", "#FFFFFF"])],
      "heads": [{"i": 0, "loaded": True, "color": "#FF0000", "mat": "PETG"}, {"i": 1, "loaded": False}, {"i": 2, "loaded": True, "color": "#0000FF", "mat": "PLA"}, {"i": 3, "loaded": True}],
      "pset": {"refill": True, "refill_color": False, "led": True, "spaghetti": False, "objects": True}, "prefs": {"bed": True}}
GET = """()=>{var out=[],w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);while(w.nextNode()){var n=w.currentNode,p=n.parentElement;if(!p||p.closest('.spn'))continue;
  var r=p.getBoundingClientRect(),cs=getComputedStyle(p);if(r.width<1||r.height<1||cs.visibility==='hidden')continue;var t=n.textContent.replace(/\\s+/g,' ').trim();if((t.length>2&&/[a-zA-ZÀ-ÿ]{3}/.test(t))||/[\\u3040-\\u9fff]/.test(t))out.push(t)}
  document.querySelectorAll('[title],[placeholder],[aria-label]').forEach(function(e){['title','placeholder','aria-label'].forEach(function(a){var v=e.getAttribute(a);if(v&&v.length>2)out.push('@'+v)})});return out}"""
def scenes(br, lang):
    mb._LANG["v"] = lang; res = {}
    h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
    fn = "/tmp/scan_p_%s.html" % lang; open(fn, "w").write(mb.i18n_page(h))
    pg = br.new_page(viewport={"width": 380, "height": 1400}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + fn); pg.wait_for_timeout(150)
    send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
    prefs = {"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True, "mode_ask": True}
    send(prefs); pg.wait_for_timeout(100); res["bienvenue"] = pg.evaluate(GET); pg.click('#acc [data-acc="0"]')
    send({"command": "state", "state": FIX, "host": "127.0.0.1:1", "prog": {"state": "printing", "p": 0.4, "file": "a.gcode", "layer": 10, "layers": 100, "elapsed": 600, "est": 3000}}); pg.wait_for_timeout(200)
    pg.click('[data-tile="bed"]'); res["panneau"] = pg.evaluate(GET); pg.click('[data-tile="cam"]'); res["cam"] = pg.evaluate(GET); pg.click('[data-tile="dry"]'); res["sechage"] = pg.evaluate(GET); pg.click('[data-tile="dry"]')
    pg.click('[data-sp="0_0"]'); pg.wait_for_timeout(150); pg.click("#e_mt"); pg.wait_for_timeout(50); pg.click("#e_spbtn"); pg.fill("#e_q", "zzzz"); pg.wait_for_timeout(100); res["editeur"] = pg.evaluate(GET); pg.click("#e_spbtn"); pg.click("#sheet [data-close]")
    send({"command": "state", "state": H, "host": "127.0.0.1:1"}); pg.wait_for_timeout(200); res["tete"] = pg.evaluate(GET)
    send(NM); pg.wait_for_timeout(200); pg.click('#noma [data-nf="1"]'); res["sans"] = pg.evaluate(GET)
    pg.close()
    hw = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(d).replace("</", "<\\/"))
    fn = "/tmp/scan_w_%s.html" % lang; open(fn, "w").write(mb.i18n_page(hw))
    pg = br.new_page(viewport={"width": 1220, "height": 1000}); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + fn); pg.wait_for_selector(".pr[data-plan]"); pg.wait_for_timeout(300)
    pg.click(".ucmp"); pg.click(".pset>h2") if pg.query_selector(".pset>h2") else None; res["fenetre"] = pg.evaluate(GET)
    pg.click('[data-uv="u1"]'); pg.wait_for_timeout(100); res["fenetre_u1"] = pg.evaluate(GET); pg.close()
    hn = mb.NOMA_PAGE.replace("/*__FONTS__*/", mb.FONT_CSS).replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(ND))
    fn = "/tmp/scan_n_%s.html" % lang; open(fn, "w").write(mb.i18n_page(hn))
    pg = br.new_page(viewport={"width": 1100, "height": 800}); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + fn); pg.wait_for_timeout(300); res["fenetre_sans"] = pg.evaluate(GET); pg.close()
    return res, errs
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1
DATA = re.compile(r"^@?(?:[\w .-]+\.gcode|192\.168\.1\.50|7f0d3455ab|PLA|Spoolman|PETG|ABS|ASA|TPU|Basic|Matte|Silk|PLA Generic Basic|MMU \d|"
                  r"PLA, 500 g|filament \d|Guide|(?:PLA|PETG)(?: · [\d.]+ (?:g|%))+)$")
SAME = {"en": {"Pause", "Purge", "Standard", "Type", "MMU 1, slot 2", "PLA · 500 g · 50 %", "· 5 filaments · 15 g", "PLA · 3 g"},
        "de": {"Pause", "Purge", "Standard"}, "es": {"Timelapse", "libre", "Auto-refill de la U1", "MMU 1, slot 2"},
        "it": {"Timelapse", "Standard", "MMU 1, slot 2"}, "zh": set(), "ja": set()}
LATIN_OK = re.compile(r"^(PLA|Spoolman|PETG|ABS|ASA|TPU|MMU|U1|gcode|Basic|Matte|Silk|Generic|SUNLU|multiACE|Bridge|Orca|Cloud|Preflight|envoyer|Black|"
                      r"RFID|FLOW_CALIBRATE|AUTO_BED_MESH_CALIBRATE|MESH_MIN|MESH_MAX|test|Rouge|head|filament|filaments|slot|Timelapse|"
                      r"Snapmaker|Klipper|Fluidd|Moonraker|GitHub|SnapSpeed|OrcaSlicer|Windows|code)$", re.I)      # 0.70.0 : Windows (sons de Windows) ; 0.70.4 : « G-code » (écrit ainsi dans les 42 textes chinois et japonais)
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    ALL = {}
    for lang in ("fr", "en", "de", "zh", "es", "it", "ja"):
        ALL[lang], errs = scenes(br, lang)
        check(not errs, "%s : aucune erreur JavaScript %s" % (lang, errs[:2]))
    for lang in ("en", "de", "zh", "es", "it", "ja"):
        left = set()
        for sc, texts in ALL[lang].items():
            fr = set(ALL["fr"].get(sc, []))
            for t in texts:
                if t in fr and not DATA.match(t) and t not in SAME[lang]:
                    left.add(t)
        check(not left, "%s : plus de texte resté en français %s" % (lang, sorted(left)[:6]))
        if lang in ("zh", "ja"):
            lat = set()
            for texts in ALL[lang].values():
                for t in texts:
                    if any(not LATIN_OK.match(w) for w in re.findall(r"[A-Za-zÀ-ÿ’']{4,}", re.sub(r"[A-Z0-9]+(?:_[A-Z0-9]+)+", "", t))):
                        lat.add(t)
            check(not lat, "%s : pas de mots latins hors noms propres %s" % (lang, sorted(lat)[:4]))
    j = ALL["ja"]
    check(any("プランの計算：multiACE 1.90-test（あなたの U1）" in t for t in j["fenetre"]), "ja : « Plans calculés par le multiACE … de ta U1 » dans le bon ordre")
    check(any((t.startswith("@") and "@このスプールをロード：T1（必要な場合）"[1:] in t) for t in j["editeur"]), "ja : « Charge cette bobine sur T1 si besoin… » dans le bon ordre")
    check(any((t.startswith("@") and "@将此料盘装到 T1（如有需要）"[1:] in t) for t in ALL["zh"]["editeur"]), "zh : « … sur T1 si besoin… » dans le bon ordre")
    for lang, ph, ty, ex in (("en", "What you would like, and why", "Type", "e.g. SUNLU"), ("de", "Was du möchtest, und warum", "Typ", "z. B. SUNLU"),
                             ("zh", "你想要什么，以及为什么", "类型", "例如 SUNLU"), ("es", "Lo que quieres, y por qué", "Tipo", "p. ej. SUNLU"),
                             ("it", "Cosa vorresti, e perché", "Tipo", "es. SUNLU"), ("ja", "ほしいものと、その理由", "タイプ", "例：SUNLU")):
        R = ALL[lang]
        check("@" + ph in R["bienvenue"], "%s : texte d'aide de « Ton idée » traduit (%s)" % (lang, ph))
        check(ty in R["editeur"] and "@" + ex in R["editeur"], "%s : fiche bobine « %s » et « %s »" % (lang, ty, ex))
    check("標準" in j["fenetre"] and "标准" in ALL["zh"]["fenetre"] and "Estándar" in ALL["es"]["fenetre"], "« Standard » (buse) en japonais, chinois, espagnol")
    # buses réelles : valeur fixe quelle que soit la langue
    for lang in ("fr", "en", "ja"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        fn = "/tmp/gl_p_%s.html" % lang; open(fn, "w").write(mb.i18n_page(h))
        pg = br.new_page(viewport={"width": 380, "height": 1200}); pg.goto("file://" + fn); pg.wait_for_timeout(150)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        send({"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
        send({"command": "state", "state": FIX, "host": "127.0.0.1:1", "prep": {"real": ["", "", "", ""], "manual": ["", "", "", ""], "real_known": False, "rows": [], "todo": []}})
        pg.wait_for_timeout(200)
        sel = pg.query_selector('select[data-rn="0"]')
        if not sel:
            check(False, "%s : choix des buses réelles affiché" % lang); pg.close(); continue
        labels = pg.evaluate('()=>Array.from(document.querySelectorAll(\'select[data-rn="0"] option\')).map(o=>o.value+"|"+o.textContent)')
        pg.evaluate('()=>window.__p.length=0')
        pg.evaluate('()=>{var s=document.querySelector(\'select[data-rn="0"]\');s.value="Haut débit";s.dispatchEvent(new Event("change"))}')
        pg.wait_for_timeout(100)
        posts = pg.evaluate("()=>window.__p")
        check(any("Haut débit" in json.dumps(p, ensure_ascii=False) for p in posts) and not any("High flow" in json.dumps(p) or "高流量" in json.dumps(p, ensure_ascii=False) for p in posts),
              "%s : buse « Haut débit » envoyée en valeur fixe %s (%s)" % (lang, labels, posts[-1:] if posts else posts))
        pg.close()
    br.close()
mb._LANG["v"] = "fr"
print("RESULTAT :", "OK" if not fails else "%d ECHEC(S)" % fails)
sys.exit(1 if fails else 0)
