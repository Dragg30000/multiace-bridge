"""0.56.0 : liste des G-code de la U1 et réimpression vérifiée (historique.py), et icône de l'onglet nommée d'après son
contenu (icone.py). Simulation : fausse U1 (multiACE : état, historique, favoris, réimpression, vignettes ; Moonraker :
liste des fichiers). Aucune vraie U1.
Vérifie : les voies notées (ancien et nouveau format, chargeur latéral), la comparaison (en place, à remettre en place
avec l'endroit où est la bobine, voie vide, non vérifiable), la liste (un fichier par ligne, nombre d'impressions,
fichiers jamais imprimés, file de multiACE exclue, fichier disparu, favoris), la réimpression par la file du panneau
(route de multiACE, refus si bobines déplacées sans « quand même », fichier disparu, impression en cours, noms
refusés), les étoiles (clé mr:/ma: de multiACE), la carte du panneau (FR/EN/DE/ZH, 320 et 280 px, deux clics, étoile,
« Tout voir », repli), la fenêtre « Tout voir » (filtres, recherche, deux clics, messages), l'icône."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import sys, types, tempfile, importlib.util, json, http.server, threading, time, os, re, io, copy, urllib.parse
S = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object), slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object), base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S)))
sp = importlib.util.spec_from_file_location("mb", "/home/claude/prive/multiace_bridge_any.py"); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
FAILS = []


def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


PORT = 7133
HOST = "127.0.0.1:%d" % PORT
NOW = time.time()
F_POCKET = "PocketPal - Alan Becker PLA - U1-by-Dragg_PLA_33m18s_multiACE.gcode"
F_XMAS = "Christmas Village - U1-by-Dragg_PLA_7h23m_multiACE.gcode"
F_AM2 = "AM2(46)(3) - U1-by-Dragg (2)_PLA_5h42m_multiACE.gcode"
F_CYL = "Cylindre_PLA_0.2g_45s_multiACE.gcode"
F_FLEX = "Flexi_feeder_test.gcode"
F_OLD = "Old_print.gcode"
F_NEW = "Marc Marquez 93 - U1-by-Dragg_PLA_1h10m_multiACE.gcode"


def job(jid, f, ago, dur, status, asn=None, thumbs=True, ma_id=None):
    j = {"source": "moonraker", "job_id": jid, "id": ma_id or ("rec-" + jid if jid else None), "filename": f,
         "start_time": NOW - ago, "end_time": NOW - ago + dur, "duration": dur + 60, "print_duration": dur, "status": status,
         "meta": {"estimated_time": dur, "thumbnails": [{"width": 300, "height": 300, "relative_path": ".thumbs/x.png"}] if thumbs else []},
         "multiace": ({"assignment": asn, "filename": f} if asn is not None else None), "ambiguous": False}
    return j


JOBS = [
    job("000120", F_POCKET, 5 * 3600, 1998, "completed", {"0": [{"ace_index": 0, "slot": 1, "color": "C0392B"}]}),
    job("000119", F_XMAS, 30 * 3600, 26580, "completed",
        {"0": [{"ace_index": 0, "slot": 0, "color": "FFFFFF"}], "1": [{"ace_index": 0, "slot": 1, "color": "C0392B"}, {"ace_index": 0, "slot": 2, "color": "2E7D32"}],
         "2": [{"ace_index": 1, "slot": 0, "color": "1E88E5"}], "3": [{"ace_index": 1, "slot": 1, "color": "F1C40F"}]}),
    job("000118", F_AM2, 3 * 86400, 20520, "cancelled", {"0": {"ace_index": 1, "slot": 2}}),
    job("000117", F_AM2, 4 * 86400, 20520, "completed", {"0": {"ace_index": 1, "slot": 2}}),
    job("000116", F_CYL, 5 * 86400, 45, "completed", {"0": [{"ace_index": 0, "slot": 0, "color": "FFFFFF"}]}, thumbs=False),
    job("000115", F_FLEX, 6 * 86400, 600, "completed", {"2": [{"ace_index": None, "slot": None, "color": "000000"}]}),
    dict(job(None, F_OLD, 40 * 86400, 900, "completed", None, thumbs=False), source="multiace", ma_id="ma-77", id="ma-77",
         multiace={"filename": F_OLD, "id": "ma-77"}),
]
FILES = [{"path": p, "modified": NOW - a, "size": 1000} for p, a in (
    (F_POCKET, 5.2 * 3600), (F_XMAS, 31 * 3600), (F_AM2, 4.1 * 86400), (F_FLEX, 6.1 * 86400), (F_OLD, 41 * 86400),
    (F_NEW, 2 * 3600), ("multiace_queue/abc123_queued.gcode", 3600), (".hidden/x.gcode", 3600), ("notes.txt", 10))]
STATE = json.load(open("/home/claude/src/multiACE/tests/fixtures/mock_state.json"))
STATE["printer_state"] = "ready"
if len(STATE["aces"]) < 2:                      # la fixture de multiACE n'a qu'un ACE ; Tommy en a deux
    a2 = copy.deepcopy(STATE["aces"][0]); a2["idx"] = 1; a2["serial_path"] = "/dev/serial/by-path/mock-usb-0:1:1.1"
    STATE["aces"].append(a2)
COLS = {0: ["#FFFFFF", "#C0392B", "#1E88E5", None], 1: ["#2E7D32", "#F1C40F", "#8E44AD", "#000000"]}
for a in STATE["aces"]:
    for s in a.get("slots") or []:
        c = COLS.get(a["idx"], [])[s["idx"]] if s["idx"] < len(COLS.get(a["idx"], [])) else s.get("color")
        if a["idx"] in COLS and c is None:
            s.update(state="empty", source="empty", color="", material="")
        elif a["idx"] in COLS:
            s.update(state="ready", color=c, material="PLA", source="override")
ST = {"favs": [{"key": "mr:000118", "filename": F_AM2, "start_time": NOW - 3 * 86400, "ts": NOW}], "reprints": [], "favposts": [],
      "ps": "ready", "hist404": False}


def png():
    from PIL import Image
    b = io.BytesIO(); Image.new("RGB", (96, 96), (200, 60, 50)).save(b, "PNG"); return b.getvalue()


PNG = png()


class Hd(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _j(self, code, obj, ctype="application/json"):
        b = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b)))
        self.send_header("Access-Control-Allow-Origin", "*"); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query)
        if u.path == "/multiace/api/state":
            st = copy.deepcopy(STATE); st["printer_state"] = ST["ps"]; self._j(200, st)
        elif u.path == "/multiace/api/history":
            if ST["hist404"]:
                self._j(404, {"detail": "Not Found"}); return
            self._j(200, {"jobs": JOBS[:int(q.get("limit", ["50"])[0])]})
        elif u.path == "/multiace/api/history/favorites":
            self._j(200, {"favorites": ST["favs"]})
        elif u.path == "/multiace/api/thumbnail":
            p = q.get("path", [""])[0]
            if p in (F_POCKET, F_XMAS, F_NEW):
                self._j(200, PNG, "image/png")
            else:
                self._j(404, {"detail": "no thumbnail"})
        elif u.path == "/server/files/list":
            self._j(200, {"result": FILES})
        else:
            self._j(404, {"detail": "Not Found"})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); body = json.loads(self.rfile.read(n) or b"{}")
        if self.path == "/multiace/api/history/reprint":
            if ST["ps"] in ("printing", "paused"):
                self._j(409, {"detail": "moonraker: printer busy"}); return
            ST["reprints"].append(body["filename"]); self._j(200, {"ok": True, "filename": body["filename"]})
        elif self.path == "/multiace/api/history/favorites":
            ST["favposts"].append(body)
            ST["favs"] = [f for f in ST["favs"] if f["key"] != body["key"]]
            if body.get("on"):
                ST["favs"].insert(0, {"key": body["key"], "filename": body.get("filename"), "start_time": body.get("start_time"), "ts": time.time()})
            self._j(200, {"favorites": ST["favs"]})
        elif self.path.startswith("/printer/") or self.path.startswith("/multiace/api/macro"):
            raise SystemExit("aucune commande vers l'imprimante dans ce test")
        else:
            self._j(404, {"detail": "Not Found"})


srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Hd); threading.Thread(target=srv.serve_forever, daemon=True).start()
mb.effective_host = lambda: HOST

# ---------------------------------------------------------------- 1. voies notées et comparaison
lo_old = mb.hist_loadout({"assignment": {"0": {"ace_index": 1, "slot": 2}}})
check(lo_old == [{"head": 0, "ace": 1, "slot": 2, "color": None}], "ancien format : une voie, pas de couleur")
lo_new = mb.hist_loadout(JOBS[1]["multiace"])
check(len(lo_new) == 5 and lo_new[1] == {"head": 1, "ace": 0, "slot": 1, "color": "#C0392B"} and lo_new[2]["color"] == "#2E7D32",
      "nouveau format : plusieurs voies par tête, couleurs en #RRGGBB")
c_ok = mb.reprint_check(JOBS[0]["multiace"], STATE)
check(c_ok == {"state": "ok", "moves": [], "unk": 0}, "PocketPal : rouge toujours en ACE 1 voie 2 : en place")
c_x = mb.reprint_check(JOBS[1]["multiace"], STATE)
mv = {(m["ace"], m["slot"]): m for m in c_x["moves"]}
check(c_x["state"] == "todo" and set(mv) == {(0, 2), (1, 0)}, "Christmas Village : vert et bleu intervertis : 2 à remettre en place")
check(mv[(0, 2)]["color"] == "#2E7D32" and mv[(0, 2)]["now"] == "#1E88E5" and mv[(0, 2)]["from"] == [1, 0]
      and mv[(1, 0)]["from"] == [0, 2], "… avec la couleur actuelle de la voie et l'endroit où est la bobine")
check(mb.reprint_check(JOBS[2]["multiace"], STATE) == {"state": "unknown", "moves": [], "unk": 1}, "ancien enregistrement : voie occupée, couleur non comparable")
check(mb.reprint_check(JOBS[5]["multiace"], STATE)["state"] == "unknown", "chargeur latéral : non comparable")
check(mb.reprint_check(None, STATE)["state"] == "none" and mb.reprint_check({"assignment": {}}, STATE)["state"] == "none", "rien de noté : none")
empt = mb.reprint_check({"assignment": {"0": [{"ace_index": 0, "slot": 3, "color": "C0392B"}]}}, STATE)
check(empt["state"] == "todo" and empt["moves"][0]["empty"] and empt["moves"][0]["from"] == [0, 1], "voie vide : à remettre, et la bobine est trouvée ailleurs")
gone = mb.reprint_check({"assignment": {"0": [{"ace_index": 3, "slot": 0, "color": "123456"}]}}, STATE)
check(gone["moves"][0]["absent"] and gone["moves"][0]["from"] is None, "ACE absent, couleur introuvable")
near = mb.reprint_check({"assignment": {"0": [{"ace_index": 0, "slot": 1, "color": "C8402F"}]}}, STATE)
check(near["state"] == "ok", "teinte proche (écart RGB ≤ 60) : en place")
st_or = copy.deepcopy(STATE)                    # 0.57.1 : une voie ambre (écart 40 avec le jaune, sous les 60) avant la vraie voie jaune
for a_ in st_or["aces"]:
    for s_ in a_["slots"]:
        if (a_["idx"], s_["idx"]) == (0, 2):
            s_.update(color="#E8B030", state="ready", source="override")
yel = mb.reprint_check({"assignment": {"0": [{"ace_index": 1, "slot": 3, "color": "F1C40F"}]}}, st_or)
check(yel["state"] == "todo" and yel["moves"][0]["from"] == [1, 1], "bobine déplacée : trouvée dans la voie à la couleur la plus proche (jaune, pas l'ambre avant) %s" % yel["moves"][:1])

# ---------------------------------------------------------------- 2. la liste
mb.remember_strip(F_XMAS, {"seg": [[0.0, "#FFFFFF", 0], [0.3, "#C0392B", 1], [0.55, "#2E7D32", 1], [0.8, "#1E88E5", 2]], "sw": [[0.3, 1, "#C0392B"], [0.55, 1, "#2E7D32"]]})
c = mb.hist_poll(HOST, force=True, wait=True)
check(c.get("err") is None and len(c["jobs"]) == len(JOBS) and c["favs"] == {"mr:000118"}, "lecture : historique, favoris")
check(set(c["files"]) == {F_POCKET, F_XMAS, F_AM2, F_FLEX, F_OLD, F_NEW}, "fichiers : sans la file de multiACE, ni dossiers cachés, ni autres fichiers")
p = mb.hist_payload(HOST, STATE, None)
rows = p["rows"]; R = {r["file"]: r for r in rows}
check([r["file"] for r in rows] == [F_NEW, F_POCKET, F_XMAS, F_AM2, F_CYL, F_FLEX, F_OLD], "un fichier par ligne, le plus récent d'abord : %s" % [r["name"][:12] for r in rows])
check(R[F_AM2]["runs"] == 2 and R[F_AM2]["fav"] and R[F_AM2]["status"] == "cancelled" and R[F_AM2]["fkey"] == "mr:000118", "AM2 : 2 impressions, favori, dernière annulée")
check(R[F_NEW]["runs"] == 0 and R[F_NEW]["exists"] and R[F_NEW]["fkey"] is None and R[F_NEW]["check"]["state"] == "none", "Marc Marquez : jamais imprimé, sans étoile")
check(R[F_CYL]["exists"] is False, "Cylindre : plus sur la U1")
check(R[F_XMAS]["strip"] and R[F_XMAS]["cols"] == ["#FFFFFF", "#C0392B", "#2E7D32", "#1E88E5", "#F1C40F"] and R[F_POCKET]["strip"] is None,
      "bande de Bridge si elle est gardée, sinon les couleurs notées")
check(R[F_OLD]["fkey"] == "ma:ma-77" and R[F_OLD]["check"]["state"] == "none", "enregistrement multiACE seul : clé ma:, rien de noté")
check(p["busy"] is False and len(mb.hist_payload(HOST, STATE, 4)["rows"]) == 4, "panneau : 4 lignes")
check(mb.hist_payload(HOST, dict(STATE, printer_state="printing"), 4)["busy"] is True, "pendant une impression : busy")

# ---------------------------------------------------------------- 3. réimprimer par la file du panneau
class Win:
    posts = []
    def post(self, d): self.posts.append(json.loads(json.dumps(d)))


pc = mb.AcePanelController(); win = Win(); pc._post = win.post


def last():
    return [x for x in win.posts if x.get("command") == "done"][-1]


def settle():
    time.sleep(0.2); end = time.time() + 8
    while (pc._qrun or pc._action) and time.time() < end:
        time.sleep(0.05)
    time.sleep(0.2)


pc.on_message({"command": "reprint", "file": F_POCKET, "force": False}); settle()
check(ST["reprints"] == [F_POCKET] and last()["ok"] and last()["text"] == "Impression relancée : " + mb.hist_name(F_POCKET),
      "en place : relancé par la route de multiACE : %r" % last()["text"])
pc.on_message({"command": "reprint", "file": F_XMAS, "force": False}); settle()
check(ST["reprints"] == [F_POCKET] and not last()["ok"] and "2 bobine(s) ne sont plus dans les mêmes voies" in last()["text"],
      "bobines déplacées : rien de lancé : %r" % last()["text"][:110])
pc.on_message({"command": "queue_clear"}); settle()
pc.on_message({"command": "reprint", "file": F_XMAS, "force": True}); settle()
check(ST["reprints"] == [F_POCKET, F_XMAS] and last()["ok"], "« Réimprimer quand même » : lancé")
pc.on_message({"command": "reprint", "file": F_CYL, "force": True}); settle()
check(len(ST["reprints"]) == 2 and not last()["ok"] and "n'est plus sur la U1" in last()["text"], "fichier disparu : refusé")
pc.on_message({"command": "queue_clear"}); settle()
ST["ps"] = "printing"
pc.on_message({"command": "reprint", "file": F_POCKET, "force": True}); settle()
check(len(ST["reprints"]) == 2 and not last()["ok"] and "en impression" in last()["text"], "U1 en impression : refusé avant multiACE")
pc.on_message({"command": "queue_clear"}); settle(); ST["ps"] = "ready"
k = len(win.posts)
for bad in ("../x.gcode", "/etc/x.gcode", "", None, 12, "a/../b.gcode", "a\\..\\b.gcode"):
    pc.on_message({"command": "reprint", "file": bad})
settle()
check(not pc._queue and len(ST["reprints"]) == 2 and len([x for x in win.posts[k:] if x.get("command") == "done"]) == 0, "noms refusés : rien en file")
check(mb.action_label("MB_REPRINT", {"FILE": F_POCKET}) == "Réimpression de " + mb.hist_name(F_POCKET), "nom dans la file")

# ---------------------------------------------------------------- 4. étoiles
pc.on_message({"command": "hist_fav", "file": F_POCKET, "on": True}); time.sleep(1.2)
check(ST["favposts"][-1] == {"key": "mr:000120", "on": True, "filename": F_POCKET, "start_time": JOBS[0]["start_time"]}, "étoile : clé mr: de la dernière impression")
check("mr:000120" in mb._HIST[HOST]["favs"], "relu aussitôt")
n0 = len(ST["favposts"])
ST["favs"].append({"key": "mr:000117", "filename": F_AM2, "ts": NOW}); mb.hist_poll(HOST, force=True, wait=True)
pc.on_message({"command": "hist_fav", "file": F_AM2, "on": False}); time.sleep(1.2)
check(sorted(x["key"] for x in ST["favposts"][n0:]) == ["mr:000117", "mr:000118"] and not any(x["on"] for x in ST["favposts"][n0:]),
      "retirer : toutes les impressions étoilées du fichier")
pc.on_message({"command": "hist_fav", "file": F_NEW, "on": True}); time.sleep(1.0)
check(len(ST["favposts"]) == n0 + 2, "jamais imprimé : pas d'étoile possible (multiACE n'a pas de clé)")
ST["hist404"] = True
mb.hist_poll(HOST, force=True, wait=True)
check(mb._HIST[HOST]["err"] == "old" and mb._HIST[HOST]["jobs"], "multiACE sans historique (404) : « old », dernière lecture gardée")
ST["hist404"] = False; mb.hist_poll(HOST, force=True, wait=True)

# ---------------------------------------------------------------- 5. icône de l'onglet
open(os.path.join(S, "multiace_icon.svg"), "w").write("<svg/>"); open(os.path.join(S, "multiace_icon_0000000000.svg"), "w").write("<svg/>")
ip = mb.MultiAcePage.get_icon(None)
check(re.fullmatch(r"multiace_icon_[0-9a-f]{10}\.svg", os.path.basename(ip)) is not None and open(ip).read() == mb.ICON_SVG,
      "icône : nom tiré du contenu (%s)" % os.path.basename(ip))
check(sorted(x for x in os.listdir(S) if x.startswith("multiace_icon")) == [os.path.basename(ip)], "anciennes icônes retirées")
check(mb.MultiAcePage.get_icon(None) == ip, "même nom tant que l'icône ne change pas")

# ---------------------------------------------------------------- 6. le panneau et la fenêtre
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True); os.makedirs("/home/claude/prive/test/shots", exist_ok=True)
P4 = mb.hist_payload(HOST, STATE, 4)
PALL = mb.hist_payload(HOST, STATE, None)
WORDS = {"fr": ("Dernières impressions", "Tout voir", "Réimprimer", "Réimprimer quand même", "Imprimer", "jamais imprimé", "2 bobines à remettre en place", "✓ Bobines en place"),
         "en": ("Recent prints", "See all", "Reprint", "Reprint anyway", "Print", "never printed", "2 spools to put back", "✓ Spools in place"),
         "de": ("Letzte Drucke", "Alle anzeigen", "Erneut drucken", "Trotzdem drucken", "Drucken", "nie gedruckt", "2 Spulen zurücksetzen", "✓ Spulen am Platz"),
         "zh": ("最近的打印", "查看全部", "重新打印", "仍然重新打印", "打印", "从未打印", "2 个料盘需放回原位", "✓ 料盘已就位")}
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en", "de", "zh"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/hist_%s.html" % lang, "w").write(mb.i18n_page(h))
        for width in (320, 280):
            pg = br.new_page(viewport={"width": width, "height": 1600}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto("file:///home/claude/testdata/hist_%s.html" % lang); pg.wait_for_timeout(150)
            send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
            send({"command": "prefs", "host": HOST, "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
            send({"command": "state", "state": STATE, "host": HOST, "hist": P4}); pg.wait_for_timeout(200)
            if pg.query_selector('[data-tile="hist"]:not(.on)'):   # 0.69.0 : l'historique est dans sa tuile
                pg.click('[data-tile="hist"]')
            pg.wait_for_timeout(300)
            W_ = WORDS[lang]
            info = pg.evaluate("""()=>{var c=document.querySelector('#hist .hist');if(!c)return null;var rows=[].map.call(c.querySelectorAll('.hr'),function(r){
                var b=r.querySelector('button[data-act="reprint"]');return {name:r.querySelector('.hn').textContent,btn:b?b.textContent:null,force:b?b.dataset.force:null,
                meta:r.querySelector('.hmeta').textContent,ck:r.querySelector('.hck').textContent,star:!!r.querySelector('[data-hfav]'),band:!!r.querySelector('.hbd'),dots:r.querySelectorAll('.hcs .fd').length,
                img:!!(r.querySelector('.hth img')&&r.querySelector('.hth img').naturalWidth),over:r.scrollWidth>r.clientWidth+1}});
                return {h2:c.querySelector('h2').textContent,all:c.querySelector('#hAll').textContent,rows:rows,after:(document.getElementById('hist').previousElementSibling||{id:'tuile'}).id}}""")
            check(info and info["h2"] == W_[0] and info["all"] == W_[1] and len(info["rows"]) == 4, "%s %d px : carte « %s », 4 lignes" % (lang, width, info and info["h2"]))
            r0, r1, r2, r3 = info["rows"]
            check(r0["btn"] == W_[4] and W_[5] in r0["meta"] and not r0["star"], "%s %d px : jamais imprimé : « %s », sans étoile" % (lang, width, r0["btn"]))
            check(r1["btn"] == W_[2] and r1["force"] == "0" and W_[7] in r1["ck"] and r1["star"] and r1["img"], "%s %d px : en place : « %s », vignette" % (lang, width, r1["btn"]))
            check(r2["btn"] == W_[3] and r2["force"] == "1" and W_[6] in r2["ck"] and r2["band"], "%s %d px : bobines déplacées : « %s », bande" % (lang, width, r2["btn"]))
            check(r3["star"] and (lang != "fr" or "2 fois" in r3["meta"]), "%s %d px : favori, 2 impressions : %s" % (lang, width, r3["meta"]))
            check(not any(r["over"] for r in info["rows"]), "%s %d px : rien ne déborde" % (lang, width))
            if lang == "fr" and width == 320:
                txt = pg.inner_text("#hist")
                import datetime     # la date du fichier envoyé il y a 2 h : aujourd'hui, ou hier juste après minuit
                dw = lambda ago: "aujourd’hui" if datetime.date.fromtimestamp(NOW - ago) == datetime.date.fromtimestamp(NOW) else "hier"
                check(dw(2 * 3600) + " " in txt and dw(5 * 3600) + " " in txt and "min" in txt, "dates et durées : %r" % txt[:160])
                pg.evaluate("window.__p.length=0")
                b = pg.locator('#hist button[data-act="reprint"][data-file="%s"]' % F_POCKET)
                b.click(); pg.wait_for_timeout(60)
                check(pg.evaluate("window.__p.filter(m=>m.command==='reprint').length") == 0 and b.inner_text() == "Confirmer ?", "un premier clic arme")
                b.click(); pg.wait_for_timeout(60)
                check(pg.evaluate("window.__p.filter(m=>m.command==='reprint')") == [{"command": "reprint", "file": F_POCKET, "force": False}], "deuxième clic : réimprimer PocketPal")
                xb = pg.locator('#hist button[data-force="1"]').first; xb.click(); pg.wait_for_timeout(40); xb.click(); pg.wait_for_timeout(60)
                check(pg.evaluate("window.__p.filter(m=>m.command==='reprint')")[-1] == {"command": "reprint", "file": F_XMAS, "force": True}, "« quand même » : force")
                fav_now = {r["file"]: r["fav"] for r in P4["rows"]}[F_POCKET]
                pg.locator('#hist [data-hfav="%s"]' % F_POCKET).click(); pg.wait_for_timeout(60)
                check(pg.evaluate("window.__p.filter(m=>m.command==='hist_fav')") == [{"command": "hist_fav", "file": F_POCKET, "on": not fav_now}], "étoile : hist_fav (inverse l'état)")
                pg.click("#hAll"); pg.wait_for_timeout(60)
                check(pg.evaluate("window.__p.filter(m=>m.command==='hist_open').length") == 1 and pg.evaluate("!!document.querySelector('#hist .hist.folded')") is False, "« Tout voir » : hist_open, sans replier")
                pg.evaluate("window.__p.length=0")
                pg.click("#hist .ah h2"); pg.wait_for_timeout(80)
                check(pg.evaluate("!!document.querySelector('#hist .hist.folded')") and pg.evaluate("window.__p.filter(m=>m.command==='prefs_set')")[-1] == {"command": "prefs_set", "fold": {"k": "hist", "on": True}},
                      "repli de la carte, retenu")
                pg.click("#hist .ah h2"); pg.wait_for_timeout(80)
                pg.evaluate("document.querySelector('#hist details.hmv').open=true"); pg.wait_for_timeout(50)
                send({"command": "state", "state": STATE, "host": HOST, "hist": dict(P4, rows=P4["rows"])}); pg.wait_for_timeout(120)
                check(pg.evaluate("document.querySelector('#hist details.hmv').open") is True, "détail ouvert gardé au rafraîchissement")
                send({"command": "state", "state": STATE, "host": HOST, "hist": mb.hist_payload(HOST, dict(STATE, printer_state="printing"), 4)}); pg.wait_for_timeout(120)
                check(pg.evaluate("[].every.call(document.querySelectorAll('#hist button[data-act=reprint]'),b=>b.disabled)"), "pendant une impression : boutons désactivés")
                send({"command": "state", "state": STATE, "host": HOST, "hist": P4}); pg.wait_for_timeout(120)
            if width == 320:
                pg.evaluate("document.querySelector('#hist details.hmv').open=true"); pg.wait_for_timeout(80)
                box = pg.evaluate("()=>{var r=document.getElementById('hist').getBoundingClientRect();return [r.top+scrollY,r.height]}")
                pg.screenshot(path="/home/claude/prive/test/shots/v0560_hist_panel_%s.png" % lang, clip={"x": 0, "y": max(0, box[0] - 6), "width": width, "height": box[1] + 12}, full_page=True)
            check(not errs, "%s %d px : aucune erreur JS %s" % (lang, width, errs[:1]))
            pg.close()
        # la fenêtre « Tout voir »
        hw = mb.i18n_page(mb.HIST_PAGE.replace("__VERSION__", mb.VERSION)).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/histwin_%s.html" % lang, "w").write(hw)
        pg = br.new_page(viewport={"width": 780, "height": 860}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///home/claude/testdata/histwin_%s.html" % lang); pg.wait_for_timeout(150)
        check(pg.evaluate("window.__p") == [{"command": "ready"}], "%s fenêtre : « ready » au chargement" % lang)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        send(dict(PALL, command="hist", host=HOST, base=1, printer="")); pg.wait_for_timeout(500)
        n_all = pg.evaluate("document.querySelectorAll('#list .hr').length")
        cnt = pg.evaluate("[].map.call(document.querySelectorAll('.bar [data-f] .c'),s=>s.textContent)")
        nfav = str(sum(1 for r in PALL["rows"] if r["fav"]))
        check(n_all == 7 and cnt == ["7", nfav, "6", "1"], "%s fenêtre : 7 fichiers ; compteurs %s" % (lang, cnt))
        check(pg.evaluate("[].every.call(document.querySelectorAll('#list details.hmv'),d=>d.open)"), "%s fenêtre : détail des bobines ouvert" % lang)
        if lang == "fr":
            pg.click('.bar [data-f="fav"]'); pg.wait_for_timeout(60)
            check(pg.evaluate("[].map.call(document.querySelectorAll('#list .hn'),x=>x.textContent)") == [r["name"] for r in PALL["rows"] if r["fav"]], "filtre Favoris")
            pg.click('.bar [data-f="new"]'); pg.wait_for_timeout(60)
            check(pg.evaluate("[].map.call(document.querySelectorAll('#list .hn'),x=>x.textContent)") == [mb.hist_name(F_NEW)], "filtre Jamais imprimés")
            pg.click('.bar [data-f="all"]'); pg.fill("#q", "christ"); pg.wait_for_timeout(80)
            check(pg.evaluate("[].map.call(document.querySelectorAll('#list .hn'),x=>x.textContent)") == [mb.hist_name(F_XMAS)], "recherche")
            pg.fill("#q", "zzz"); pg.wait_for_timeout(60)
            check("Aucun fichier ne correspond." in pg.inner_text("#list"), "recherche sans résultat")
            pg.fill("#q", ""); pg.wait_for_timeout(60)
            pg.evaluate("window.__p.length=0")
            b = pg.locator('#list button[data-act="reprint"][data-force="1"]')
            b.click(); pg.wait_for_timeout(50)
            check(b.inner_text() == "Confirmer ?" and pg.evaluate("window.__p.length") == 0, "fenêtre : premier clic arme")
            send(dict(PALL, command="hist", host=HOST, base=1, printer="")); pg.wait_for_timeout(80)
            check(pg.locator('#list button.arm').count() == 1, "fenêtre : reste armé si la liste se rafraîchit")
            pg.locator('#list button.arm').click(); pg.wait_for_timeout(60)
            check(pg.evaluate("window.__p") == [{"command": "reprint", "file": F_XMAS, "force": True}] and "file d’attente" in pg.inner_text("#msg"), "fenêtre : réimprimer, message")
            send({"command": "done", "ok": False, "text": "Echec de Réimpression de x : test"}); pg.wait_for_timeout(50)
            check(pg.evaluate("document.getElementById('msg').className") == "show err", "fenêtre : résultat affiché")
            pg.locator('#list [data-hfav]').first.click(); pg.wait_for_timeout(50)
            check(pg.evaluate("window.__p.filter(m=>m.command==='hist_fav').length") == 1, "fenêtre : étoile")
            pg.click("#rf"); pg.wait_for_timeout(50)
            check(pg.evaluate("window.__p.filter(m=>m.command==='hist_refresh').length") == 1, "fenêtre : relire")
            send(dict(PALL, command="hist", host=HOST, base=1, printer="")); pg.wait_for_timeout(120)
        else:
            t = pg.inner_text("body")
            check(WORDS[lang][3] in t and not re.search(r"Réimprimer|Bobines|jamais imprimé|Tous\b", t), "%s fenêtre : traduite" % lang)
        pg.screenshot(path="/home/claude/prive/test/shots/v0560_hist_fenetre_%s.png" % lang)
        check(not errs, "%s fenêtre : aucune erreur JS %s" % (lang, errs[:1]))
        pg.close()
    br.close()
mb._LANG["v"] = "fr"
print("HISTORIQUE", "FAIL" if FAILS else "OK", len(FAILS))
sys.exit(1 if FAILS else 0)
