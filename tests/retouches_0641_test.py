"""0.64.1 (retouches_0641.py) : 1. la caméra revient toute seule après un échec (nouvel essai, « Relancer la caméra »,
bouton du mode Simple) ; 2. liste « Bobine » de la fiche d'une voie rangée comme « Mes bobines » (matière de la voie
d'abord, familles de couleur, alertes) ; 3. « + Nouvelle bobine » en haut ; anglais sans français ; pas d'erreur JS."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, json, os, re, sys, base64
exec(open("/home/claude/prive/test/bobines_test.py").read().split("# ---------------------------------------------------------------- 1. Python")[0])
from playwright.sync_api import sync_playwright
FAKE = """<script>window.__h=[];window.__p=[];window.orca={postMessage:function(m){window.__p.push(typeof m==="string"?JSON.parse(m):m)},onMessage:function(f){window.__h.push(f)}};</script>"""
os.makedirs("/home/claude/testdata", exist_ok=True)
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==")
vis = lambda pg, s: pg.evaluate("s=>{var e=document.querySelector(s);if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).display!=='none'}", s)
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en"):
        mb._LANG["v"] = lang
        h = mb.PANEL.replace("__VERSION__", mb.VERSION).replace("<head>", "<head>" + FAKE, 1)
        open("/home/claude/testdata/r641_%s.html" % lang, "w").write(h if lang == "fr" else mb.i18n_page(h)); mb._LANG["v"] = "fr"
        pg = br.new_page(viewport={"width": 360, "height": 1400}); errs = []; cam = {"ok": False, "n": 0}
        pg.on("pageerror", lambda e: errs.append(str(e)))
        def serve(route):
            cam["n"] += 1
            route.fulfill(status=200, content_type="image/png", body=PNG) if cam["ok"] else route.abort()
        pg.route("**/webcam/snapshot.jpg*", serve); pg.route("**/screen/snapshot*", lambda r: r.abort())
        pg.goto("file:///home/claude/testdata/r641_%s.html" % lang); pg.wait_for_timeout(150)
        send = lambda m: pg.evaluate("m=>window.__h.forEach(f=>f(m))", m)
        prefs = {"command": "prefs", "host": "127.0.0.1:9", "screen": "off", "camera": "top", "compact": False, "auto_home": True, "folds": {}, "progress": True}
        send(prefs); send({"command": "state", "state": ST, "host": "127.0.0.1:9"}); pg.wait_for_timeout(1500)
        txt = lambda s: pg.evaluate("s=>{var e=document.querySelector(s);return e?e.innerText:''}", s)
        # ---- 1. caméra
        check(vis(pg, ".cam .err") and vis(pg, ".cam .camre") and not pg.query_selector("#camimg"), lang + " : U1 pas prête : message et bouton « Relancer la caméra »")
        if lang == "fr":
            check("Caméra indisponible" in txt(".cam .err") and "5 secondes" in txt(".cam .err"), "fr : le message annonce le nouvel essai")
            n0 = cam["n"]; pg.wait_for_timeout(6500)
            check(cam["n"] > n0 and vis(pg, ".cam .err"), "fr : nouvel essai tout seul pendant la panne (%d demandes), le message reste" % (cam["n"] - n0))
            cam["ok"] = True; pg.wait_for_timeout(7000)
            check(pg.query_selector("#camimg") is not None and not pg.query_selector(".cam .err"), "fr : la U1 répond → l'image revient sans clic")
            cam["ok"] = False; pg.wait_for_timeout(2500)
            check(vis(pg, ".cam .camre"), "fr : nouvelle panne → message de retour")
            cam["ok"] = True; pg.click(".cam .camre"); pg.wait_for_timeout(900)
            check(pg.query_selector("#camimg") is not None, "fr : « Relancer la caméra » → image tout de suite")
            # mode simple
            send(dict(prefs, ui_light=True, camera="off")); pg.wait_for_timeout(300)
            pg.click('[data-tile="cam"]' if pg.query_selector("#tiles") else "#lrCam"); pg.wait_for_timeout(100)   # 0.69.0 : tuile Caméra
            check(vis(pg, "#lrCR") and "Relancer la caméra" in txt("#lrCR"), "fr : mode simple : bouton « Relancer la caméra »")
            n0 = len(pg.evaluate("window.__p")); pg.click("#lrCR"); pg.wait_for_timeout(900)
            sent = [m for m in pg.evaluate("window.__p")[n0:] if m.get("command") == "prefs_set"]
            check(pg.query_selector("#camimg") is not None and sent and sent[-1].get("camera") == "top", "fr : caméra masquée → le bouton l'affiche et la relance %s" % sent[-1:])
            send(dict(prefs, ui_light=False)); pg.wait_for_timeout(300)
        else:
            check("Caméra" not in txt(".cam .err") and "Restart the camera" in txt(".cam .err"), "en : message de la caméra en anglais (%r)" % txt(".cam .err"))
        # ---- 2 et 3. liste « Bobine » de la fiche d'une voie (ACE 2, voie 3 : PLA)
        st = copy.deepcopy(ST); st["aces"][1]["slots"][2]["material"] = "PLA"
        send({"command": "state", "state": st, "host": "127.0.0.1:9"}); pg.wait_for_timeout(250)
        pg.click('[data-pk="s:1:2"]'); pg.wait_for_timeout(150); pg.click('[data-ed="1_2"]'); pg.wait_for_timeout(200)
        check(pg.query_selector("#e_spbtn") is not None, lang + " : fiche de la voie ouverte")
        if pg.query_selector("#e_spbtn"):
            pg.click("#e_spbtn"); pg.wait_for_timeout(150)
            items = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('#e_splist>:not(.spq)'),function(e){return [e.className,e.dataset.v||'',e.innerText.replace(/\\n/g,' | ')]})")
            if lang == "fr":
                check(items[0][1] == "" and "Aucune" in items[0][2] and items[1][1] == "new" and "Nouvelle bobine" in items[1][2] and items[-1][1] != "new", "fr : « + Nouvelle bobine » en haut, juste après « Aucune » %s" % items[:2])
                heads = [i[2] for i in items if i[0] == "sph"]
                check(heads[0] == "Noir et gris" and heads[-1] == "Autres matières" and "Rouge et rose" in heads and heads.count("Autres matières") == 1, "fr : familles de couleur puis « Autres matières » %s" % heads)
                order = [i[1].replace("copy:", "") for i in items if "spo" in i[0] and i[1] not in ("", "new")]
                petg = [order.index(x) for x in ("5", "6", "20")]; pla = [order.index(x) for x in ("41", "31", "33", "38")]
                check(min(petg) > max(pla) and len(order) == len(SPOOLS), "fr : les bobines PLA (matière de la voie) avant les PETG")
                row = lambda i: [x[2] for x in items if x[1].replace("copy:", "") == i][0]
                check("Rouge · PLA 10" in row("31") and "PLA Polymaker Basic" in row("31") and "472 g" in row("31") and "en stock" in row("31") and "#31" in row("31") and "même nom que #45" in row("31"), "fr : ligne comme « Mes bobines » (%r)" % row("31"))
                check("presque vide" in row("23") and "sur ACE 1, voie 4" in row("23") and "sans nom" in row("38") and "sur cette voie" in row("38") and "Bleu foncé" in row("38"), "fr : alertes, voie occupée, bobine de cette voie (%r)" % row("38"))
                pg.screenshot(path="/home/claude/prive/test/shots/liste_bobine_voie.png")
                pg.locator('#e_splist .spo[data-v="31"]').click(); pg.wait_for_timeout(100)
                check(pg.input_value("#e_spid") == "31" and "Rouge · PLA 10" in txt("#e_spbtn") and "même nom" not in txt("#e_spbtn") and pg.input_value("#e_w") == "472", "fr : bobine choisie : bouton propre, poids repris (%r)" % txt("#e_spbtn"))
                pg.click("#e_spbtn"); pg.locator('#e_splist .spo[data-v="new"]').click(); pg.wait_for_timeout(100)
                check(pg.input_value("#e_spid") == "new" and pg.input_value("#e_w") == "1000", "fr : « + Nouvelle bobine » choisie")
            else:
                body = " ".join(i[2] for i in items)
                fr = [w for w in ("Aucune", "Nouvelle", "Autres", "sur ", "en stock", "presque", "sans nom", "même nom", "Noir", "Rouge", "voie") if w in body]
                check(not fr and "Other materials" in body and "on this lane" in body, "en : liste sans français %s" % fr)
        check(not errs, lang + " : sans erreur JS %s" % errs)
        pg.close()
    br.close()
print("ÉCHECS : %d" % fails); sys.exit(1 if fails else 0)
