"""0.68.0 : image animée du glisser-déposer (description Orca Cloud, README) : la fenêtre d'impression en anglais
(et en français), cas de Tommy : deux bobines crème (MMU 1 et MMU 2, slot 3) : la pastille du filament 2 glisse sur celle que Bridge n'a pas prise.
Images faites dans Chrome avec le vrai code de la fenêtre ; curseur dessiné par-dessus. Sortie : test/shots/drag_<lang>.gif"""
import copy, json, os, sys, tempfile
sys.argv = [sys.argv[0]]
exec(open("/home/claude/prive/test/glisser_bobine_test.py").read().split("\nwith sync_playwright() as pw:")[0])
from PIL import Image
import io

CURSOR = """(function(){var c=document.createElement('div');c.id='fakecur';c.style.cssText='position:absolute;z-index:99999;left:0;top:0;width:28px;height:28px;pointer-events:none;transform:translate(-4px,-2px)';
c.innerHTML='<svg viewBox="0 0 24 24" width="28" height="28"><path d="M4 2l15 9-6.5 1.5L16 20l-3 1.5-3.5-7.5L4 18z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>';
document.body.appendChild(c);var g=document.createElement('div');g.id='ghost';g.style.cssText='position:absolute;z-index:99998;pointer-events:none;opacity:.85;transform:translate(10px,14px)';document.body.appendChild(g)})()"""

def url(dd, nm, lang="fr"):                                    # comme le vrai plugin : i18n_page aussi en français (ACE → MMU)
    mb._LANG["v"] = lang
    h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(mb.i18n_page(h))
    mb._LANG["v"] = "fr"
    return "file:///home/claude/testdata/%s.html" % nm


d_gif = run([P(0, 0, "#F5A524"), P(0, 1, "#F2C230"), P(0, 2, "#E6DEC4"), P(0, 3, "#F4F4F4"),
             P(1, 0, "#6B4A2E"), P(1, 1, "#1F8A3A"), P(1, 2, "#EBE2CB"), P(1, 3, "#1E3A8A")], [0, 1], "beige_cream.gcode")


def frames_for(lang):
    d = copy.deepcopy(d_gif); d["view"] = "pro"; d["ui_light"] = False
    out = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = br.new_page(viewport={"width": 1220, "height": 1800}, device_scale_factor=1)
        pg.goto(url(d, "gif_" + lang, lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(400)
        pg.evaluate(CURSOR)
        BOX = """()=>{var m=document.getElementById('pmap').getBoundingClientRect(),h=document.getElementById('gdhint'),b=h?h.getBoundingClientRect():m;
          return {x:Math.max(0,m.left-14),y:Math.max(0,m.top-34),w:m.width+28,h:Math.max(m.bottom,b.bottom)-m.top+42}}"""
        center = lambda sel: pg.evaluate("s=>{var r=document.querySelector(s).getBoundingClientRect();return [r.left+r.width/2+window.scrollX,r.top+r.height/2+window.scrollY]}", sel)
        def shot(ms):
            box = pg.evaluate(BOX)
            raw = pg.screenshot(clip={"x": box["x"], "y": box["y"], "width": box["w"], "height": box["h"]})
            out.append((Image.open(io.BytesIO(raw)).convert("RGB"), ms))
        def cur(x, y, ghost=False):
            pg.evaluate("([x,y,g])=>{var c=document.getElementById('fakecur');c.style.left=x+'px';c.style.top=y+'px';var h=document.getElementById('ghost');h.style.left=x+'px';h.style.top=y+'px';h.style.display=g?'block':'none'}", [x, y, ghost])
        tgt = "1_2"                                             # Bridge a pris la Crème du MMU 1 : on force celle du MMU 2
        p0 = center('#pmap .fpill[data-ft="1"]'); t0 = center('#pmap .spw[data-sp="%s"]' % tgt)
        start = [p0[0] + 120, p0[1] + 90]
        cur(*start); shot(900)
        for k in range(1, 7):                                   # le curseur va sur la pastille
            f = k / 6; cur(start[0] + (p0[0] - start[0]) * f, start[1] + (p0[1] - start[1]) * f); shot(70)
        pg.click('#pmap .fpill[data-ft="1"]', force=True); pg.wait_for_timeout(250)      # prise : bobines possibles affichées
        pg.evaluate("()=>{var p=document.querySelector('#pmap .fpill[data-ft=\"1\"]');document.getElementById('ghost').innerHTML=p.outerHTML}")
        cur(*p0, ghost=True); shot(700)
        for k in range(1, 13):                                  # glisser jusqu'à la bobine Crème
            f = k / 12; f = f * f * (3 - 2 * f)
            cur(p0[0] + (t0[0] - p0[0]) * f, p0[1] + (t0[1] - p0[1]) * f, ghost=True); shot(70)
        shot(500)
        pg.evaluate("()=>{document.getElementById('ghost').style.display='none'}")
        pg.click('#pmap .spw[data-sp="%s"]' % tgt, force=True); pg.wait_for_timeout(500)    # déposé
        cur(t0[0] + 30, t0[1] + 40); shot(2600)
        txt = pg.evaluate("()=>document.getElementById('pmap').innerText")
        print(lang, "après dépôt :", " | ".join(l for l in txt.split("\n") if l.strip())[:400])
        br.close()
    return out

for lang in ("en", "fr"):
    fr = frames_for(lang)
    pal = fr[len(fr) // 2][0].quantize(colors=160, method=Image.Quantize.MEDIANCUT)
    imgs = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im, _ in fr]
    path = "/home/claude/prive/test/shots/drag_%s.gif" % lang
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=[ms for _, ms in fr], loop=0, optimize=True, disposal=1)
    print(lang, path, len(imgs), fr[0][0].size, os.path.getsize(path))
