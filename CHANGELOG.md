# multiACE Bridge : journal des mises à jour

Plugin OrcaSlicer 2.5 pour Snapmaker U1 + multiACE (1 à 4 ACE).
Fichier à installer : `multiace_bridge_any.py` (Fichier → Plugins → désinstaller l'ancien → *Install local plugin* → redémarrer Orca).
Toutes les versions précédentes sont dans `versions\` : pour revenir en arrière, installe l'une d'elles à la place.

## 0.72.2 (30/12/2026)
- **« Déverrouiller » une bobine** (ticket 73, merci à juampe389) : Bridge montrait le cadenas des bobines verrouillées contre l'éjection dans multiACE, sans dire comment l'enlever. Panneau, clic sur la bobine, « Déverrouiller », puis confirmer. Même commande que multiACE : la bobine ne bouge pas et n'est pas éjectée. Marche aussi sur un slot vide resté verrouillé, et pendant une impression.
- Fenêtre d'impression : sous « Ne pas déplacer les bobines verrouillées », une ligne dit où déverrouiller.
- multiACE d'avant la 1.97 (sans verrou) : rien ne change. 7 langues.
- Test : deverrouiller_test (nouveau), en simulation. **Pas encore essayé sur une vraie U1.**

## 0.72.1 (28/12/2026)
- **Départ à une heure choisie** (fenêtre d'impression, « Au départ ») : 24 h au plus. L'attente est écrite dans le fichier : la U1 attend, chauffe coupée, et le PC peut être éteint une fois le fichier envoyé. « Arrêter » répond en 5 secondes environ. L'heure est affichée sur l'écran de la U1, dans le panneau et dans le nom du fichier. Heure déjà passée : rien n'est lancé. Pas disponible avec la file de multiACE ni avec « Envoyer sans lancer ».
- **« Mes bobines » avec Spoolman** : la fenêtre dit d'où vient la liste (« Source : Spoolman », avec son adresse, ou la table de multiACE). Quand multiACE est réglé sur Spoolman, elle montre tout le stock de Spoolman, même les bobines pas encore posées, avec leur numéro (SM12) et leur poids.
  - les anciennes bobines locales sont masquées, comme dans multiACE, jamais supprimées ; une bobine locale encore dans un MMU reste visible, marquée « pas dans Spoolman » ;
  - nom, couleur, poids et ajout se font dans Spoolman (un bouton ouvre la bonne page) ; le slot se choisit toujours dans Bridge ;
  - même choix dans la fiche d'un slot ;
  - sans Spoolman, rien ne change.
- **Reste et coût Spoolman dans la fenêtre d'impression** : besoin, reste, reste après l'impression et coût de chaque bobine, coût total. L'adresse vient de multiACE : rien à régler. Bridge ne fait que lire Spoolman, multiACE retire déjà le poids consommé.
- **Remplir « Préparer »** (bouton du panneau) : met les bobines de la U1 dans les filaments d'OrcaSlicer, après un aperçu. Même matière : ton profil et ses réglages restent. Autre matière : Bridge propose un de tes profils et tu valides. Bridge n'écrit jamais dans un profil.
  - limite d'OrcaSlicer 2.5 : un plugin ne peut pas changer la couleur d'un filament. La fenêtre liste les couleurs à mettre à la main et coche chacune toute seule.
- 7 langues.
- Tests : bobines_spoolman_test, depart_programme_test, preparer_test (nouveaux) ; série complète : 98 suites OK, en simulation. **Le départ programmé, Spoolman et « Préparer » n'ont pas encore été essayés sur une vraie U1.**
- Pas de 0.72.0 publique (version privée).

## 0.71.3 (28/12/2026)
- **La bobine chargée au départ est toujours celle du plan** (ticket 66, merci à joebednar4) : la fenêtre montrait MMU 2 slot 1, la U1 chargeait MMU 1 slot 1. Sur sa U1, le code qui prépare le fichier date de multiACE 1.27b ou d'avant : pour une impression à un seul filament, il charge toujours la voie par défaut de la tête. Bridge compare maintenant le chargement de départ avec le plan, le corrige s'il n'y a qu'une bobine possible pour la tête, et refuse l'envoi sinon.
- Même correction pour une ligne « T0 » écrite avec des espaces ou un commentaire (mal reconnue par toutes les versions de multiACE essayées, jusqu'à la 2.01.1).
- **« Optimisé », « Par couche », « Moins de mélange »** (multiACE 1.99 et plus) : quand ces plans ne font pas mieux que les bobines en place, la fenêtre montre les bobines en place, mais le code de la U1 en chargeait d'autres. Bridge envoie maintenant le plan montré.
- Écran « Bienvenue » : la nouveauté annoncée, dans les 7 langues.
- Tests : bonne_bobine_test (43 vérifications avec le vrai code de multiACE 1.27b, 1.91, 1.97, 1.99, 2.00 et 2.01.1, et le G-code du ticket).

## 0.71.2 (21/12/2026)
- **Bouton ▴ « Enrouler »** dans la ligne du haut du panneau : la colonne se ferme (la vue 3D reprend la place) et le panneau devient une **petite fenêtre flottante** « multiACE mini » avec l'état de la U1 et la barre de progression. ▾, un bouton de la ligne du haut ou le ✕ de la mini-fenêtre remettent le panneau dans la colonne. Le choix est gardé au redémarrage d'OrcaSlicer. (OrcaSlicer ne laisse pas un plugin changer la largeur de sa colonne : d'où la fenêtre flottante.)
- **Panneau masqué ou fermé** : la notification « Afficher » revient à chaque export ou envoi et à chaque fin d'impression (une fois par minute au plus) ; fermer la colonne avec son ✕ la fait apparaître aussi. Question de Janoh82 sur Orca Cloud.
- Survol du bouton « Masquer » : explique comment rouvrir le panneau (notification, Fichier › Plugins › multiACE Bridge › « multiACE : panneau ACE », ou redémarrer OrcaSlicer).
- Écran « Bienvenue » : les nouveautés, dans les 7 langues.
- Tests : panneau_retour_test (38 vérifications), suites du PC en simulation ; pas de 0.71.1 publique (version privée).

## 0.71.0 (20/12/2026)
- **Entretien des têtes** (idée reprise de la carte Home Assistant d'Ironoxx) : la U1 compte elle-même chaque changement de tête réussi ; Bridge lit ces compteurs.
  - **bouton « Entretien »** dans le panneau, à côté de « Erreurs de la U1 » : pour chaque tête, les changements depuis le dernier entretien sur le seuil de la U1 (25 100 par tête et 100 000 au total, ou ceux réglés dans sa config), en barre verte, orange dès 90 %, rouge à 100 % ; total, relances et erreurs comptées par la U1 ;
  - **par impression** : le nombre de changements de tête dans le résumé de fin (onglet « U1 ») et dans la fenêtre « Entretien » (8 dernières impressions), compté seulement si OrcaSlicer reste ouvert pendant l'impression ;
  - **veille** : notification « Entretien des têtes bientôt » à 90 %, « conseillé » à 100 %, une seule fois par palier (case « Me prévenir quand l'entretien approche », cochée par défaut) ;
  - **« Entretien fait »** (deux clics) : remet à zéro les compteurs d'entretien de la U1 (sa commande RESET_EXTRUDER_MAINTENANCE_COUNT), jamais pendant une impression ;
  - firmware trop ancien sans ces compteurs : la fenêtre le dit, rien d'autre ne change.
- Écran « Bienvenue » : la nouveauté annoncée, dans les 7 langues.
- Tests : entretien_test (36 vérifications, fausse U1), onglet_u1_test, alertes_test, pipeline_test et security_test OK ; fenêtre « Entretien » vue dans Chrome (FR / EN).

## 0.70.5 (20/12/2026)
- **Plusieurs OrcaSlicer ouverts en même temps** (par exemple avec le plugin ORCA_PLUS, qui met plusieurs OrcaSlicer en onglets, ou la copie publique et la privée activées ensemble) : chaque OrcaSlicer charge Bridge, et tout partait en double (sons, fenêtres d'alerte, notifications de fin), avec le garde-fou et le séchage long lancés deux fois sur la même U1. Maintenant **une seule fenêtre de Bridge s'en occupe** ; les autres restent utilisables (panneau, fenêtre d'impression, envoi, caméra).
  - si cette fenêtre se ferme (ou plante), une autre prend le relais en quelques secondes ; OrcaSlicer le dit par une notice ;
  - un séchage long lancé ou arrêté dans une fenêtre est vu par les autres ;
  - « Écouter » et les essais de son marchent dans toutes les fenêtres ;
  - si Bridge ne peut pas savoir (dossier de réglages illisible), il fait comme avant.
- Écran « Bienvenue » : la nouveauté annoncée, dans les 7 langues.
- Tests : 92 suites OK (nouvelle : une_copie_test, deux copies de Bridge et un OrcaSlicer qui plante, en simulation).

## 0.70.4 (19/12/2026)
- **Le G-code ne reste plus sur le PC après l'envoi** (demande d'un utilisateur sur Orca Cloud) :
  - toujours : les fichiers de travail de Bridge (le G-code préparé pour la U1) sont effacés dès que l'envoi a réussi ; la copie faite pour la fenêtre « U1 sans multiACE » est effacée quand la fenêtre se ferme ;
  - nouvelle option **« Effacer le G-code du PC après l'envoi »** (Options, décochée par défaut) : après un envoi réussi, Bridge efface aussi sa copie du G-code (« Renvoyer le dernier G-code » ne marche plus : il faut trancher à nouveau). Le message de fin le dit : « G-code effacé du PC. » ;
  - si l'envoi échoue ou est annulé, rien n'est effacé ;
  - les G-code que tu exportes toi-même ne sont jamais touchés.
- **« Imprimer la plaque » juste après « Exporter le fichier G-code » ne part plus directement sur la U1** : si tu cliquais sur « Imprimer la plaque » moins de 90 s après avoir exporté la même plaque, Bridge prenait ça pour un doublon et laissait OrcaSlicer envoyer le fichier tout seul à la U1, sans la fenêtre de Bridge. Maintenant, l'envoi d'OrcaSlicer est toujours bloqué quand le fichier part vers l'imprimante, et la fenêtre de Bridge se rouvre.
- **Plus de message « Erreur Orca Slicer » quand Bridge prend la main** : après « Imprimer » → « Envoyer » ou « Envoyer & Imprimer », OrcaSlicer affichait « Échec du plugin… envoi direct d'OrcaSlicer annulé, c'est normal ». C'est la seule façon d'arrêter l'envoi d'OrcaSlicer, mais Bridge ferme maintenant cette fenêtre tout de suite (Windows). Une vraie erreur reste affichée.
- **Appli Android (essai)** : ta U1 et multiACE sur ton téléphone, au style de Bridge, basée sur U1 Home de Fabrice (AGPL-3.0). APK dans les pré-versions « 📱 Appli Android … (essai) » du dépôt (ce n'est pas le plugin, rien ne part sur Orca Cloud) ; présentée dans le README et la description Orca Cloud.
- Écran « Bienvenue » : la nouvelle option annoncée.
- Tests : 89 suites OK (nouvelle : nettoyage_test), plus les deux nouvelles doublon_test et erreur_muette_test (OK ; Windows simulé pour la fermeture de la fenêtre, vérifiée ensuite chez Dragg).

## 0.70.3 (18/12/2026)
- **« Avant de trancher » et « Dernières impressions » se déplient de nouveau en vue réduite** : un panneau resté en vue réduite (réglage d'avant la 0.69.0, quand il y avait le bouton « Réduire / Agrandir ») cachait toujours le contenu de ces deux cartes : le clic tournait la flèche, mais rien ne s'affichait. En vue réduite, elles sont maintenant repliées au départ et un clic les déplie. Vue normale : inchangée.
- Tests : 88 suites OK (nouvelle : depli_test).

## 0.70.2 (17/12/2026)
- **Envoi compressé, 3 à 4 fois plus rapide** : la U1 n'a que le Wi-Fi 2,4 GHz, et un gros G-code mettait plusieurs minutes à arriver (98 Mo à environ 0,25 Mo/s ≈ 6 min 30). Le fichier part maintenant zippé (format « .ufp ») : le Moonraker de la U1 le dézippe lui-même et ne lance l'impression qu'une fois le fichier prêt. Mesuré sur un export de 100 Mo : 29 Mo à envoyer au lieu de 100. Sur la U1, c'est exactement le même G-code.
  - Pour Lancer, Envoyer sans lancer et Mettre en file multiACE, dès 2 Mo.
  - Barre d'envoi : « Compression du fichier pour l'envoi », « Envoi compressé sur la U1 (98 → 29 Mo) », puis « La U1 décompresse… ». « ✕ Annuler » marche aussi pendant la compression.
  - Si la U1 refuse le fichier zippé ou ne le dézippe pas en entier, Bridge renvoie tout de suite le fichier normal (et envoie normalement à cette U1 pendant 1 h).
  - Options › Préparation : « Envoi compressé (plus rapide) », cochée par défaut.
- **Temps et vitesse de l'envoi** (Options › Préparation, cochée par défaut) : pendant l'envoi, la barre affiche la vitesse et le temps restant (« 9 / 28 Mo · 33 % · 0,25 Mo/s · reste 1 min 15 s ») ; à la fin, le message dit combien de temps l'envoi a pris (« Envoi compressé : 28 Mo en 1 min 52 s (0,25 Mo/s), 99 Mo sur la U1. »).
- Écran « Bienvenue » de la version : l'envoi plus rapide annoncé.
- Tests : 87 suites OK (nouvelle : envoi_zip_test, 138 vérifications ; le dézippage y est fait par le metadata.py du Moonraker de la U1, firmware 2.00).

## 0.70.1 (14/12/2026)
- **Sons rigolos par défaut** (Options › Alertes › Sons) : fin d'impression → **« Fanfare 8-bit »**, pause ou erreur → **« Trombone triste »**. Deux autres au choix : **« Ta-da ! »** et **« Boing boing »**. Ils sont fabriqués par le code de Bridge (aucun fichier audio dans le plugin) et écrits dans le dossier « sons » de Bridge la première fois qu'ils servent.
- **Toujours le choix** : pour chaque ligne (fin d'impression, pause ou erreur), une liste : les 4 sons de Bridge, « Son de Windows », « Mon fichier » (ton WAV ou MP3, comme en 0.70.0) ou **« Aucun son »**. Le choix est gardé tout de suite ; « ▶ Écouter » joue le son choisi. La case « Sons » coupe toujours tout.
- Un fichier choisi en 0.70.0 reste ton son. Le bouton « ↺ » est remplacé par la liste.
- Écran « Bienvenue » de la version : les sons rigolos annoncés.
- Tests : 86 suites OK (nouvelle : sons_test).

## 0.70.0 (14/12/2026)
- **Fenêtre d'alerte au premier plan** (Options › Alertes, cochée) : quand une U1 se met en pause, s'arrête sur une erreur ou que Klipper plante, une fenêtre « multiACE Bridge - Alerte » passe devant tout, même OrcaSlicer réduit, jusqu'à ce que tu cliques « J'ai vu ».
  - Nom de la U1, message de la U1, photo de la caméra au moment de l'alerte, fichier, avancement, couche, temps restant.
  - « Ouvrir le panneau de cette U1 » (la U1 passe partout, le panneau s'ouvre, OrcaSlicer revient devant), « Couper le son ».
  - Plusieurs alertes : une seule fenêtre, les autres en liste. Impression reprise ou Klipper revenu : l'alerte reste, marquée réglée, sans son.
  - « Aussi pour les fins d'impression » (décochée).
- **Sons** : un pour la fin, un pour une pause ou une erreur ; ton propre fichier WAV ou MP3 (« Choisir un fichier… », « ▶ Écouter », « ↺ »), sinon les sons de Windows. Le son d'erreur se répète toutes les 2 min tant que l'alerte est ouverte (option).
- **Avancement sur le bouton d'OrcaSlicer dans la barre des tâches** (option) : vert pendant l'impression, jaune en pause, rouge en cas d'erreur, clignote à une nouvelle alerte ; la bulle donne l'état de chaque U1.
- **« Ouvrir le panneau multiACE tout seul en cas d'erreur »** (option, décochée).
- **Plusieurs U1** : « Surveiller toutes mes U1 » (cochée) : les alertes et notifications viennent de chaque U1, pas seulement de celle affichée dans le panneau. Pastilles des U1 en haut des onglets « U1 » et « multiACE » : un clic change la U1 partout (onglets, panneau, fenêtre d'impression). Avec une seule U1, rien ne change.
- **Caméras figées pendant l'envoi** d'un fichier à cette U1 (panneau, onglet U1, caméra en grand) : elles prenaient une part du Wi-Fi de la U1 et ralentissaient l'envoi.
- **Relance du séchage vérifiée** : après une coupure de l'ACE en plein séchage, Bridge annonçait « séchage relancé » dès que multiACE acceptait la commande, même si l'ACE la refusait ensuite (sécheur encore en refroidissement). Maintenant il vérifie au bout d'une minute que l'ACE sèche, réessaie toutes les 2 min (5 essais), annonce « séchage relancé, l'ACE sèche » seulement quand c'est vrai, sinon « le séchage ne repart pas » avec « Relancer le séchage ».
- Options : nouvelle rubrique **« Alertes »** (« Me prévenir à la fin de l'impression » y passe), avec « Essayer une alerte d'erreur » et « Essayer une fin d'impression ».
- Tests : 85 suites OK (nouvelles : alertes_test, relance_test).

## 0.69.8 (13/12/2026)
- **Bouton « ✕ Annuler » pendant l'envoi** : dans la fenêtre d'impression, à côté de la barre de chargement, pendant la préparation du fichier et pendant l'envoi sur la U1 (Lancer, Envoyer sans lancer, Mettre en file multiACE). Un clic suffit.
  - Pendant l'envoi : Bridge arrête d'envoyer et coupe la connexion ; la U1 ne lance rien et ne garde pas le morceau reçu.
  - Pendant la préparation : la barre dit « Annulation : la préparation se termine, rien ne sera envoyé » ; ensuite rien n'est envoyé (ni fichier, ni préférences, ni file).
  - Une fois tout le fichier parti (« La U1 enregistre le fichier » / « démarre l'impression »), c'est trop tard : le bouton disparaît.
  - À la fin : « Envoi annulé : rien n'a été lancé sur la U1. » ; on peut relancer tout de suite.
- **Panneau : une U1 lente n'est plus une « mauvaise adresse »** : quand la U1 a déjà répondu et met seulement du temps (Wi-Fi faible, U1 occupée) ou ne répond plus un moment (redémarrage), le panneau affiche un voyant orange « répond lentement » et réessaie tout seul pendant une minute, sans ouvrir l'encadré « vérifie l'adresse » et sans effacer ce qu'il affiche. Après une minute sans réponse, ou si elle n'a jamais répondu, comme avant. Délai de lecture : 8 s au lieu de 4.
- **Panneau en pause pendant un envoi** à cette U1 (voyant orange « envoi en cours ») : ses lectures toutes les 2 s ralentissaient l'envoi sur un Wi-Fi faible. Il reprend tout seul à la fin.
- Tests : 83 suites OK (nouvelle : annuler_test).

## 0.69.7 (13/12/2026)
- **On voit d'un coup d'œil quelles têtes sont déjà calibrées** dans la fenêtre d'impression (« Au départ » › « Débit (PA) au départ ») : à côté du nom de chaque tête, une pastille **verte « ✓ Calibrée »** quand la bobine de sa voie a déjà un PA mémorisé pour la buse de cette tête, **rouge « ✗ Pas calibrée »** sinon (bobine sans PA, PA seulement pour une autre buse, ou pas de bobine liée). Mêmes couleurs que « Calibrer le débit » (0.69.5). Bulle : « Déjà calibrée pour cette buse : PA 0.0186 » ou « Pas encore calibrée pour cette buse ».
- **Liste repliée** (case « Débit (PA) au départ » décochée) : sous « n tête(s) chargée(s) au départ », une rangée de pastilles **● T1 ✓** (vertes) / **● T2 ✗** (rouges), de T1 à T4, puis **● →T2 ✓** (bord en pointillés) pour chaque bobine qui arrive pendant l'impression. Quand on coche la case, la rangée disparaît et chaque ligne garde sa pastille.
- Les bobines qui arrivent pendant l'impression ont la même pastille ; « PA mémorisé 0.0186 » s'affiche en vert ; « Calibrer avant » reste. Rien d'autre ne change (cases, mesure, envoi).
- Tests : 82 suites OK (nouvelle : pa_vu_test).

## 0.69.6 (12/12/2026)
Correction de l'[issue #53](https://github.com/Dragg30000/multiace-bridge/issues/53) (fustvmax-png, OrcaSlicer 2.5.1, multiACE 1.97, 1 ACE Pro).
- **Mode tête, impression sur les chargeurs latéraux avec « Pickup-Cleaning » activé** : elle était refusée (« le fichier préparé n'a pas la marque multiACE alors qu'il utilise les MMU : envoi annulé »). Le code de la U1 écrit `ACE_PICKUP_CLEAN HEAD=n` (nettoyage de la buse) après chaque prise de tête sans échange, y compris pour une tête du chargeur latéral ; comme aucune tête n'est chargée depuis un MMU, il n'écrit ni bloc de chargement ni marque. Bridge comptait cette ligne comme une demande aux MMU. Elle ne compte plus : l'impression part normalement.
- Inchangé : un fichier sans marque qui charge vraiment depuis un MMU (`ACE_SWAP_HEAD`, `ACE_BG_SWAP`, `ACE_LOAD_HEAD`, `ACE_CUT_HEAD`) ou qui garde un outil virtuel (T5 et plus) est toujours refusé.
- Tests : 81 suites OK (nouvelle : nettoyage_prise_test, avec le vrai code de multiACE 1.97 et 1.99).

## 0.69.5 (11/12/2026)
La 0.69.4 n'a pas eu de release : tout ce qu'elle apporte (logos seuls, clic droit, double-clic, nom des bobines) est dans celle-ci, voir plus bas.
- **« Calibrer le débit » en couleur** dans la fiche d'une bobine : **vert** quand la bobine a déjà un PA mémorisé pour la buse de sa tête (table des bobines de multiACE), **rouge** sinon ; gris, comme avant, sans bobine de la table sur la voie. La bulle dit « Déjà calibrée pour cette buse : PA 0.0320 » ou « Pas encore calibrée pour cette buse ». Même couleur dans le menu du clic droit.
- La buse de chaque tête (diamètre et type) est lue sur la U1 au plus une fois toutes les 2 minutes ; si elle ne se lit pas et que la bobine a déjà un PA, le bouton reste sans couleur.
- Tests : 80 suites OK (nouvelle : pa_couleur_test).

## 0.69.4 (11/12/2026)
La 0.69.3 n'a pas eu de release : ses logos et ses correctifs sont dans celle-ci (voir plus bas).
- **Boutons de la fiche en logo seul** (bobine, tête : Charger, Échanger, Décharger, Calibrer le débit, Tout décharger, Remise à zéro). **Laisse la souris sur un bouton : son texte s'affiche en bulle** (avec l'explication qu'il avait déjà). Au premier clic, le bouton s'élargit et affiche « Confirmer ? ». Les boutons du plateau et du séchage gardent leur texte à côté du logo.
- **Clic droit** sur une bobine ou une tête de la carte : un petit menu avec ses actions (logo + texte). Deux clics comme partout : le premier affiche « Confirmer ? », le second lance. Échap ou un clic ailleurs ferme le menu.
- **Double-clic** sur une bobine : sa fiche s'ouvre avec l'action principale prête (Charger dans la tête, Échanger, ou Décharger si elle y est déjà) ; un clic sur « Confirmer ? » pour lancer.
- **Nommer une bobine** : champ « Nom » en haut de la fiche ; Entrée ou « Enregistrer » l'enregistre dans la table des bobines de multiACE (une voie sans bobine de la table en reçoit une à ce nom). Le nom s'affiche dans le titre de la fiche.
- Tests : 79 suites OK (nouvelle : menu_icones_test).

## 0.69.3 (10/12/2026)
- **Logos sur les boutons du panneau** : un petit dessin devant Charger, Échanger, Décharger, Calibrer le débit, Modifier, Tout décharger, Remise à zéro, Lancer le séchage, et les boutons du plateau. Il reste pendant « Confirmer ? ».
- **Moins d'appels directs à Windows** : la langue « auto » vient du réglage régional de Windows lu par Python, puis des variables d'environnement ; la taille de l'écran (fenêtres réduites sur un petit écran) vient du panneau et de la fenêtre d'impression, gardée pour les fois suivantes. La notification Windows de fin d'impression reste.
- Petites différences : la langue « auto » suit maintenant le format régional de Windows (presque toujours la même que la langue de Windows ; sinon, choisis-la dans Options) ; tant que le panneau ou la fenêtre d'impression ne s'est pas ouvert une fois, les fenêtres gardent leur taille normale.
- Tests : 78 suites OK (nouvelle : correctifs_0693_test).

## 0.69.2 (09/12/2026)
La 0.69.1 n'a pas eu de release : tout ce qu'elle apporte (une seule interface, U1 sans multiACE, guide en 7 langues…) est dans celle-ci, voir plus bas. En plus, après les premiers essais :
- **Glisser-déposer à la souris** dans la fenêtre d'impression : la fenêtre d'OrcaSlicer ne lançait pas le glisser-déposer du navigateur (la souris sélectionnait du texte). Maintenant la pastille du filament suit la souris, la bobine visée s'allume, on lâche. Un clic sans bouger reste « choisir le filament, puis la bobine ».
- **Fiche d'une bobine plus légère** : un clic sur une bobine ouvre ses actions et le choix de la couleur ; matière, type, marque, bobine de la table, reste et calibration sont derrière « Plus d'options ». « Enregistrer / Annuler » apparaissent dès qu'on change quelque chose.
- **Plan impossible : plus de carte vide sans explication.** Les filaments qui ne sont sur aucune tête s'affichent au-dessus de la carte (« Filaments à placer », avec leur couleur et leur matière), à glisser sur une bobine. Un filament sans bobine de sa matière est grisé, avec le message « aucune bobine de cette matière dans les MMU : charge-en une, ou change la matière de ce filament dans OrcaSlicer et tranche à nouveau ». Quand tous les plans sont impossibles, la comparaison s'ouvre, et la raison donne la matière (« filament 3 (PETG) »).
- « Placer pas à pas » en bouton principal ; les MMU nommés « ACE_1 », « ACE_2 » par multiACE s'affichent « MMU 1 », « MMU 2 » ; dans le panneau, plus de traits des têtes vers les bobines (le badge « T1 » sur la bobine le dit).
- Tests : 77 suites OK (nouvelle : souris_fiche_test ; glisser_bobine_test fait un vrai glisser à la souris).

## 0.69.1 (09/12/2026, sans release : voir 0.69.2)
Les 0.67.11, 0.68.0 et 0.69.0 étaient des versions de test privées : tout ce qu'elles apportaient est dans celle-ci.

**Une seule interface, simple et complète** (plus de bascule « Simple | Complet ») :
- **Panneau** : le **reste de chaque bobine en couleur** (la partie utilisée est grisée, on voit toujours la couleur), le **numéro du slot**, **« T2 » sur la bobine qui est dans une tête**, et **six tuiles** avec icône sous la carte : Plateau (calibration, descente), Caméra (caméra, écran, relancer, caméra en grand), Bobines (« Mes bobines »), Historique, Séchage, Erreurs. Carte d'avancement compacte (Pause, Arrêter, caméra en grand sur une ligne). **Mode tête** : une colonne par tête avec sa source (MMU et ses slots, ou chargeur latéral).
- **Clic sur une bobine = fiche + éditeur** (plus de bouton « Modifier ») : couleur en un clic, matière et type en boutons, **curseur « Reste »** avec « Bobine neuve », et une **recherche intelligente** dans la table des bobines (couleur en français ou en anglais, marque, « #43 », « mmu 1 slot 2 », « stock », « plus de 500 g », dans n'importe quel ordre, avec ou sans accents). La fiche ne bouge plus pendant la saisie.
- **Fenêtre d'impression** en deux colonnes : les bobines à gauche avec **« Maintenant | Proposée par la U1 »** sur la même carte, le plan choisi par la U1 à droite avec **« Comparer les plans »**, puis Au départ (le détail d'une case n'apparaît que si elle est cochée), À la fin, Réglages de l'imprimante (repliés, avec un résumé).
- **Glisser un filament sur une bobine** de la carte de la fenêtre pour l'imposer (la bobine ne bouge pas, c'est la sélection qui change).
- **Bouton « Guide »** : le guide d'utilisation (PDF) **dans la langue du plugin** (7 langues ; anglais pour une autre langue).

**U1 sans multiACE** : le panneau montre l'impression, la caméra, l'écran, l'historique et les 4 têtes, avec **Charger / Décharger une tête** (la commande de la U1, `FEED_AUTO`, refusée pendant une impression) ; à l'export, la **fenêtre d'impression de Bridge** : la tête de chaque filament et ce que la U1 a dedans, calibrations du plateau et du débit, timelapse, déchargement à la fin, réglages de l'imprimante, Lancer ou Envoyer sans lancer. Option « Fenêtre d'impression de Bridge aussi sans multiACE » (décochée : OrcaSlicer envoie comme d'habitude).

**Aussi :**
- **Onglet « U1 »** dans OrcaSlicer (option, décochée par défaut) : la caméra en grand avec une étiquette par tête, la progression, et le résumé de la dernière impression avec une photo.
- **« Me prévenir à la fin de l'impression »** : notification Windows et OrcaSlicer à la fin, à l'annulation, en pause ou sur erreur (PC allumé avec OrcaSlicer ouvert).
- **« Ventilateurs du capot »** au départ de chaque impression (multiACE 1.99).
- **« MMU » et « slot »** partout, comme multiACE.
- **Espagnol, italien et japonais** : 7 langues. Textes qui restaient en français dans les autres langues corrigés ; dans « Ma U1 (buses vissées) », choisir « Haut débit » marche maintenant dans toutes les langues.
- **« Proposer une évolution »** : une page GitHub déjà remplie, que tu envoies toi-même.
- **multiACE 1.99** pris en charge (le mode multi passe par son planificateur par tête).
- Tests : 76 suites OK avec le vrai code de multiACE servi par une fausse U1, et une matrice de simulations : 1 à 4 MMU × mode multi et mode tête × 4, 8, 16, 20 couleurs × petit fichier et fichier de 100 Mo, plus une U1 sans multiACE. Pas encore vérifié sur une vraie U1 : charger / décharger sans multiACE, la fenêtre sans multiACE, la notification Windows, l'onglet « U1 ».

## 0.67.10 (07/12/2026)
La 0.67.9 était une version de test privée.
- **Nouveau : « Auto-refill : autre couleur permise »**, dans la fenêtre d'impression, rubrique « Réglages de l'imprimante », juste sous « Auto-refill de la U1 ». C'est l'option de la U1 « Autoriser l'auto-refill avec d'autres couleurs » (`SET_PRINT_PREFERENCES REPLENISH_IGNORE_COLOR`) : quand une bobine est finie et qu'aucune tête n'a la même couleur, la U1 prend une tête de même marque et même matière, de la couleur la plus proche. La case montre l'état enregistré sur la U1 et l'enregistre en un clic, comme sur son écran ; elle est cachée si la U1 ne connaît pas ce réglage. Le « Quad Replenish » de multiACE n'est pas concerné : il recharge toujours depuis une voie de même matière et même couleur.
- **Correction : fichiers restaurables avec la dernière pré-version 1.99 de multiACE.** Depuis le 6 décembre, multiACE écrit ses marques de restauration autrement : il compare le fichier fini avec l'export d'OrcaSlicer, une seule fois à la fin. Bridge attendait une fonction que multiACE a retirée : avec ce nouveau code, ses fichiers partaient sans marques (l'impression était la même, mais la U1 ne pouvait plus les remettre comme à la sortie d'OrcaSlicer). Les marques sont maintenant écrites avec les deux pré-versions 1.99 ; avec la nouvelle, elles ne coûtent presque plus de temps (fichier de 100 Mo : 24 s avec ou sans marques, contre environ deux fois plus avant).
- Texte de l'option « Fichiers restaurables » corrigé : la préparation ne prend deux fois plus de temps qu'avec la première pré-version 1.99.
- Avec multiACE avant 1.99 : rien ne change pour les marques.
- Textes en français, en anglais, en allemand et en chinois.
- Tests : 68 suites OK, avec le vrai code de multiACE servi par une fausse U1 (nouvelle : refill_couleur_test ; restauration_test avec les deux pré-versions 1.99).

## 0.67.8 (07/12/2026)
Version de correctifs. Les 0.67.0 à 0.67.7 étaient des versions de test privées.
- **Correction : tête « inconnu » ou impossible à charger après une fin de bobine.** Pour une tête alimentée par un ACE, l'état de multiACE donne la porte de l'ACE (la voie qui alimente la tête), pas le capteur de la tête ; en pause, multiACE la force même à « pleine ». Bridge croyait donc la tête encore chargée : « Charger » répondait « Déjà en place » et il fallait décharger dans le vide. Bridge lit maintenant le capteur de la tête (`filament_at_extruder`) quand multiACE le donne. Têtes manuelles et chargeurs latéraux : rien ne change.
- **Charger, échanger ou décharger une tête pendant une pause.** Avant, ces boutons étaient grisés dès que la U1 était en pause. Ils marchent maintenant, sauf pendant un échange de multiACE ou un « Tout décharger ». En pause, recharger la même bobine la décharge puis la recharge, et « Décharger » une tête vue vide est envoyé quand même. « Tout décharger », les calibrations et le homing restent refusés en pause.
- **Nouveau bouton « Remise à zéro »**, dans la fiche d'une tête, à côté de « Tout décharger », en deux clics. Il sert quand multiACE garde une fausse mémoire « tête → voie » (message « Unload jam », tête qu'on n'arrive plus à charger). C'est la remise à zéro conseillée par le README de multiACE : Bridge décharge toutes les têtes (`ACE_UNLOAD_ALL_HEADS`), vérifie par leur capteur qu'elles sont vides, puis efface la mémoire (`ACE_CLEAR_HEADS`). Si une tête reste pleine, Bridge s'arrête et n'efface rien. Ensuite : éteindre puis rallumer la U1, et recharger chaque tête. Refusé pendant une impression, une pause ou un échange, et quand une action de la file est en cours ; homing seulement si « Homing automatique » est coché.
- **Le G-code envoyé porte la date et l'heure.** Avant, chaque envoi s'appelait `<export>_multiACE.gcode` et remplaçait le précédent sur la U1. Maintenant : `<export>_multiACE_AAAA-MM-JJ_HH-MM-SS.gcode`, à l'heure du PC (deux envois dans la même seconde : `-2`, `-3`…). Si le nom de l'export a déjà une date, par exemple avec `{timestamp}` dans « Format du nom de fichier » d'OrcaSlicer, Bridge n'en ajoute pas une deuxième. Chaque envoi crée donc un nouveau fichier sur la U1 : « Supprimer » dans « Tout voir » permet de faire le ménage. L'envoi au Preflight web de multiACE garde le nom choisi par multiACE.
- **Sécurité.** L'interface web de multiACE n'a pas de mot de passe : un nom de bobine piégé pouvait glisser du code dans le panneau. Les textes lus chez multiACE sont maintenant nettoyés (ni « " < > », ni caractères de contrôle), les couleurs vérifiées, les guillemets échappés dans les quatre pages du plugin, et un nom de fichier piégé est refusé à la réimpression.
- Textes en français, en anglais, en allemand et en chinois.
- Tests : 67 suites OK, avec le vrai code de multiACE servi par une fausse U1 (nouvelles : pause_tete_test, failles_test, remise_zero_test, nom_horodate_test).

## 0.66.0 (06/12/2026)
- **La caméra en grand.** Un bouton ⤢ sur la caméra du panneau (ou un clic sur l'image) ouvre une grande fenêtre « Caméra de la U1 » : la caméra, l'état et les températures (buse, plateau, chambre), la lumière, la barre de progression du panneau (bande de couleurs, couche, reste, fin, Pause / Arrêter en deux clics), et sur le côté :
  - **Capot** : mode en cours, extraction, ventilateur intérieur, « Arrêter le capot » (seulement si un capot est branché) ;
  - **Réglages en direct** : vitesse, débit, ventilateur de pièce ;
  - **Babystep Z** : pas de 0,05 mm, total affiché.
- « Masquer les commandes » pour voir l'image en entier, ✕ ou Échap pour fermer ; fenêtre étroite : les commandes passent sous la caméra.
- Tout passe par les commandes d'impression de multiACE (`/api/print-control`, multiACE 1.90 et plus, capot depuis 1.91), avec ses garde-fous (valeurs bornées, ±0,5 mm de babystep par impression, lumière gardée pendant la détection IA) ; ses refus sont affichés. Plus ancien : la caméra et l'avancement seulement.
- Textes en français, en anglais, en allemand et en chinois.
- Tests : nouvelle suite grande_cam_test (fausse U1, panneau et fenêtre dans Chrome) ; 63 suites OK.

## 0.65.2 (04/12/2026)
- **Correction : « Envoi annulé : le fichier préparé n'a pas la marque multiACE ».** En mode tête, quand toutes les couleurs d'une impression sont déjà sur les chargeurs latéraux (plan « Comme chargé »), le code de la U1 n'a aucune tête à charger depuis un ACE : il n'écrit alors ni bloc de chargement automatique, ni sa marque. C'est normal (le Preflight web de multiACE imprime ce fichier tel quel), mais Bridge refusait de l'envoyer. Maintenant, un fichier sans marque part s'il ne demande rien aux ACE ; la fenêtre l'indique : « Aucune tête à charger depuis les ACE : l'impression utilise les bobines déjà sur les têtes ». Un fichier sans marque qui demande des échanges d'ACE reste refusé (préparation incomplète). Signalé sur Orca Cloud par schmiddi78.
- Textes en français, en anglais, en allemand et en chinois.
- Tests : nouvelle suite sans_marque_test (vrai code de multiACE 1.91, 1.97 et 1.99 en préparation, servi par une fausse U1).

## 0.65.1 (04/12/2026)
- **Prêt pour multiACE 1.99 : des fichiers « restaurables ».** À partir de la 1.99, multiACE ajoute à chaque fichier qu'il prépare des marques de restauration : des commentaires seulement, l'impression ne change pas. Grâce à elles, la U1 peut remettre un fichier déjà préparé comme à la sortie d'OrcaSlicer et le préparer à nouveau avec les bobines du moment, au lieu de le refuser. Les fichiers préparés par Bridge portent maintenant ces marques eux aussi : la réécriture de la U1, les préférences de lancement et les étapes de Bridge (flux sur les têtes cochées, maillage sur la zone imprimée, départ en douceur, déchargement à la fin) passent par le journal de la U1, comme le décrit multiACE.
- **Nouvelle option « Fichiers restaurables (multiACE 1.99 et plus) »** dans Options → Préparation de l'impression, cochée par défaut. Avec les marques, la préparation dans OrcaSlicer prend environ deux fois plus de temps (fichier de 100 Mo : 18 s → 37 s). Décochée : pas de marques, préparation aussi rapide qu'avant.
- **Un fichier déjà préparé par multiACE n'est plus ignoré à l'export** s'il porte ces marques : le code de la U1 le remet comme à la sortie d'OrcaSlicer, puis il est préparé à nouveau, et la fenêtre d'impression le dit. Un fichier modifié depuis est refusé avec un message clair.
- Correction : le message « À la fin, multiACE décharge T1… » retrouve sa ligne dans un fichier marqué.
- Avec multiACE avant 1.99 : rien ne change.
- Textes en français, en anglais, en allemand et en chinois.
- Tests : 61 suites OK, avec le vrai code de multiACE servi par une fausse U1 (nouvelle : restauration_test, avec le code de la pré-version 1.99 et un vrai export de 100 Mo).

## 0.65.0 (03/12/2026)
- **Arrêt d'urgence.** Un bouton rouge en bas du panneau, en mode Simple comme en Complet. Il faut deux clics (« Confirmer l'arrêt d'urgence ? ») ; sans second clic il se désarme en 4 secondes. La U1 s'arrête tout de suite, moteurs et chauffe coupés, et l'impression en cours est perdue. Un encadré propose ensuite **« Redémarrer le firmware »** pour relancer la U1.
- **Erreurs de la U1.** Un bouton à côté ouvre les dernières lignes d'erreur écrites par la U1 dans sa console, la plus récente d'abord, avec leur heure. Si Klipper n'est pas prêt, son message s'affiche en haut. Plus besoin d'ouvrir Fluidd pour comprendre une panne.
- **Supprimer un G-code.** Dans la fenêtre « Tout voir » des dernières impressions, un bouton « Supprimer » par fichier, en deux clics (« Supprimer définitivement ? »). Refusé pendant une impression. La suppression est définitive.
- Rappel de ce qui existait déjà : la liste des G-code de la U1 avec « Imprimer / Réimprimer », la pause, la reprise et l'arrêt dans la barre de progression, et le refus des actions (charger, décharger, calibrer, homing) pendant une impression, une pause ou un échange de bobine.
- Textes en français, en anglais, en allemand et en chinois.
- Tests : 60 suites OK, avec le vrai code de multiACE servi par une fausse U1 et un faux Moonraker (nouvelle : securite_test).

## 0.64.1 (03/12/2026)
- **La caméra revient toute seule.** Quand OrcaSlicer démarrait avant que la U1 soit prête, le panneau affichait « Caméra indisponible pour le moment. » et n'essayait plus jamais : il fallait masquer puis réafficher la caméra. Maintenant le plugin réessaie toutes les 5 secondes et l'image revient dès que la U1 répond. Un bouton **« Relancer la caméra »** sous le message relance tout de suite ; le même bouton est dans la ligne « Caméra et écran de la U1 » du mode Simple (il affiche aussi la caméra si elle était masquée). Même retour automatique pour l'écran de la U1.
- **La liste « Bobine » de la fiche d'une voie ressemble à « Mes bobines ».** Les bobines de la matière de la voie d'abord, rangées par famille de couleur (Noir et gris, Blanc et beige, Rouge et rose…), puis « Autres matières ». Chaque ligne : « Rouge · PLA 10 », matière et marque, poids restant, où elle est (« sur ACE 2, voie 4 », « sur cette voie », « en stock »), son numéro. Mêmes alertes : « presque vide », « sans nom », « même nom que #45 ».
- **« + Nouvelle bobine » en haut de cette liste**, juste après « Aucune (détacher) » : plus besoin de descendre tout en bas.
- « Mes bobines » : l'alerte « même nom que #45 » ne se coupe plus en deux lignes dans un panneau étroit.
- Textes en français, en anglais, en allemand et en chinois.
- Tests : 59 suites OK, avec le vrai code de multiACE servi par une fausse U1 (nouvelle : retouches_0641_test).

## 0.64.0 (03/12/2026)
- **« Mes bobines » : tout ton stock d'un coup d'œil, dans le panneau.** Nouveau bouton dans l'en-tête du panneau (et une ligne « Mes bobines » en mode Simple). L'écran lit la table des bobines de multiACE, la même que la page « Spools » de son interface web, et écrit avec les mêmes commandes.
  - **Rangement par couleur** (par défaut) : Noir et gris, Blanc et beige, Rouge et rose, Orange et jaune, Vert, Bleu et violet, Marron. Ou **par emplacement** (ACE 1, ACE 2, chargeurs de la U1, en stock), ou **par poids restant** (du plus vide au plus plein).
  - **Filtres** : par matière (PLA, PETG…), « Dans les ACE », « Presque vides ».
  - **Chaque bobine** : pastille et nom de couleur, son nom, matière et marque, où elle est (« ACE 2, voie 3 → T3 » ou « en stock »), poids restant avec sa barre.
  - **Alertes** : « presque vide » sous 60 g, « sans nom », « même nom que #31 » quand deux bobines portent le même nom.
  - **Clic sur une bobine** : changer son nom, corriger son poids restant (après une pesée), la poser sur une voie ou la remettre en stock, puis « Enregistrer ». Le PA mémorisé de la bobine est rappelé.
  - **« + Ajouter »** : une nouvelle bobine en stock (couleur, matière, marque, nom, poids).
  - Sécurités : une bobine notée sur une voie qui n'est pas vide n'est pas déplacée ailleurs (message clair) ; une bobine posée sur un chargeur de la U1 se change depuis la tête ; pas de suppression de bobine depuis le plugin.
- Avec une version de multiACE sans table des bobines, l'écran le dit et ne propose rien.
- Textes en français, en anglais, en allemand et en chinois.
- Tests : 58 suites OK, avec le vrai code de multiACE servi par une fausse U1 (nouvelle : bobines_test). Les écritures dans la table (nom, poids, voie, ajout) n'ont pas été essayées sur une vraie U1 par l'auteur des tests : elles envoient les mêmes commandes que la fiche « Modifier » d'une voie.

## 0.63.0 (02/12/2026)
- **Mode Simple ou mode Complet.** Deux façons de voir le plugin, à choisir une fois puis à changer quand tu veux (« Simple | Complet » en haut du panneau, « Mode simple / Mode complet » dans la fenêtre d'impression). Le choix est gardé et vaut pour le panneau et pour la fenêtre d'impression : avec Simple, la fenêtre s'ouvre en Simple après le tranchage. Les deux modes envoient exactement la même chose à la U1, seul l'affichage change.
  - **Simple** : dans le panneau, la carte des ACE et trois lignes (Plateau, Caméra et écran, Réglages). Dans la fenêtre d'impression, 3 étapes côte à côte : Bobines, Plan, Options ; le meilleur plan de la U1 d'abord, les autres repliés sous « Autres plans ». Avantages : l'essentiel au même endroit, moins de boutons, moins à lire. Inconvénient : moins de détails à l'écran (barres d'échanges, PA par tête, autres plans : à un clic).
  - **Complet** : tout est affiché, comme avant (tous les plans côte à côte, barres d'échanges, PA par tête, portée, toutes les icônes du panneau). Avantage : tout voir et tout régler. Inconvénient : plus chargé.
- **Écran « Bienvenue ».** Au premier lancement après une mise à jour, le panneau présente les deux modes avec une petite animation, leurs avantages et inconvénients, et tu choisis (ou « Garder le mode actuel »). Il ne revient qu'à la version suivante ; « Revoir l'animation » la rejoue.
- **La carte de la fenêtre d'impression se clique**, en Simple comme en Complet :
  - une **tête** : « Bobine de T3 », pour choisir la bobine de chaque filament de cette tête (quand la U1 accepte les bobines imposées) ;
  - une **bobine** : « Charger sur T4 » ou « Décharger T3 » (passe par la file du panneau, comme ses boutons). Pour une tête où la U1 ne reconnaît plus le filament : « Décharger », comme dans le panneau ;
  - un **ACE** : lancer ou arrêter son séchage (température et durée).
- **« Disposition proposée par la U1 »** sous la carte : le plan Optimisé de la U1 avec toutes les voies, son nombre d'échanges pendant l'impression, les gestes à faire numérotés sur une petite carte, et « Choisir cette disposition » puis « Placer pas à pas ». C'est une proposition de la U1 : compare ses échanges avec ceux de ton plan.
- **« Utiliser Marron (ACE 2, voie 1) »** dans l'alerte « couleur différente » : quand la bonne couleur est déjà dans une voie de la même tête, un bouton choisit cette bobine. Bonne couleur, rien à déplacer.
- **Le mode guidé devient une option** (Options → « Mode guidé »). **Désactivé** (par défaut) : la fenêtre d'impression s'ouvre directement dans ton mode, Simple ou Complet, sans bouton « Mode guidé ». **Activé** : elle s'ouvre en mode guidé, une question à la fois (le plan, les bobines, leur placement, les options), et le bouton « Mode guidé » reste dans la barre.
- Textes en français, en anglais, en allemand et en chinois.
- Les 0.61.x et 0.62.x n'ont pas été publiées seules : leurs nouveautés sont dans cette version.
- Tests : 57 suites OK, avec le vrai code de multiACE servi par une fausse U1 (nouvelles : light_test, tetes_clic_test, ideal_test, accueil_test, utiliser_test). Les clics charger / décharger / sécher n'ont pas été essayés sur une vraie U1 par l'auteur des tests : ils envoient les mêmes commandes que les boutons du panneau.

## 0.60.0 (01/12/2026)
- **« Toutes les têtes » pour le déchargement à la fin.** Dans la fenêtre d'impression, « À la fin » → « Décharger » a maintenant une case « Toutes les têtes » avant T1 à T4 (dès qu'il y a au moins deux têtes proposées). Cochée, elle coche toutes les têtes ; décochée, elle les décoche ; elle se met à jour quand tu coches une tête à la main (tiret quand seulement quelques-unes sont cochées). Ce qui part dans le fichier ne change pas.
- **« Avant de trancher » d'accord avec les noms de couleur.** Le panneau disait « Marron (filament 1) n'est dans aucun ACE » alors qu'une bobine Marron était dans un ACE, quand les deux codes couleur étaient un peu éloignés. Maintenant une bobine compte aussi quand elle porte le même nom de couleur que le filament (la plus proche si plusieurs). Simple affichage : le choix des bobines reste celui de la U1.
- **Tête « inconnu » : un message clair.** Quand la U1 voit du filament dans une tête sans savoir lequel, la fiche d'une bobine disait « T4 a déjà un filament inconnu ». Elle dit maintenant « T4 a un filament que la U1 ne reconnaît plus », ajoute « sans doute cette bobine » quand c'est la seule bobine des ACE qui va vers cette tête, et explique quoi faire : décharger puis recharger la tête.

## 0.59.1 (30/11/2026)
- **multiACE 1.97** (pré-version de decay71) : ses nouveautés apparaissent dans la fenêtre d'impression et le panneau. Avec une version plus ancienne, rien ne change.
  - **Bobines verrouillées** contre l'éjection (dans multiACE : fenêtre de la bobine, bouton « Eject ») : un petit cadenas sur leur voie, dans la carte de la fenêtre d'impression et dans le panneau. Le plugin ne pose ni n'enlève de verrou.
  - **« Ne pas déplacer les bobines verrouillées »** : une case au-dessus des plans quand une bobine est verrouillée et qu'il y a plus d'un plan. C'est le réglage de multiACE, gardé sur la U1 et partagé avec son Preflight web : un clic l'enregistre et la U1 recalcule ses plans.
  - **Sous-type différent** : une alerte quand le profil de filament d'Orca et la bobine choisie ont deux sous-types connus différents (Silk, Matte, Support…). La U1 ne refuse pas : le plugin prévient seulement.
  - **Cases « Au départ » gardées sur la U1** (calibration du plateau, débit (PA), timelapse), partagées avec le Preflight web de multiACE et son plugin multiACE+.
  - **« non définie »** au lieu de « vide » pour une voie occupée dont la matière n'est pas connue.
- **PA mesuré au départ gardé sur la bobine.** Avec « Débit (PA) au départ », dès que la U1 a fini la mesure, le plugin lit le PA de chaque tête et l'écrit sur la bobine liée à sa voie (commande ACE_SPOOL_PA de multiACE), si multiACE ne l'a pas déjà fait. Le panneau dit ce qui a été gardé (« PA mesuré au départ gardé sur la bobine #44 (T2, 0.4 mm standard) : 0.0321 ») ou pourquoi pas ; dans la fenêtre, sous chaque tête, ce qui arrivera à son PA. **OrcaSlicer doit rester ouvert jusqu'à la première couche.**
- **L'heure dans la barre de progression** : temps écoulé, temps restant dès le début (durée estimée par la U1 pour le plan envoyé, sinon celle du trancheur, puis l'avancement réel) et heure de fin (« fin vers 19:48 », « fin demain vers … »), aussi sur les cartes des autres U1.
- **La bonne bobine pour chaque couleur** au placement pas à pas : toutes les paires filament / bobine sont classées ensemble (rapprochement de la U1, puis écart de teinte). Une bobine or ne part plus sur le filament jaune. « Doré » dans les noms de couleur.
- **Un seul nom par filament** dans la fenêtre : celui du plugin, comme dans l'en-tête ; celui de la U1 entre parenthèses quand il désigne une autre couleur (« Marron (« Gray » pour la U1) ») : c'est ce nom que la U1 compare aux bobines.
- **« filament inconnu »** au lieu de « Gris » pour une tête où la U1 voit du filament sans savoir lequel.
- **Mode tête** : choisir une bobine à la main fait passer la fenêtre sur « Comme chargé », le seul plan qui utilise ces choix ; « Revenir au choix de la U1 » ramène au plan d'avant.
- **« Plateau vide ? »** : la calibration du plateau se confirme en regardant une photo du plateau prise par la caméra de la U1 ; les boutons armés restent lisibles sous la souris.
- **Air-Print Detection** : la description dit ce que fait multiACE (pause sur un bouchon ou quand l'extrudeur mâche le filament ; l'impression dans le vide n'est pour l'instant que notée dans le journal).
- Textes en français, en anglais, en allemand et en chinois.
- Les 0.58.x et 0.59.0 n'ont pas été publiées seules : leurs nouveautés sont dans cette version.
- Tests : 51 suites OK, avec le vrai code de multiACE 1.94 et 1.97 servi par une fausse U1 (nouvelles : plateau_vide_test, airprint_test, multiace197_test, bobine_proche_test, temps_test, pa_depart_test, noms_test).

## 0.57.2 (30/11/2026)
- La description du plugin dans le gestionnaire de plugins d'OrcaSlicer est à jour, en anglais puis en français (celle d'avant, en français seulement, datait d'avant la 0.45).
- Rien d'autre ne change dans le plugin.
- Première version publiée sur Orca Cloud directement depuis GitHub : la release envoie le fichier, la version, ses notes et la description.
- Tests : 8 suites OK (dont refonte_ui_test, qui lit maintenant l'en-tête du plugin : version, auteur, description). Seul l'en-tête change.

## 0.57.1 (30/11/2026)
- **Dernières impressions.** Dans le panneau, sous « Descendre le plateau », la carte « Dernières impressions » montre les 4 derniers fichiers de la U1 : la vignette, le nom, la date (« aujourd'hui 15:19 », « hier »…), la durée, l'état (terminée, annulée, erreur, interrompue, jamais imprimé), le nombre d'impressions et les couleurs de la dernière impression. Elle se replie comme les autres cartes.
  - **Les bobines vérifiées.** Pour chaque fichier, Bridge compare les voies et les couleurs notées par multiACE à sa dernière impression avec les bobines des ACE maintenant (teinte proche acceptée, comme le placement) : « ✓ Bobines en place », ou « 2 bobines à remettre en place » avec le détail (« Jaune → ACE 2, voie 3 », ce qu'il y a maintenant dans cette voie, et dans quelle voie se trouve la bobine). « Bobines non vérifiables » quand multiACE n'a rien noté (fichier jamais imprimé, impression lancée sans multiACE).
  - **Réimprimer** : deux clics, puis la file du panneau. Le fichier repart tel qu'il est sur la U1, par multiACE : rien à réexporter, ni Preflight ni réécriture. Juste avant de partir, Bridge relit la U1 : fichier disparu, refusé ; bobines déplacées, refusé, et le bouton devient « Réimprimer quand même ». Refusé aussi pendant une impression ou une pause.
  - « Imprimer » pour un fichier jamais imprimé ; « Plus sur la U1 », grisé, pour une impression dont le fichier a été supprimé. L'étoile : les favoris de multiACE, gardés sur la U1 (les mêmes que dans son interface web).
- **Fenêtre « Impressions de la U1 ».** « Tout voir » ouvre tous les G-code de la U1, même ceux jamais imprimés, un par ligne avec sa dernière impression : filtres Tous / Favoris / Déjà imprimés / Jamais imprimés, recherche, bouton pour relire la liste, mêmes vérifications et mêmes boutons que le panneau. Pas de bouton pour supprimer un fichier.
  - La liste est relue au plus toutes les 45 s, et tout de suite après une réimpression, une étoile ou « Relire ». Avec une version de multiACE qui ne donne pas son historique, le panneau le dit.
- **Rappel « PC allumé ».** En orange, « Le PC doit rester allumé (pas en veille) avec OrcaSlicer ouvert. » sur tout ce qui part du PC : le garde-fou (options et réglages de départ), le séchage de plus de 10 h (au choix de la durée, sous la barre et dans la bulle) et la file d'actions du panneau quand des actions attendent. Rien là où le PC n'est pas utile : le séchage auto (fait par multiACE sur la U1), « Décharger à la fin » (dans le fichier envoyé), la file d'impression de multiACE.
- **Icône de l'onglet.** OrcaSlicer garde les images par nom de fichier jusqu'à sa fermeture : après la mise à jour 0.55.0, l'onglet pouvait garder l'ancienne icône. Le nom du fichier de l'icône change maintenant avec l'icône. Redémarre OrcaSlicer une fois, avec une seule copie du plugin activée.
- Textes en français, en anglais, en allemand et en chinois.
- Les 0.56.0 et 0.57.0 n'ont pas été publiées seules : leurs nouveautés sont dans cette version.
- Tests : 44 suites OK avec le code de multiACE 1.91 (nouvelles : historique_test, avec une fausse U1 : bobines en place, déplacées ou absentes, réimpression refusée puis « quand même », favoris, la carte et la fenêtre dans les 4 langues ; rappel_pc_test). Pas encore essayée dans OrcaSlicer ; la réimpression n'a pas encore relancé de vraie impression.

## 0.55.0 (29/11/2026)
- **Les gestes joués sur la carte.** Dans la fenêtre guidée, à l'étape « Placer », la carte joue les gestes l'un après l'autre avant de commencer : la flèche se trace, la bobine glisse le long de la flèche jusqu'à sa voie (sa voie de départ s'efface), une nouvelle bobine descend dans sa voie, celle à sortir part le long de la flèche orange. Le geste joué est surligné dans la liste ; pour finir, « Après les gestes » montre les bobines du plan.
  - Elle se joue en arrivant à l'étape, et de nouveau quand on y revient ou que les gestes à faire changent ; « Pause », « Reprendre », « Revoir les gestes ».
  - En mode tête, la carte (plus large, avec les chargeurs latéraux) est au-dessus de la liste.
  - Si le système demande moins d'animations, rien ne bouge seul : « Voir les gestes » les montre un par un.
  - Le placement pas à pas ne change pas, avec « Décharger Tn » quand une tête est chargée depuis la voie à vider.
- **« Mode guidé » dans la barre.** Dans la fenêtre avancée, « Mode guidé » est un bouton de la barre du bas (il n'est plus dans le menu ⋯).
- **« Regarder la U1 » : juste l'œil**, dans toutes les barres ; la bulle dit ce qu'il ouvre.
- **« Descendre le plateau »** dans le panneau, sous « Calibration du plateau » : de 10 mm, de 50 mm ou tout en bas (par défaut), deux clics pour confirmer, puis la file d'attente.
  - Le plugin lit la hauteur du plateau et sa course sur la U1 : jamais vers le haut, jamais à moins de 5 mm du bas, à la vitesse des mouvements en Z de multiACE.
  - Jamais de homing automatique pour ce bouton, même avec l'option cochée : sur la U1, le homing fait remonter le plateau jusqu'au capteur de la tête, et une pièce posée dessus pourrait toucher la buse. Si la U1 ne connaît pas la hauteur du plateau, un message le dit, avec « Faire le homing puis reprendre ».
  - Refusé pendant une impression ou une pause.
- **La barre de progression garde ses couleurs quand on relance OrcaSlicer.** La bande des couleurs et des échanges d'une impression envoyée revient au retour dans OrcaSlicer (avant : une barre générique). Elle est gardée à côté des réglages : elle reste aussi après une mise à jour du plugin.
- **Nouvelle icône** de l'onglet « multiACE » d'OrcaSlicer : le nouveau logo (l'ACE, le pont de filament et Munch).
- **Munch-3MF.** L'animation de lancement porte le nom de la mascotte, Munch-3MF (avant Mange-3MF), comme le plugin de conversion des 3MF.
- Nouvelle vidéo de démo dans le README : de « Guidé ou Avancé » jusqu'à Munch-3MF qui mange le G-code (en anglais, et en français dans `presentation`).
- Textes en français, en anglais, en allemand et en chinois.
- Tests : 42 suites OK avec le code de multiACE 1.91 (nouvelles : gestes_test, qui vérifie aussi « Décharger Tn » dans le placement pas à pas ; plateau_test, avec une fausse U1 ; bande_test, deux copies du plugin et un redémarrage). Pas encore essayée dans OrcaSlicer ; « Descendre le plateau » n'a pas encore bougé de vrai plateau.

## 0.54.1 (29/11/2026)
- **Mode guidé.** À l'ouverture de la fenêtre d'impression, une question : **Guidé** ou **Avancé**. Guidé pose une question à la fois, avec Retour / Suivant et les étapes cliquables en haut :
  1. Tes bobines (quand multiACE propose les deux portées) : les garder où elles sont, ou pouvoir en déplacer et en ajouter ;
  2. Le plan : une carte par plan avec sa phrase, la durée, les échanges et la purge ; le plus rapide est signalé ; un plan impossible est grisé avec la raison ;
  3. Les bobines du plan : la carte des têtes, ce qu'il y a à faire, « Modifier les bobines ». Après une bobine modifiée, les chiffres sont recalculés, avec « Avant tes choix » pour comparer ;
  4. Placer (s'il y a des bobines à bouger) : les gestes dans l'ordre, puis « Placer pas à pas » ;
  5. Options : au départ, à la fin, réglages de l'imprimante (repliés), et les boutons d'envoi.
  - Une phrase explique chaque étape, pour une première fois. **Avancé** est la fenêtre d'avant, inchangée.
  - Case « Se souvenir de ce choix » ; sans elle, la question revient à chaque impression. Le choix se change aussi dans les Options (« Fenêtre d'impression »), avec « Mode avancé » en haut du guide et « Mode guidé » dans le menu ⋯.
- **Une flèche pour chaque geste.** Dans le placement pas à pas, la carte montre le geste en cours : flèche d'une voie à l'autre pour une bobine déplacée (comme avant), flèche verte qui descend dans « pose-la ici » pour une nouvelle bobine, flèche orange pour une bobine à sortir ; depuis un chargeur latéral, la flèche part du chargeur.
- **Revenir en arrière.** À côté de « C'est fait », **Revenir en arrière** annule le dernier geste coché, puis le précédent. La U1 reprend ce que ce geste avait changé : l'étiquette du slot (couleur, matière, marque) et la bobine de la table multiACE. Rien à remettre pour une bobine RFID ; refusé pendant une impression.
- **Options dans leur fenêtre.** Le bouton Options du panneau ouvre une fenêtre à part : la langue, tes U1 (avec **Tester**), toutes les options et l'état de l'étape Preflight du profil. « Enregistrer » applique tout de suite. Au premier lancement, la même fenêtre s'appelle « Réglages de départ ».
- **Déchargement à la fin : une case par tête.** On coche les têtes à décharger après l'impression : une, deux, trois ou toutes. Le choix est gardé pour la fois suivante.
- **Fenêtres à la taille de l'écran.** Sous Windows, la fenêtre d'impression, les Options et les fenêtres multiACE sont réduites sur un petit écran (échelle d'affichage comprise) et restent redimensionnables. Ascenseur plus visible ; quand la page dépasse, « ↓ Fais défiler pour voir la suite » au-dessus de la barre du bas.
- Les textes de la 0.54 sont en français, en anglais, en allemand et en chinois.
- Les 0.53.0 et 0.54.0 n'ont pas été publiées seules : leurs nouveautés sont dans cette version.
- Tests : 39 suites OK avec le code de multiACE 1.91. Nouvelles : options_test, retour_test, guide_test, ecran_test et fleches_test. Mode guidé ouvert dans OrcaSlicer avec une U1 (multiACE 1.94) ; le retour arrière et les flèches n'ont pas encore servi sur une vraie U1.

## 0.52.0 (28/11/2026)
- **Plusieurs U1.** Le plugin gère jusqu'à 8 U1, avec les noms que tu leur donnes.
  - Panneau : une puce par U1 en haut (état, avancement, « en pause » ou « hors ligne ») ; un clic change la U1 affichée (bobines, têtes, actions, caméra, écran). Chaque autre U1 qui imprime a sa carte : nom, avancement, bande des couleurs, **Pause** / **Reprendre** et **Arrêter** pour elle seule. Un bouton caméra sur la puce et sur la carte de chaque autre U1 affiche sa caméra dans sa carte, sans changer de U1 affichée. Les autres U1 sont relues en parallèle, au plus toutes les 3,5 s.
  - Envoi : la U1 dont l'adresse est celle du profil imprimante d'OrcaSlicer, sinon la dernière U1 choisie pour ce profil, sinon la U1 affichée. Dans la fenêtre d'impression, **Imprimer sur** permet de changer (le choix reste visible quand l'en-tête est réduit) : l'analyse est refaite avec les bobines de l'autre U1, et le choix est gardé pour ce profil.
  - File d'attente, garde-fou et séchage long : chaque U1 a les siens. Chaque action de la file garde sa U1 ; plans de séchage dans un fichier par U1 ; messages et notifications avec le nom de la U1 ; « Relancer le séchage » sur la bonne U1. L'autorisation réseau est demandée au chargement pour toutes les U1.
  - Avec une seule U1 : rien ne change. L'ancien réglage (une seule adresse) devient une liste d'une U1, et une adresse changée reste la même U1 (nom, buses et choix d'envoi suivent).
- **Réglages de départ.** Au premier lancement de la 0.52 (installation ou mise à jour), une fenêtre règle tout : la langue ; tes U1 (nom, adresse, bouton **Tester** qui donne la version de multiACE ou la raison de l'échec) ; la préparation de l'impression ; ce qui se passe pendant l'impression ; le panneau. Chaque option dit ce qu'elle fait. Après une mise à jour, la fenêtre ne revient que si la version apporte une nouvelle option, marquée « Nouveau ». Elle se rouvre depuis les options du panneau (« Réglages de départ… ») ; changer la langue la rouvre dans cette langue, sans perdre la saisie.
- Les textes de la 0.52 sont en français, en anglais, en allemand et en chinois.
- Tests : 34 suites OK avec le code de multiACE 1.91. Nouvelle : plusieurs_test (deux fausses U1 avec le vrai code multiACE : U1 visée par un export, « Imprimer sur », panneau avec deux U1 dans Chrome, pause et arrêt sur la bonne U1, garde-fou et séchage par U1, réglages de départ). Pas encore essayée avec deux vraies U1.

## 0.51.0 (28/11/2026)
- **Barre de progression de l'impression dans le panneau.** Pendant une impression ou une pause, une carte en haut du panneau montre l'avancement avec les couleurs du plan envoyé (la partie à venir est assombrie), un repère au-dessus de la barre pour chaque échange de bobine, la couche, le temps restant estimé (au survol : le temps écoulé) et le prochain échange (vers quel pourcentage, sur quelle tête, quelle couleur). Boutons **Pause** / **Reprendre** et **Arrêter** (l'arrêt se confirme d'un deuxième clic) : plus besoin de garder l'écran de la U1 ouvert. Un bouton de la barre d'outils du panneau masque ou réaffiche la carte.
  - L'avancement est celui de la U1 (M73 du fichier, sinon la position dans le fichier), lu sur Moonraker toutes les 4 s. Pause, reprise et arrêt passent par multiACE, comme son interface web : pendant un échange de bobine, la commande attend la fin de l'échange, et le panneau le dit. Avant multiACE 1.90 : par Moonraker.
  - Les couleurs et les échanges viennent du plan envoyé depuis la fenêtre d'impression (gardés pour les 12 derniers fichiers, aussi après un redémarrage d'OrcaSlicer). Impression lancée ailleurs : barre simple.
- **Barre de chargement de l'envoi.** Après « Lancer l'impression », « Envoyer sur la U1 sans lancer » ou « Mettre en file multiACE », la fenêtre montre où en est l'envoi : la préparation du fichier par le code de la U1 (durée estimée d'après les envois précédents sur ce PC), l'envoi sur la U1 en Mo, puis la U1 qui démarre l'impression ou enregistre le fichier. On ne croit plus que la fenêtre a planté.
- **Allemand et chinois.** Le plugin est aussi en allemand et en chinois simplifié, les langues de multiACE, avec ses mots (Spule, Kopf, Slot… ; 料盘, 换料, 工具头…) : panneau, fenêtre d'impression, notifications. En automatique, il suit la langue de Windows ; sinon ⚙ Options → Langue.
- **Correctif.** Le titre de la fenêtre d'impression clignotait quand on la faisait défiler juste sous le haut : WebView2 recalait le défilement à chaque changement de taille de l'en-tête.
- Têtes du panneau : un nom de couleur long n'est plus coupé au milieu.
- Les 0.49.1, 0.50.0 et 0.50.1 n'ont pas été publiées seules : leurs nouveautés sont dans cette version.
- Tests : 33 suites OK avec le code de multiACE 1.91. Nouvelles : progres_test (avancement, pause, arrêt, carte du panneau dans Chrome), chargement_test (barre de chargement) et langues_test (dictionnaires, notifications, panneau et fenêtre dans Chrome en allemand et en chinois).

## 0.49.0 (27/11/2026)
- **L'en-tête reste en vue.** Dans la fenêtre d'impression, dès que tu fais défiler, l'en-tête se réduit et reste en haut : l'aperçu aux couleurs de tes bobines, le total, les changements d'outil et la liste des filaments restent visibles. En haut de la fenêtre, il reprend sa taille.
- **Matière sur chaque bobine.** La carte des voies affiche la matière de chaque bobine (PLA, PETG…). Elle passe en rouge quand ce n'est pas celle du filament que la bobine imprime ; au survol, la fenêtre dit laquelle était attendue.
- **Pas de mélange de matières.** « Choisir les bobines moi-même » ne propose plus que les bobines de la matière du filament, comme le Preflight web de multiACE. Les autres sont listées en grisé, avec la raison. Avant, en mode multi, la fenêtre laissait choisir une bobine d'une autre matière (par exemple du PETG pour un filament PLA), et multiACE refusait seulement au lancement (« material mismatch »).
  - Si une bobine choisie change de matière sur la U1, une alerte rouge le dit en haut. « Lancer l'impression », « Mettre en file multiACE » et « Envoyer sur la U1 sans lancer » restent bloqués tant que la bobine n'est pas changée.
  - Pour imprimer un filament dans une autre matière : change sa matière dans Orca et retranche ; la bobine sera proposée, avec les bonnes températures.
- **Panneau : croix sur le message.** Le message du panneau (par exemple « Étape … ajoutée au profil ») se ferme d'un clic sur sa croix, une fois lu.
- Tests : 30 suites OK avec le code de multiACE 1.91. Nouvelle : matiere_test (vrai code multiACE sur une fausse U1, fenêtre et panneau dans Chrome en français et en anglais : matières sur la carte, choix limité à la matière, bobine changée en PETG, en-tête réduit, croix du message).

## 0.48.0 (27/11/2026)
- **multiACE 1.94 : « Bobines chargées » ou « Toutes les voies ».** Avec la 1.94 (pré-version), la U1 calcule ses plans par tête aussi en mode multi, et propose deux façons de faire les plans Optimisé, Par couche et Moins de mélange. La fenêtre d'impression montre le même choix que le Preflight web de multiACE, au-dessus des plans :
  - **Bobines chargées** (par défaut, comme dans multiACE) : les bobines restent où elles sont. Au besoin, une couleur prend la bobine la plus proche sur sa tête, et la fenêtre le signale.
  - **Toutes les voies** : la U1 propose où poser les bobines ; il peut falloir en déplacer (« Placer pas à pas »).
  L'impression utilise le même choix que l'aperçu, et le choix est gardé d'une fenêtre à l'autre. « Comme chargé » ne change pas.
- Les raisons « impossible avec les bobines chargées » de la 1.94 sont traduites.
- Avec multiACE 1.91 et avant, rien ne change.
- Vérifié avec le code de multiACE 1.94 sur une fausse U1, pas encore sur une vraie U1.
- Tests : 29 suites OK avec le code de multiACE 1.91. Nouvelle : portee_test (code de multiACE 1.94 : rapport, impression avec la même portée, options de départ, envoi sans lancer ; fenêtre dans Chrome en français et en anglais).

## 0.47.1 (27/11/2026)
- **« Panneau multiACE » dans sa propre fenêtre.** Dans « Regarder la U1 », le panneau multiACE était intégré dans un cadre de la fenêtre d'impression, et l'interface de multiACE n'y démarrait pas dans OrcaSlicer (« The multiACE web UI did not start »). C'est maintenant un bouton qui ouvre la vue compacte de multiACE dans sa propre fenêtre, chargée en entier comme l'onglet multiACE. L'écran et les caméras restent dans la vue.
- Description Orca Cloud raccourcie sous la limite de 10 000 caractères.
- Tests : 28 suites OK avec le code de multiACE 1.91.

## 0.47.0 (27/11/2026)
- **La fenêtre d'impression suit la U1.** Tant qu'elle est ouverte, le plugin relit les bobines de la U1 toutes les 3 s. Une bobine posée, retirée ou changée : la fenêtre est recalculée par le code de la U1 et le dit (« Bobines changées sur la U1 : la fenêtre est à jour. »). Tes choix encore valables restent : plan, cases cochées, bobines imposées encore en place. Pas de relecture pendant un envoi ni pendant le placement pas à pas ; elle s'arrête une fois l'impression lancée ou la fenêtre fermée. Une erreur pendant une relecture n'affiche rien et n'envoie rien au Preflight.
- **Grammes purge comprise.** Avec l'estimation de la U1 (multiACE 1.90+), chaque couleur affiche ce qu'il faut, purge comprise (au survol : impression + purge), et le total le dit. Sur la carte, chaque bobine utilisée affiche ce qu'il faut et ce qui lui reste (« 23 g / 500 g »), en rouge si elle ne suffit pas. L'alerte « Pas assez de filament » compte aussi la purge. Sans estimation (multiACE avant 1.90) : les grammes d'OrcaSlicer, comme avant.
- **Regarder la U1.** Un bouton de la fenêtre, aussi pendant le placement pas à pas, ouvre :
  - l'écran tactile de la U1 : un clic touche l'écran, glisser fait défiler (firmware Extended avec « Remote Screen ») ;
  - sa caméra, ou une par onglet si multiACE en liste plusieurs (multiACE 1.90+), avec l'interrupteur de la lumière ;
  - le panneau multiACE.
  Échap ou un clic à côté ferme la vue.
- **Couleurs identiques sur l'aperçu.** Quand deux filaments du projet ont la même couleur, un « ! » sur la vignette le signale : l'aperçu repeint ne peut pas les séparer. Le fichier n'est pas touché.
- **Envoi plus léger pour la U1.** « Lancer l'impression » envoie le fichier préparé directement à Moonraker sur la U1, comme le Preflight web de multiACE. Avant, il passait par multiACE, qui chargeait tout le fichier en mémoire (souvent 100 Mo et plus) avant de le renvoyer à Moonraker. Si la U1 garde le fichier sans lancer l'impression, la fenêtre le dit.
- Comprend le correctif de la 0.46.3 (marque de multiACE cherchée dans le 1er Mo du fichier préparé).
- Idées vues dans le plugin multiACE+ 1.95 de decay71 (test interne, qui demande multiACE 1.94) ; ici, elles marchent avec multiACE+ 1.90 et 1.91.
- Tests : 28 suites OK avec le code de multiACE 1.91. Nouvelle : vue_test (fenêtre sur une fausse U1, dans Chrome, en français et en anglais : relecture des bobines, grammes, « Regarder la U1 », couleurs identiques).

## 0.46.3 (27/11/2026)
- **Correctif : envoi annulé à tort, « le fichier préparé n'a pas la marque multiACE ».** Avant d'envoyer, le plugin vérifie que le fichier préparé porte la marque de multiACE. Il ne la cherchait que dans les 64 premiers Ko du fichier. Or multiACE l'écrit juste avant la 1re couche, après les vignettes d'aperçu et le G-code de démarrage. Avec un aperçu lourd (modèle détaillé, beaucoup de couleurs), elle tombait plus loin, et la fenêtre annulait l'envoi d'un fichier pourtant bon. Le plugin la cherche maintenant dans le 1er Mo (multiACE lui-même lit 512 Ko). Rien d'autre ne change.
  - Avec la 0.46.2, pour contourner : menu ⋯ → « Ouvrir dans le Preflight multiACE ».
- Tests : 27 suites OK avec le code de multiACE 1.91. Nouvelle : marque_test (vrai export de la U1 avec un aperçu plus lourd, préparé par le vrai code multiACE : marque à 93 Ko, puis à 411 Ko).

## 0.46.2 (27/11/2026)
- **multiACE+ 1.91 : options « Au départ » envoyées avant l'impression.** Depuis multiACE 1.90.2, le Preflight de la U1 ne met plus la calibration du plateau, la calibration du flux (PA) et le time-lapse en ligne dans le fichier : une impression en cours ne peut plus les changer (avec le firmware 2.0 de la U1, elle était annulée, erreur 531). Il met une marque en tête du fichier. Pour « Imprimer », le plugin envoie maintenant ces options à la U1 juste avant de lancer l'impression, comme le Preflight web de multiACE. Sans cela, elles n'étaient plus appliquées avec multiACE 1.90.2 et 1.91.
  - Si la U1 les refuse, l'impression n'est pas lancée et la fenêtre dit pourquoi.
  - « Envoyer sans lancer » dit de les choisir sur l'écran de la U1 au lancement, ou de passer par « Mettre en file multiACE ».
  - Rien ne change avec multiACE 1.90.1 et avant.
- Tests : 26 suites OK avec le code de multiACE 1.91 et avec celui de la 1.90.1. Le plugin est vérifié avec le code de chaque version de multiACE, de 1.25b à 1.91.

## 0.46.1 (26/11/2026)
- **Aperçu plus vif.** Dans la fenêtre d'impression, la vignette repeinte aux couleurs des bobines est plus proche des bobines. Un projet noir, gris ou blanc repeint d'une couleur n'est plus terne : leur clarté est mesurée sur la vignette (le noir d'Orca n'est pas une ombre). Les couleurs sont rendues avec moins de blanc que la vignette d'Orca. Quand aucune couleur ne change, la vignette d'origine reste affichée.
- Tests : 26 suites OK.

## 0.46.0 (25/11/2026, publiée avec la 0.46.1)
- **Séchage auto selon l'humidité (ACE 2 Pro).** Le séchage auto de multiACE (déjà dans la 1.90) se règle depuis le panneau. Visible seulement si un ACE 2 Pro est détecté ; sans lui, rien ne change. Un bouton « Auto » sous « Sécher » ouvre les réglages de chaque ACE :
  - ACE 2 Pro : il démarre au-dessus d'un taux d'humidité, s'arrête sous un autre, à la température choisie. Les seuils qui se croisent ne sont pas proposés.
  - ACE Pro : il n'a pas de capteur. Il suit l'humidité de l'ACE 2 Pro choisi, à sa propre température, et continue de 0 min à 4 h après lui.
  Chaque changement part tout de suite, aussi pendant une impression. C'est multiACE qui sèche, sur la U1, même OrcaSlicer fermé ; par défaut pas pendant une impression. Un cycle du séchage auto est marqué « Auto » dans la colonne de l'ACE.
- **Décharger à la fin.** Nouvelle rubrique « À la fin » dans la fenêtre d'impression : aucune tête (par défaut), toutes, ou une seule. Seules les têtes du plan affiché alimentées par un ACE sont proposées. Juste après le PRINT_END du fichier, le plugin ajoute le déchargement de multiACE (`ACE_UNLOAD_HEAD`, comme le bouton « Décharger » du panneau) : homing XY si besoin, chauffe, filament renvoyé dans l'ACE, chauffe coupée. Une tête déjà vide est sautée ; le message d'envoi dit quelles têtes seront déchargées. Le réglage « décharger à la fin » de la U1 n'est pas utilisé : il ne fait rien pour une impression lancée par multiACE, la U1 n'apprenant les têtes utilisées que par son écran de lancement.
- Panneau : les traits des voies passent sous les rangées ouvertes (séchage, séchage auto) au lieu de barrer leur texte.
- Tests : 26 suites OK. Nouvelles : autodry_test (ACE 2 Pro simulé) et decharge_test (fichier préparé par le vrai code multiACE), en français et en anglais.

## 0.45.0 (25/11/2026, publiée avec la 0.46.1)
- **Aperçu aux couleurs de tes bobines.** En haut de la fenêtre « Preflight de la U1 », la vignette du G-code (agrandie : 120 px) est repeinte avec les couleurs des bobines du plan affiché. Elle suit le plan choisi et les bobines imposées. Un clic remet les couleurs du projet. C'est une approximation (l'image est repeinte, pas recalculée en 3D) ; rien ne change dans le fichier.
- **Filament restant.** Pour le plan affiché, les grammes de chaque couleur sont comparés, par bobine, au poids restant noté dans la table des bobines multiACE : « Pas assez de filament : ACE 2, voie 4 (Noir) a encore 41 g, il en faut environ 56 g (filament 1). » Moins de 10 % de marge : « Filament juste ». Poids inconnu : rien.
- **Réglages de l'imprimante**, sous « Au départ », avec leur état lu sur la U1 : Air-Print Detection et Quad Replenish (multiACE 1.90+), auto-refill de la U1, lumière éteinte à la fin, détection des spaghettis et des objets sur le plateau par la caméra, avec leur sensibilité (basse ou haute). Un clic les enregistre sur la U1, comme sur son écran. Un réglage que la U1 ne connaît pas n'est pas affiché.
- Idées vues dans le plugin multiACE+ de decay71 (test interne pour multiACE+ 1.95) ; ici, elles marchent avec multiACE+ 1.90.
- Tests : 24 suites OK. Nouvelle : envoi_test (aperçu identique à la référence Python, alerte filament, réglages, français et anglais).

## 0.44.0 (23/11/2026)
- **Séchage jusqu'à 7 jours** (avant : 8 h au plus). Durées : 1, 2, 4, 6, 8 et 12 h, puis 1, 2, 3, 5 et 7 jours.
  - Une commande de séchage dure 10 h au plus (le maximum de l'interface web de multiACE). Au-delà, l'ACE sèche par cycles de 10 h : le plugin lance le cycle suivant à la fin du précédent, avec la même commande ACE_DRY qu'avant, aussi pendant une impression.
  - Le bandeau de l'ACE affiche le temps restant au total (« 50 °C, 2 j 14 h ») et une barre sur toute la durée. Au survol : la durée choisie. Entre deux cycles : « démarrage… ». File d'attente : « Séchage ACE 1 (50 °C, 3 j par cycles de 10 h) ».
  - « Arrêter » arrête tout : le cycle en cours, les cycles suivants, et un séchage de cet ACE encore dans la file.
  - Séchage arrêté ailleurs avant la fin d'un cycle (écran de la U1, interface web multiACE) : pas relancé tout seul. Le panneau le dit avec « Relancer le séchage » ; le bandeau affiche « En pause », « Relancer » et « Arrêter ».
  - ACE déconnecté puis revenu : le cycle suivant repart tout seul. Durée atteinte : « séchage terminé », aussi en notification d'Orca.
  - Ce sont les relances d'OrcaSlicer : il doit rester ouvert. Fermé, l'ACE finit son cycle puis s'arrête. Le plan est enregistré (`dry_plan.json`, à côté des réglages) : à la réouverture d'Orca, le séchage reprend s'il n'est pas fini. Marche aussi case « Garde-fou » décochée.
- Tests : 23 suites OK. Nouvelle : dry_test (cycles, fausse U1 avec la vraie file et le vrai fil du garde-fou, panneau en français et en anglais).

## 0.43.1 (23/11/2026)
- **Mode tête dans la fenêtre « Preflight de la U1 ».** En mode tête (un ACE par tête, combineur 4→1), et en mode multi avec les copies de couleur, une tête alimentée à la main ou les changements en arrière-plan (ace2k), le Preflight de la U1 répond par un rapport « par tête ». La fenêtre le montre maintenant :
  - **Carte** : en mode tête, une colonne par tête, avec les 4 voies de son ACE ou son chargeur latéral. ACE non connecté signalé. En mode multi, la carte des voies habituelle, copies marquées « copie ».
  - **Plans de la U1** : « Comme chargé », « Optimisé », « Par couche », « Moins de mélange ». Durée, échanges, purge, rubans, et les **changements en arrière-plan** (« 14 sur 14, ~21 min gagnées », et pourquoi les autres ne le sont pas).
  - **Plans proposés** : la U1 les calcule sans regarder les bobines en place. La fenêtre donne les gestes (déplacer, poser, charger un chargeur latéral) avec « Placer pas à pas ». Le lancement attend que les bobines soient en place, vérifié avec le rapprochement de couleurs de la U1.
  - **Choisir les bobines moi-même** (plan « Comme chargé ») : une voie ou un chargeur de la matière du filament. Durée, échanges, arrière-plan et copies recalculés par le code de la U1.
  - **Envoi** : le fichier est réécrit par le code de la U1 en mode « head », identique octet pour octet à celui du Preflight web de multiACE pour le même choix. File multiACE en mode « head ».
  - Nouveau, **pas encore essayé sur une vraie U1 câblée en mode tête** : en cas de doute, « Ouvrir dans le Preflight multiACE » (menu ⋯).
- **Plusieurs bobines pareilles** (plusieurs rouges) : dans « Modifier », une bobine de la table multiACE déjà posée dans une autre voie occupée est proposée avec « Une bobine pareille sera créée pour cette voie ». Choisie, elle donne une **nouvelle bobine de la table**, pareille (marque, matière, type, couleur, nom, densité), avec son **PA mémorisé**. L'originale ne bouge pas. Avant : refusé.
- Interface anglaise : trois phrases du placement pas à pas restaient en français.
- Nouvelle bannière avec la nouvelle interface.
- Tests : 22 suites OK. Nouvelles : head_test (mode tête, copies, tête à la main ; fichier identique au Preflight web), copie_test.
- Versions 0.42.1 et 0.43.0 : internes, regroupées dans la 0.43.1.

## 0.42.0 (22/11/2026)
- **Nouvelle interface** du panneau et de la fenêtre « Preflight de la U1 ». Polices intégrées : rien n'est téléchargé.
  - **Carte des voies**, la même avec 1 à 4 ACE en mode multi : les 4 têtes en haut, une ligne par ACE. Trait plein : bobine chargée dans la tête. Pointillé de couleur : chargement prévu par la file. Losange orange : chemin pas encore calibré dans multiACE.
  - Clic sur une bobine ou une tête : charger, échanger, décharger, calibrer le débit, modifier. Séchage dans la bande de chaque ACE. File d'actions avec une barre de la couleur du filament.
  - Fenêtre : les plans dans un tableau (durée, échanges, purge, écart avec « Comme tranché »), un ruban par tête (chaque changement de couleur est un échange de bobine), la carte des bobines du plan, « Au départ » à côté du lancement, autres actions dans le menu « ⋯ ».
  - Mode tête (une ACE par tête) : rendu en liste gardé.
- **Placer pas à pas** : un geste à la fois, avec une flèche sur la carte. Si la bobine du geste alimente une tête chargée : bouton « Décharger Tn » (file du panneau, jamais pendant une impression).
- **Couleurs différentes du projet** : avertissement en haut de la fenêtre (« Rouge (filament 3) sera imprimé en Marron (ACE 2, voie 1) »), nombre sous chaque plan, repère « ! » et « remplace Rouge » sur la carte, rappel près du lancement. Rien n'est bloqué.
  - Une bobine que multiACE rapproche par son nom de couleur approché est aussi signalée (un violet que multiACE appelle « Blue »).
  - Quand le plan « Optimisé » donne les bonnes couleurs, l'avertissement propose « Choisir le plan Optimisé ». Ce plan ne réutilise plus une bobine d'une autre couleur : il demande de poser la bonne.
  - Sinon, l'avertissement dit quoi poser et où : une voie vide qui débloque une tête, les autres voies vides, à la place d'une bobine non identifiée, d'une bobine pas utilisée, ou d'une bobine qui ne fait que remplacer une couleur. Un ACE que la U1 ne compte pas est signalé. Bouton « Recharger ».
- **« Optimisé » impossible parce qu'une tête n'a aucune bobine de la matière dans sa voie** : le plugin redemande au code de la U1 sa proposition de disposition, comme pour « impossible avec les bobines chargées » (0.38.0).
- **Tête vide au départ** : la fenêtre la signale avec un bouton « Charger Tn depuis ACE x, voie y » (file du panneau). Essai réel : avec T4 vide, la U1 s'est arrêtée au tout début (erreur 523, séquence de départ de la U1) avant que multiACE ne charge la tête.
- **Éditeur de bobine** : choisir une bobine de la table multiACE notée dans une autre voie qui n'est pas vide est refusé tout de suite, en clair, sans rien enregistrer. Avant : erreur HTTP 400 de multiACE, et la couleur était enregistrée quand même.
- Polices : versions modifiées de Hubot Sans et Mona Sans (GitHub, SIL Open Font License 1.1), réduites au latin et renommées « MB Display » et « MB Text » : voir `OFL.txt`.
- Tests : 20 suites OK. Nouvelles : refonte_ui_test, refonte_window_test, couleurs_test, conseil_test, depart_test. ui_queue_test, mini_test, fold_test et pop_test testaient l'ancienne interface : retirées.

## 0.40.1 (22/11/2026)
- **En haut du panneau : le nom donné à la U1**, lu dans l'imprimante (le même que multiACE affiche en haut de son interface, « … · U1 »). Au survol : nom, firmware de la U1 et imprimante choisie dans Orca. Si la U1 ne donne pas de nom : celui de l'imprimante d'Orca.
- Aperçu de l'animation de lancement : `presentation\animation_lancement.mp4` et `.gif`.

## 0.40.0 (22/11/2026)
- **Animation au lancement de l'impression** : quand tu lances depuis la fenêtre « Preflight de la U1 », la mascotte Mange-3MF mange le G-code (« nom nom », « CRUNCH! »), les bobines sautent, puis « Impression lancée ! Bon appétit, la U1 ! » avec le nom du fichier. 6 s environ, clic pour fermer ; image fixe si Windows est réglé sur « mouvements réduits ». Rien pour « Envoyer sans lancer » ni la file.
- **En haut du panneau : le nom de l'imprimante** sélectionnée dans OrcaSlicer (au lieu de « ACE », déjà dans l'onglet « multiACE »), sur sa propre ligne, sans « (modified) ».

## 0.39.1 (22/11/2026)
- **« Optimisé » : la disposition revient quand les bobines en place n'ont pas les bonnes couleurs.** Avec multiACE 1.90, l'optimiseur peut tout faire tenir dans les bobines chargées en prenant d'autres couleurs (Brown → Rouge, Red → Bleu foncé…). Le plugin compare avec le choix de couleurs de la U1 (plan « Comme tranché ») ; si un filament imprimé tombe sur une autre couleur, il redemande à la U1 sa disposition (bonnes couleurs) et affiche à nouveau les étapes et la « Disposition finale ». La carte rappelle ce que la U1 ferait sans rien déplacer ; pour l'accepter, impose ces bobines.
- Tests : v037_test.py (102 vérifications), 19 tests OK.

## 0.39.0 (22/11/2026)
- **« Optimisé » et « Par couche » avec tes bobines imposées.** Imposer une bobine ne grise plus les autres plans : l'optimiseur de ta U1 les recalcule autour de ton choix. Ton choix lui est donné comme une contrainte de son propre format (le filament imposé ne peut aller que sur la tête de sa bobine, avec la couleur et la matière de cette bobine) ; la U1 décide de tout le reste. Chaque plan affiche ses échanges et sa durée « avec tes choix », ou « impossible avec tes choix ». À l'envoi, la disposition complète passe par le chemin des choix manuels de multiACE (comme « Comme tranché » avec bobines imposées) : test à l'appui, le fichier préparé est identique octet pour octet à celui du plan « Optimisé » de la U1 pour la même disposition. Avec multiACE 1.27b : comme avant (Comme tranché seulement).
- Tests : v037_test.py (82 vérifications), 19 tests OK.

## 0.38.3 (22/11/2026)
- **Bobines imposées : les chiffres suivent tes choix.** Quand tu imposes une bobine, le nombre d'échanges et la durée estimée sont recalculés par le code de ta U1 (le même calcul que son Preflight web quand on modifie la correspondance) : « 140 échanges · avec tes choix ». Avant, ils restaient ceux du plan d'origine (« avant tes choix »). Pendant le calcul : « calcul avec tes choix… ». Le plan « Comme tranché » affiche aussi ces chiffres.
- Tests : v037_test.py (69 vérifications), 19 tests OK.

## 0.38.2 (21/11/2026)
- Interface anglaise : textes restés en français traduits (« attente » / « échec » dans la file, « Aucune » dans le choix de bobine, étape « pose une bobine » de la Disposition finale). Rien d'autre ne change.
- Vidéo démo (anglais, 40 s, carrée) : `presentation\multiACE_Bridge_demo.mp4`.

## 0.38.1 (21/11/2026)
- **« Disposition finale » : couleur qu'aucune bobine chargée n'a.** Premier essai réel (Grinch, filament 5 vert absent des ACE) : le plugin demandait de déplacer la bobine marron (que la U1 n'avait associée que par « même matière, autre couleur ») à la place du vert. Maintenant, seule une bobine dont la U1 a reconnu la couleur est déplacée ; pour une couleur absente, l'étape devient « Retire Bleu de ACE 1 · slot 4, puis pose une bobine Vert PLA (filament 5, pas dans les ACE) dans ACE 1 · slot 4 », avec son « C'est fait » qui donne au slot la couleur et la matière du filament. Le titre l'indique (« en déplaçant 4 bobine(s) et posant 1 bobine(s) hors des ACE ») et la grille marque « à poser ».
- Premier essai réel de la 0.38.0 sur multiACE+ 1.90 : « Optimisé » proposé (33 échanges au lieu de 97, 13 h 24 au lieu de 16 h 20), file multiACE OK (« Loadout matches - ready to launch »).
- Tests : v037_test.py (61 vérifications), 19 tests OK.

## 0.38.0 (21/11/2026)
- **« Optimisé » n'est plus grisé avec multiACE 1.90.** En 1.90, multiACE ne calcule « Optimisé » qu'avec les bobines déjà en place (sinon : « impossible avec les bobines chargées »). Dans ce cas, le plugin redemande au même code de la U1 sa proposition de disposition (son mode « loadout suggestion », celui de la 1.27b). La fenêtre affiche à nouveau la carte « Plan Optimisé : N échanges au lieu de M en déplaçant X bobines », les étapes dans l'ordre avec « C'est fait » et la grille « Disposition finale ». Le lancement attend que les bobines soient en place ; après « Recharger », c'est le plan de la U1 avec tes bobines qui est imprimé. Le plugin n'a toujours aucune logique d'attribution.
- **Le premier export d'une nouvelle copie du plugin ouvrait le Preflight de multiACE** (par exemple après « Install local plugin »). OrcaSlicer refuse l'accès aux fichiers tant que tu n'as pas répondu à sa demande d'autorisation « open » : le plugin attend maintenant ta réponse (3 min au plus) au lieu de partir dans le Preflight de multiACE.
- Tests : v037_test.py (51 vérifications), 19 tests OK.

## 0.37.1
- Version interne, regroupée dans la 0.38.0.

## 0.37.0 (21/11/2026)
- **Filaments 5 et plus (outils virtuels multiACE 1.90).** Carte « Avant de trancher » : nouvelle section « Filaments 5 et plus » qui lit la table « Slicer filament → MMU / Slot » de multiACE (Config), ou sa formule par défaut (filament 5 = MMU 1 slot 1, 9 = MMU 2 slot 1…). Pour chaque filament : slot visé, tête, buse, et si la bobine de ce slot a la bonne couleur (⚠ slot vide, autre couleur, ACE absent). Cette table sert quand le fichier est imprimé tel quel ; avec le Preflight, la U1 réattribue par couleur. Avec multiACE 1.27b (sans outils virtuels) : comme avant.
- **« Disposition finale » : bouton « C'est fait » à chaque étape.** Quand tu as déplacé une bobine à la main, un clic fait suivre son identité dans le nouveau slot : couleur / matière / marque (étiquette du slot, comme le sélecteur de multiACE), l'ancienne étiquette est retirée, la bobine de la table multiACE (poids, PA) est réassociée. Une bobine RFID se relit seule. Refusé si le slot d'arrivée est vide ou pendant une impression. Quand toutes les étapes sont faites, la fenêtre se recharge toute seule.
- **« Mettre dans la file multiACE »** (Print Hub, multiACE 1.90) : le fichier préparé par la U1 est déposé dans sa file au lieu d'être lancé (même chemin que le Preflight de multiACE : dossier `multiace_queue`, puis `/api/queue` avec les slots utilisés et l'estimation). Tu le lances depuis multiACE ; la U1 revérifie les bobines au lancement. Bouton absent si la U1 n'a pas de file.
- **Panneau : « chemin non calibré »** sur chaque slot dont le chemin (Bowden) n'est pas calibré, avec la même règle que multiACE (valeurs enregistrées pour le slot ou son ACE, jamais la valeur globale). Lecture seule de la config ; la calibration se fait dans multiACE → Config → Calibration (le plugin ne la lance pas).
- Format de la file vérifié contre le vrai serveur multiACE 1.90. Nouveau test v037_test.py (43 vérifications) ; 19 tests OK.

## 0.36.1 (21/11/2026)
- Fenêtre « Preflight de la U1 » : la version de multiACE s'affiche (« code multiACE de ta U1 (version 1.90+…) »). Elle était cherchée au mauvais endroit et restait vide ; elle est lue dans `/api/version`, comme l'interface de multiACE (1.27b et 1.90).
- Premier essai réel en multiACE+ 1.90 : impression lancée depuis la fenêtre, estimation de la U1 identique à son Preflight web (42 min), un seul filament affiché, chargement automatique de T1 confirmé.
- Tests : u1full_test.py (50 vérifications). 18 tests OK.

## 0.36.0 (21/11/2026)
- **Estimation de temps de la U1** (multiACE+ 1.90) dans la fenêtre « Preflight de la U1 » : durée totale de chaque plan à côté de son nom (« ≈ 20 h 42 »), et un compteur « durée estimée par la U1 · dont 9 h 32 d'échanges · purge 47 g ». C'est le calcul de multiACE, appris sur la durée réelle de tes échanges. Rien n'est affiché avec multiACE 1.27b, qui ne le fournit pas.
- **Buses Haut débit / Standard lues dans les données de multiACE** (1.90 : envoyées avec le chargement) : l'alerte des buses utilise la même source que multiACE. Sinon, comme avant : lues dans la U1, puis le réglage « Ma U1 ».
- **Plans impossibles expliqués en clair** : « impossible avec les bobines chargées », « aucune répartition par couche possible », « plus de 4 couleurs dans une couche »… au lieu du message anglais de multiACE.
- Tests : u1full_test.py (49 vérifications). 18 tests OK avec multiACE 1.90 et 1.27b.

## 0.35.7 (21/11/2026)
- **Compatible multiACE+ 1.90** (sortie le 21/11/2026), toujours compatible 1.27b. Vérifié sur le vrai code des deux versions : le Preflight de la U1 (rapport, fichier préparé, bobines imposées, options au lancement), les commandes du panneau (charger, échanger, décharger, sécher, calibrer, éditer une bobine) et leurs paramètres sont identiques.
- multiACE 1.90 répond `{"klippy": "disconnected"}` pendant un redémarrage de Klipper : le panneau affiche « Klipper n'est pas prêt… » et le garde-fou n'en conclut rien sur les ACE (avant, un état sans ACE aurait pu être pris pour une déconnexion).
- Tests : les 18 tests passent avec multiACE 1.90 et 1.27b ; u1full_test.py (46 vérifications).

## 0.35.6 (21/11/2026)
- **Fenêtre « Preflight de la U1 » : seuls les filaments vraiment imprimés sont affichés.** Le code multiACE analyse tous les filaments déclarés dans le projet Orca, même ceux qui ne servent pas (exemple : un projet à 7 filaments où une seule couleur est imprimée). Ils n'apparaissent plus dans le tableau, le choix des bobines, les alertes de buse, les têtes chargées au départ, le PA par tête ni la disposition finale. Une ligne indique combien sont masqués. Filament utilisé = poids > 0 ou outil appelé dans le G-code. Rien ne change dans le calcul de la U1.
- Tests : u1full_test.py (44 vérifications). 18 tests OK.

## 0.35.5 (21/11/2026)
- **Interface en anglais.** Nouveau choix dans ⚙ Options : « Langue / Language » = Auto (Windows), Français ou English. En automatique, le plugin suit la langue de Windows (français si Windows est en français, anglais sinon). OrcaSlicer ne donne pas sa langue aux plugins, d'où ce choix.
  - Tout est traduit à l'affichage : panneau, options, fenêtre « Preflight de la U1 », fenêtre multiACE, messages, notifications d'Orca et résultats des étapes. Les valeurs (bobines, couleurs, buses Haut débit / Standard…) restent les mêmes en interne : rien ne change dans ce qui est envoyé à la U1.
  - Le nom de l'étape « multiACE : envoyer au Preflight » n'est jamais traduit (c'est son identifiant dans les profils).
  - Après un changement de langue : ferme et rouvre le panneau, ou redémarre OrcaSlicer.
- Tests : u1full_test.py (41 vérifications, dont la langue), harness. 18 tests OK.

## 0.35.4 (21/11/2026)
- **Étape « multiACE : envoyer au Preflight » ajoutée toute seule au profil de traitement** quand l'imprimante est une U1 (au démarrage, à l'ouverture d'un projet, puis contrôlée par le panneau toutes les 10 s). L'ancienne version attendait un événement « profil choisi » qu'OrcaSlicer 2.5 n'envoie jamais : elle ne s'ajoutait donc jamais. Les autres plugins du profil sont gardés ; les profils d'une autre imprimante (P1S…) ne sont jamais touchés. OrcaSlicer ne permet pas à un plugin d'enregistrer un profil : il passe en « modifié », enregistre-le (disquette) pour garder l'étape. Option ⚙ « Ajouter l'étape Preflight aux profils de la U1 ».
- **Bonne copie du plugin** : ⚙ Options affiche « ✓ Étape Preflight présente dans « profil » » et « Dernier export préparé par cette copie (vX) », ou ⚠ si le dernier export est passé par une autre copie (copie locale + copie Orca Cloud).
- **Bobines du panneau** : un 2e clic sur une bobine la replie (plus besoin de « Annuler »).
- **Chargement automatique au départ** vérifié dans le fichier préparé : le message après l'envoi dit quelles têtes seront chargées avant la 1re couche, ou prévient s'il n'y a pas de chargement automatique. Rappel dans « Au lancement ».
- Tests : u1full_test.py (35 vérifications), ui_queue_test (repli au 2e clic), harness. 18 tests OK.

## 0.35.3 (20/11/2026)
- **Plans « Optimisé » et « Par couche » : schéma « Disposition finale » de retour.** Avec multiACE 1.27b, ces plans ne partent pas des bobines chargées : ils proposent une nouvelle disposition (correspondance « disposition proposée »). La fenêtre l'affichait comme si les bobines y étaient déjà. Maintenant :
  - carte « Plan : N échanges au lieu de M en déplaçant X bobine(s) », avec les étapes **dans l'ordre** (« Retire Marron de ACE 1 · slot 2, puis Jaune : ACE 2 · slot 2 → ACE 1 · slot 2 ») ;
  - grille **Disposition finale** ACE × slot (T1 à T4) : en place, à mettre, libérée, pas utilisée, absente ;
  - « à mettre ici » / « en place » sur chaque ligne du tableau ;
  - **Lancer / Envoyer bloqués** tant que les bobines ne sont pas en place (vérifié aussi côté plugin avant tout envoi) ; bouton « J'ai placé les bobines : recharger ».
  - La bobine de chaque couleur est celle que la U1 associe à cette couleur (plan « Comme tranché ») : aucune logique d'attribution ajoutée.
- Tests : u1full_test.py (28 vérifications). 18 tests OK.

## 0.35.2 (20/11/2026)
- **Premier export de chaque session qui partait dans le Preflight de multiACE** : la vraie cause. Au premier chargement du code de la U1, OrcaSlicer demande l'autorisation « open » (le plugin ouvre des fichiers Python) et, tant que la question est affichée, refuse l'accès au fil d'arrière-plan : le chargement échouait et le plugin croyait le code de la U1 inutilisable. Maintenant il attend ta réponse (jusqu'à 3 min) avec le message « réponds Oui, la préparation continue toute seule », puis continue normalement. Les modules Python utilisés par le plugin sont chargés au démarrage d'Orca.
- Tests : u1full_test.py (25 vérifications, dont l'autorisation en attente). 18 tests OK.

## 0.35.1 (20/11/2026)
- **Premier export qui partait dans le Preflight de multiACE** : quand la U1 imprime, elle peut mettre plus de 8 s à servir son code au premier appel. Le plugin attend maintenant jusqu'à 30 s et refait jusqu'à 3 essais si la U1 ne répond pas à temps (pas si elle répond une erreur), au lieu d'abandonner tout de suite.
- **Liste « Forcer une bobine » refaite comme avant** : bouton avec la pastille de couleur et « Automatique · Marron ACE 1 · slot 2 → T2 · Haut débit » (la bobine choisie par la U1), menu avec une pastille par bobine, la tête, la buse, le poids et l'étiquette rouge « buse ≠ » sur les mauvaises têtes. Échap ou clic à côté ferme le menu.
- **Déplacement doux vers la ligne d'amorce** de retour (option « Au lancement », cochée par défaut) : après le chargement et les calibrations, les déplacements rapides avant la 1re couche passent à 100 mm/s avec une accélération réduite, et la buse remonte de 5 mm avant. Même traitement que la 0.33.
- Tests : u1full_test.py (22 vérifications). 18 tests OK.

## 0.35.0 (20/11/2026)
- **La fenêtre « Preflight de la U1 » reprend l'ancienne fenêtre d'attribution (v0.20)**, en respectant la méthode de decay71 : le calcul reste fait par le code multiACE de la U1, le plugin affiche et applique sans choisir lui-même.
  - En-tête avec la vignette, compteurs (changements d'outil, échanges de bobine, têtes chargées au départ, couleurs), plans de la U1.
  - Tableau Slicer → Bobine → Correspondance : « tranché pour T1 · Haut débit », tête et buse réelle de chaque bobine, poids restant.
  - **Forcer une bobine** : liste des bobines chargées, avec la buse de leur tête. Le choix est passé tel quel au code de la U1 (`remap_override`, le même mécanisme que l'édition manuelle dans le Preflight web de multiACE) ; le plan passe sur « Comme tranché ». Bobine absente ou filament inconnu : envoi refusé. « Revenir au choix de la U1 » annule.
  - **Alerte buse** Haut débit / Standard pour chaque filament du plan affiché (et de tes choix), sans blocage : « ⚠ Filament 2 : tranché pour une buse Haut débit (T2), imprimé sur T3 (Standard) ».
  - **Calibration du flux (PA) au départ** : cases par tête chargée au départ (les têtes décochées gardent leur PA mémorisé) ; pour les filaments qui arrivent en cours d'impression, PA mémorisé sur la bobine pour la buse de la tête et bouton **Calibrer avant** (file d'attente du panneau).
  - **Calibration du plateau sur la zone imprimée** : si le profil palpe tout le plateau (`BED_MESH_CALIBRATE PROBE_COUNT=11,11`), le plugin ajoute `MESH_MIN` / `MESH_MAX` autour des objets et de tout ce qui est extrudé à la 1re couche (tour de purge comprise), marge 5 mm, avec le même écart entre points. Commande Klipper standard, vérifiée dans le firmware de la U1 (Snapmaker/u1-klipper). Si le profil vise déjà une zone, rien ne change.
  - Boutons : Lancer l'impression, **Envoyer sur la U1 sans lancer**, Ouvrir dans le Preflight multiACE, **Recharger**, Fermer.
- Tests : u1full_test.py (19 vérifications : infos du fichier, bobines imposées, refus, maillage zone, flux par tête, envoi sans lancer, Calibrer avant). 18 tests OK.

## 0.34.5 (20/11/2026)
- Options « Au lancement » de retour avec multiACE 1.27b (maillage du plateau, calibration du flux, time-lapse) dans la fenêtre « Preflight de la U1 ». En 1.27b, multiACE ne les met pas dans le code partagé (elles sont dans son serveur) : le plugin reprend à l'identique la fonction de multiACE 1.27b (_prepend_print_prefs, decay71, GPL-3.0), et seulement dans ce cas. Avec une version de multiACE qui fournit prepend_print_prefs, c'est la sienne qui est utilisée.
- Tests : u1code_test vérifie que le résultat est identique, octet pour octet, à la fonction de multiACE 1.27b (3 combinaisons d'options). 17 tests OK.

## 0.34.4 (20/11/2026)
- Préparation avec le code de la U1 : prise en charge de **multiACE 1.27b**. Premier essai sur la vraie U1 : la vérification avait refusé le Preflight de la 1.27b (« parse_meta a changé (with_header) ») et, comme prévu, envoyé le fichier d'origine au Preflight de multiACE. Le plugin s'adapte maintenant à la version de la U1 : il n'exige que les fonctions présentes depuis la 1.27b et n'utilise les nouveautés (en-tête, estimation des échanges, options de lancement) que si le code de la U1 les fournit. Toujours lu sans être exécuté avant de décider.
- Avec multiACE 1.27b, les options « Au lancement » ne font pas partie du code partagé : la fenêtre le signale, la U1 garde ses réglages, et « Ouvrir dans le Preflight multiACE » permet de les choisir. Le plugin n'ajoute rien lui-même.
- Tests : u1code_test.py vérifie aussi le vrai code de multiACE 1.27b (rapport, fichier préparé, aucune option ajoutée). 17 tests OK.

## 0.34.3 (20/11/2026)
- Options déplacées en haut : bouton **⚙** dans la barre du panneau (à côté de ↻). Il ouvre une carte « Options » (adresse de la U1 avec Modifier, homing automatique, garde-fou, préparation de l'export avec le code de la U1), visible même quand les modules sont repliés ou en mode réduit ; ✕ la ferme. Les options ne sont plus cachées dans le module Têtes.
- Tests : host_test et ui_queue_test ouvrent les options par le bouton ⚙. 17 tests OK.

## 0.34.2 (20/11/2026)
- Adresse de la U1 : si le plugin ne la trouve pas (ni dans ses réglages, ni dans l'« hôte d'impression » du profil U1), ou si la U1 ne répond pas à cette adresse, une **boîte « Adresse de la U1 »** apparaît en haut du panneau ACE (aussi en mode réduit) pour la saisir ou la corriger. L'adresse est vérifiée (multiACE doit répondre) avant d'être enregistrée ; Orca peut alors demander l'autorisation réseau.
- Options du panneau : ligne « Adresse de la U1 : … » avec un bouton **Modifier**.
- Messages d'erreur : renvoient vers le panneau ACE (Options → Adresse de la U1) au lieu de l'onglet multiACE.
- Tests : host_test.py (adresse invalide, U1 muette, bonne adresse enregistrée, boîte affichée / fermée / pré-remplie, bouton Modifier). 17 tests OK.

## 0.34.1 (20/11/2026)
- Le plugin démarre **au lancement d'OrcaSlicer**, sans devoir ouvrir l'onglet multiACE : le panneau ACE s'ouvre et le garde-fou se lance dès le chargement (capacité « panneau ACE », `on_load`), puis à chaque événement d'Orca (projet ouvert, préréglage choisi…) si ce n'était pas encore possible. Avant, seul l'onglet multiACE recevait ces événements, et il n'était créé qu'à son ouverture.
- Adresse de la U1 : celle enregistrée dans le plugin, sinon l'« hôte d'impression » du profil imprimante U1, maintenant lue et mémorisée dès le chargement.
- Tests : harness vérifie que le panneau s'ouvre au chargement.

## 0.34.0 (20/11/2026)
- Aligné sur la demande de decay71 (multiACE, issue #243) : **le plugin n'a plus aucune logique d'attribution**. À l'export, il exécute dans Orca **le Preflight fourni par ta U1** (code multiACE de ta version : `/api/preflight/pysrc`, avec le chargement de `/api/preflight/livedata`), exactement ce que lance l'interface web multiACE. Il suit donc toute seule les mises à jour de multiACE.
- **Vérifications avant d'exécuter** : code présent, taille limitée, fonctions et paramètres attendus lus **sans exécuter** le code ; sinon (multiACE trop ancien ou version non reconnue, tête en manuel), rien n'est exécuté et le G-code **original** part dans le Preflight de multiACE (`/api/preflight/inbox`), avec la raison affichée.
- **Vérifications avant d'envoyer** : U1 libre, bobines identiques à celles de l'analyse (sinon nouvelle analyse), fichier préparé marqué par multiACE, uniquement des bobines présentes ; l'export d'origine n'est jamais modifié.
- Nouvelle fenêtre « multiACE - Preflight de la U1 » : plans proposés par multiACE (slicer / optimize / layer, avec échanges de bobine), bobine de chaque filament, préférences de lancement de multiACE (maillage, flux, time-lapse), boutons Imprimer et « Ouvrir dans le Preflight multiACE ».
- Option du panneau : « Préparer l'export avec le code multiACE de la U1 » (cochée). Décochée : le fichier d'origine part toujours dans le Preflight de multiACE, rien n'est exécuté.
- Retirés : l'ancienne fenêtre d'attribution, le moteur 1.27b embarqué (`multiace_engine_127.py`), le plan de placement maison, le choix de bobine forcé, le blocage sur les buses et le déplacement doux (le début du G-code est maintenant préparé par multiACE).
- De nouveau **un seul fichier** : `multiace_bridge_any.py` (désinstaller le .whl de la 0.33.0). Réglages conservés.
- Tests : u1code_test.py (vraies sources multiACE servies par une fausse U1 : plans, fichier préparé, refus si bobines changées, code absent ou modifié, tête manuelle, fichier déjà traité, repli vers le Preflight) ; security_test vérifie qu'aucun code n'est caché et que la vérification passe avant l'exécution. 16 tests OK.

## 0.33.0 (20/11/2026)
- Version prête pour Orca Cloud : le plugin est maintenant livré en **paquet .whl** (`multiace_bridge-0.33.0-py3-none-any.whl`), à installer à la place de `multiace_bridge_any.py` (désinstaller l'ancien, *Install local plugin*, choisir le .whl, redémarrer Orca). Réglages conservés.
- Moteur multiACE 1.27b de decay71 : fichier **lisible** `multiace_engine_127.py`, repris tel quel (plus de version compressée dans le plugin). Le test vérifie qu'il est identique à l'original.
- Option « Utiliser le moteur multiACE de la U1 » **retirée** : le plugin ne télécharge ni n'exécute plus aucun code venu du réseau (c'est ce qui classait le plugin « High risk » sur Orca Cloud). Aucun changement sur les impressions avec multiACE 1.27b : c'est le même moteur.
- Description du plugin : « Interface pour multiACE de decay71 ». En-tête du fichier simplifié.
- Tests : engine_test.py réécrit (moteur livré seulement, identique à l'original, plus aucun code réseau exécuté) ; run_all.py trouve le moteur à côté du plugin.

## 0.32.0 (20/11/2026)
- Caméra de la U1 dans le panneau : bouton 📷 dans la barre du haut (masquée → en haut → en bas, comme ▣ pour l'écran). Image fixe de la webcam « case » de la U1 (/webcam/snapshot.jpg, vérifié sur la vraie U1 : 1920 × 1080), rafraîchie chaque seconde, avec une étiquette « LIVE ». Visible aussi en mode réduit. Masquée : aucune requête. Choix mémorisé (réglage « camera »). Si la caméra ne répond pas : « Caméra indisponible pour le moment ».
- Tests : cam_test.py (fausse U1 avec caméra : cycle du bouton, rafraîchissement, mode réduit, caméra absente), ajouté à run_all.py ; harness.py et pop_test.py connaissent le réglage camera.

## 0.31.0 (20/11/2026)
- Température de chaque ACE (🌡, donnée « temp » de multiACE) affichée à côté de l'humidité (💧) : en-tête du module ACE (déplié et replié), mode réduit et menu d'un ACE. Pas de pastille si multiACE ne donne pas la température.
- Tests : pop_test.py vérifie la température et l'humidité aux quatre endroits.

## 0.30.0 (20/11/2026)
- Modules repliables un par un : « Avant de trancher », « Têtes » et chaque ACE ont un en-tête cliquable (flèche ▾ / ▸). Replié, le module garde une rangée de pastilles de couleur dans son en-tête (têtes ou bobines de l'ACE, 🔥 si l'ACE sèche) ; « Tout décharger » reste accessible. L'état replié de chaque module est mémorisé (réglage « folds », clés et valeurs vérifiées côté plugin).
- Actions au clic en petit : dans le mode réduit et sur les pastilles des modules repliés, un clic ouvre un petit menu :
  - tête : « Décharger Tn » ;
  - bobine : « Charger / Échanger → Tn » (ou « Décharger » si elle est sur une tête) et « Modifier couleur / matière / poids… » (ouvre le panneau complet sur son éditeur) ;
  - nom d'un ACE : « Sécher 45 °C · 4 h » ou « Arrêter le séchage ».
  Mêmes règles que le panneau complet : double clic pour confirmer, file d'attente, boutons bloqués pendant une impression. Le menu se ferme après l'action, sur Échap ou en cliquant ailleurs.
- Carte « Avant de trancher » : titre unique (plus de répétition dans le texte).
- Tests : fold_test.py et pop_test.py, ajoutés à run_all.py.

## 0.29.0 (20/11/2026)
- Mode réduit (bouton « – ») refait : une rangée « Têtes » (bobine en couleur + T1…T4), puis une rangée par ACE avec ses 4 bobines en couleur (slot vide hachuré, numéro du slot, ou « T2 » en couleur si la bobine est sur une tête), l'humidité en pastille et le séchage en cours (température, temps restant) ; en haut, une ligne « ✓ Buses OK » ou « ⚠ Buses à régler : T2 Standard… ».
- Carte « Avant de trancher » : petit bouton « ↓ en bas » / « ↑ en haut » pour la placer en haut ou sous les ACE ; le choix est mémorisé.
- Tests : mini_test.py (mode réduit, déplacement de la carte), ajouté à run_all.py ; harness.py connaît le réglage prep_pos.

## 0.28.0 (20/11/2026)
- Panneau relooké (aucune fonction changée) :
  - cartes arrondies pour les têtes et pour chaque ACE ;
  - têtes en tuiles 2 × 2 avec une bobine dessinée à la couleur du filament et une teinte de fond assortie ;
  - bobines dessinées dans les ACE, jauge de poids à la couleur de la bobine ;
  - humidité en pastille colorée (vert < 30 %, orange < 45 %, rouge au-delà) ; séchage en cours avec barre de progression ;
  - les 3 cases (homing auto, garde-fou, moteur de la U1) rangées dans « ⚙ Options », replié ;
  - boutons arrondis, titre en dégradé.
- Fenêtre d'attribution : le bloc « Détails du moteur » vide (reste d'une ancienne version) n'apparaît plus ; il ne s'affiche que s'il y a un message du moteur.
- Tests : ui_queue_test.py ouvre « ⚙ Options » avant de cliquer une case ; shot13.py (capture du nouveau panneau).

## 0.27.0 (20/11/2026)
- Choc au démarrage corrigé : après le chargement automatique des têtes, le G-code de démarrage Snapmaker envoie la tête au bord avant du plateau (ligne d'amorce, « G0 X85 Y1 Z2 F18000 », 300 mm/s) ; la tête, qui sort de son support à l'arrière, traversait tout le plateau à pleine vitesse et tapait. Nouvelle option « Déplacement doux vers la ligne d'amorce » (carte « Au lancement », cochée par défaut) : entre la fin du chargement auto (ou du maillage du plateau) et la 1re couche, les déplacements sans extrusion plus rapides que 100 mm/s passent à 100 mm/s, avec une accélération de 3000 mm/s² et la buse remontée de 5 mm avant ; l'accélération d'origine est remise avant la 1re couche. Rien d'autre n'est touché (extrusion, impression). Vérifié sur le vrai fichier du dragon : une seule ligne modifiée.
- Désinstallation / désactivation : OrcaSlicer prévient le plugin (on_unload) ; le garde-fou, la fenêtre d'attribution et le panneau s'arrêtent alors, plus aucun appel réseau (avant, le garde-fou continuait et Orca demandait une autorisation réseau pour un plugin supprimé).
- Tests : softstart_test.py (ralentissement, cas limites, arrêt propre), ajouté à run_all.py.

## 0.26.0 (20/11/2026)
- Buses vissées lues directement dans la U1 : le plugin interroge en lecture seule les têtes (extruder…extruder3 → nozzle_volume_type, même source que multiACE ; disponible sur les firmwares récents). Testé sur la vraie U1 : T1 Haut débit · T2 Haut débit · T3 Standard · T4 Haut débit.
  - « Ma U1 » se remplit tout seul (« lues dans la U1 · Rien à saisir ») ; la saisie manuelle ne sert plus qu'en secours (firmware sans l'info, ou U1 injoignable), tête par tête.
  - Utilisé par la carte « Avant de trancher » et par la fenêtre d'attribution. Valeur gardée 60 s pour ne pas interroger la U1 à chaque actualisation. Une valeur inconnue (ex. hybride) n'est jamais devinée.
- Tests : u1nozzle_test.py (réponse réelle d'une U1, vieux firmware, lecture partielle, U1 injoignable, panneau), ajouté à run_all.py.

## 0.25.0 (20/11/2026)
- Carte « Avant de trancher » simplifiée :
  - quand il y a quelque chose à régler : une grille T1 T2 / T3 T4 disposée comme le bloc « Buse » d'OrcaSlicer, avec seulement les cases à changer en couleur (« T2 STANDARD ← »). On recopie case par case ;
  - quand tout est bon : une seule ligne verte « ✓ buses d'OrcaSlicer OK pour tes bobines » ;
  - « Détail par filament » et « Ma U1 (buses vissées) » sont repliés (leur état ouvert/fermé est gardé entre deux actualisations) ; les alertes importantes (deux filaments sur la même tête, couleur absente des ACE) restent visibles ;
  - premier usage : la carte demande d'abord les buses vissées sur la U1.
- Vérifié : OrcaSlicer ne permet pas au plugin de régler ces buses lui-même (réglage du projet ; le profil imprimante ne les applique qu'au choix de l'imprimante).

## 0.24.0 (20/11/2026)
- Panneau : nouvelle carte « Avant de trancher ». OrcaSlicer considère que le filament N est imprimé par la tête TN, alors qu'en vrai il part sur la tête du slot de sa bobine (slot 3 → T3). La carte :
  - demande une fois les **buses réelles** de la U1 (T1 à T4 : Standard ou Haut débit), mémorisées dans le plugin ;
  - lit dans OrcaSlicer les couleurs des filaments 1 à 4 et les buses réglées, retrouve la bobine de chaque couleur dans les ACE (couleur la plus proche ; à égalité, celle qui ne demande aucun changement) ;
  - affiche pour chaque filament la tête qui l'imprimera vraiment et sa buse, et en haut « À régler dans OrcaSlicer : T2 Standard · T3 Haut débit » (ou « ✓ » si tout correspond), pour que le tranchage corresponde à la réalité ;
  - signale deux filaments sur la même tête (échanges de bobine), une couleur absente des ACE, et les filaments au-delà du 4e (non vérifiés).
  - OrcaSlicer ne permet pas à un plugin de changer ces buses lui-même (réglage du projet, non accessible) : il faut les recopier dans « Imprimante → Buse ».
- Fenêtre d'attribution : quand les buses réelles sont renseignées, les vérifications de buse les utilisent (buse prévue au tranchage = en-tête du G-code, buse réelle = réglage du plugin). L'astuce « inverser les buses dans Orca » ne déclenche donc plus de fausse alerte ni de blocage.
- Tests : prep_test.py (cas réel du dragon, lecture des réglages d'Orca, carte du panneau), ajouté à run_all.py.

## 0.23.0 (20/11/2026)
- Fenêtre d'attribution : type de buse pris en compte comme dans Snapmaker Orca.
  - Ligne « Buses de la U1 : T1 … · T4 … » au-dessus du tableau, avec le rappel que le slot d'une bobine décide de sa tête (slot 3 → T3).
  - Liste « Forcer une bobine » triée : la bonne couleur d'abord (bonne buse puis mauvaise buse), ensuite les autres couleurs. Chaque bobine indique sa tête et sa buse, avec « bonne buse » ou « buse ≠ ».
  - Choix automatique : si la même bobine (couleur + matière) est en double, celle dont la tête a la buse prévue au tranchage est prise.
  - Blocage : un filament de 5 g ou plus qui partirait sur un autre type de buse que celui du tranchage bloque « Lancer l'impression » et « Envoyer sur la U1 ». Une carte rouge explique le risque (sous-extrusion si une buse Standard reçoit un tranchage Haut débit) et comment corriger ; la case « Imprimer quand même avec ces buses » débloque. Le plugin vérifie aussi de son côté : sans la case, l'envoi est refusé.
- Tests : nozzle_test.py (détection, blocage côté plugin, fenêtre dans un navigateur), ajouté à run_all.py.
- Correction : l'en-tête du fichier (version affichée dans la liste des plugins d'OrcaSlicer) était resté à 0.21.0 en 0.22.0 et 0.23.0 ; corrigé, y compris dans versions\multiace_bridge_v0.22.0.py. security_test.py vérifie maintenant que l'en-tête et la version du panneau sont identiques.

## 0.22.0 (20/11/2026)
- Nouveau garde-fou ACE (case « Garde-fou : relancer après une déconnexion d'ACE » dans le panneau, cochée par défaut). Quand un ACE perd sa liaison USB, il redémarre sans sécher ni pousser. Tant qu'OrcaSlicer est ouvert, le plugin surveille l'état multiACE toutes les 2 s :
  - séchage : si un ACE est vu déconnecté puis revenu et que son séchage s'est arrêté, il est relancé 8 s plus tard avec la même température et le temps qu'il restait. Si le séchage s'arrête sans déconnexion visible (coupure trop brève pour être vue), le plugin ne relance pas tout seul : il propose un bouton « Relancer le séchage » (panneau et notification). Jamais de relance après un arrêt demandé depuis le panneau, pour un séchage automatique multiACE, ou s'il restait moins de 3 min ;
  - poussée du filament : pendant une impression uniquement, et uniquement pour la tête qui imprime (lue dans Klipper). multiACE 1.27b relance déjà la poussée après une reconnexion ; le plugin n'intervient que si l'ACE de cette tête ne pousse toujours pas après 12 s : ACE_ENABLE_FEED_ASSIST sur le slot de cette tête, au plus 3 essais espacés d'une minute, puis une alerte. Rien n'est envoyé pendant un échange, pour une tête manuelle, ni si l'ACE concerné n'est pas l'ACE actif (la commande agit sur l'ACE actif : on ne risque pas de pousser le mauvais) ;
  - chaque déconnexion, retour et relance est affiché dans le panneau (et en notification pour les alertes) : utile pour savoir combien de fois ça arrive.
- Tests : guard_test.py (21 cas de décision) et guard_live_test.py (fausse U1 qui simule une coupure d'ACE pendant une impression), ajoutés à run_all.py.

## 0.21.0 (20/11/2026)
- Code nettoyé : suppression de l'ancien générateur de profil 8 têtes et de la mémorisation des filaments associée (plus utilisés), variables mortes retirées ; analyse statique (pyflakes) sans avertissement.
- Sécurité :
  - une seule fonction de nettoyage (gcode_safe) pour toute valeur libre placée dans une commande G-code : caractères de commentaire, guillemets, retours à la ligne et caractères de contrôle retirés, longueur limitée ;
  - poids / températures / numéros reçus des fenêtres bornés (y compris valeurs infinies) ;
  - adresse de la U1 : toute entrée mal formée est refusée proprement ;
  - nom de fichier envoyé à la U1 nettoyé ;
  - moteur de l'imprimante : taille limitée (2 Mo), auto-test, et nouvelle case « Utiliser le moteur multiACE de la U1 » dans le panneau pour ne jamais télécharger de code.
- En-tête du fichier : description à jour et résumé des règles de sécurité ; licence GPL-3.0 indiquée.
- Tests : nouveaux security_test.py et run_all.py (lance toute la suite) ; profile_test.py retiré (fonction supprimée).
- Documentation : guide complet en PDF, français et anglais (dossier docs).

## 0.20.3 (20/11/2026)
- Éditeur de slot : choisir une bobine existante reprend maintenant SA couleur, sa matière, sa marque et son type (avant, seuls les poids étaient repris et le slot gardait son ancienne couleur). La case « appliquer à la bobine » est décochée dans ce cas, pour ne pas écraser la bobine avec l'ancienne couleur du slot.

## 0.20.2 (20/11/2026)
- Fenêtre d'attribution, carte « Au lancement » : pour un filament qui arrive en cours d'impression sans bobine associée à son slot, champ de poids (1000 g par défaut) et bouton « Créer la bobine ». La bobine est créée dans la table multiACE avec la couleur, la matière et la marque du slot, liée au slot ; l'analyse se met à jour et « Calibrer avant » apparaît.
- Plus de sélection de texte en bleu dans cette carte.

## 0.20.1 (20/11/2026)
- Export : quand OrcaSlicer bloque la lecture du G-code exporté (sa demande d'autorisation « open » s'affiche), le message dit maintenant de répondre « Oui » puis de réexporter, au lieu de « copie du G-code impossible ».

## 0.20.0 (20/11/2026)
- Fenêtre d'attribution : nouvelle carte « Au lancement », comme le Preflight multiACE.
  - Calibration du plateau oui / non (maillage sur la zone imprimée, au début du G-code). Non : la U1 garde le maillage précédent (la réactivation forcée par le début du G-code Snapmaker est neutralisée).
  - Calibration du flux (PA) oui / non, avec le choix des têtes mesurées au départ (chaque tête chargée au départ est listée avec sa couleur). La mesure est placée juste après le chargement automatique, quand les têtes sont pleines.
  - Pour les filaments qui n'arrivent qu'en cours d'impression : PA déjà mémorisé sur la bobine affiché, et bouton « Calibrer avant » qui ajoute la calibration de cette bobine à la file du panneau.
  - Time-lapse caméra oui / non.
  - Choix mémorisés pour la fois suivante. Appliqués à « Lancer l'impression » et à « Envoyer sur la U1 sans lancer » (ligne SET_PRINT_PREFERENCES … FORCE=1 en tête du fichier, comme multiACE). Avant, une impression lancée depuis Orca gardait les réglages de la dernière impression faite à l'écran.
- Chargement automatique au départ (déjà présent via le moteur multiACE) : expliqué dans la carte, statistique renommée « tête(s) chargée(s) automatiquement au départ ».

## 0.19.1 (20/11/2026)
- Choix de la bobine dans l'éditeur de slot : liste maison sur fond sombre (le menu Windows affichait du texte blanc sur fond blanc), avec une pastille de couleur, le nom de la couleur en français, le poids et l'endroit où la bobine est déjà montée.
- Les autres menus déroulants du panneau (matière, températures…) sont aussi lisibles.

## 0.19.0 (20/11/2026)
- Bobines sans RFID : dans l'éditeur d'un slot, menu « Bobine » pour l'associer à une bobine de la table multiACE (ACE_SPOOL_ASSIGN), en créer une nouvelle avec son poids (ACE_SPOOL_ADD), ou la détacher. Le poids et la calibration PA sont alors mémorisés sur la bobine.
- Calibration du filament : bouton « Calibrer cette bobine (PA) » dans l'éditeur du slot. Passe par la file : charge d'abord la bobine sur sa tête si besoin, puis mesure le PA (ACE_PA_CALIBRATE FORCE=1, via FLOW_CALIBRATE du firmware). multiACE mémorise la valeur sur la bobine pour cette buse : utilisable plus tard, pas seulement juste avant une impression. L'éditeur affiche le PA déjà mémorisé.
- Calibration du plateau : ligne « Calibration du plateau » sous les têtes (température 55 à 100 °C), lance la macro de la U1 AUTO_BED_MESH_CALIBRATE (chauffe, 2 min d'attente, maillage enregistré par la U1). Passe aussi par la file.
- Les calibrations demandent un homing comme les chargements (automatique si la case est cochée) et sont refusées pendant une impression.

## 0.18.0 (20/11/2026)
- Moteur d'attribution : le plugin utilise désormais le post-processeur INSTALLÉ sur l'imprimante (GET /api/preflight/pysrc, le « contrat plugin » annoncé par decay71 dans decay71/multiACE#243). Il suit donc automatiquement les mises à jour de multiACE.
- Le moteur de l'imprimante passe un auto-test avant d'être utilisé ; si l'imprimante ne le fournit pas (multiACE plus ancien) ou s'il échoue, le plugin garde sa copie intégrée 1.27b.
- La fenêtre d'attribution indique quel moteur a servi (« ⚙ moteur multiACE de l'imprimante… » ou « intégré 1.27b »).
- Brouillon de commentaire pour l'issue #243 : COMMENTAIRE_ISSUE_243.md.

## 0.17.1 (20/11/2026)
- Les boutons du panneau se calculent sur l'état prévu APRÈS la file d'attente : tu peux préparer toute une séquence d'avance (une bobine qui va quitter sa tête retrouve son bouton, celle qui va y aller affiche « prévue sur Tx »).
- Une action déjà prévue n'est plus proposée une deuxième fois.
- Sous chaque tête : « après la file : ACE x · slot y » (ou « vide ») quand la file va la changer.
- Plus de sélection de texte en bleu quand on clique dans la file.

## 0.17.0 (20/11/2026)
- Homing automatique : case « Homing automatique si nécessaire » dans le panneau (rubrique Têtes, décochée par défaut). Cochée, si la U1 n'a pas fait son homing, le plugin le fait tout seul avant de charger / échanger / décharger, sans te demander. Jamais pendant une impression. Le message de fin indique « homing automatique fait avant ».
- Séchage dans la file d'attente : « Sécher » prend sa place dans l'ordre des clics (file vide : il part tout de suite). Toujours autorisé pendant une impression. « Arrêter » le séchage part tout de suite, hors file.

## 0.16.5 (20/11/2026)
- Déchargement : le panneau attend jusqu'à 12 s que le capteur de tête se mette à jour (multiACE le rafraîchit avec du retard) avant de conclure.
- Si le capteur indique encore du filament alors que multiACE a terminé sans erreur, c'est un simple avertissement : la file n'est plus bloquée (constaté sur T3 vide physiquement mais vue « chargée »).

## 0.16.4 (20/11/2026)
- Autorisation réseau corrigée. Orca n'avait enregistré qu'une autorisation pour une seule adresse précise (…/multiace/api/version), pas pour toute la U1 : d'autres appels étaient bloqués (« AUDIT BLOCKED » dans ses journaux). Au prochain démarrage, Orca demande une fois l'accès à toute l'adresse de la U1 : il faut accepter.
- L'adresse de la U1 est relue même quand le stockage du plugin n'est pas encore prêt au démarrage (sinon aucune autorisation n'était demandée).

## 0.16.3 (20/11/2026)
- Homing et envoi « sur la U1 sans lancer » passent maintenant par l'adresse normale de la U1 (port 80), déjà autorisée dans Orca. Avant, ils utilisaient le port 7125 de Moonraker, qu'Orca bloquait (« AUDIT BLOCKED » dans ses journaux) : le homing ne pouvait pas marcher.
- Plus de demande d'autorisation réseau supplémentaire.

## 0.16.2 (20/11/2026)
- File d'attente : si la U1 est « occupée » (busy : échange multiACE, homing ou macro encore en cours), l'action attend qu'elle se libère (jusqu'à 10 min) au lieu d'échouer tout de suite.
- Message d'échec plus clair (en impression, en pause, occupée depuis plus de 10 min…) avec la marche à suivre.
- Numéro de version affiché en bas du panneau ACE, pour vérifier la version chargée par Orca.

## 0.16.1 (20/11/2026)
- File d'attente : les boutons ne se grisent plus pendant un échange multiACE ; tu peux ajouter autant d'actions que tu veux pendant qu'une tourne (seule une impression les bloque).
- Une action de la file attend la fin d'un échange multiACE en cours au lieu d'échouer.
- Double-clic de confirmation : un rafraîchissement du panneau n'annule plus le « Confirmer ? » (c'est ce qui empêchait le séchage de partir). La confirmation s'annule seule après 6 s.
- Boutons de séchage toujours actifs, même pendant un chargement.

## 0.16.0 (20/11/2026)
- File d'attente : charger, échanger et décharger s'enchaînent. Tu peux cliquer plusieurs actions à la suite (double-clic pour confirmer chacune), elles partent dans l'ordre.
- Chaque action est revérifiée au moment de partir : « Charger » devient « Échanger » si la tête est occupée entre-temps, et une action déjà faite est sautée (« Déjà en place », « Déjà vide »).
- Au premier échec, la file se met en pause et rien d'autre ne part. Boutons : Reprendre, Vider la file, ✕ pour retirer une action. « Faire le homing puis reprendre » relance toute la file.
- Le séchage ne passe pas par la file : il part tout de suite, même pendant un chargement.
- Auteur du plugin : « Dragg avec son ami Claude » (plus aucune donnée personnelle dans le plugin, les anciennes versions et les tests).

## 0.15.4 (20/11/2026)
- Homing : avant un chargement, un échange ou un déchargement, le plugin vérifie que la U1 est référencée. Sinon il propose « Faire le homing puis relancer » (G28, puis l'action est relancée toute seule) ou « Homing seul ». Refusé pendant une impression.
- Erreurs lisibles : plus de trace Python de Moonraker dans le panneau, seulement le message en français.
- Déchargement vérifié : si du filament est encore détecté dans une tête après la commande, le panneau le dit au lieu d'afficher « Terminé ».
- Actions affichées en clair (« Échange T1 ← ACE 1 slot 1 », « Séchage ACE 2 (50 °C, 4 h) »…) au lieu des noms de macros.
- Autorisation réseau demandée aussi pour Moonraker (port 7125) au lancement d'Orca : sert au homing et à l'envoi vers la liste des fichiers de la U1.

## 0.15.3 (20/11/2026)
- Filaments mixtes d'Orca 2.5 : ligne « Mélange filament X = … » dans la fenêtre, et alerte si un composant partage sa tête avec un autre filament (sinon : un échange de bobine à chaque couche).
- Un filament mixte ne provoque plus d'erreur « pas de bobine » (il n'est jamais envoyé tel quel à l'imprimante).
- Purge : la table de rinçage n'est plus multipliée deux fois (Orca l'écrit déjà multipliée).
- Purge : si la table n'a pas la taille attendue, on laisse la purge par défaut de multiACE au lieu d'une table mal lue.
- Description du plugin mise à jour dans la liste des plugins d'Orca.
- Kit de test du mélange : dossier `kit_test_melange\`.

## 0.15.2 (19/11/2026)
- Correction : la fenêtre d'attribution ne s'ouvrait plus à l'export (elle était créée pendant l'export, ce qu'Orca refuse). Elle s'ouvre maintenant ~1 s après.

## 0.15.1 (19/11/2026)
- Plan optimal complet : étapes numérotées dans l'ordre (retirer, déplacer, poser à côté si deux bobines échangent leur place) et disposition finale ACE 1 puis ACE 2, slots 1 à 4.
- Purge : lecture correcte des tables de rinçage par buse d'Orca 2.5 (4 tables à la suite, avant lues à tort comme une seule table 10 × 10).
- Vérifié sur un vrai G-code (casse-noisette) : grammes, type de buse, têtes prévues et miniature bien lus.

## 0.15.0 (19/11/2026)
- Fenêtre d'attribution refaite : miniature de l'objet, alertes, grammes nécessaires / restants, type de buse rappelé dans le choix des bobines.
- Suivi en direct : si tu changes une bobine, l'attribution se recalcule sans réexporter ; le plan appliqué est détecté.
- Bouton Imprimer d'Orca redirigé vers la fenêtre d'attribution (l'envoi direct d'Orca est annulé, c'est normal).
- Lancement bloqué tant que la U1 imprime ou si les bobines ont changé depuis l'analyse.
- Purge par paire de couleurs calculée comme le Preflight multiACE (ACE_SET_PURGE, 40 à 150 mm).
- Alertes : filament insuffisant sur une bobine, type de buse différent du tranchage.
- Mode « par couche » retiré.

## 0.14.2
- Suppression automatique de l'ancien profil « Snapmaker U1 multiACE » (8 têtes).

## 0.14.1
- Accès réseau demandé dès le lancement d'Orca ; bouton « Autoriser et réessayer ».
- Réglages gardés hors du dossier du plugin (plus perdus à la réinstallation).

## 0.14.0
- Plan optimal : placement des bobines qui minimise les échanges, bobines en double de même couleur utilisées.
- Ajout automatique du plugin de tranchage au profil de traitement.

## 0.12.0
- Couleurs Orca avec transparence (#RRGGBBAA) correctement lues : plus de pastilles grises.

## 0.11.0
- On reste sur le profil U1 4 têtes ; filaments mémorisés et restaurés au changement de profil.

## 0.10.0
- Choix forcé d'une bobine pour chaque couleur ; noms de couleur en français.

## 0.9.0 / 0.9.1
- Attribution automatique des couleurs aux bobines ACE à l'export, dans une fenêtre par-dessus l'Aperçu.

## 0.8.0
- Écran de la U1 incrusté dans le panneau ; panneau réductible.

## 0.7.0
- Modification de la couleur, matière et poids des bobines depuis le panneau.

## 0.6.x
- Séchage des ACE (aussi pendant une impression) et quantité de filament ; correction du temps restant affiché.

## 0.5.0
- Envoi du G-code exporté vers le Preflight multiACE, avec fenêtre sans quitter l'Aperçu.

## 0.4.x
- Panneau ACE ancré : têtes, bobines, charger / décharger / échanger ; ouverture automatique.

## 0.3.0
- Onglet multiACE : interface web multiACE dans OrcaSlicer.
