"""0.55.0 : la bande de la barre de progression survit à un redémarrage d'OrcaSlicer (bande.py). Simulation :
deux copies du plugin (publique et privée) dans un faux dossier d'OrcaSlicer, storage() qui refuse hors d'un appel
d'OrcaSlicer (comme orca.host.plugin.storage, « plugin courant » propre à chaque fil), mise à jour du plugin
(dossier de la copie vidé), ancien fichier strips.json, écriture ratée."""
import sys, os, types, json, time, shutil, tempfile, importlib.util
PLUGIN = "/home/claude/prive/multiace_bridge_any.py"
ROOT = tempfile.mkdtemp(); DATA = os.path.join(ROOT, "OrcaSlicer")
STA = os.path.join(DATA, "orca_plugins", "storage", "multiace_bridge_any")
STB = os.path.join(DATA, "orca_plugins", "storage", "multiace_bridge_prive")
SHARED = os.path.join(DATA, "multiace_bridge", "strips.json")
NOCTX = {"A": False, "B": False}
FAILS = []


def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


def load(name, key, path):
    def storage():
        if NOCTX[key]:
            raise RuntimeError("plugin.storage() must be called from a plugin callback")
        os.makedirs(path, exist_ok=True)
        return path
    sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object), slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object), base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=storage)))
    sp = importlib.util.spec_from_file_location(name, PLUGIN); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def onfile():
    try:
        return set(json.load(open(SHARED)))
    except (OSError, ValueError):
        return None


SP = {"seg": [[0.0, "#e53935", 0], [0.41, "#ffffff", 1], [0.77, "#1e88e5", 2]], "sw": [[0.41, 1, "#ffffff"], [0.77, 2, "#1e88e5"]]}
SQ = {"seg": [[0.0, "#43a047", 3]], "sw": []}

# ---------------------------------------------------------------- 1. première lecture hors d'un appel d'OrcaSlicer
A = load("mbA", "A", STA)
NOCTX["A"] = True
check(A._storage_cache is None and A.strip_for("PocketPal_multiACE.gcode") is None, "dossier pas encore donné : pas de bande, pas d'erreur")
check(A._STRIPS["d"] is None, "la liste vide n'est pas gardée pour la session (bogue d'avant : barre générique jusqu'au prochain lancement)")
A.remember_strip("PocketPal_multiACE.gcode", SP)
check(A.strip_for("PocketPal_multiACE.gcode") == SP and onfile() is None, "bande envoyée pendant ce temps : gardée en mémoire")
NOCTX["A"] = False
check(A.strip_for("PocketPal_multiACE.gcode") == SP and onfile() == {"PocketPal_multiACE.gcode"}, "dossier donné : relue, et écrite dans strips.json")
check(os.path.isfile(SHARED) and not os.path.exists(os.path.join(STA, "strips.json")), "strips.json à côté des réglages (multiace_bridge), pas dans le dossier de la copie")
check(not [n for n in os.listdir(os.path.dirname(SHARED)) if n.startswith(".tmp-strips-")] and "\n" not in open(SHARED).read().strip(),
      "écriture compacte, sans fichier temporaire laissé")

# ---------------------------------------------------------------- 2. redémarrage après une mise à jour du plugin
shutil.rmtree(STA)
A2 = load("mbA2", "A", STA)
NOCTX["A"] = True
check(A2.strip_for("PocketPal_multiACE.gcode") is None, "redémarrage, première relecture dans un fil : rien encore")
NOCTX["A"] = False
check(A2.strip_for("PocketPal_multiACE.gcode") == SP, "puis la bande revient (dossier de la copie vidé par la mise à jour : sans effet)")

# ---------------------------------------------------------------- 3. ancien emplacement (0.54 et avant)
os.unlink(SHARED)
os.makedirs(STA, exist_ok=True)
json.dump({"Ancien_multiACE.gcode": dict(SQ, at=1)}, open(os.path.join(STA, "strips.json"), "w"))
A3 = load("mbA3", "A", STA)
check(A3.strip_for("Ancien_multiACE.gcode") == SQ, "bande d'une 0.54 (dossier de la copie) encore lue")
A3.remember_strip("Neuf_multiACE.gcode", SP)
check(onfile() == {"Ancien_multiACE.gcode", "Neuf_multiACE.gcode"}, "première écriture : l'ancienne bande passe dans le nouveau fichier")

# ---------------------------------------------------------------- 4. deux copies du plugin (publique et privée)
B = load("mbB", "B", STB)
check(B.strip_for("Neuf_multiACE.gcode") == SP, "copie privée : voit la bande envoyée par la copie publique")
time.sleep(0.05)
B.remember_strip("Prive_multiACE.gcode", SQ)
check(onfile() == {"Ancien_multiACE.gcode", "Neuf_multiACE.gcode", "Prive_multiACE.gcode"}, "la copie privée ajoute sans effacer")
check(A3.strip_for("Prive_multiACE.gcode") == SQ, "la copie publique voit la nouvelle (fichier changé : relu)")
time.sleep(0.05)
A3.remember_strip("Public2_multiACE.gcode", SQ)
check(onfile() == {"Ancien_multiACE.gcode", "Neuf_multiACE.gcode", "Prive_multiACE.gcode", "Public2_multiACE.gcode"},
      "et la publique ajoute à son tour sans effacer celle de la privée")
check(B.strip_for("Public2_multiACE.gcode") == SQ, "la privée voit celle de la publique")

# ---------------------------------------------------------------- 5. écriture ratée : gardée en mémoire
real = A3._strips_write
def boom(path, d):
    raise OSError("disque plein")
A3._strips_write = boom
A3.remember_strip("Rate_multiACE.gcode", SP)
A3._strips_write = real
check(A3.strip_for("Rate_multiACE.gcode") == SP and "Rate_multiACE.gcode" not in onfile(), "écriture ratée : la bande reste dans le panneau")
time.sleep(0.05)
B.remember_strip("Autre_multiACE.gcode", SQ)
check(A3.strip_for("Autre_multiACE.gcode") == SQ and A3.strip_for("Rate_multiACE.gcode") == SP, "relecture du fichier : celle d'avant reste en mémoire")
A3.remember_strip("Suite_multiACE.gcode", SQ)
check({"Rate_multiACE.gcode", "Suite_multiACE.gcode", "Autre_multiACE.gcode"} <= onfile(), "écriture suivante : elle est enfin écrite")

# ---------------------------------------------------------------- 6. les 12 dernières
for i in range(14):
    A3.remember_strip("f%02d.gcode" % i, SQ); time.sleep(0.002)
check(len(onfile()) == 12 and "f13.gcode" in onfile() and "f01.gcode" not in onfile(), "les 12 dernières seulement")
A4 = load("mbA4", "A", STA)
check(A4.strip_for("f13.gcode") == SQ and A4.strip_for("f01.gcode") is None, "relues au redémarrage")

print("BANDE", "FAIL" if FAILS else "OK", len(FAILS))
sys.exit(1 if FAILS else 0)
