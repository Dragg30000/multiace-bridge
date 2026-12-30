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
    if "function bedAsk(" in _src:          # 0.58.1 : « Plateau vide ? » (photo du plateau pour confirmer la calibration)
        tests.append("plateau_vide_test")
    if "l’impression dans le vide n’est pour l’instant que" in _src:   # 0.58.2 : description d’Air-Print Detection
        tests.append("airprint_test")
    if "function klHTML(" in _src:          # 0.59.0 : multiACE 1.97 (bobines verrouillées, sous-type, cases gardées sur la U1)
        tests.append("multiace197_test")
    if "def head_match_rank(" in _src:     # 0.59.0 : placement : la bobine de la couleur la plus proche (or / jaune)
        tests.append("bobine_proche_test")
    if "def file_estimate(" in _src:        # 0.59.0 : barre de progression : temps écoulé, restant, heure de fin
        tests.append("temps_test")
    if "class PaKeeper" in _src:            # 0.59.0 : PA mesuré au départ gardé sur la bobine
        tests.append("pa_depart_test")
    if "def u1_name_hex(" in _src:          # 0.59.1 : un seul nom par filament, « filament inconnu », plan des choix en mode tête
        tests.append("noms_test")
    if "def _fr_colour_name(" in _src:      # 0.60.0 : « Avant de trancher », même nom de couleur = trouvée
        tests.append("prep_noms_test")
    if "function lightCols(" in _src:       # 0.61.0 : mode light (panneau et fenêtre)
        if "function uniCols(" not in _src:   # 0.69.0 : le mode light n'existe plus (unifie_test)
            tests.append("light_test")
    if "function hpopInit(" in _src:        # 0.61.1 : clic sur une tête pour choisir sa bobine
        tests.append("tetes_clic_test")
    if "function idealFill(" in _src:       # 0.61.3 : disposition idéale sous la carte
        tests.append("ideal_test")
    if "mode_seen" in _src:                  # 0.62.0 : écran « Bienvenue », mode Simple ou Complet
        if "function uniCols(" not in _src:   # 0.69.0 : Bienvenue sans choix Simple / Complet (unifie_test)
            tests.append("accueil_test")
    if "function useHTML(" in _src:         # 0.63.0 : « Utiliser Marron (ACE 2, voie 1) » dans l'alerte des couleurs
        tests.append("utiliser_test")
    if "function bobDraw(" in _src:         # 0.64.0 : « Mes bobines » (table des bobines rangée par couleur)
        tests.append("bobines_test")
    if "function camRetry(" in _src:        # 0.64.1 : caméra qui revient seule, liste « Bobine » rangée par couleur
        tests.append("retouches_0641_test")
    if "function errShow(" in _src:         # 0.65.0 : arrêt d'urgence, erreurs de la U1, suppression d'un G-code
        tests.append("securite_test")
    if "def u1_restore(" in _src:           # 0.65.1 : multiACE 1.99, marques de restauration
        tests.append("restauration_test")
    if "def ace_need_scan(" in _src:        # 0.65.2 : mode tête sur les chargeurs latéraux seulement, sans marque
        tests.append("sans_marque_test")
    if "class BigCamWindow" in _src:        # 0.66.0 : « Caméra en grand »
        tests.append("grande_cam_test")
    if "PAUSE_MOVES = " in _src:            # 0.67.5 : charger / décharger en pause, tête lue par son capteur
        tests.append("pause_tete_test")
    if "def clean_state(" in _src:          # 0.67.5 : failles (textes de multiACE, esc, dot, réimpression)
        tests.append("failles_test")
    if "def _reset_heads(" in _src:         # 0.67.6 : « Remise à zéro »
        tests.append("remise_zero_test")
    if "def upload_name(" in _src:          # 0.67.7 : date, heure et secondes dans le nom envoyé
        tests.append("nom_horodate_test")
    if '"refill_color"' in _src:            # 0.67.9 : « Auto-refill : autre couleur permise »
        tests.append("refill_couleur_test")
    if "function gdTargets(" in _src:       # 0.67.11 : glisser un filament sur une bobine de la carte
        tests.append("glisser_bobine_test")
    if "def suggest_url(" in _src:          # 0.67.11 : « Proposer une évolution »
        tests.append("evolution_test")
    if "def enclosure_clean(" in _src:      # 0.67.11 : ventilateurs du capot (multiACE 1.99)
        tests.append("capot_test")
    if "class U1TabPage(" in _src:          # 0.68.0 : onglet « U1 », fin d'impression, notifications
        tests.append("onglet_u1_test")
    if "def noma_payload(" in _src:         # 0.68.0 : U1 sans multiACE
        tests.append("u1_seule_test")
        tests.append("multi199_test")       # 0.68.0 : multiACE 1.99 en mode multi (cas de Dragg, planificateur par tête)
    if "def _terms_js(" in _src:            # 0.68.0 : ACE → MMU, voie → slot ; es / it / ja
        tests.append("mmu_slot_test")
    if "function uniCols(" in _src:         # 0.69.0 : une seule interface, U1 sans multiACE, matrice de simulations
        tests.append("unifie_test")
        tests.append("matrice_test")
        if "guide_langues.py" in _src or "GUIDE_URLS.update(" in _src:   # 0.69.1 : tout dans la langue choisie
            tests.append("guide_langues_test")
        if "function gdLoose(" in _src:     # 0.69.2 : glisser à la souris, filaments à placer, fiche courte
            tests.append("souris_fiche_test")
        if "def screen_seen(" in _src:      # 0.69.3 : logos, langue et écran sans ctypes (éjection retirée)
            tests.append("correctifs_0693_test")
        if "window.__ctxClose" in _src:     # 0.69.4 : logos seuls, clic droit, double-clic, nom des bobines
            tests.append("menu_icones_test")
        if "def pa_keys_cached(" in _src:   # 0.69.5 : « Calibrer le débit » vert / rouge
            tests.append("pa_couleur_test")
        if "0.69.6 (issue #53)" in _src:   # 0.69.6 : ACE_PICKUP_CLEAN ne compte plus comme une demande aux ACE
            tests.append("nettoyage_prise_test")
        if "function paTag(" in _src:       # 0.69.7 : pastille « ✓ Calibrée » / « ✗ Pas calibrée » dans « Au départ »
            tests.append("pa_vu_test")
        if "class SendCancelled(" in _src:   # 0.69.8 : « Annuler » pendant l'envoi, U1 lente ≠ mauvaise adresse
            tests.append("annuler_test")
        if "class AlertCenter:" in _src:   # 0.70.0 : alertes au premier plan, sons, barre des tâches, plusieurs U1 dans les onglets
            tests.append("alertes_test")
        if "def arm(self, i, temp, left, now):" in _src:   # 0.70.0 : relance du séchage vérifiée et réessayée
            tests.append("relance_test")
        if "function isFolded(k)" in _src:   # 0.70.3 : cartes dépliables en vue réduite
            tests.append("depli_test")
        if "def make_ufp(" in _src:        # 0.70.2 : envoi compressé (.ufp)
            tests.append("envoi_zip_test")
        if "def clean_after_send(" in _src:   # 0.70.4 : G-code effacé du PC après l'envoi
            tests.append("nettoyage_test")
    if "_recent_to_printer = {}" in _src:   # 0.70.4 : export puis « Imprimer la plaque » : envoi d'OrcaSlicer bloqué
        tests.append("doublon_test")
    if "def win_close_own_dialog(" in _src:   # 0.70.4 : fenêtre « Erreur Orca Slicer » de l'annulation fermée toute seule
        tests.append("erreur_muette_test")
    if "def maint_read(" in _src:   # 0.71.0 : entretien des têtes (compteurs de la U1, veille, « Entretien fait »)
        tests.append("entretien_test")
    if "def fill_apply(" in _src:   # 0.72.0 : remplir « Préparer », départ programmé, Spoolman
        tests += ["preparer_test", "depart_programme_test"]
    if "def sm_world(" in _src:   # 0.72.1 : « Mes bobines » avec Spoolman
        tests.append("bobines_spoolman_test")
    if '"ACE_SET_EJECT_LOCK"' in _src:   # 0.72.2 : « Déverrouiller » (ticket 73)
        tests.append("deverrouiller_test")
    if "def check_autoload(" in _src:   # 0.71.3 / 0.72.1 : bonne bobine au départ (ticket 66)
        tests.append("bonne_bobine_test")
    if "def remind(self):" in _src:   # 0.71.1 : panneau qui revient, ▴ Enrouler
        tests.append("panneau_retour_test")
    if "def bridge_lead(" in _src:   # 0.70.5 : plusieurs OrcaSlicer ouverts : une seule copie mène
        tests.append("une_copie_test")
        if "def fun_sound_wav(" in _src:   # 0.70.1 : sons rigolos par défaut, liste par ligne dans Options › Alertes
            tests.append("sons_test")
except OSError:
    pass
env = dict(os.environ, PYTHONPATH=os.path.dirname(here))  # le moteur multiace_engine_127.py est a cote du plugin
# 0.68.0 : les suites d'avant gardent les mots d'origine (ACE, voie) ; celles-ci testent les nouveaux (MMU, slot)
NEW_TERMS = ("onglet_u1_test", "u1_seule_test", "mmu_slot_test", "multi199_test", "unifie_test", "matrice_test", "guide_langues_test", "souris_fiche_test", "correctifs_0693_test", "menu_icones_test", "pa_couleur_test", "nettoyage_prise_test", "bonne_bobine_test", "bobines_spoolman_test")
# 0.68.0 : clone multiACE en v1.99 (dernière version). En 1.99, le mode multi passe par le planificateur « par tête »
# (multi199_test, head_test, glisser_bobine_test, decharge_test le vérifient). Ces suites-ci testent le mode multi
# d'avant 1.99 (plan « Comme tranché », bobines imposées en ace*4+voie) : la fausse U1 sert le code de multiACE 1.91.
ZIP_TESTS = ("envoi_zip_test",)    # 0.70.2 : les autres fausses U1 lisent le G-code envoyé tel quel
MA191 = ("u1code_test", "u1full_test", "v037_test", "couleurs_test", "conseil_test", "depart_test", "envoi_test", "vue_test",
         "portee_test", "matiere_test", "progres_test", "chargement_test", "fleches_test", "gestes_test", "multiace197_test",
         "bobine_proche_test", "pa_depart_test", "pa_vu_test", "annuler_test", "envoi_zip_test", "nettoyage_test")
env_of = lambda t: dict(env if t in NEW_TERMS else dict(env, MB_NO_TERMS="1"), **({"MA_REF": "v1.91"} if t in MA191 else {}),
                        **({"MX_QUICK": "1"} if t == "matrice_test" else {}),   # 0.69.0 : la matrice sans les gros fichiers
                        **({} if t in ZIP_TESTS else {"MB_NO_ZIP": "1"}))       # 0.70.2 : envoi compressé seulement dans ses suites
bad = []
for t in tests:
    r = subprocess.run([sys.executable, os.path.join(here, t + ".py")], cwd=here, capture_output=True, text=True, env=env_of(t))
    ok = r.returncode == 0 and "FAIL" not in r.stdout
    print(("OK   " if ok else "ECHEC"), t)
    if not ok:
        bad.append(t); print(r.stdout[-1500:], r.stderr[-1500:])
sys.exit(1 if bad else 0)
