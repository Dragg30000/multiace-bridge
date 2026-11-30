"""Lance tous les tests du plugin (simulation : fausse U1 + faux OrcaSlicer). Usage : python run_all.py"""
import subprocess, sys, os
here = os.path.dirname(os.path.abspath(__file__))
# 0.41 (refonte privée) : ui_queue_test, mini_test, fold_test et pop_test testaient l'ancienne interface
# (tuiles des têtes, mini-panneau, cartes repliables, bulles) ; refonte_ui_test et refonte_window_test les remplacent.
tests = ["security_test", "harness", "home_test", "pipeline_test", "stable_test", "cleanup_test",
         "guard_test", "guard_live_test", "prep_test", "u1nozzle_test", "cam_test", "u1code_test", "host_test", "u1full_test", "v037_test",
         "refonte_ui_test", "refonte_window_test", "couleurs_test", "conseil_test", "depart_test", "head_test", "copie_test", "dry_test", "envoi_test", "autodry_test", "decharge_test", "vue_test", "marque_test", "portee_test", "matiere_test", "progres_test", "chargement_test", "langues_test", "plusieurs_test"]
try:        # 0.53.0 : fenêtre « Options » flottante, testée seulement dans la version qui l'a
    _src = open(os.path.join(os.path.dirname(here), "multiace_bridge_any.py"), encoding="utf-8").read()
    if 'mode="options"' in _src:
        tests.append("options_test")
    if "def _undo_last(self)" in _src:      # 0.53.0 : « Revenir en arrière » dans le placement des bobines
        tests.append("retour_test")
    if "function gHTML(" in _src:           # 0.54.0 : fenêtre d'impression en mode guidé
        tests.append("guide_test")
    if "def fit_window(" in _src:           # 0.54.0 : fenêtres à la taille de l'écran, « Fais défiler »
        tests.append("ecran_test")
    if "function curArrows(" in _src:       # 0.54.1 : une flèche pour chaque geste, gestes listés dans le guide
        tests.append("fleches_test")
    if "function gAnim(" in _src:           # 0.55.0 : l'étape « Placer » du guide joue les gestes sur la carte
        tests.append("gestes_test")
    if "def bed_down(" in _src:             # 0.55.0 : « Descendre le plateau » dans le panneau
        tests.append("plateau_test")
    if "def _strips_reload(" in _src:       # 0.55.0 : bande de la barre de progression gardée au redémarrage
        tests.append("bande_test")
    if "def hist_rows(" in _src:            # 0.56.0 : liste des G-code de la U1, réimpression vérifiée
        tests.append("historique_test")
    if "Les actions suivantes partent depuis ce PC" in _src:   # 0.57.1 : rappel « PC allumé » (extinction retirée)
        tests.append("rappel_pc_test")
except OSError:
    pass
bad = []
env = dict(os.environ, PYTHONPATH=os.path.dirname(here))  # le moteur multiace_engine_127.py est a cote du plugin
for t in tests:
    r = subprocess.run([sys.executable, os.path.join(here, t + ".py")], cwd=here, capture_output=True, text=True, env=env)
    ok = r.returncode == 0 and "FAIL" not in r.stdout
    print(("OK   " if ok else "ECHEC"), t)
    if not ok:
        bad.append(t); print(r.stdout[-1500:], r.stderr[-1500:])
sys.exit(1 if bad else 0)
