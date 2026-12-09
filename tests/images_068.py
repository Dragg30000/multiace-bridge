"""0.68.0 : images de présentation de l'onglet « U1 » (description Orca Cloud, README, presentation\\0.68\\), anglais et
français : impression en cours (têtes, barre de progression) et fin d'impression (résumé avec photo). La caméra est une
scène dessinée (pas de vraie U1). Sortie : test/shots/images_068/."""
import base64, copy, io, os, sys, time
exec(open("/home/claude/prive/test/onglet_u1_test.py").read().split("\nwith sync_playwright() as pw:")[0])
from PIL import Image, ImageDraw, ImageFilter
OUT = "/home/claude/prive/test/shots/images_068"; os.makedirs(OUT, exist_ok=True)


def scene(w=1600, h=900, part=1.0):
    """Une U1 vue de face, floue comme une webcam : portique, tête, plateau, pièce crème et marron."""
    im = Image.new("RGB", (w, h), (34, 35, 38)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h * 0.42], fill=(40, 41, 45))
    d.polygon([(w * 0.18, h * 0.47), (w * 0.82, h * 0.47), (w * 0.95, h), (w * 0.05, h)], fill=(58, 59, 63))
    for k in range(14):
        y = h * 0.47 + (h * 0.53) * (k / 14) ** 1.3
        d.line([(w * 0.1, y), (w * 0.9, y)], fill=(64, 65, 69), width=2)
    d.rectangle([w * 0.13, h * 0.19, w * 0.87, h * 0.235], fill=(92, 93, 98))
    bx, by = w * 0.47, h * 0.235
    d.rounded_rectangle([bx - 60, by, bx + 60, by + 120], 10, fill=(84, 85, 90))
    d.polygon([(bx - 12, by + 120), (bx + 12, by + 120), (bx, by + 146)], fill=(226, 180, 60))
    ph = 210 * part
    d.rounded_rectangle([w * 0.42, h * 0.86 - ph, w * 0.58, h * 0.86], 12, fill=(230, 222, 196))
    d.rectangle([w * 0.42, h * 0.86 - ph * 0.45, w * 0.58, h * 0.86 - ph * 0.30], fill=(122, 74, 30))
    d.rectangle([w * 0.42, h * 0.86 - ph, w * 0.58, h * 0.86 - ph + 10], fill=(242, 236, 214))
    im = im.filter(ImageFilter.GaussianBlur(5))
    b = io.BytesIO(); im.save(b, "JPEG", quality=86)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


CAM = scene(part=0.55); DONE = scene(part=1.0)
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("en", "fr"):
        mb._LANG["v"] = lang
        page = mb.i18n_page(mb.U1TAB_PAGE).replace("<head>", "<head>" + FAKE, 1)
        mb._LANG["v"] = "fr"
        open("/home/claude/testdata/im68_%s.html" % lang, "w").write(page)
        for case in ("print", "done"):
            pg = br.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=1)
            pg.goto("file:///home/claude/testdata/im68_%s.html" % lang); time.sleep(0.3)
            d = copy.deepcopy(DATA); d["pc"]["light"] = 100.0
            if case == "done":
                d["prog"] = {"state": "complete"}; d["pc"]["state"] = "complete"; d["last"] = LAST; d["photo"] = DONE
                for hh in d["heads"]: hh.pop("used", None)
            send(pg, d); time.sleep(1.0)
            pg.evaluate("""src=>{var st=document.createElement('style');st.textContent='#stage{background:#202124 url('+src+') center/cover no-repeat!important}#img,#camerr{display:none!important}';
              document.head.appendChild(st)}""", CAM if case == "print" else DONE)
            time.sleep(0.4)
            p = "%s/u1tab_%s_%s.png" % (OUT, case, lang); pg.screenshot(path=p)
            Image.open(p).convert("RGB").save(p[:-4] + ".jpg", quality=90)
            print(p, os.path.getsize(p[:-4] + ".jpg"))
            pg.close()
    br.close()
