# Construire le site

Le site est fabriqué par un programme à partir de deux choses : les données des
projets (`_data/projects.json`) et les gabarits (`_gen/templates/`). Les pages
produites ne se modifient pas à la main : on modifie la donnée ou le gabarit,
puis on relance le build.

## La commande

```
python3 _gen/build.py
```

Elle écrit dans le dépôt :

- les 42 pages projet (14 projets × français, anglais, arabe) ;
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
```

`verify` classe les écarts en trois familles : identique octet pour octet,
identique après remise en clair des entités et des espaces, ou vraiment
différent. Un fichier qui tombe dans la dernière famille doit être expliqué
avant publication.

## Où est quoi

| Fichier | Rôle |
| --- | --- |
| `_data/projects.json` | tout le contenu des projets : titres, textes, photos, légendes, textes alternatifs, bandeau de contact utilisé, et les textes de la page portfolio |
| `_gen/build.py` | le build : lit la donnée, remplit les gabarits, écrit les pages |
| `_gen/templates/head.html` | le `<head>` commun (titre, description, canonical, og, hreflang) |
| `_gen/templates/header.<lang>.html` | l'en-tête ; `{{slug}}` y marque le lien de langue |
| `_gen/templates/footer.<lang>.html` | le pied de page |
| `_gen/templates/cta-<variante>.<lang>.html` | le bandeau de contact en bas des pages projet |
| `_gen/templates/cta-portfolio.<lang>.html` | le même bandeau, version portfolio |
| `_gen/templates/dialog.<lang>.html` | la visionneuse d'images |
| `_gen/gen.py` | génère les pages service, le 404 et les sitemaps |
| `_gen/c_fr.py`, `c_en.py`, `c_ar.py` | le texte des pages service, un fichier par langue |
| `_gen/migrate_extract.py` | l'extraction d'origine : a fabriqué la donnée et les gabarits à partir des pages écrites à la main. Ne tourne pas au build. |

## Ajouter un projet

1. Déposer les images dans `assets/img/`.
2. Ajouter un objet dans `projects` de `_data/projects.json` : `slug`, `card`
   (la vignette du portfolio, dans les trois langues), puis un bloc `pages`
   par langue avec `title`, `desc`, `eyebrow`, `h1`, `lead`, `meta`, `hero`,
   `chip`, `notice`, `prose`, `aside`, `gallery`, `next`, `cta`.
3. Relancer `python3 _gen/build.py`.

Le plus simple est de copier un projet existant et de remplacer son contenu :
la structure est la même pour tous.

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
