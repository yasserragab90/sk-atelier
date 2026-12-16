# Éditeur du site

Page d'administration : `https://yasserragab90.github.io/sk-atelier/admin/`

Elle ne sert qu'à écrire la donnée des projets. Le site lui-même reste fabriqué
par `_gen/build.py` à partir de `_data/` ; l'éditeur ne fait qu'écrire des
fichiers JSON dans `_data/projects/`.

## Ce que l'éditeur modifie

- les projets : un fichier par projet, en trois langues (français, anglais, arabe) ;
- les photos : dépôt dans `assets/img/`, avec le texte alternatif et la légende ;
- la vidéo : un lien YouTube ou Vimeo suffit, la page affiche le lecteur ;
- la carte du projet dans la grille du portfolio ;
- le bloc « autres projets » et le bandeau de contact en bas de page.

Enregistrer écrit dans le dépôt, et GitHub Pages republie le site tout seul en
une minute environ. Il n'y a pas de brouillon : ce qui est enregistré est en
ligne. Pour préparer un projet sans le publier, le laisser de côté et
l'enregistrer quand il est prêt.

## Ce que l'éditeur ne modifie pas encore

Les pages d'accueil, « à propos », contact et devis sont écrites à la main dans
le dépôt, et le texte des pages service et des questions fréquentes est dans le
programme (`_gen/c_fr.py`, `c_en.py`, `c_ar.py`). Ces pages demandent une
deuxième passe pour entrer dans l'éditeur.

## Trois règles

- **L'adresse de la page** (`slug`) ne change pas sur un projet déjà publié :
  c'est elle qui donne l'adresse `projet-<slug>.html`. La changer casse le lien.
- **La position** : `0` met le projet en tête du portfolio. Les projets existants
  vont de 1 à 19.
- **Les mentions** « Réalisé · photographie » et « Visuel 3D · concept non
  réalisé » restent obligatoires : une image de synthèse ne se présente jamais
  comme un espace livré.

## Mise en service (une fois)

L'éditeur s'appuie sur Sveltia CMS Additions, un service gratuit hébergé sur
Cloudflare Workers. Il faut :

1. un compte Cloudflare gratuit, au nom de l'atelier ;
2. déployer le Worker depuis <https://sveltiacms.app/docs/additions/setup> ;
3. allumer l'adresse de production du Worker (Workers & Pages > le Worker >
   Domains) ;
4. recopier cette adresse dans `base_url` de `config.yml`, à la place de
   `REMPLACER-PAR-LE-WORKER` ;
5. lancer l'assistant du Worker pour créer le premier compte administrateur et
   le relier au dépôt `yasserragab90/sk-atelier` ;
6. créer un compte pour chaque personne qui édite, depuis l'écran
   d'administration du Worker.

Coût : 0. Les comptes sont gérés par le Worker (nom d'utilisateur et mot de
passe), les personnes qui éditent n'ont pas besoin d'un compte GitHub.

## Après une modification de `config.yml`

`config.yml` décrit la donnée champ par champ. Si un champ de la donnée n'y est
pas décrit, Sveltia le signale à l'ouverture et peut l'effacer à
l'enregistrement. Contrôle avant de publier une modification de ce fichier :

```
python3 _gen/build.py --check    # le site ne bouge pas
python3 _gen/check_cms.py        # le schema couvre bien toute la donnee
```
