"""0.68.0 : multiACE 1.99 en mode multi, cas de Dragg (2 ACE Pro ; projet Blanc, Beige, Orange ; ACE 1 Orange, Jaune,
Crème, Blanc ; ACE 2 Marron, Vert, Bleu). En 1.99, le code de la U1 passe le mode multi par le planificateur « par tête » :
plans Comme chargé / Optimisé / Par couche / Moins de mélange, cibles « slot-a-v », portée « bobines chargées » ou
« toutes les voies », marques de restauration. Vérifié avec le vrai code de la U1 (clone multiACE en v1.99) :
1. rapport « par tête » accepté en mode multi ;
2. fichier préparé par Bridge = celui du Preflight web dans le navigateur (preflight_pyodide_worker.js, marques
   comprises) : Comme chargé, Comme chargé avec une bobine imposée (la Crème), Optimisé sur les bobines chargées ;
3. fenêtre : « Imprimer » (fichier envoyé avec print=true, préférences envoyées juste avant), « Envoyer sans lancer »,
   file multiACE en mode « head », plan Optimisé refusé tant que les bobines ne sont pas posées (toutes les voies) ;
4. page : plans, choix de la portée, pastilles glissables, avancement prévu (timeline), anglais.
Le clone n'est pas en 1.99 ou plus : rien à vérifier (la suite le dit)."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import copy, json, os, re, sys, tempfile, time
exec(open("/home/claude/prive/test/glisser_bobine_test.py").read().split("\nwith sync_playwright() as pw:")[0])
exec(open("/home/claude/prive/test/v199.py").read())


def url(dd, nm, lang="fr"):                       # comme le plugin : i18n_page aussi en français (MMU / slot)
    mb._LANG["v"] = lang
    h = mb.U1_PAGE.replace("<head>", "<head>" + FAKE, 1).replace("__DATA__", json.dumps(dd).replace("</", "<\\/"))
    open("/home/claude/testdata/%s.html" % nm, "w").write(mb.i18n_page(h))
    mb._LANG["v"] = "fr"
    return "file:///home/claude/testdata/%s.html" % nm

PREFS = {"bed": False, "zone": False, "flow": False, "cam": False, "soft": False}
rep = d_tom["report"]
if not HM(rep):
    print("PASS multiACE avant 1.99 (mode multi en plan « slicer ») : rien à vérifier ici")
    print("\nÉCHECS : 0"); sys.exit(0)

# ---------------------------------------------------------------- 1. rapport
check(rep.get("topology") == "multi" and {"loadout", "optimize"} <= set(rep["plans"]) and isinstance(rep.get("plans_reorder"), dict),
      "1.99, mode multi : rapport « par tête » de la U1 (plans %s, portée « bobines chargées » proposée)" % sorted(rep["plans"]))
check(d_tom.get("can_force") and all(str(m.get("target_id", "")).startswith("slot-") for m in rep["plans"]["loadout"]["mapping"]),
      "Comme chargé : une bobine de l'ACE pour chaque filament, bobines imposables")
check(all(rep["plans"][k].get("timeline") for k in rep["plans"] if rep["plans"][k].get("feasible")),
      "avancement prévu (timeline) pour chaque plan possible : barre de progression et échanges suivants")

# ---------------------------------------------------------------- 2. fichier préparé = Preflight web du navigateur
pp, core, _sha = mb.u1_code(c)
colors, types, naces, _u, _p, meta = core.parse_meta(pp, mb._read_lines(gpath))
TMP = tempfile.mkdtemp()


def browser(plan, assignment=None, copies=None, scope="all"):
    """preflight_pyodide_worker.js de multiACE 1.99 : journal, rewrite_pipeline en mode « head », finish_restore."""
    a, b = os.path.join(TMP, "a.gcode"), os.path.join(TMP, "b.gcode")
    rj = core.restore_journal(pp)
    out = core.run_journaled(rj, core.rewrite_pipeline, pp, src_path=gpath, tmp_a=a, tmp_b=b, slicer_colors=colors,
                             slicer_types=types, num_aces=naces, live_slots=LIVE["live_slots"], head_ctx=LIVE["head_ctx"],
                             mode="head", head_assignment=assignment, head_plan=plan, meta=meta, head_copies=copies, head_scope=scope)
    out = core.finish_restore(rj, gpath, out, b if out == a else a)
    return open(out, "rb").read()


def bridge(plan, forced=None, scope=None):
    ids = mb.head_ids(rep, forced) if plan == "loadout" else None
    head = {"plan": plan, "assignment": {str(t): v for t, v in ids.items()} if ids else None}
    if scope:
        head["scope"] = scope
    return open(mb.u1_prepare(c, gpath, "dragg.gcode", plan, PREFS, mb._signature(LIVE), report=rep, head=head), "rb").read()


ids = {str(t): v for t, v in mb.head_ids(rep).items()}
f_lo = bridge("loadout")
check(f_lo == browser("loadout", ids, rep.get("copies") or {}) and b"; multiACE original: sha1=" in f_lo[-200:],
      "Comme chargé : fichier identique au Preflight web, marques de restauration comprises")
FORCE = forced_for(rep, {"1": 2})
ids2 = {str(t): v for t, v in mb.head_ids(rep, FORCE).items()}
f_cr = bridge("loadout", FORCE)
check(ids2["1"] == "slot-0-2" and f_cr == browser("loadout", ids2, {}) and f_cr != f_lo,
      "Comme chargé avec la Crème imposée au filament 2 : fichier identique au Preflight web")
if (rep.get("plans_reorder") or {}).get("optimize", {}).get("feasible"):
    # 0.71.3 : à égalité, l'aperçu montre les bobines en place ; Bridge envoie ce plan-là (la U1 en recalcule un autre)
    head = {"plan": "optimize", "assignment": None, "scope": "reorder"}
    tie = mb.as_loaded(rep, head) is not head
    check(bridge("optimize", scope="reorder") == (browser("loadout", ids, rep.get("copies") or {}) if tie else browser("optimize", scope="reorder")),
          "Optimisé sur les bobines chargées : fichier identique au Preflight web%s" % (" (Comme chargé, égalité)" if tie else ""))
tmpf = os.path.join(TMP, "cr.gcode"); open(tmpf, "wb").write(f_cr)
check(mb.gcode_facts(tmpf)["processed"], "fichier marqué multiACE (reconnu comme préparé)")

# ---------------------------------------------------------------- 3. fenêtre : imprimer, envoyer, file, placement
W.report, W.info, W.live_sig = rep, d_tom["info"], mb._signature(LIVE)
W.job = {"path": gpath, "name": "dragg.gcode", "host": host, "id": 7}
replies = []
W._reply = lambda ok_, text, final=False, step=None: replies.append((ok_, text))
UP.clear(); W._print("loadout", dict(PREFS, bed=True), FORCE, "print")
paths = [p_ for p_, _b in UP]
body = UP[-1][1] if UP else b""
check(replies and replies[-1][0] and paths and paths[-1].endswith("/server/files/upload") and b'name="print"\r\n\r\ntrue' in body[:1024]
      and paths[:-1] == ["/multiace/api/preflight/prefs"] and json.loads(UP[0][1]) == {"bed_mesh": True, "camera": False, "flow_cal": False},
      "« Imprimer » (Crème imposée) : préférences envoyées juste avant, fichier envoyé avec print=true (%s)" % (replies[-1][1][:90] if replies else None))
check(b"; multiACE original: sha1=" in body, "fichier envoyé avec ses marques de restauration ; message : %s" % (replies[-1][1][:140] if replies else None))
replies.clear(); UP.clear(); W._print("loadout", dict(PREFS), None, "upload")
check(replies and replies[-1][0] and UP and b'name="print"\r\n\r\ntrue' not in UP[-1][1][:1024], "« Envoyer sans lancer » : fichier sur la U1, impression pas lancée")
POSTS = []
_post0 = mb.MultiAce.post_json
mb.MultiAce.post_json = lambda self, path, body, timeout=None: POSTS.append((path, body)) or {"ok": True}
try:
    replies.clear(); UP.clear(); W._print("loadout", dict(PREFS), None, "queue")
finally:
    mb.MultiAce.post_json = _post0
check(POSTS and POSTS[-1][1].get("mode") == "head" and replies and replies[-1][0], "file multiACE : entrée en mode « head »")
pl = [r for r in ((rep.get("_h") or {}).get("place") or {}).get("optimize") or [] if not r.get("ok")]
if pl and rep["plans"]["optimize"].get("feasible"):
    replies.clear(); UP.clear(); W._print("optimize", dict(PREFS, scope="all"), None, "upload")
    check(replies and not replies[-1][0] and "place d'abord les bobines" in replies[-1][1] and not UP,
          "Optimisé sur toutes les voies, bobines pas posées : refusé (%s)" % (replies[-1][1][:80] if replies else None))

# ---------------------------------------------------------------- 4. page de la fenêtre
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lang in ("fr", "en"):
        d = copy.deepcopy(d_tom); d["view"] = "pro"; d["ui_light"] = False
        pg = br.new_page(viewport={"width": 1220, "height": 1500}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url(d, "m199_" + lang, lang)); pg.wait_for_selector(".pr[data-plan]", timeout=8000); pg.wait_for_timeout(300)
        keys = pg.evaluate("Array.prototype.map.call(document.querySelectorAll('.pr[data-plan]'),function(e){return e.dataset.plan})")
        check(keys[:2] == ["loadout", "optimize"] and pg.is_checked('input[value="loadout"]') and not pg.is_disabled("#go"),
              lang + " : plans %s, « Comme chargé » choisi, lancement possible" % keys)
        check(pg.locator('[data-scope="reorder"]').count() == 1 and pg.get_attribute('[data-scope="reorder"]', "aria-checked") == "true",
              lang + " : portée proposée, « bobines chargées » par défaut")
        pills = pg.evaluate("Array.prototype.map.call(document.querySelectorAll('#pmap .fpill[data-ft]'),function(e){return +e.dataset.ft})")
        check(sorted(pills) == [0, 1, 2], lang + " : une pastille glissable par filament sur la carte")
        if lang == "fr":
            check("MMU 1" in pg.inner_text("#pmap") and "ACE 1" not in pg.inner_text("#pmap"), "fr : la carte dit « MMU 1 »")
        else:
            t = pg.inner_text("body")
            left = [w for w in ("Comme chargé", "Optimisé", "Bobines chargées", "voie", "pas utilisée", "Imprimer") if w in t]
            check(not left and "As loaded" in t, "en : rien en français %s" % left)
        check(not errs, lang + " : aucune erreur JavaScript %s" % errs)
        pg.close()
    br.close()
print("\nÉCHECS : %d" % fails)
