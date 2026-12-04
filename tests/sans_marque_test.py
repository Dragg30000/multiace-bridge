"""0.65.2 : « le fichier préparé n'a pas la marque multiACE : envoi annulé » sur un fichier bon (Orca Cloud, schmiddi78).
Le code de la U1 n'écrit sa marque que s'il charge au moins une tête depuis un ACE. En mode tête, une impression dont
toutes les couleurs sont déjà sur les chargeurs latéraux sort sans marque : le Bridge doit l'envoyer quand même.
Vrai code multiACE (fausse U1), export de la U1 ramené à 2 couleurs (noir et blanc, celles des chargeurs)."""
import json, os, sys, tempfile, shutil
exec(open("/home/claude/prive/test/head_scenario.py").read())
FAILS = []
def ok(c_, m):
    print(("PASS " if c_ else "FAIL ") + m)
    if not c_: FAILS.append(m)
PREFS = {"bed": False, "zone": False, "flow": False, "cam": False, "soft": False}

# export de la U1 à 2 couleurs : filaments 1 (noir) et 4 (blanc) seulement
g2 = tempfile.mktemp(suffix=".gcode")
m = {"T1": "T0", "T2": "T3", "T4": "T3"}
with open(g, "r", encoding="utf-8", errors="replace") as src, open(g2, "w", encoding="utf-8", newline="\n") as out:
    for line in src:
        s = line.rstrip("\n")
        if s in m:
            line = m[s] + "\n"
        elif s.startswith("; filament used [g] ="):
            line = "; filament used [g] = 81.13, 0.00, 0.00, 193.68, 0.00\n"
        elif s.startswith("; filament used [mm] ="):
            line = "; filament used [mm] = 27000.00, 0.00, 0.00, 64000.00, 0.00\n"
        out.write(line)

def prepare(plan, path=g2, prefs=PREFS):
    d = run(LIVE_H2, head_ctx(), LOAD_H2, path=path)
    rep = d.get("report") or {}
    ids = mb.head_ids(rep, None) if plan == "loadout" else None
    return mb.u1_prepare(c, path, "head.gcode", plan, prefs, mb._signature(LIVE), report=rep,
                         head={"plan": plan, "assignment": {str(t): v for t, v in ids.items()} if ids else None})

# 1. le cas signalé : « Comme chargé », noir et blanc déjà sur les chargeurs T1 / T2
try:
    final, err = prepare("loadout"), None
except Exception as e:
    final, err = None, str(e)
ok(err is None, "mode tête, couleurs sur les chargeurs latéraux : préparé et envoyé (erreur : %s)" % err)
if final:
    txt = open(final, encoding="utf-8", errors="replace").read()
    ok("; multiACE processed:" not in txt and "ACE_SWAP_HEAD" not in txt, "  le code de la U1 n'a mis ni marque ni échange (rien depuis les ACE)")
    ok(mb.autoload_heads(final) is None and mb.ace_need_scan(final) == "none", "  vu par le Bridge : pas de bloc auto-load, aucune commande ACE")
    # et avec le déchargement à la fin (ACE_UNLOAD_HEAD ajouté par le Bridge) : toujours accepté
    try:
        f3 = prepare("loadout", prefs=dict(PREFS, unload_heads=[0, 1])); e3 = None
    except Exception as e:
        f3, e3 = None, str(e)
    ok(e3 is None and f3 and "ACE_UNLOAD_HEAD" in open(f3, encoding="utf-8", errors="replace").read(),
       "  avec « Décharger à la fin » (ACE_UNLOAD_HEAD) : toujours envoyé (erreur : %s)" % e3)

# 2. plan qui passe par un ACE : marque présente comme avant
try:
    fo, eo = prepare("optimize"), None
except Exception as e:
    fo, eo = None, str(e)
ok(eo is None and fo and mb.gcode_facts(fo)["processed"], "plan avec un ACE : marque présente, envoyé comme avant (%s)" % eo)

# 3. sans marque mais avec des échanges ACE : toujours refusé
def fake(body, pad=0):
    p = tempfile.mktemp(suffix=".gcode")
    with open(p, "w") as f:
        f.write("; HEADER_BLOCK_START\n")
        f.write(("; " + "A" * 76 + "\n") * (pad // 79))
        f.write("G28\n" + body + ";LAYER_CHANGE\nG1 X1 E1\n" * 2000 + "PRINT_END\n")
    return p
ok(mb.ace_need_scan(fake("T0\nACE_SWAP_HEAD HEAD=2 ACE=0 SLOT=1\n")) == "ace", "sans marque avec ACE_SWAP_HEAD : refusé")
ok(mb.ace_need_scan(fake("ACE_BG_SWAP HEAD=3 ACE=1 SLOT=0\n")) == "ace", "sans marque avec ACE_BG_SWAP : refusé")
ok(mb.ace_need_scan(fake("T5\n")) == "ace" and mb.ace_need_scan(fake("T12 ; x\n")) == "ace", "outil virtuel T5 / T12 resté dans le fichier : refusé")
ok(mb.ace_need_scan(fake("T0\nT3\nACE_UNLOAD_HEAD HEAD=0\n")) == "none", "T0 / T3 et ACE_UNLOAD_HEAD seulement : accepté")
ok(mb.ace_need_scan(fake("; multiACE auto-load: load 1 head(s)\n; multiACE processed: format=15\n", pad=1200 << 10)) == "mark",
   "marque au-delà du 1er Mo : comptée comme une marque")
# 4. le refus passe bien par u1_prepare (message nouveau, traduit)
src = open("/home/claude/prive/multiace_bridge_any.py", encoding="utf-8").read()
ok("n'a pas la marque multiACE alors qu'il utilise les ACE" in src and 'ace_need_scan(final) == "ace"' in src, "u1_prepare : refus seulement si le fichier demande les ACE")
MSG = "Envoi annulé : le fichier préparé n'a pas la marque multiACE alors qu'il utilise les ACE : envoi annulé. Utilise « Ouvrir dans le Preflight multiACE »"
NOTE = "Impression lancée avec le plan « Comme chargé ». Aucune tête à charger depuis les ACE : l'impression utilise les bobines déjà sur les têtes (chargeurs latéraux)."
_ui0 = mb.ui_lang
for lang in ("en", "de", "zh"):
    mb.ui_lang = lambda lang=lang: lang
    t1, t2 = mb.tr(MSG), mb.tr(NOTE)
    ok("préparé" not in t1 and "Aucune tête" not in t2 and "têtes" not in t2, "traduit (%s) : %s | %s" % (lang, t1, t2))
mb.ui_lang = _ui0
print("\n%s" % ("TOUT OK" if not FAILS else "%d FAIL" % len(FAILS)))
sys.exit(1 if FAILS else 0)
