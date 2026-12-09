"""0.63.0 : « Utiliser Jaune (ACE 1 · voie 1) » dans l'alerte des couleurs différentes (ideal.py), mode tête, vrai code
multiACE (fausse U1) : la bonne couleur est dans une autre voie de la même tête → un bouton l'impose ; clic → l'alerte
part ; pas de bouton quand la bonne couleur n'est sur aucune voie de la tête ; anglais ; mode simple et complet."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, json, os, re, sys
exec(open("/home/claude/prive/test/ideal_test.py").read().split("seen_map = False")[0])
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for light in (True, False):
        for lang in ("fr", "en"):
            tag = "%s/%s" % ("simple" if light else "complet", lang)
            d = copy.deepcopy(d_head); d["view"] = "pro"; d["ui_light"] = light
            pg = br.new_page(viewport={"width": 1220, "height": 1600}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(url(d, "ut_%d_%s" % (light, lang), lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(200)
            check(not pg.query_selector(".usb"), tag + " : pas de bouton sans couleur différente")
            if not ((d.get("report") or {}).get("_h") or {}).get("can_force"):
                print("   bobines imposées pas disponibles avec ce multiACE : rien à tester"); pg.close(); continue
            # clic sur une tête à ACE, puis une bobine d'une autre couleur de la même tête
            T = {x["id"]: x for x in d["report"]["targets"]}
            opts = pg.evaluate("""()=>{var out=[],e=document.querySelectorAll('#pmap .head[data-h]');for(var i=0;i<e.length;i++){e[i].dispatchEvent(new MouseEvent('click',{bubbles:true}));var gl=document.getElementById('gdlist');if(gl)gl.click();
                Array.prototype.forEach.call(document.querySelectorAll('#hpop .hpl div[data-ch][data-v]'),function(b){var k=b.dataset.ch+'|'+b.dataset.v;if(out.indexOf(k)<0)out.push(k)})}return out}""")
            check(len(opts) > 0, tag + " : des bobines proposées au clic sur une tête (%d)" % len(opts))
            btn = []; pick = None
            for k in opts:
                ch, v = k.split("|", 1)
                if v not in T or T[v].get("ace") is None: continue
                okc = pg.evaluate("""p=>{var e=document.querySelectorAll('#pmap .head[data-h]');for(var i=0;i<e.length;i++){e[i].dispatchEvent(new MouseEvent('click',{bubbles:true}));var gl=document.getElementById('gdlist');if(gl)gl.click();
                    var b=document.querySelector('#hpop .hpl div[data-ch="'+p[0]+'"][data-v="'+p[1]+'"]');if(b){b.dispatchEvent(new MouseEvent('click',{bubbles:true}));return true}}return false}""", [ch, v])
                pg.wait_for_timeout(250)
                btn = pg.evaluate("()=>Array.prototype.map.call(document.querySelectorAll('.cwarn .usb button'),function(b){return {x:b.innerText,ch:b.dataset.ch,v:b.dataset.v}})")
                if btn: pick = {"t": ch, "v": v}; break
            check(pick is not None, tag + " : une bobine imposée fait apparaître le bouton (%s)" % pick)
            if not pick: pg.close(); continue
            g = T.get(btn[0]["v"]) or {}
            check(len(btn) == 1 and str(btn[0]["ch"]) == pick["t"] and g.get("head") == T[pick["v"]]["head"] and btn[0]["v"] != pick["v"], tag + " : le bouton vise une autre voie de la même tête %s" % btn)
            pick["ace"] = g.get("ace", 0)
            word = "Utiliser " if lang == "fr" else "Use "
            check(btn and btn[0]["x"].startswith(word) and "ACE %d" % (pick["ace"] + 1) in btn[0]["x"], tag + " : libellé « %s »" % (btn[0]["x"] if btn else ""))
            if lang == "en":
                check("déjà dans" not in pg.evaluate("()=>document.querySelector('.cwarn').innerText"), tag + " : pas de français")
            if light and lang == "fr":
                pg.screenshot(path="/home/claude/prive/test/shots/utiliser.png")
            pg.locator(".cwarn .usb button").dispatch_event("click"); pg.wait_for_timeout(300)
            check(not pg.query_selector(".cwarn"), tag + " : clic → plus d'alerte de couleur")
            check(not errs, tag + " : sans erreur JS %s" % errs)
            pg.close()
    br.close()
print("ÉCHECS : %d" % fails); sys.exit(1 if fails else 0)
