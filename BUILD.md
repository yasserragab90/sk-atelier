# Construire le site

Le site est fabriqué par un programme à partir de deux choses : la donnée
(`_data/`) et les gabarits (`_gen/templates/`). Les pages produites ne se
modifient pas à la main : on modifie la donnée ou le gabarit, puis on relance le
build.

## La commande

```
python3 _gen/build.py
```

Elle écrit dans le dépôt :

- les 57 pages projet (19 projets × français, anglais, arabe) ;
- les 3 pages portfolio ;
- les 21 pages service, la page 404 et les 4 sitemaps (via `_gen/gen.py`, qui
  garde le texte des prestations dans `_gen/c_fr.py`, `c_en.py`, `c_ar.py`).

Rien d'autre n'est touché. Restent écrites à la main : `index.html`,
`a-propos.html`, `contact.html`, `devis.html`, `brief.html`, `reply-kit.html`,
`assets/`.

## Vérifier avant de publier

```
python3 _gen/build.py --check     # construit à côté et compare avec le dépôt
python3 _gen/verify.py            # même chose, avec le détail des différences
python3 _gen/check_cms.py         # l'éditeur admin/ couvre bien toute la donnée
```

`verify` classe les écarts en trois familles : identique octet pour octet,
identique après remise en clair des entités et des espaces, ou vraiment
différent. Un fichier qui tombe dans la dernière famille doit être expliqué
avant publication.

`check_cms` compare `admin/config.yml` à la donnée des projets. Sveltia signale
à l'ouverture tout élément de la donnée qui n'a pas de champ correspondant, et
peut l'effacer à l'enregistrement : après toute modification du schéma ou de la
donnée, ce contrôle doit répondre « aucun écart ».

## Où est quoi

| Fichier | Rôle |
| --- | --- |
| `_data/site.json` | la base provisoire du site et sa date de dernière modification |
| `_data/portfolio.json` | tout le texte de la page portfolio, une entrée par langue |
| `_data/projects/` | un fichier JSON par projet : carte du portfolio, vidéo, et les trois langues |
| `admin/` | l'éditeur en ligne (Sveltia CMS) : `index.html`, `config.yml`, mode d'emploi |
| `_gen/build.py` | le build : lit la donnée, remplit les gabarits, écrit les pages |
| `_gen/templates/head.html` | le `<head>` commun (titre, description, canonical, og, hreflang) |
| `_gen/templates/header.<lang>.html` | l'en-tête ; `{{slug}}` y marque le lien de langue |
| `_gen/templates/footer.<lang>.html` | le pied de page |
| `_gen/templates/cta-<variante>.<lang>.html` | le bandeau de contact en bas des pages projet |
| `_gen/templates/cta-portfolio.<lang>.html` | le même bandeau, version portfolio |
| `_gen/templates/dialog.<lang>.html` | la visionneuse d'images |
| `_gen/gen.py` | génère les pages service, le 404 et les sitemaps |
| `_gen/c_fr.py`, `c_en.py`, `c_ar.py` | le texte des pages service, un fichier par langue |
| `_gen/check_cms.py` | le contrôle du schéma de l'éditeur contre la donnée |
| `_gen/migrate_extract.py` | l'extraction d'origine : a fabriqué la donnée et les gabarits à partir des pages écrites à la main. Ne tourne pas au build. |

Un fichier par projet, et non un seul gros fichier : l'éditeur en ligne écrit un
projet à la fois, donc une faute de saisie ne peut abîmer qu'un projet. L'ordre
du portfolio vient du champ `order` de chaque projet (`0` passe en tête), puis
du slug à égalité.

## Ajouter un projet

Par l'éditeur : `https://yasserragab90.github.io/sk-atelier/admin/`. C'est le
chemin normal, il n'y a rien à relancer ensuite.

À la main, si besoin :

1. Déposer les images dans `assets/img/`.
2. Copier un fichier de `_data/projects/`, le renommer sur le slug du projet,
   et remplacer son contenu : `order`, `slug`, `card` (la vignette du portfolio,
   dans les trois langues), puis un bloc `pages` par langue avec `title`,
   `desc`, `eyebrow`, `h1`, `lead`, `meta`, `hero`, `chip`, `notice`, `prose`,
   `aside`, `gallery`, `next`, `cta`.
3. `python3 _gen/build.py`, puis `--check`.

Le plus simple est de copier un projet existant et de remplacer son contenu : la
structure est la même pour tous.

## Vidéo

Un projet peut porter une vidéo, à la racine de son fichier :

```
"video": {
  "url": "https://www.youtube.com/watch?v=...",
  "caption": {"fr": "...", "en": "...", "ar": "..."}
}
```

YouTube et Vimeo sont intégrés dans la page (lecteur `youtube-nocookie` ou
Vimeo sans suivi) ; tout autre lien devient un bouton qui ouvre la vidéo dans un
onglet. Un projet sans `video` ne rend rien du tout : sa page est exactement
celle d'aujourd'hui. Aucune vidéo n'est hébergée sur le site.

## Les dimensions des images

`w` et `h` (largeur et hauteur en pixels) sont facultatifs : le build les lit
dans le fichier JPEG ou PNG quand ils manquent. Ils restent écrits dans la
donnée là où ils existent déjà, et c'est la donnée qui gagne.

## Modifier l'en-tête ou le pied de page

Le texte est dans `_gen/templates/`. Une modification là-bas vaut pour toutes
les pages générées : c'est voulu. Les pages écrites à la main (`index.html`…)
ont leur propre copie de l'en-tête : si le menu ou le téléphone change, il faut
les corriger aussi.

## Après une modification

La page publiée se met à jour toute seule quand le build et la publication
tournent sur GitHub (`.github/workflows/build.yml`). Tant que la publication
par GitHub Actions n'est pas activée, c'est la branche `main` qui publie :
il faut donc committer le résultat du build en même temps que la donnée.
