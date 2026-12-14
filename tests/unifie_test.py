"""0.69.0 : une seule interface (unifie.py), U1 sans multiACE (sans_ace.py), onglet « U1 » en option (0.68.1).
1. Python : lien du guide selon la langue ; FEED_AUTO par tête (configuration de la U1) ; charger / décharger sans
   multiACE par Moonraker (refusé pendant une impression) ; export sans multiACE : fenêtre de Bridge et envoi direct
   d'OrcaSlicer annulé, ou envoi normal si l'option est décochée ; réglages (noma_window coché, u1_tab décoché) ;
2. panneau dans Chrome : plus de « Simple | Complet », six tuiles (Plateau, Caméra, Bobines, Historique, Séchage,
   Erreurs), reste de la bobine en couleur, numéros de slot, « T1 » sur la bobine chargée, clic sur une bobine = fiche
   + éditeur, pastilles, matière et type en boutons, curseur « Reste » et « Bobine neuve », recherche intelligente,
   fiche gardée pendant la saisie, enregistrement, Guide, carte d'avancement compacte, mode tête en colonnes,
   Bienvenue 0.69, U1 sans multiACE (Charger / Décharger), langues ;
3. fenêtre d'impression : deux colonnes, « Maintenant | Proposée par la U1 », « Comparer les plans », options
   repliées ; langues."""
import copy, json, os, re, sys, tempfile, threading, time, types, http.server, importlib.util
S0 = tempfile.mkdtemp()


class _R:
    RecoverableError, FatalError = "recoverable", "fatal"


sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object, Step=types.SimpleNamespace(psGCodePostProcess="pp")),
    script=types.SimpleNamespace(ScriptPluginCapabilityBase=object), PluginResult=_R,
    ExecutionResult=types.SimpleNamespace(failure=lambda *a: ("fail",) + a, success=lambda *a: ("ok",) + a, skipped=lambda *a: ("skip",) + a,
                                          skip=lambda *a: ("skip",) + a, ok=lambda *a: ("ok",) + a),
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
for lang, want in (("fr", "Guide_FR.pdf"), ("en", "Guide_EN.pdf"), ("de", "Guide_DE.pdf"), ("zh", "Guide_ZH.pdf"), ("es", "Guide_ES.pdf"),
                   ("it", "Guide_IT.pdf"), ("ja", "Guide_JA.pdf"), ("pt", "Guide_EN.pdf")):
    mb._LANG["v"] = lang
    check(mb.guide_url().endswith(want) and mb.guide_url().startswith("https://github.com/Dragg30000/multiace-bridge/"), "guide en %s : %s" % (lang, mb.guide_url()))
mb._LANG["v"] = "fr"
opened = []
mb.open_browser = lambda u: opened.append(u) or True
pc = mb.AcePanelController(); posts = []; pc._post = posts.append; pc._refresh = lambda: None
pc.on_message({"command": "guide"}); time.sleep(0.2)
check(opened and opened[-1].endswith("multiACE_Bridge_Guide_FR.pdf"), "panneau : « Guide » ouvre le guide dans le navigateur")
check([mb.feed_command(h, True) for h in range(4)] == ["FEED_AUTO MODULE=left CHANNEL=1 LOAD=1", "FEED_AUTO MODULE=left CHANNEL=0 LOAD=1",
      "FEED_AUTO MODULE=right CHANNEL=0 LOAD=1", "FEED_AUTO MODULE=right CHANNEL=1 LOAD=1"], "FEED_AUTO : T1 = left 1, T2 = left 0, T3 = right 0, T4 = right 1 (configuration de la U1)")
check(mb.feed_command(2, False) == "FEED_AUTO MODULE=right CHANNEL=0 UNLOAD=1", "décharger T3 : FEED_AUTO … UNLOAD=1")
st = mb.load_settings()
check(st.get("noma_window") is True and st.get("u1_tab") is False and "noma_window" in mb.SETUP_OPTS and "noma_window" in mb.SETUP_KEYS,
      "réglages : fenêtre de Bridge sans multiACE cochée, onglet « U1 » décoché, tous deux dans Options")
cmd = mb.noma_task_command({0: 0, 1: 1, 4: 0}, True, False, True, [1, 3])
check(cmd == "SET_PRINT_TASK_PARAMETERS MAP_TABLE=[[0,0],[1,1],[4,0]] BED_LEVEL=1 FLOW_CALIBRATE=0 TIME_LAPSE_CAMERA=1 END_UNLOAD_FILAMENT=[0,1,0,1]",
      "SET_PRINT_TASK_PARAMETERS : tête de chaque filament, calibrations, timelapse, déchargement (%s)" % cmd)

# fausse U1 sans multiACE
got, STATE = [], {"ps": "standby"}
class MH(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _j(self, obj, code=200):
        b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith("/printer/objects/query"):
            return self._j({"result": {"status": {"print_stats": {"state": STATE["ps"]}}}})
        self._j({"detail": "Not Found"}, 404)
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); self.rfile.read(n) if n else b""
        if self.path.startswith("/printer/gcode/script"):
            got.append(mb.urllib.parse.unquote(self.path.split("script=", 1)[1])); return self._j({"result": "ok"})
        self._j({"detail": "Not Found"}, 404)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), MH); threading.Thread(target=srv.serve_forever, daemon=True).start()
HOST = "127.0.0.1:%d" % srv.server_address[1]
mb.effective_host = lambda: HOST
posts.clear(); pc.on_message({"command": "noma_feed", "head": 1, "load": False})
for _ in range(40):
    time.sleep(0.05)
    if len([p for p in posts if p.get("command") == "done"]) >= 2: break
dn = [p for p in posts if p.get("command") == "done"]
check(got == ["FEED_AUTO MODULE=left CHANNEL=0 UNLOAD=1"] and dn and dn[0]["text"].startswith("Déchargement de T2") and dn[-1]["ok"],
      "sans multiACE : « Décharger T2 » envoie FEED_AUTO à la U1 par Moonraker (%s)" % got)
STATE["ps"] = "printing"; got.clear(); posts.clear(); pc.on_message({"command": "noma_feed", "head": 0, "load": True})
for _ in range(40):
    time.sleep(0.05)
    if [p for p in posts if p.get("command") == "done"]: break
dn = [p for p in posts if p.get("command") == "done"]
check(not got and dn and not dn[-1]["ok"] and "Pas pendant une impression" in dn[-1]["text"], "sans multiACE : refusé pendant une impression, rien envoyé")
STATE["ps"] = "standby"
pc.on_message({"command": "noma_feed", "head": 7, "load": True}); time.sleep(0.1)
check(not got, "tête inconnue : rien envoyé")

# export : U1 sans multiACE
g = os.path.join(S0, "x.gcode"); open(g, "w").write("; filament_colour = #FF0000FF;#00FF00FF\n; filament_type = PLA;PETG\n; filament used [g] = 3.0,4.0\n; filament_map = 1,2\nT0\nG1 X1\n")
started = []
mb._NOMAW.start = lambda p, n, h: started.append((p, n, h))
mb.u1_kind = lambda h, **k: "u1"
mb.target_host = lambda ctx: HOST
mb.note_pipeline_ran = lambda: None
step = mb.SendToPreflight.__new__(mb.SendToPreflight)
step.get_config = lambda: "{}"
ctx = types.SimpleNamespace(step="pp", gcode_path=g, host="U1", output_name="x.gcode")
r = step.execute(ctx)
check(started and started[-1][0] == g and "fatal" in repr(r) and "fenêtre de Bridge" in repr(r),
      "export sans multiACE vers la U1 : fenêtre de Bridge, envoi direct d'OrcaSlicer annulé (%s)" % (r,))
ctx.host = ""; started.clear(); r = step.execute(ctx)
check(started and "fatal" not in repr(r), "export vers un fichier : fenêtre de Bridge, export d'OrcaSlicer gardé")
st = mb.load_settings(); st["noma_window"] = False; mb.save_settings(st); started.clear(); ctx.host = "U1"; r = step.execute(ctx)
check(not started and "envoi normal" in repr(r), "option décochée : envoi normal d'OrcaSlicer (comme la 0.68)")
st["noma_window"] = True; mb.save_settings(st)
F = mb.gcode_filaments(g)
check([(f["color"], f["type"], f["g"], f["head"]) for f in F] == [("#FF0000", "PLA", 3.0, 0), ("#00FF00", "PETG", 4.0, 1)], "filaments lus à la fin du G-code (couleur, matière, grammes, tête)")
# 0.68.1 : onglet en option
check(mb.u1_tab_state()["want"] is False and "onglet" in mb.noma_tab_txt(), "onglet « U1 » : décoché par défaut, le texte sans multiACE propose de l'afficher")

# ---------------------------------------------------------------- 2. panneau
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
FIX = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
for t in FIX["toolheads"]: t.pop("filament_at_extruder", None)
W8 = {"6": (500, 1000), "1": (650, 1000), "7": (820, 1000), "9": (300, 750), "10": (1000, 1000)}
for k, (w, i) in W8.items():
    FIX["spools"][k]["weight_g"] = w; FIX["spools"][k]["weight_initial_g"] = i
FIX["spool_binding"]["0_1"] = "1"
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).display!=='none'}", s)
sent = lambda pg, c: [m for m in pg.evaluate("window.__p") if m.get("command") == c]
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh", "es", "it", "ja"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/uni_panel_%s.html" % lang, "w").write(mb.i18n_page(h))
        pg = br.new_page(viewport={"width": 360, "height": 1200}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/uni_panel_%s.html" % lang); pg.wait_for_timeout(150)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        prefs = {"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True, "ui_light": True}
        send(prefs); send({"command": "state", "state": FIX, "host": "127.0.0.1:1"}); pg.wait_for_timeout(250)
        full = lang == "fr"
        check(not vis(pg, "#ltg") and not pg.evaluate("()=>document.body.classList.contains('light')") and pg.evaluate("()=>document.querySelectorAll('#tiles .tile').length") == 6
              and all(vis(pg, "#" + i) for i in ("opt", "rf", "hd", "gdb", "evb", "es")) and not any(vis(pg, "#" + i) for i in ("cam", "scr", "pgb", "cmp", "bobb", "erb")),
              lang + " : une seule interface (réglage « simple » ignoré), six tuiles, en-tête Options / Actualiser / Masquer, Guide en bas")
        if full:
            labs = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#tiles .tile span'),function(s){return s.textContent})")
            check(labs == ["Plateau", "Caméra", "Bobines", "Historique", "Séchage", "Erreurs"] and pg.evaluate("()=>document.querySelectorAll('#tiles .tile svg').length") == 6,
                  "tuiles avec icône : %s" % labs)
            rg = pg.evaluate("()=>{var e=document.querySelector('[data-sp=\"0_0\"] .rg');return e?getComputedStyle(e).getPropertyValue('--p').trim():null}")
            sn = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#map .spw .sn'),function(s){return s.textContent})")
            tb = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#map .spw .tb'),function(s){return s.closest('[data-sp]').dataset.sp+':'+s.textContent})")
            pc_ = pg.inner_text('[data-lane="0"] .lab')
            check(rg == "50%" and sn == ["1", "2", "3", "4"] and tb == ["0_0:T1"] and "50 %" in pc_,
                  "bobines : reste en couleur (50 %% grisé), numéros de slot %s, « T1 » sur la bobine chargée %s, « %s »" % (sn, tb, pc_.replace("\n", " ")))
            check(pg.evaluate("()=>!document.querySelector('[data-sp=\"0_3\"] .rg')"), "bobine sans poids connu : pas de partie grisée")
            # tuiles
            check(not vis(pg, "#bedRow") and not vis(pg, "#tilebox"), "plateau replié au départ")
            pg.click('[data-tile="bed"]'); pg.wait_for_timeout(100)
            check(vis(pg, "#tilebox #bedRow") and vis(pg, "#tilebox #bedDown") and pg.get_attribute('[data-tile="bed"]', "aria-expanded") == "true", "tuile Plateau : calibration et descente du plateau")
            pg.click('[data-tile="bed"]'); pg.wait_for_timeout(100)
            check(not vis(pg, "#tilebox"), "deuxième clic : tuile refermée")
            pg.click('[data-tile="cam"]'); pg.wait_for_timeout(100)
            c0 = pg.inner_text("#lrC"); pg.click("#lrC"); pg.wait_for_timeout(150)
            cams = [m for m in sent(pg, "prefs_set") if m.get("camera")]
            check(vis(pg, "#tilebox #lrCamBox") and c0 == "Caméra : masquée" and cams and cams[-1]["camera"] == "top", "tuile Caméra : caméra, écran, relancer (%s → en haut)" % c0)
            pg.click("#lrCamBox .camx"); pg.wait_for_timeout(100)
            check(sent(pg, "bigcam_open"), "tuile Caméra : « Caméra en grand »")
            pg.click("#lrC"); pg.click("#lrC"); pg.wait_for_timeout(100)
            pg.click('[data-tile="dry"]'); pg.wait_for_timeout(100)
            check(vis(pg, '#tilebox [data-udry="0"]'), "tuile Séchage : un MMU, bouton « Sécher »")
            pg.click('#tilebox [data-udry="0"]'); pg.wait_for_timeout(150)
            check(vis(pg, ".dryrow") and not vis(pg, "#tilebox"), "« Sécher » ouvre le séchage du MMU sur la carte")
            pg.click('[data-tile="hist"]'); pg.wait_for_timeout(100)
            check(pg.evaluate("()=>!!document.querySelector('#tilebox [data-tb=\"hist\"] #hist')"), "tuile Historique : l'historique des G-code")
            pg.click('[data-tile="hist"]')
            pg.click('[data-tile="bob"]'); pg.wait_for_timeout(150)
            check(vis(pg, "#bobs"), "tuile Bobines : « Mes bobines »")
            pg.click("#bobx"); pg.wait_for_timeout(100)
            pg.click('[data-tile="err"]'); pg.wait_for_timeout(150)
            check(vis(pg, "#errs") and sent(pg, "errors"), "tuile Erreurs : erreurs de la U1")
            pg.click("#errx"); pg.wait_for_timeout(100)
            pg.click("#gdb"); pg.wait_for_timeout(50)
            check(sent(pg, "guide"), "bouton Guide → commande « guide »")
            # éditeur
            pg.click('[data-sp="0_0"]'); pg.wait_for_timeout(200)
            check(vis(pg, "#e_c") and vis(pg, ".sw2 [data-qc]") and vis(pg, "#e_mt") and not vis(pg, "#e_mc") and not vis(pg, "#e_wr") and not vis(pg, "#e_ok") and not vis(pg, "#sheet [data-ed]"),
                  "0.69.2 : clic sur une bobine : fiche avec la couleur seulement (matière, reste… derrière « Plus d’options », pas encore d’« Enregistrer »)")
            pg.click(".sw2 [data-qc]"); pg.wait_for_timeout(60)
            check(vis(pg, "#e_ok") and vis(pg, "#e_no") and not vis(pg, "#e_mc"), "0.69.2 : une couleur choisie → « Enregistrer / Annuler » apparaissent")
            pg.click("#e_mt"); pg.wait_for_timeout(60)
            check(vis(pg, "#e_ok") and vis(pg, "#e_mc") and vis(pg, "#e_tc") and vis(pg, "#e_wr") and vis(pg, "#e_new") and "Moins" in pg.inner_text("#e_mt") and not sent(pg, "edit"),
                  "« Plus d’options » : matière et type en boutons, curseur, « Bobine neuve » (rien d’envoyé)")
            check(pg.input_value("#e_w") == "500" and pg.inner_text("#e_wp") == "50 %", "reste : 500 g, 50 %")
            pg.click('#e_mc [data-um="PETG"]'); pg.click('#e_tc [data-ut="Silk"]')
            pg.fill("#e_b", "SUNLU")
            send({"command": "state", "state": FIX, "host": "127.0.0.1:1"}); pg.wait_for_timeout(200)
            check(pg.input_value("#e_b") == "SUNLU" and pg.input_value("#e_m") == "PETG" and pg.input_value("#e_s") == "Silk",
                  "fiche gardée pendant la saisie (nouvel état de la U1 reçu) : marque, matière et type tapés restent")
            pg.click("#e_new"); pg.wait_for_timeout(50)
            check(pg.input_value("#e_w") == "1000" and pg.input_value("#e_wr") == "1000" and pg.inner_text("#e_wp") == "100 %", "« Bobine neuve » : 1000 g, 100 %")
            pg.evaluate("()=>{var r=document.getElementById('e_wr');r.value='250';r.dispatchEvent(new Event('input',{bubbles:true}))}")
            check(pg.input_value("#e_w") == "250", "curseur « Reste » → poids 250 g")
            pg.click("#sheet .sh svg"); pg.wait_for_timeout(50)
            pg.click("#e_spbtn"); pg.wait_for_timeout(100)
            check(vis(pg, "#e_q"), "liste des bobines : zone de recherche")
            def q(t):
                pg.fill("#e_q", t); pg.wait_for_timeout(60)
                return pg.evaluate("()=>Array.prototype.filter.call(document.querySelectorAll('#e_splist .spo[data-uid]'),function(o){return !o.classList.contains('hid')}).map(function(o){return o.dataset.uid})")
            check(sorted(q("noir")) == ["6"] and sorted(q("black")) == ["6"], "recherche « noir » / « black » : la bobine #6")
            check(q("#7") == ["7"] and sorted(q("bleu marine")) == ["7"] and sorted(q("marine bleu")) == ["7"], "recherche « #7 », « bleu marine », « marine bleu » (ordre des mots)")
            check(sorted(q("petg")) == ["9"] and sorted(q("plus de 600 g")) == ["1", "10", "7"], "recherche « petg », « plus de 600 g »")
            check(sorted(q("mmu 1 slot 1")) == ["6"] and sorted(q("stock")) == ["10", "3", "7", "9"] and sorted(q("800")) == ["7"], "recherche « mmu 1 slot 1 », « stock », « 800 » (± 100 g)")
            check(q("xyzzy") == [] and vis(pg, "#e_splist .spno"), "recherche sans résultat : « Aucune bobine ne correspond. »")
            pg.fill("#e_q", ""); pg.click("#e_spbtn"); pg.wait_for_timeout(50)
            pg.click("#e_ok"); pg.wait_for_timeout(100)
            ed = sent(pg, "edit")
            check(ed and ed[-1]["material"] == "PETG" and ed[-1]["subtype"] == "Silk" and ed[-1]["brand"] == "SUNLU" and str(ed[-1]["weight"]) == "250",
                  "Enregistrer : matière, type, marque et reste envoyés (%s)" % ({k: ed[-1].get(k) for k in ("material", "subtype", "brand", "weight")} if ed else None))
            pg.click('[data-sp="0_2"]'); pg.wait_for_timeout(150)
            if not vis(pg, "#e_mt"):
                pg.click('[data-sp="0_2"]'); pg.wait_for_timeout(150)
            check(not vis(pg, "#e_wr") and "Plus" in pg.inner_text("#e_mt"), "0.69.2 : autre bobine : la fiche rouvre en version courte")
            pg.click("#e_mt"); pg.wait_for_timeout(50)
            pg.click("#e_spbtn"); pg.wait_for_timeout(80); pg.fill("#e_q", "marine"); pg.wait_for_timeout(80)
            pg.click('#e_splist .spo[data-v="7"]'); pg.wait_for_timeout(80)
            check(pg.input_value("#e_spid") == "7" and pg.input_value("#e_w") == "820" and not sent(pg, "queue_remove"),
                  "clic sur une bobine trouvée : choisie, son poids repris (et rien d'autre n'est demandé à la U1)")
            pg.screenshot(path="/home/claude/prive/test/shots/v0690_panneau_fr.png", full_page=True)
            pg.click("#sheet [data-close]"); pg.wait_for_timeout(80)
            pg.click('[data-sp="0_1"]'); pg.wait_for_timeout(120)
            F2 = copy.deepcopy(FIX); F2["aces"][0]["slots"][3]["color"] = "#00ff00"
            send({"command": "state", "state": F2, "host": "127.0.0.1:1"}); pg.wait_for_timeout(150)
            check(vis(pg, "#e_mt") and pg.evaluate("()=>document.querySelector('[data-sp=\"0_3\"] circle').getAttribute('fill')") == "#00ff00",
                  "fiche ouverte sans rien changer : la carte suit la U1 (nouvel état affiché)")
            pg.click("#sheet [data-close]"); pg.wait_for_timeout(80)
            # avancement
            send({"command": "state", "state": FIX, "host": "127.0.0.1:1", "prog": {"state": "printing", "p": 0.38, "file": "grinch.gcode", "layer": 236, "layers": 710, "elapsed": 7200, "est": 45000}})
            pg.wait_for_timeout(150)
            check(pg.evaluate("()=>!!document.querySelector('#progTop .pgh .pgb')&&!!document.querySelector('#progTop .pgh .pgc.camx')&&!document.querySelector('#progTop .pgt')"),
                  "carte d'avancement : Pause / Arrêter et caméra en grand sur la ligne du haut, sans ligne « écoulé »")
            pg.screenshot(path="/home/claude/prive/test/shots/v0690_avancement_fr.png", clip={"x": 0, "y": 0, "width": 360, "height": 520})
            # mode tête
            H = copy.deepcopy(FIX); H["mode"] = "head"; H["head_ace"] = {"3": 0}
            H["toolheads"] = [{"idx": 0, "filament_detected": True, "feeder": True, "color": "#FFFFFF", "material": "PLA"},
                              {"idx": 1, "filament_detected": True, "feeder": True, "color": "#000000", "material": "PLA"},
                              {"idx": 2, "filament_detected": False}, {"idx": 3, "filament_detected": True, "ace": 0, "slot": 1, "color": "#d4af37", "material": "PLA"}]
            send({"command": "state", "state": H, "host": "127.0.0.1:1"}); pg.wait_for_timeout(200)
            cols = pg.evaluate("()=>document.querySelectorAll('#legacy .hm4 .hcol').length")
            src = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#legacy .hm4 .src .st'),function(s){return s.firstChild.textContent.trim()})")
            check(cols == 4 and src[:2] == ["Chargeur latéral", "Chargeur latéral"] and pg.evaluate("()=>document.querySelectorAll('#legacy .hsl').length") == 4
                  and pg.evaluate("()=>!!document.querySelector('#legacy [data-pk=\"s:0:1\"] .tb')"),
                  "mode tête : une colonne par tête, sa source (%s), slots du MMU, « T4 » sur la bobine chargée" % src)
            pg.click('#legacy [data-pk="s:0:2"]'); pg.wait_for_timeout(150)
            check(vis(pg, "#e_mt") and "T4" in pg.inner_text("#sheet"), "mode tête : clic sur une bobine → fiche (vers T4) et éditeur")
            pg.screenshot(path="/home/claude/prive/test/shots/v0690_panneau_tete_fr.png", full_page=True)
            # Bienvenue
            pg.evaluate("()=>{document.getElementById('acc').hidden=true}")
            send(dict(prefs, mode_ask=True)); pg.wait_for_timeout(150)
            check(vis(pg, "#acc") and pg.evaluate("()=>document.querySelectorAll('#acc [data-acc]').length") == 1 and ("Un seul mode" in pg.inner_text("#acc") or "Options › Alertes" in pg.inner_text("#acc"))
                  and vis(pg, "#acclike"),
                  "Bienvenue 0.69 : la nouvelle interface, un seul bouton")
            pg.click('#acc [data-acc="0"]'); pg.wait_for_timeout(100)
            check(not vis(pg, "#acc") and [m for m in sent(pg, "prefs_set") if m.get("mode_seen")], "« C’est parti » ferme l'écran (vu pour cette version)")
            # U1 sans multiACE
            send({"command": "state", "noma": True, "host": "127.0.0.1:1", "heads": [{"i": 0, "loaded": True, "color": "#FF0000", "mat": "PLA", "name": "Rouge"},
                  {"i": 1, "loaded": False}, {"i": 2, "loaded": True, "color": "#00FF00", "mat": "PETG"}, {"i": 3, "loaded": False}]})
            pg.wait_for_timeout(200)
            bt = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#noma [data-nf]'),function(b){return b.dataset.nf+':'+b.dataset.load})")
            check(bt == ["0:0", "1:1", "2:0", "3:1"] and vis(pg, '[data-tile="cam"]') and not vis(pg, '[data-tile="bed"]') and not vis(pg, '[data-tile="dry"]'),
                  "sans multiACE : Décharger / Charger par tête %s ; tuiles Caméra, Historique, Erreurs seulement" % bt)
            pg.click('#noma [data-nf="1"]'); pg.wait_for_timeout(50)
            check(not sent(pg, "noma_feed") and pg.inner_text('#noma [data-nf="1"]') == "Confirmer ?", "premier clic : « Confirmer ? »")
            pg.click('#noma [data-nf="1"]'); pg.wait_for_timeout(50)
            nf = sent(pg, "noma_feed")
            check(nf and nf[-1] == {"command": "noma_feed", "head": 1, "load": True}, "deuxième clic : charger T2 demandé")
            pg.screenshot(path="/home/claude/prive/test/shots/v0690_sans_multiace_fr.png", full_page=True)
        else:
            send({"command": "state", "state": FIX, "host": "127.0.0.1:1"}); pg.wait_for_timeout(100)
            pg.click('[data-sp="0_0"]'); pg.wait_for_timeout(200)
            pg.click("#e_mt"); pg.wait_for_timeout(60)
            txt = pg.inner_text("body")
            fr_left = [w for w in ("Plateau", "Historique", "Séchage", "Bobine neuve", "Autre matière", "Proposer une évolution", "Moins d’options", "Plus d’options") if w in txt]
            check(vis(pg, "#e_ok") and not fr_left, lang + " : éditeur ouvert, sans texte français %s" % fr_left)
        check(not errs, lang + " : panneau sans erreur JS %s" % errs[:2])
        pg.close()

    # ------------------------------------------------------------ 3. fenêtre
    HS = {"__name__": "uni"}
    exec(open("/home/claude/prive/test/head_scenario.py").read(), HS)
    d = HS["run"](HS["LIVE_H2"], HS["head_ctx"](), HS["LOAD_H2"])
    d["view"] = "pro"; d["ui_light"] = True
    for lang in ("fr", "en", "de", "ja"):
        mb._LANG["v"] = lang
        h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(d).replace("</", "<\\/"))
        open("/home/claude/testdata/uni_win_%s.html" % lang, "w").write(mb.i18n_page(h))
        pg = br.new_page(viewport={"width": 1220, "height": 1000}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/uni_win_%s.html" % lang); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(300)
        cols = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#app .body > .col'),function(c){var r=c.getBoundingClientRect();return [Math.round(r.x),Math.round(r.width),!!c.querySelector('#pmap'),!!c.querySelector('.plans'),!!c.querySelector('.start')]})")
        check(len(cols) == 2 and cols[0][2] and cols[1][3] and cols[1][4] and cols[0][0] < cols[1][0] and not vis(pg, "#glight"),
              lang + " : deux colonnes, bobines à gauche, plan et options à droite, sans « Mode simple » (%s)" % cols)
        shown = pg.evaluate("()=>Array.prototype.filter.call(document.querySelectorAll('.plans .pr'),function(e){return e.getBoundingClientRect().height>0}).length")
        check(shown == 1 and vis(pg, ".ucmp"), lang + " : le plan choisi seul, « Comparer les plans »")
        pg.click(".ucmp"); pg.wait_for_timeout(100)
        n_all = pg.evaluate("()=>Array.prototype.filter.call(document.querySelectorAll('.plans .pr'),function(e){return e.getBoundingClientRect().height>0}).length")
        check(n_all > 1 and vis(pg, ".scope"), lang + " : comparaison : %d plans et la portée" % n_all)
        check(vis(pg, ".useg") and vis(pg, "#pmap") and not vis(pg, "#pidmap"), lang + " : « Maintenant » : tes bobines")
        pg.click('[data-uv="u1"]'); pg.wait_for_timeout(100)
        check(vis(pg, "#pidmap") and not vis(pg, "#pmap") and vis(pg, "#idgo"), lang + " : « Proposée par la U1 » : sa disposition au même endroit, « Choisir cette disposition »")
        if lang == "fr":
            pg.screenshot(path="/home/claude/prive/test/shots/v0690_fenetre_u1_fr.png", full_page=True)
            pg.click('[data-uv="now"]'); pg.click(".ucmp"); pg.wait_for_timeout(100)
            pg.screenshot(path="/home/claude/prive/test/shots/v0690_fenetre_fr.png", full_page=True)
            pg.click("#mo"); pg.wait_for_timeout(100)
            if pg.evaluate("()=>{var b=document.getElementById('up');return !!b&&!b.disabled}"):
                pg.click("#up"); pg.wait_for_timeout(200)
                ups = [m for m in pg.evaluate("window.__p") if m.get("a") == "upload"]
                check(bool(ups), "l'envoi marche (« Envoyer sans lancer »)")
        if lang == "en":
            pg.screenshot(path="/home/claude/prive/test/shots/v0690_fenetre_en.png", full_page=True)
        check(not errs, lang + " : fenêtre sans erreur JS %s" % errs[:2])
        pg.close()
srv.shutdown()
print("\nÉCHECS : %d" % fails)
