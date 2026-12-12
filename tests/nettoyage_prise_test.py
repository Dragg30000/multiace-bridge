"""0.69.6 : issue #53. Mode tête, impression sur une bobine du chargeur latéral, « Pickup-Cleaning » activé sur la U1 :
le code de la U1 écrit ACE_PICKUP_CLEAN pour la tête du chargeur, sans bloc auto-load ni marque. Le Bridge refusait
(« pas la marque multiACE alors qu'il utilise les ACE »). Vrai code multiACE (fausse U1) ; MA_REF=589c571 pour la 1.97."""
import json, os, re, sys, tempfile, shutil
exec(open("/home/claude/prive/test/head_scenario.py").read())
FAILS = []
def ok(c_, m):
    print(("PASS " if c_ else "FAIL ") + m)
    if not c_: FAILS.append(m)
PREFS = {"bed": False, "zone": False, "flow": False, "cam": False, "soft": False}

def export(path_out, tmap, grams):
    """Copie de l'export de la U1 : chaque ligne « Tn » remplacée selon tmap (None = ligne retirée)."""
    with open(g, "r", encoding="utf-8", errors="replace") as src, open(path_out, "w", encoding="utf-8", newline="\n") as out:
        for line in src:
            s = line.rstrip("\n")
            if re.fullmatch(r"T\d+", s):
                n = tmap(s)
                if n is None:
                    continue
                line = n + "\n"
            elif s.startswith("; filament used [g] ="):
                line = "; filament used [g] = %s\n" % grams
            elif s.startswith("; filament used [mm] ="):
                line = "; filament used [mm] = %s\n" % grams.replace(".13", "00.00").replace(".68", "00.00")
            out.write(line)
    return path_out

# une seule couleur : filament 1 (noir), sur le chargeur latéral T2
mono = export(tempfile.mktemp(suffix=".gcode"), lambda s: "T0", "81.13, 0.00, 0.00, 0.00, 0.00")
_first = []
mono_start = export(tempfile.mktemp(suffix=".gcode"), lambda s: (_first.append(1) or "T0") if not _first else None,
                    "81.13, 0.00, 0.00, 0.00, 0.00")
# deux couleurs, noir et blanc, celles des deux chargeurs (cas de la 0.65.2)
duo = export(tempfile.mktemp(suffix=".gcode"), lambda s: {"T1": "T0", "T2": "T3", "T4": "T3"}.get(s, s),
             "81.13, 0.00, 0.00, 193.68, 0.00")

def prepare(plan, path, pc=True, prefs=PREFS):
    d = run(LIVE_H2, head_ctx(pickup_cleaning=pc), LOAD_H2, path=path)
    rep = d.get("report") or {}
    ids = mb.head_ids(rep, None) if plan == "loadout" else None
    try:
        return mb.u1_prepare(c, path, "head.gcode", plan, prefs, mb._signature(LIVE), report=rep,
                             head={"plan": plan, "assignment": {str(t): v for t, v in ids.items()} if ids else None}), None
    except Exception as e:
        return None, str(e)

ma = os.environ.get("MA_REF") or "clone (1.99)"
for name, path in (("une couleur", mono), ("une couleur, un seul T au départ", mono_start), ("noir et blanc", duo)):
    f, e = prepare("loadout", path)
    ok(e is None and f, "multiACE %s, mode tête, %s sur les chargeurs, Pickup-Cleaning activé : envoyé (erreur : %s)" % (ma, name, e))
    if f:
        t = open(f, encoding="utf-8", errors="replace").read()
        ok("; multiACE processed:" not in t and "ACE_SWAP_HEAD" not in t and mb.ace_need_scan(f) == "none",
           "  ni marque ni échange ; vu par le Bridge : aucune demande aux ACE (%d ACE_PICKUP_CLEAN)" % t.count("ACE_PICKUP_CLEAN"))
    f0, e0 = prepare("loadout", path, pc=False)
    ok(e0 is None and f0 and "ACE_PICKUP_CLEAN" not in open(f0, encoding="utf-8", errors="replace").read(),
       "  Pickup-Cleaning coupé : envoyé, sans ACE_PICKUP_CLEAN (erreur : %s)" % e0)

# le cas signalé : avant la 0.69.6 il y avait bien des ACE_PICKUP_CLEAN et le refus
f, e = prepare("loadout", mono)
ok(f and open(f, encoding="utf-8", errors="replace").read().count("ACE_PICKUP_CLEAN") > 0,
   "le fichier signalé porte bien des ACE_PICKUP_CLEAN (ce que la 0.69.5 refusait)")

# un plan qui passe par un ACE : marque présente comme avant
fo, eo = prepare("optimize", duo)
ok(eo is None and fo and mb.gcode_facts(fo)["processed"], "plan avec un ACE et Pickup-Cleaning : marque présente, envoyé (%s)" % eo)

# fichiers faits main : ACE_PICKUP_CLEAN seul accepté, un vrai échange ACE sans marque toujours refusé
def fake(body):
    p = tempfile.mktemp(suffix=".gcode")
    with open(p, "w") as f:
        f.write("; HEADER_BLOCK_START\nG28\n" + body + ";LAYER_CHANGE\nG1 X1 E1\n" * 200 + "PRINT_END\n")
    return p
ok(mb.ace_need_scan(fake("T1\nACE_PICKUP_CLEAN HEAD=1\nT1\nACE_PICKUP_CLEAN HEAD=1\n")) == "none", "ACE_PICKUP_CLEAN seul : accepté")
ok(mb.ace_need_scan(fake("T1\nACE_PICKUP_CLEAN HEAD=1\nACE_SWAP_HEAD HEAD=2 ACE=0 SLOT=1\n")) == "ace",
   "ACE_PICKUP_CLEAN puis ACE_SWAP_HEAD sans marque : toujours refusé")
ok(mb.ace_need_scan(fake("ACE_LOAD_HEAD HEAD=3 ACE=1\n")) == "ace" and mb.ace_need_scan(fake("ACE_CUT_HEAD HEAD=2\n")) == "ace"
   and mb.ace_need_scan(fake("T6\n")) == "ace", "ACE_LOAD_HEAD, ACE_CUT_HEAD, outil virtuel T6 sans marque : toujours refusés")
src = open("/home/claude/prive/multiace_bridge_any.py", encoding="utf-8").read()
ok("CUT_HEAD|PICKUP_CLEAN" not in src and "0.69.6 (issue #53)" in src, "source : ACE_PICKUP_CLEAN retiré de la liste des demandes aux ACE")
print("\n%s" % ("TOUT OK" if not FAILS else "%d FAIL" % len(FAILS)))
sys.exit(1 if FAILS else 0)
