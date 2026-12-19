# multiACE Bridge – Appli Android (« Bridge Android »)

> 📱 **Ceci est l'appli Android, pas le plugin OrcaSlicer.** Le plugin multiACE Bridge a ses releases `v0.x` (et lui seul part sur Orca Cloud) ; l'appli a les siennes, `android-v1.x` (`mobile-v1.0.x` avant), toujours en pré-version.

**Français** · [English](#english)

Application Android **non officielle** pour piloter une **Snapmaker U1** (firmware étendu paxx12 + **multiACE**) depuis le téléphone, dans l'esprit de **multiACE Bridge**, le plugin OrcaSlicer de ce dépôt. Par Dragg avec son ami Claude.

> **Version d'essai.** Chaque version d'essai est publiée en **pré-version** `android-v1.1.0.N`, titrée « 📱 Appli Android … — pas le plugin » (page *Releases* du dépôt, APK en pièce jointe) ; l'appli d'essai la propose toute seule à l'ouverture. Commence par une petite pièce, reste à côté de l'imprimante.

## D'où elle vient

Elle est tirée de **[U1 Home](https://github.com/fustvmax-png/u1-home)** de **Fabrice** (version 10.1), sous licence **GNU AGPL-3.0**, que nous gardons. Merci à lui. Le moteur de tranchage intégré est celui de **[Your One Slicer for Android](https://github.com/taylormadearmy/u1-slicer-for-android)** v5.0.15 (AGPL-3.0), utilisé tel quel (empreinte vérifiée à chaque construction).

Ce dossier `mobile/` est sous **AGPL-3.0** (voir `LICENSE` et `SOURCES-AGPL.txt`) ; le plugin multiACE Bridge, à la racine du dépôt, reste sous GPLv3.

## Ce qu'elle fait

Tout ce que fait U1 Home 10.1 : état de l'imprimante et caméra, têtes T1-T4 aux couleurs des bobines, fichiers, page multiACE (bobines, charger / décharger, séchage), MakerWorld → tranchage sur le téléphone, historique, entretien, widgets, notifications.

Ce que Bridge Android ajoute :

- **Envoi compressé** (comme Bridge 0.70.2) : la U1 n'a que le Wi-Fi 2,4 GHz ; un G-code de plus de 2 Mo part zippé (« .ufp », 3 à 4 fois plus petit) et la U1 le dézippe elle-même avant d'imprimer. Si elle refuse, le fichier normal part tout de suite. Réglage « Envoi compressé (plus rapide) », activé par défaut.
- **« Préparer avec le Preflight de multiACE »** : après le tranchage, le G-code d'origine part dans la boîte d'arrivée de multiACE et la page multiACE s'ouvre pour finir la préparation (couleurs, échanges de bobines), comme Bridge sur le PC. Conseillé en multicolore.
- **Accueil comme l'appli officielle**, au style de Bridge : « Mes appareils ▾ » en haut (changer d'imprimante ou en ajouter une), l'état et le nom de l'imprimante, la caméra, une carte « Commande › » (buse, plateau, cavité) et une carte « Filament › » (têtes 1 à 4 en anneaux à la couleur de la bobine ; le titre ouvre les MMU).
- **Onglet MultiACE comme le panneau de Bridge** : têtes T1-T4 en cartes, puis une rangée de bobines par MMU (anneau à la couleur, part colorée selon le reste, numéro du slot, pastille « T1 » de la tête alimentée, nom de la couleur), bouton « Sécher » ; toucher une bobine ouvre ses actions (charger, décharger, couleur, matériau, quantité).
- **Choix de couleur des bobines** : 29 couleurs avec leur vraie pastille, aux noms de Bridge, plus la couleur personnalisée.
- Le nom, l'icône et les visuels de multiACE Bridge (aucune photo de produit de marque).
- Mises à jour lues sur les releases `android-v…` (et les anciennes `mobile-v…`) de ce dépôt (les releases `v0.x` sont celles du plugin).

Elle s'installe **à côté** de U1 Home (paquet `fr.dragg.multiacebridge`).

## Construire

`build.sh` construit, teste et signe l'APK sans Gradle (JDK 17, plateforme Android 35, build-tools 35.0.0 : ceux du système s'ils sont là, sinon téléchargés). Il télécharge le moteur de tranchage depuis la release v5.0.15 de Your One Slicer et vérifie son empreinte. Il faut une clé : `KEYSTORE` (fichier) et `KEYSTORE_PASS` (variable d'environnement, jamais dans le dépôt).

Sur GitHub, le workflow `.github/workflows/mobile-apk.yml` construit l'APK d'essai à chaque modification de `mobile/` (branche `mobile`), signé avec une clé de test, et le publie en pré-version `android-v<version>.<construction>` : jamais « dernière version » du dépôt, jamais sur Orca Cloud.

---

## English

**Unofficial** Android app to control a **Snapmaker U1** (paxx12 extended firmware + **multiACE**) from your phone, in the spirit of **multiACE Bridge**, the OrcaSlicer plugin in this repository. By Dragg with his friend Claude.

> **Test version.** No release yet: the test APK is built by GitHub (*Actions* tab, `multiACE-Bridge-Mobile` artifact). Start with a small part and stay near the printer.

It is based on **[U1 Home](https://github.com/fustvmax-png/u1-home)** by **Fabrice** (version 10.1), under the **GNU AGPL-3.0**, which we keep. Thanks to him. The built-in slicing engine is the one from **[Your One Slicer for Android](https://github.com/taylormadearmy/u1-slicer-for-android)** v5.0.15 (AGPL-3.0), used as is (its checksum is verified at every build). This `mobile/` folder is under **AGPL-3.0**; the multiACE Bridge plugin at the root of the repository stays under GPLv3.

Added by multiACE Bridge Mobile: **compressed upload** (`.ufp`, 3 to 4 times smaller over the U1's 2.4 GHz Wi-Fi, with automatic fallback; setting on by default), **"Prepare with the multiACE Preflight"** (the original G-code goes to the multiACE inbox and the multiACE page opens to finish colors and spool swaps), the multiACE Bridge name, icon and visuals, and updates read from this repository's `mobile-v…` releases. It installs **next to** U1 Home (package `fr.dragg.multiacebridge`).
