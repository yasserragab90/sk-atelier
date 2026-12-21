# /admin — لوحة الإدارة

Panneau d'administration du site, en arabe, pour le téléphone.

Il sert à une chose pour l'instant : **publier un projet avec ses photos**.
D'autres écrans viendront un par un (modifier un projet, changer les textes).

## Comment ça marche

Le site est statique : il n'y a pas de serveur pour recevoir un formulaire. La
page écrit donc directement dans le dépôt, par l'API GitHub.

1. Les photos choisies sur le téléphone sont réduites sur place (canvas) :
   héros 1600 × 1000, galerie 1600 × 1200, vignette 800 × 1000, JPEG 80-82 %.
   Le ré-encodage efface au passage les données EXIF, dont la position GPS.
2. Elles sont envoyées dans `assets/img/` sous le nom `proj-<slug>-<n>.jpg`,
   plus `-1-sm.jpg` pour la vignette.
3. Le projet est ajouté en tête de `_data/projects.json`, dans les trois
   langues (fr, en, ar).
4. Un seul commit, puis `.github/workflows/build.yml` relance
   `_gen/build.py` et committe les pages régénérées : c'est ce commit-là que
   GitHub Pages publie.

La page ne génère jamais de HTML elle-même : elle écrit la donnée, le build
fait les pages. Une seule source de vérité, `_gen/build.py`.

## La clé

Il faut une clé GitHub « fine-grained », limitée à ce dépôt :

- Repository access : `sk-atelier` seulement
- Permissions : Contents = Read and write
- Durée : un an

Elle est conservée dans le `localStorage` du navigateur, sous la clé
`skat.admin.token`, et n'est envoyée qu'à `api.github.com`. Aucun script
extérieur n'est chargé par cette page : ne pas y ajouter de CDN.

Pour la retirer : bouton « خروج » dans le panneau, ou
github.com/settings/personal-access-tokens.

## Fichiers

| Fichier | Rôle |
| --- | --- |
| `index.html` | la coquille : barre, zone de vue, chargement du script |
| `admin.css` | les styles, repris des jetons de `assets/css/main.css` |
| `admin.js` | toute la logique : étapes, photos, API GitHub |

`robots.txt` interdit `/admin/` aux moteurs de recherche. La page est en
`noindex` de toute façon.
