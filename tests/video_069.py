"""0.69.0 : vidéo de présentation (anglais et français), 1920 × 1080, environ 1 min 30, avec la partie rigolote
(la U1-monstre de Munch-3MF qui croque le G-code au lancement, « CRUNCH! »). Vraie interface du plugin dans Chrome,
vrai code multiACE 1.99 (fausse U1), pointeur dessiné, sous-titres, musique et bruitages synthétisés (pas de droits).
Usage : python3 test/video_069.py en|fr  →  test/shots/video_069/multiACE_Bridge_0.69_tour_<LANG>.mp4 (+ .gif court)."""
import json, math, os, shutil, subprocess, sys, tempfile, time, wave
import numpy as np
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
exec(open("/home/claude/prive/test/images_069.py").read().split("with sync_playwright() as pw:")[0])
OUTV = "/home/claude/prive/test/shots/video_069"; os.makedirs(OUTV, exist_ok=True)
REC = tempfile.mkdtemp()
mb._LANG["v"] = LANG
E = LANG == "en"
CAP = {
    "title": ("multiACE Bridge 0.69", "multiACE Bridge 0.69"),
    "title2": ("One interface. Simple and complete.", "Une seule interface. Simple et complète."),
    "c1": ("The panel: your MMUs, your spools, your print", "Le panneau : tes MMU, tes bobines, ton impression"),
    "c2": ("Filament left, in colour. The head each spool is in.", "Le reste de chaque bobine, en couleur. La tête où elle est."),
    "c3": ("Click a spool: edit it right away", "Clique sur une bobine : tu la modifies tout de suite"),
    "c4": ("Smart search: colour, brand, #id, “mmu 1 slot 2”, “more than 500 g”", "Recherche intelligente : couleur, marque, #id, « mmu 1 slot 2 », « plus de 500 g »"),
    "c5": ("Six tiles: bed, camera, spools, history, drying, errors", "Six tuiles : plateau, caméra, bobines, historique, séchage, erreurs"),
    "c6": ("Print window: your spools now…", "Fenêtre d’impression : tes bobines maintenant…"),
    "c7": ("…or the U1’s layout, on the same map", "…ou la disposition de la U1, sur la même carte"),
    "c8": ("The plan the U1 picked. Compare the others in one click.", "Le plan choisi par la U1. Les autres en un clic."),
    "c9": ("Start the print…", "Lance l’impression…"),
    "c10": ("…and the U1 eats it. Bon appétit!", "…et la U1 le croque. Bon appétit !"),
    "c11": ("Head mode: one column per head", "Mode tête : une colonne par tête"),
    "c12": ("No multiACE? Load, unload, and print from Bridge", "Pas de multiACE ? Charger, décharger et imprimer depuis Bridge"),
    "end1": ("Plugins › Orca Cloud › multiACE Bridge", "Plugins › Orca Cloud › multiACE Bridge"),
    "end2": ("multiACE by decay71 does all the real work · github.com/Dragg30000/multiace-bridge",
             "multiACE de decay71 fait tout le vrai travail · github.com/Dragg30000/multiace-bridge"),
    "end3": ("Made by Dragg with his friend Claude", "Fait par Dragg avec son ami Claude"),
}
C = {k: v[0 if E else 1] for k, v in CAP.items()}

# pages des cadres
hh = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
open(os.path.join(TMP, "vp.html"), "w").write(mb.i18n_page(hh))
hw = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(d_multi).replace("</", "<\\/"))
open(os.path.join(TMP, "vw.html"), "w").write(mb.i18n_page(hw))
hw2 = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(d_head).replace("</", "<\\/"))
open(os.path.join(TMP, "vw2.html"), "w").write(mb.i18n_page(hw2))
nd = {"name": "Rainbow vase.gcode", "u1n": "Workshop" if E else "Atelier", "filaments": mb.gcode_filaments(GC),
      "heads": [{"i": 0, "loaded": True, "color": "#F4F4F4", "mat": "PLA"}, {"i": 1, "loaded": True, "color": "#1E88E5", "mat": "PLA"},
                {"i": 2, "loaded": False}, {"i": 3, "loaded": True, "color": "#E53935", "mat": "PETG"}],
      "pset": {"refill": True, "refill_color": False, "led": False, "spaghetti": True}, "prefs": {"bed": True}}
hn = mb.NOMA_PAGE.replace("/*__FONTS__*/", mb.FONT_CSS).replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(nd))
open(os.path.join(TMP, "vn.html"), "w").write(mb.i18n_page(hn))
STAGE = ("<!doctype html><html><head><meta charset='utf-8'><style>" + mb.FONT_CSS + """
html,body{margin:0;background:#101113;overflow:hidden;font-family:'MB Text',sans-serif;color:#E9EAEC}
#bg{position:absolute;inset:0;background:radial-gradient(1400px 600px at 80% -20%,rgba(34,179,165,.16),transparent 60%),#101113}
#cap{position:absolute;left:0;right:0;top:34px;text-align:center;font:700 40px/1.2 'MB Display',sans-serif;letter-spacing:-.3px;transition:opacity .35s}
iframe{position:absolute;border:0;border-radius:14px;background:#1C1D20;box-shadow:0 20px 60px rgba(0,0,0,.6),0 0 0 1px #35383D;transition:opacity .4s}
#pf{left:70px;top:130px;width:380px;height:920px}
#wf,#wf2,#nf{left:490px;top:130px;width:1370px;height:920px}
#cur{position:absolute;left:960px;top:600px;width:30px;height:30px;z-index:9;transition:left .55s cubic-bezier(.3,.7,.3,1),top .55s cubic-bezier(.3,.7,.3,1);pointer-events:none}
#cur i{position:absolute;left:-14px;top:-14px;width:28px;height:28px;border-radius:50%;background:rgba(34,179,165,.45);transform:scale(0);transition:transform .18s}
#cur.dn i{transform:scale(1)}
.card{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;background:#101113;z-index:8;transition:opacity .6s}
.card h1{font:800 92px/1 'MB Display',sans-serif;margin:0;letter-spacing:-1.5px}
.card h1 b{color:#22B3A5}
.card p{font-size:34px;color:#B8BCC3;margin:0}
.card small{font-size:24px;color:#8A8E96}
.hide{opacity:0;pointer-events:none}
</style></head><body><div id='bg'></div><div id='cap'></div>
<iframe id='pf' name='pf' src='vp.html'></iframe><iframe id='wf2' name='wf2' class='hide' src='vw2.html'></iframe><iframe id='nf' name='nf' class='hide' src='vn.html'></iframe><iframe id='wf' name='wf' src='vw.html'></iframe>
<div id='cur'><i></i><svg viewBox='0 0 24 24' width='30' height='30'><path d='M3 2l7 19 2.6-7.6L20 11z' fill='#fff' stroke='#141920' stroke-width='1.6' stroke-linejoin='round'/></svg></div>
<div class='card' id='t1'><h1>multiACE <b>Bridge</b> 0.69</h1><p>__T2__</p></div>
<div class='card hide' id='t2'><h1>multiACE <b>Bridge</b></h1><p>__E1__</p><small>__E2__</small><small>__E3__</small></div>
</body></html>""").replace("__T2__", C["title2"]).replace("__E1__", C["end1"]).replace("__E2__", C["end2"]).replace("__E3__", C["end3"])
open(os.path.join(TMP, "stage.html"), "w").write(STAGE)

EV = []
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx = br.new_context(viewport={"width": 1920, "height": 1080}, record_video_dir=REC, record_video_size={"width": 1920, "height": 1080})
    pg = ctx.new_page(); T0 = time.time()
    pg.goto("file://" + os.path.join(TMP, "stage.html")); pg.wait_for_timeout(600)
    pf, wf = pg.frame(name="pf"), pg.frame(name="wf")
    off = {"pf": (70, 130), "wf": (490, 130)}
    def show(i):
        pg.evaluate("i=>['wf','wf2','nf'].forEach(function(k){document.getElementById(k).classList.toggle('hide',k!==i)})", i)
    def ev(k): EV.append((time.time() - T0, k))
    def cap(t):
        pg.evaluate("t=>{var c=document.getElementById('cap');c.style.opacity=0;setTimeout(function(){c.textContent=t;c.style.opacity=1},300)}", t); pg.wait_for_timeout(350)
    def move(fr, sel, name):
        b = fr.evaluate("s=>{var e=document.querySelector(s);if(!e)return null;e.scrollIntoView({block:'nearest'});var r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}", sel)
        if not b: return False
        x, y = off[name][0] + b[0], off[name][1] + b[1]
        pg.evaluate("p=>{var c=document.getElementById('cur');c.style.left=p[0]+'px';c.style.top=p[1]+'px'}", [x, y]); pg.wait_for_timeout(650)
        return True
    def click(fr, sel, name, wait=500):
        if not move(fr, sel, name): return
        pg.evaluate("()=>document.getElementById('cur').classList.add('dn')"); ev("click")
        fr.click(sel, force=True); pg.wait_for_timeout(160); pg.evaluate("()=>document.getElementById('cur').classList.remove('dn')"); pg.wait_for_timeout(wait)
    psend = lambda m: pf.evaluate("m=>window.__h.forEach(f=>f(m))", m)
    psend({"command": "prefs", "host": "127.0.0.1:1", "screen": "off", "camera": "off", "compact": False, "auto_home": True, "folds": {}, "progress": True})
    psend({"command": "state", "state": ST, "host": "127.0.0.1:1", "printer": "U1", "prog": PROG})
    wf.wait_for_selector(".pr[data-plan]", timeout=15000)
    # titre
    ev("music"); pg.wait_for_timeout(2600)
    pg.evaluate("()=>document.getElementById('t1').classList.add('hide')"); ev("whoosh"); pg.wait_for_timeout(700)
    cap(C["c1"]); pg.wait_for_timeout(2600)
    cap(C["c2"]); move(pf, '[data-sp="0_2"]', "pf"); pg.wait_for_timeout(2200)
    # éditeur
    cap(C["c3"]); click(pf, '[data-sp="1_0"]', "pf", 900)
    click(pf, '#e_mc [data-um="PETG"]', "pf", 300); click(pf, '#e_tc [data-ut="Silk"]', "pf", 300)
    move(pf, "#e_wr", "pf")
    pf.evaluate("()=>{var r=document.getElementById('e_wr'),v=+r.value,k=0,t=setInterval(function(){v=Math.max(150,v-25);r.value=v;r.dispatchEvent(new Event('input',{bubbles:true}));if(++k>30)clearInterval(t)},40)}")
    pg.wait_for_timeout(1500)
    click(pf, "#e_new", "pf", 700)
    cap(C["c4"]); click(pf, "#e_spbtn", "pf", 400)
    move(pf, "#e_q", "pf"); pf.type("#e_q", "yellow" if E else "jaune", delay=140); ev("type"); pg.wait_for_timeout(1300)
    pf.fill("#e_q", ""); pf.type("#e_q", "mmu 2", delay=120); pg.wait_for_timeout(1300)
    pf.fill("#e_q", ""); pf.type("#e_q", "more than 800 g" if E else "plus de 800 g", delay=80); pg.wait_for_timeout(1500)
    click(pf, "#e_spbtn", "pf", 200); click(pf, "#sheet [data-close]", "pf", 400)
    # tuiles
    cap(C["c5"])
    pf.evaluate("()=>window.scrollTo(0,document.body.scrollHeight)"); pg.wait_for_timeout(300)
    click(pf, '[data-tile="bed"]', "pf", 900); click(pf, '[data-tile="dry"]', "pf", 900); click(pf, '[data-tile="cam"]', "pf", 900)
    click(pf, '[data-tile="cam"]', "pf", 300)
    pf.evaluate("()=>window.scrollTo(0,0)")
    # fenêtre
    cap(C["c6"]); move(wf, "#pmap", "wf"); pg.wait_for_timeout(2000)
    cap(C["c7"]); click(wf, '[data-uv="u1"]', "wf", 2400)
    click(wf, '[data-uv="now"]', "wf", 400)
    cap(C["c8"]); move(wf, ".pr.on", "wf"); pg.wait_for_timeout(1200); click(wf, ".ucmp", "wf", 2200); click(wf, ".ucmp", "wf", 500)
    # la partie rigolote
    cap(C["c9"]); click(wf, "#go", "wf", 300)
    wf.evaluate("()=>window.__orca_on_message({type:'done',final:true,ok:true,text:''})"); ev("crunch"); pg.wait_for_timeout(1400); cap(C["c10"]); ev("burp"); pg.wait_for_timeout(3600)
    wf.evaluate("()=>{var o=document.getElementById('m3ov');if(o)o.click()}")
    # mode tête, sans multiACE
    cap(C["c11"])
    H = copy.deepcopy(ST); H["mode"] = "head"; H["head_ace"] = {"2": 0, "3": 1}
    H["toolheads"] = [{"idx": 0, "filament_detected": True, "feeder": True, "color": "#FFFFFF", "material": "PLA"},
                      {"idx": 1, "filament_detected": True, "feeder": True, "color": "#000000", "material": "PLA"},
                      {"idx": 2, "filament_detected": True, "ace": 0, "slot": 2, "color": "#FDD835", "material": "PLA"},
                      {"idx": 3, "filament_detected": True, "ace": 1, "slot": 0, "color": "#E53935", "material": "PLA"}]
    psend({"command": "state", "state": H, "host": "127.0.0.1:1", "printer": "U1"})
    show("wf2"); pg.wait_for_timeout(3600)
    cap(C["c12"])
    psend({"command": "state", "noma": True, "host": "127.0.0.1:1", "printer": "U1", "printer_tip": "U1 sans multiACE",
           "heads": [{"i": h["i"], "loaded": h["loaded"], "color": h.get("color"), "mat": h.get("mat"), "brand": "Snapmaker", "name": ""} for h in nd["heads"]]})
    show("nf"); pg.wait_for_timeout(800)
    wf = pg.frame(name="nf"); click(pf, '#noma [data-nf="2"]', "pf", 500); click(pf, '#noma [data-nf="2"]', "pf", 1200)
    move(wf, "#go", "wf"); pg.wait_for_timeout(1800)
    # fin
    pg.evaluate("()=>{document.getElementById('cap').style.opacity=0;document.getElementById('t2').classList.remove('hide')}"); ev("end"); pg.wait_for_timeout(4800)
    DUR = time.time() - T0
    vid = pg.video.path(); ctx.close(); br.close()

# ------------------------------------------------------------------ son : musique douce et bruitages (synthétisés)
SR = 44100
n = int((DUR + 1) * SR); t = np.arange(n) / SR
mix = np.zeros(n)
def env(L, a=0.01, r=0.3):
    e = np.ones(L); A = max(1, int(a * SR)); R = max(1, min(L, int(r * SR)))
    e[:A] = np.linspace(0, 1, A); e[-R:] *= np.linspace(1, 0, R); return e
def tone(f, d, amp, kind="sine"):
    L = int(d * SR); x = np.arange(L) / SR
    w = np.sin(2 * np.pi * f * x) + (0.3 * np.sin(4 * np.pi * f * x) if kind == "bell" else 0)
    return amp * w * env(L, 0.005, d * 0.8)
def put(sig, at):
    i = int(at * SR); j = min(n, i + len(sig))
    if i < n: mix[i:j] += sig[:j - i]
NOTES = [261.63, 329.63, 392.0, 523.25, 440.0, 349.23, 392.0, 293.66]
beat = 60 / 104
k = 0
while k * beat / 2 < DUR - 4.5:
    f = NOTES[(k // 1) % len(NOTES)] * (1 if (k // 16) % 2 == 0 else 1.122)
    put(tone(f, beat * 0.9, 0.05, "bell"), k * beat / 2)
    if k % 4 == 0:
        put(tone(f / 2, beat * 1.8, 0.05), k * beat / 2)
    k += 1
rng = np.random.default_rng(3)
for at, kind in EV:
    if kind == "click":
        put(tone(1800, 0.03, 0.18) + np.concatenate([rng.normal(0, 0.05, 300), np.zeros(int(0.03 * SR) - 300)]), at)
    elif kind == "whoosh":
        L = int(0.6 * SR); x = rng.normal(0, 1, L); x = np.convolve(x, np.ones(40) / 40, "same"); put(0.25 * x * env(L, 0.2, 0.35), at)
    elif kind == "type":
        for i in range(6): put(tone(2400, 0.015, 0.08), at - 0.9 + i * 0.14)
    elif kind == "crunch":
        for i in range(4):
            L = int(0.16 * SR); x = rng.normal(0, 1, L) * np.exp(-np.linspace(0, 6, L)); put(0.55 * x, at + 0.55 + i * 0.32)
    elif kind == "burp":
        L = int(0.7 * SR); x = np.arange(L) / SR; f = 95 - 30 * x
        put(0.45 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sign(np.sin(2 * np.pi * 13 * x)) * env(L, 0.03, 0.4), at + 1.6)
    elif kind == "end":
        for i, f in enumerate((523.25, 659.25, 783.99, 1046.5)): put(tone(f, 1.2, 0.12, "bell"), at + i * 0.12)
fade = int(1.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
mix = mix / max(1e-6, np.abs(mix).max()) * 0.6
wav = os.path.join(REC, "a.wav")
with wave.open(wav, "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
mp4 = os.path.join(OUTV, "multiACE_Bridge_0.69_tour_%s.mp4" % LANG.upper())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", mp4], check=True)
# GIF court : la partie rigolote (la U1 croque le G-code)
crunch = [a for a, k in EV if k == "crunch"][0]
gif = os.path.join(OUTV, "multiACE_Bridge_0.69_crunch_%s.gif" % LANG.upper())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "%.2f" % (crunch - 1.2), "-t", "6.2", "-i", mp4, "-vf",
                "fps=15,crop=1380:920:490:130,scale=760:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=5",
                "-loop", "0", gif], check=True)
print("durée %.1f s" % DUR, mp4, os.path.getsize(mp4) // 1024, "Ko", gif, os.path.getsize(gif) // 1024, "Ko")
