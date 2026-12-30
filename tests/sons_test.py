"""0.70.1 (sons_rigolos.py) : sons rigolos par défaut, choix par ligne dans Options › Alertes.
1. Synthé : les 4 WAV du plugin sont exactement ceux que Dragg a écoutés (sons_0.70.1), format, durée, fondu.
2. Fichiers : écrits dans « sons » la première fois, réutilisés, réécrits s'ils sont abîmés, rien si le dossier est
   impossible, pas de .tmp oublié.
3. Choix : défauts (fanfare / trombone), réglage nettoyé, liste, fichier choisi (et fichier de la 0.70.0 gardé),
   fichier disparu, retour par défaut, « Aucun son », « Son de Windows ».
4. Lecteur : ce qui est joué pour chaque choix, case « Sons », « Aucun son » même avec « ▶ Écouter », fil des sons
   (son de Bridge -> son WAV, winsound avec un faux).
5. Alertes : erreur -> trombone, fin -> fanfare, « Aucun son » : fenêtre sans son.
6. Fenêtre Options (messages) : sound_src, sound_play avec « Aucun son », sound_set, sound_reset, données de la page.
7. Page dans Chrome (7 langues) : deux listes de 7 choix, choix envoyé, « Mon fichier… » ouvre le sélecteur,
   réponse de Python, note, rien ne dépasse, pas de français oublié ; écran Bienvenue 0.70.1."""
import ctypes, hashlib, http.server, importlib.util, io, json, os, sys, tempfile, threading, time, types, wave
S0 = tempfile.mkdtemp()
NOTES, WINS = [], []
# md5 des WAV envoyés à Dragg le 14/12 et écoutés (copie : prive\sons_0.70.1 sur le PC)
REF_MD5 = {"fanfare": "bdff8954d2a3f46d30c5d4754aebdd9a", "tada": "2f7308b41d0dc7a8a1c460621fe8a587",
           "trombone": "872957c9d09850a485ae37fa09b7d425", "boing": "4ecff6adf70541b0407c3c54c2ae9032"}


class FakeWin:
    def __init__(self, **k):
        self.k, self.posts, self.open = k, [], True
        WINS.append(self)

    def post(self, d):
        self.posts.append(json.loads(json.dumps(d)))

    def is_open(self):
        return self.open

    def show(self):
        pass

    def close(self):
        if self.open:
            self.open = False
            cb = self.k.get("on_close")
            if cb:
                cb()

    def hide(self):
        pass


ui = types.SimpleNamespace(NotificationLevel=types.SimpleNamespace(RegularNotificationLevel="R", WarningNotificationLevel="W"),
                           push_notification=lambda lv, text, *a: NOTES.append((lv, text)),
                           create_window=lambda **k: FakeWin(**k), create_dock_panel=lambda **k: FakeWin(**k))


class Cap:
    def __init__(self):
        self.posted = []

    def post_message(self, m):
        self.posted.append(json.loads(json.dumps(m)))


sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=Cap),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0), ui=ui))
MB = os.environ.get("MB_FILE", "/home/claude/prive/multiace_bridge_any.py")
sp = importlib.util.spec_from_file_location("mb", MB); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
mb.win_notify = lambda title, text: False
fails = 0


def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1


# ---------------------------------------------------------------- 1. synthé
DUR = {"fanfare": 1.05, "tada": 1.15, "trombone": 2.68, "boing": 1.35}
WAVS = {}
for n in mb.FUN_SOUNDS:
    t0 = time.time()
    raw = mb.fun_sound_wav(n)
    dt = time.time() - t0
    WAVS[n] = raw
    check(hashlib.md5(raw).hexdigest() == REF_MD5[n], "%s : le WAV du plugin est exactement celui écouté par Dragg (%d octets)" % (n, len(raw)))
    w = wave.open(io.BytesIO(raw))
    fr = w.readframes(w.getnframes())
    smp = [int.from_bytes(fr[i:i + 2], "little", signed=True) for i in range(0, len(fr), 2)]
    check(w.getnchannels() == 1 and w.getsampwidth() == 2 and w.getframerate() == 22050 and abs(w.getnframes() / 22050 - DUR[n]) < 0.02,
          "%s : mono, 16 bits, 22 050 Hz, %.2f s" % (n, w.getnframes() / 22050))
    pk = max(abs(x) for x in smp)
    check(22000 <= pk <= 23000 and abs(smp[0]) < 200 and abs(smp[-1]) < 200, "%s : volume réglé (crête %d), début et fin en fondu" % (n, pk))
    check(dt < 3, "%s : fabriqué en %.2f s" % (n, dt))
check(mb.SOUND_DEF == {"done": "fanfare", "err": "trombone"} and mb.SOUND_SRCS == ("fanfare", "tada", "trombone", "boing", "windows", "file", "none"),
      "défauts : fanfare pour la fin, trombone pour les erreurs ; 7 choix")
code = open(MB, encoding="utf-8").read()
check("RIFF" not in code.split("def fun_sound_wav", 1)[1].split("def fun_sound_file", 1)[0] and ".wav\"" not in code.split("FUN_SOUNDS = ", 1)[1][:200],
      "aucun son tout fait dans le plugin : les notes sont calculées")

# ---------------------------------------------------------------- 2. fichiers
p = mb.fun_sound_file("fanfare")
check(p == os.path.join(mb.sound_dir(), "bridge_fanfare_1.wav") and open(p, "rb").read() == WAVS["fanfare"], "fanfare écrite dans « sons » (bridge_fanfare_1.wav)")
os.utime(p, (1000, 1000))
check(mb.fun_sound_file("fanfare") == p and os.path.getmtime(p) == 1000, "deuxième fois : le fichier est réutilisé, pas réécrit")
open(p, "wb").write(b"RIFF")
check(mb.fun_sound_file("fanfare") == p and open(p, "rb").read() == WAVS["fanfare"], "fichier abîmé : réécrit")
check(mb.fun_sound_file("klaxon") == "" and mb.fun_sound_file("../x") == "", "nom inconnu : rien")
blk = os.path.join(S0, "bloque"); open(blk, "w").write("x")
sd = mb.sound_dir
mb.sound_dir = lambda: os.path.join(blk, "sons")
check(mb.fun_sound_file("boing") == "", "dossier impossible : rien (le son de Windows prendra le relais)")
mb.sound_dir = sd
check(not [f for f in os.listdir(mb.sound_dir()) if f.endswith(".tmp")], "pas de fichier .tmp oublié")

# ---------------------------------------------------------------- 3. choix
st = mb.load_settings()
check(st["sound_done_src"] == "" and st["sound_err_src"] == "" and mb.sound_src("done") == "fanfare" and mb.sound_src("err") == "trombone",
      "réglages neufs : fanfare pour la fin, trombone pour les erreurs")
raw = dict(json.load(open(mb._settings_path()))) if os.path.exists(mb._settings_path()) else {}
raw.update(sound_done_src="rm -rf", sound_err_src=["x"])
mb.write_json_atomic(mb._settings_path(), raw)
st = mb.load_settings()
check(st["sound_done_src"] == "" and st["sound_err_src"] == "" and mb.sound_src("done") == "fanfare", "réglage abîmé : nettoyé, son par défaut")
check(mb.sound_set_src("err", "boing") == "boing" and mb.load_settings()["sound_err_src"] == "boing" and mb.sound_src("err") == "boing", "liste : boing gardé")
check(mb.sound_set_src("err", "klaxon") == "boing" and mb.sound_set_src("zz", "tada") == "" and mb.sound_src("err") == "boing", "choix inconnu ou ligne inconnue : rien ne change")
check(mb.sound_set_src("done", "file") == "fanfare" and mb.sound_src("done") == "fanfare", "« Mon fichier » sans fichier : refusé, la fanfare reste")
MP3 = b"ID3\x04\x00\x00\x00\x00\x00\x00" + b"\x00" * 20
ok, name = mb.sound_save("err", "alarme.mp3", MP3.hex())
check(ok and mb.sound_src("err") == "file" and mb.load_settings()["sound_err_src"] == "file", "fichier choisi : « Mon fichier » sélectionné")
check(mb.sound_set_src("err", "windows") == "windows" and mb.sound_file("err").endswith("erreur.mp3"), "Son de Windows : le fichier reste gardé")
check(mb.sound_set_src("err", "file") == "file", "retour à « Mon fichier » sans le rechoisir")
s = mb.load_settings(); s["sound_err_src"] = ""; mb.save_settings(s)
check(mb.sound_src("err") == "file", "fichier choisi en 0.70.0 (pas de choix dans la liste) : il reste le son d'erreur")
os.remove(mb.sound_file("err"))
check(mb.sound_src("err") == "trombone", "fichier disparu : trombone")
mb.sound_save("err", "alarme.mp3", MP3.hex())
mb.sound_reset("err")
check(mb.sound_src("err") == "trombone" and mb.load_settings()["sound_err"] == "", "remise à zéro : son par défaut")
check(mb.sound_set_src("done", "none") == "none" and mb.sound_src("done") == "none", "« Aucun son » pour la fin")

# ---------------------------------------------------------------- 4. lecteur
SP = mb.SoundPlayer()
n0 = len(SP.log)
check(SP.play("done") is False and len(SP.log) == n0, "« Aucun son » : rien de demandé")
check(SP.play("done", force=True) is False and len(SP.log) == n0, "« Aucun son » : rien non plus avec « ▶ Écouter »")
mb.sound_set_src("done", "tada")
SP.play("done"); SP.play("err")
check(SP.log[-2:] == [("done", "tada"), ("err", "trombone")], "sons de Bridge demandés : %s" % SP.log[-2:])
mb.sound_set_src("err", "windows"); SP.play("err")
check(SP.log[-1] == ("err", ""), "Son de Windows : chemin vide (SystemHand)")
mb.sound_save("err", "alarme.mp3", MP3.hex()); SP.play("err")
check(SP.log[-1] == ("err", mb.sound_file("err")), "Mon fichier : le MP3")
s = mb.load_settings(); s["sound_on"] = False; mb.save_settings(s)
n0 = len(SP.log); SP.play("done")
check(len(SP.log) == n0, "case « Sons » décochée : aucun son")
SP.play("done", force=True)
check(SP.log[-1] == ("done", "tada"), "« ▶ Écouter » joue même décochée")
s = mb.load_settings(); s["sound_on"] = True; mb.save_settings(s)
c = mb.sound_ready(("play", "err", "", "trombone"))
check(c == ("play", "err", os.path.join(mb.sound_dir(), "bridge_trombone_1.wav")) and os.path.isfile(c[2]), "fil des sons : trombone -> son WAV écrit")
check(mb.sound_ready(("play", "err", "C:/x.mp3", "")) == ("play", "err", "C:/x.mp3") and mb.sound_ready(("stop",)) == ("stop",), "fil des sons : fichier et arrêt inchangés")
CALLS = []
ws = types.SimpleNamespace(PlaySound=lambda *a: CALLS.append(a), SND_FILENAME=0x20000, SND_ASYNC=1, SND_NODEFAULT=2, SND_ALIAS=0x10000)


class Mci:
    def __call__(self, *a):
        CALLS.append(("mci", a[0]))
        return 0


dll = types.SimpleNamespace(mciSendStringW=Mci())
ct = types.SimpleNamespace(WinDLL=lambda n: dll, c_wchar_p=ctypes.c_wchar_p, c_uint32=ctypes.c_uint32, c_void_p=ctypes.c_void_p)
r = mb.win_sound(mb.sound_ready(("play", "done", "", "fanfare")), ws=ws, ctypes_mod=ct)
check(r == "wav" and CALLS[-1] == (os.path.join(mb.sound_dir(), "bridge_fanfare_1.wav"), 0x20000 | 1 | 2), "winsound : la fanfare jouée comme un WAV")
real = mb.fun_sound_file
mb.fun_sound_file = lambda n: ""
r = mb.win_sound(mb.sound_ready(("play", "err", "", "boing")), ws=ws, ctypes_mod=ct)
check(r == "system" and CALLS[-1] == ("SystemHand", 0x10000 | 1), "son de Bridge impossible à écrire : son de Windows")
mb.fun_sound_file = real
GOT = []
ws_real = mb.win_sound
mb.win_sound = lambda cmd, *a, **k: GOT.append(cmd)
SP2 = mb.SoundPlayer()
SP2._send(("play", "err", "", "boing"))
for _ in range(50):
    if GOT:
        break
    time.sleep(0.05)
mb.win_sound = ws_real
check(GOT == [("play", "err", os.path.join(mb.sound_dir(), "bridge_boing_1.wav"))], "SoundPlayer : le fil écrit le son de Bridge avant de le jouer %s" % GOT)

# ---------------------------------------------------------------- 5. alertes
mb.sound_reset("done"); mb.sound_reset("err")
mb._SOUND.log.clear()
mb._ALERTS.test("err")
check(mb._SOUND.log[-1] == ("err", "trombone"), "alerte d'erreur : trombone triste")
mb._ALERTS.test("done")
check(mb._SOUND.log[-1] == ("done", "fanfare"), "fin d'impression : fanfare 8-bit")
mb.sound_set_src("err", "none")
n0, w0 = len(mb._SOUND.log), len([w for w in WINS if w.open])
mb._ALERTS.test("err")
check(len(mb._SOUND.log) == n0 and mb._ALERTS.is_open(), "« Aucun son » pour les erreurs : la fenêtre s'ouvre, sans son")
mb._ALERTS.close()

# ---------------------------------------------------------------- 6. fenêtre Options (messages)
SW = mb._SETUP
SW.window = FakeWin()
SW.on_message({"a": "sound_src", "kind": "err", "src": "boing"})
check(SW.window.posts[-1] == {"type": "sound", "ok": True, "kind": "err", "name": "", "src": "boing"} and mb.sound_src("err") == "boing", "sound_src : boing gardé, réponse à la page")
SW.on_message({"a": "sound_src", "kind": "done", "src": "file"})
check(SW.window.posts[-1]["src"] == "fanfare", "sound_src « file » sans fichier : la page revient à la fanfare")
SW.on_message({"a": "sound_src", "kind": "done", "src": "none"})
SW.on_message({"a": "sound_play", "kind": "done"})
check(SW.window.posts[-1] == {"type": "ntest", "ok": False, "text": "Aucun son pour cette ligne."}, "▶ Écouter sur « Aucun son » : message clair")
SW.on_message({"a": "sound_play", "kind": "err"})
check(SW.window.posts[-1]["type"] == "ntest" and SW.window.posts[-1]["text"] == "Les sons ne marchent que sous Windows." and mb._SOUND.log[-1] == ("err", "boing"),
      "▶ Écouter : boing demandé (hors Windows : message)")
SW.on_message({"a": "sound_set", "kind": "done", "name": "bip.mp3", "data": MP3.hex()})
check(SW.window.posts[-1] == {"type": "sound", "ok": True, "kind": "done", "name": "bip.mp3", "text": "", "src": "file"}, "sound_set : « Mon fichier : bip.mp3 »")
SW.on_message({"a": "sound_set", "kind": "done", "name": "x.txt", "data": "00"})
check(SW.window.posts[-1]["ok"] is False and "src" not in SW.window.posts[-1] and mb.sound_src("done") == "file", "sound_set refusé : le choix reste")
SW.on_message({"a": "sound_reset", "kind": "done"})
check(SW.window.posts[-1] == {"type": "sound", "ok": True, "kind": "done", "name": "", "src": "fanfare"}, "sound_reset : retour à la fanfare")
d = SW.data()
check(d["snd_src"] == {"done": "fanfare", "err": "boing"} and d["sounds"] == {"done": "", "err": ""}, "données de la page : choix des deux lignes %s" % d["snd_src"])

# ---------------------------------------------------------------- 7. page dans Chrome
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True)
os.makedirs("/home/claude/prive/test/shots", exist_ok=True)


def page(html, nm, data=None):
    h = html.replace("<head>", "<head>" + FAKE, 1)
    if data is not None:
        h = h.replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
    path = "/home/claude/testdata/%s.html" % nm
    open(path, "w").write(mb.i18n_page(h))
    return "file://" + path


ns = {}
exec(open("/home/claude/prive/sons_rigolos.py").read(), ns)
NEWK = ns["T"]
LBL = {"fr": ["Fanfare 8-bit", "Ta-da !", "Trombone triste", "Boing boing", "Son de Windows", "Mon fichier : alarme.mp3", "Aucun son"],
       "en": ["8-bit fanfare", "Ta-da!", "Sad trombone", "Boing boing", "Windows sound", "My file: alarme.mp3", "No sound"]}
LANGS = ("fr", "en", "de", "zh", "es", "it", "ja")
WAVF = os.path.join(S0, "bip court.wav"); open(WAVF, "wb").write(WAVS["boing"])
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in LANGS:
        mb._LANG["v"] = lang
        fr = lang == "fr"
        same = {k for k in NEWK if ns["NEXT_" + lang.upper()].get(k) == k} if not fr else set()
        left = lambda txt: [] if fr else [k for k in NEWK if k not in same and k.replace("%s", "") in txt]
        dd = {"lang": lang, "langs": ["auto", "fr", "en"], "u1s": [{"host": "192.168.1.20", "name": "Atelier"}],
              "opts": {k: True for k in mb.SETUP_OPTS}, "camera": "off", "screen": "off", "seen": True,
              "fresh": [], "mode": "options", "sounds": {"done": "", "err": "alarme.mp3"},
              "snd_src": {"done": "fanfare", "err": "file"}, "watch_skip": []}
        pg = br.new_page(viewport={"width": 640, "height": 820}); err = []; pg.on("pageerror", lambda e: err.append(str(e)))
        pg.goto(page(mb.DEPART_PAGE.replace("__VERSION__", mb.VERSION), "sons_%s" % lang, dd)); pg.wait_for_timeout(250)
        sel = pg.evaluate("[].map.call(document.querySelectorAll('#snd select'),s=>[s.dataset.ss,s.value,[].map.call(s.options,o=>o.value),[].map.call(s.options,o=>o.textContent)])")
        check(len(sel) == 2 and sel[0][:3] == ["done", "fanfare", list(mb.SOUND_SRCS)] and sel[1][:3] == ["err", "file", list(mb.SOUND_SRCS)],
              lang + " : deux listes (fin : fanfare, erreur : mon fichier), 7 choix chacune")
        if lang in LBL:
            check(sel[1][3] == LBL[lang] and sel[0][3][5] == ("Mon fichier…" if fr else "My file…"), lang + " : noms des choix %s" % sel[1][3])
        check(pg.query_selector("[data-sr]") is None and pg.query_selector(".snd .nm") is None, lang + " : plus de bouton ↺ ni de nom à part (tout est dans la liste)")
        box = pg.evaluate("()=>document.getElementById('o4').closest('.box').innerText") + " " + " ".join(" ".join(s[3]) for s in sel)
        check(not left(box), lang + " : pas de français oublié %s" % left(box))
        check(pg.evaluate("(()=>{var e=document.getElementById('snd');return e.scrollWidth<=e.clientWidth+1})()") and pg.evaluate("document.documentElement.scrollWidth<=640"),
              lang + " : rien ne dépasse à 640 px")
        pg.set_viewport_size({"width": 480, "height": 820}); pg.wait_for_timeout(80)
        check(pg.evaluate("document.documentElement.scrollWidth<=480"), lang + " : rien ne dépasse à 480 px")
        pg.set_viewport_size({"width": 640, "height": 820}); pg.wait_for_timeout(80)
        if lang in ("fr", "en"):
            pg.evaluate("document.getElementById('o4').scrollIntoView()"); pg.wait_for_timeout(100)
            pg.screenshot(path="/home/claude/prive/test/shots/v0701_sons_%s.png" % lang)
        pg.evaluate("window.__p.length=0"); pg.select_option("[data-ss=err]", "boing"); pg.wait_for_timeout(60)
        check(pg.evaluate("window.__p") == [{"a": "sound_src", "kind": "err", "src": "boing"}], lang + " : choix envoyé à Python")
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "sound", "ok": True, "kind": "err", "name": "alarme.mp3", "src": "boing"}); pg.wait_for_timeout(80)
        nt = pg.inner_text("#note")
        check(pg.evaluate("document.querySelector('[data-ss=err]').value") == "boing" and ("Son enregistré : Boing boing" in nt if fr else ("Boing" in nt or "ボヨヨーン" in nt or "啵嘤" in nt)),
              lang + " : réponse : boing choisi, note « %s »" % nt)
        if lang == "en":
            pg.select_option("[data-ss=err]", "trombone"); pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "sound", "ok": True, "kind": "err", "name": "alarme.mp3", "src": "trombone"}); pg.wait_for_timeout(80)
            check(pg.inner_text("#note") == "Sound saved: Sad trombone", "en : note traduite en entier (« %s »)" % pg.inner_text("#note"))
        pg.select_option("[data-ss=done]", "none")
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "sound", "ok": True, "kind": "done", "name": "", "src": "none"}); pg.wait_for_timeout(80)
        check(pg.evaluate("document.querySelector('[data-ss=done]').value") == "none" and pg.inner_text("#note") == ("Aucun son pour cette ligne." if fr else ns["NEXT_" + lang.upper()]["Aucun son pour cette ligne."]),
              lang + " : « Aucun son » : note « %s »" % pg.inner_text("#note"))
        pg.evaluate("window.__p.length=0")
        with pg.expect_file_chooser() as fc:
            pg.select_option("[data-ss=done]", "file")
        check(pg.evaluate("document.querySelector('[data-ss=done]').value") == "none" and pg.evaluate("window.__p") == [],
              lang + " : « Mon fichier… » sans fichier : le sélecteur s'ouvre, la liste ne change pas encore")
        fc.value.set_files(WAVF); pg.wait_for_timeout(300)
        P = pg.evaluate("window.__p")
        check(P and P[-1]["a"] == "sound_set" and P[-1]["kind"] == "done" and P[-1]["name"] == "bip court.wav", lang + " : le fichier part (sound_set)")
        pg.evaluate("m=>window.__h.forEach(f=>f(m))", {"type": "sound", "ok": True, "kind": "done", "name": "bip court.wav", "src": "file"}); pg.wait_for_timeout(80)
        o = pg.evaluate("(()=>{var s=document.querySelector('[data-ss=done]');return [s.value,s.options[s.selectedIndex].textContent]})()")
        check(o[0] == "file" and "bip court.wav" in o[1], lang + " : « %s » sélectionné" % o[1])
        pg.evaluate("window.__p.length=0"); pg.click("[data-sp=done]"); pg.wait_for_timeout(60)
        check(pg.evaluate("window.__p") == [{"a": "sound_play", "kind": "done"}], lang + " : ▶ Écouter")
        check(not err, lang + " : Options sans erreur JS %s" % err)
        pg.close()
    # écran Bienvenue de la 0.70.1
    mb._LANG["v"] = "fr"
    acc = code.split('<div id="acc" class="acc"', 1)[1][:3000]
    check("Bienvenue dans multiACE Bridge __VERSION__" in acc and mb.VERSION in ("0.70.1", "0.70.2", "0.70.3", "0.70.4", "0.70.5", "0.71.0", "0.71.1", "0.71.3", "0.72.0", "0.72.1", "0.72.2") and ("Nouveau : sons rigolos, alertes et plusieurs U1" in acc
          or "Nouveau : envoi plus rapide, sons rigolos, alertes et plusieurs U1" in acc)
          and "Des sons rigolos pour la fin et les erreurs (fanfare, trombone…) : à changer ou à couper dans Options › Alertes." in acc
          and "ceux de Windows ou les tiens" not in acc, "Bienvenue 0.70.1 : sons rigolos annoncés, avec le choix de changer ou couper")
    br.close()

print("\n%d échec(s)" % fails)
sys.exit(1 if fails else 0)
