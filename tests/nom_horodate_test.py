"""0.67.7 (nom_horodate.py) : date, heure et secondes dans le nom du G-code envoyé sur la U1.
upload_name : <nom>_multiACE_AAAA-MM-JJ_HH-MM-SS.gcode à l'heure du PC ; même seconde -> -2, -3 ; date de Bridge déjà
dans le nom remplacée ; extension gardée ou ajoutée ; plus d'ancien nom fixe dans le code d'envoi."""
import importlib.util, inspect, re, sys, tempfile, time, types
S0 = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0)))
sp = importlib.util.spec_from_file_location("mb", "/home/claude/prive/multiace_bridge_any.py"); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1
UN = mb.upload_name
t0 = time.mktime((2026, 12, 7, 9, 11, 42, 0, 0, -1))
a = UN("Boite - U1-by-Dragg_PLA_2h43m.gcode", t0)
check(a == "Boite - U1-by-Dragg_PLA_2h43m_multiACE_2026-12-07_09-11-42.gcode", "nom avec date, heure et secondes : %s" % a)
b, c = UN("Boite - U1-by-Dragg_PLA_2h43m.gcode", t0), UN("Boite - U1-by-Dragg_PLA_2h43m.gcode", t0)
check(b.endswith("_09-11-42-2.gcode") and c.endswith("_09-11-42-3.gcode"), "deux envois dans la même seconde : -2, -3 (%s, %s)" % (b, c))
d = UN("Boite - U1-by-Dragg_PLA_2h43m.gcode", t0 + 1)
check(d.endswith("_09-11-43.gcode"), "seconde suivante : pas de suffixe (%s)" % d)
check(len({a, b, c, d}) == 4, "4 envois en 2 secondes : 4 noms différents (plus d'écrasement)")
e = UN("Boite_multiACE_2026-12-06_22-01-05.gcode", t0 + 5)
check(e == "Boite_multiACE_2026-12-07_09-11-47.gcode", "fichier renvoyé : l'ancienne date remplacée (%s)" % e)
f = UN("Boite_multiACE_2026-12-06_22-01-05-3.gcode", t0 + 6)
check(f == "Boite_multiACE_2026-12-07_09-11-48.gcode", "ancienne date avec -3 aussi remplacée (%s)" % f)
check(UN("Boite_multiACE.gcode", t0 + 7) == "Boite_multiACE_2026-12-07_09-11-49.gcode", "ancien nom fixe : pas de _multiACE en double")
check(UN("/tmp/x/Petit.GCO", t0 + 8) == "Petit_multiACE_2026-12-07_09-11-50.GCO" and UN("sans_ext", t0 + 9) == "sans_ext_multiACE_2026-12-07_09-11-51.gcode"
      and UN("a.3mf", t0 + 10) == "a.3mf_multiACE_2026-12-07_09-11-52.gcode", "dossier retiré, extension gardée ou ajoutée")
g = UN("Strong_Hook - U1-by-Dragg (2)_PLA_2h43m_20261207-095103.gcode", t0 + 20)
check(g == "Strong_Hook - U1-by-Dragg (2)_PLA_2h43m_20261207-095103_multiACE.gcode", "0.67.8 : {timestamp} d'OrcaSlicer déjà dans le nom : pas de 2e date (%s)" % g)
h = UN("Boite_2026-12-07_09h51.gcode", t0 + 21)
check(h == "Boite_2026-12-07_09h51_multiACE.gcode", "0.67.8 : date écrite à la main : pas de 2e date (%s)" % h)
i_ = UN("Boite_20261207-095103_multiACE_2026-12-07_09-52-00.gcode", t0 + 22)
check(i_ == "Boite_20261207-095103_multiACE.gcode", "0.67.8 : fichier renvoyé avec les deux dates : une seule gardée (%s)" % i_)
j_ = UN("Piece_12345678_PLA_1h2m.gcode", t0 + 23)
check(j_.startswith("Piece_12345678_PLA_1h2m_multiACE_2026-12-07_"), "0.67.8 : un nombre qui n'est pas une date : date ajoutée (%s)" % j_)
now = UN("x.gcode")
check(re.fullmatch(r"x_multiACE_\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d(-\d+)?\.gcode", now) and time.strftime("%Y-%m-%d") in now, "sans heure donnée : heure du PC (%s)" % now)
src = inspect.getsource(mb)
check(src.count('upload_name(job["name"])') == 2 and src.count('target = sched_name(upload_name(job["name"]), prefs)') == 2 and 'target = base + "_multiACE"' not in src, "envoi multi et tête : le nouveau nom partout")
print("\nÉCHECS : %d" % fails)
