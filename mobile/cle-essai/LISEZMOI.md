# Clé d'essai (publique)

`essai.keystore` signe **seulement les APK d'essai** construits par GitHub Actions (branche `mobile`).
Son mot de passe est public : `android`, comme la clé de débogage d'Android. Elle ne protège rien :
elle sert juste à ce que chaque APK d'essai s'installe par-dessus le précédent.

Les vraies versions (releases `mobile-v…`) seront signées avec la clé de Dragg, gardée hors du dépôt
(secret GitHub). Passer de l'essai à la vraie version demande de désinstaller une fois l'appli d'essai.
