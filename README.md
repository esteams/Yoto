# Flux Oli filtré pour Yoto

Flux RSS d'« Une histoire et... Oli » (France Inter) sans doublons, sans histoires en
plusieurs parties, sans bandes-annonces ni promos, et sans les histoires déjà mises
sur la carte Yoto de 5 h (listées dans `selection.json`). Les MP3 restent servis
par Radio France : seul le flux est réécrit. Une GitHub Action le régénère chaque jour.

Flux à lier dans l'appli Yoto : `https://esteams.github.io/Yoto/oli.xml`

## Mise en place

1. Ajouter à la racine le `selection.json` produit par `telecharger_oli.py`
   (dossier `Documents/yoto`), puis commit + push.
2. Settings → Pages → Source « Deploy from a branch », branche `main`, dossier `/docs`.
3. Le push lance l'Action « Mettre à jour le flux Oli » (sinon : Actions → Run workflow).

## Réglages

- `MAX_ITEMS` dans `filtrer_flux.py` : 100 par défaut (limite de pistes d'une carte). 0 = pas de limite.
- Si vous changez la carte de 5 h, remplacez `selection.json` et poussez : le flux se régénère.
