# La base du panneau

Ce dossier contient le schéma Supabase du panneau et explique comment la
donnée voyage. Il ne contient aucun secret.

## Ce qui change, et ce qui ne change pas

Le site reste statique sur GitHub Pages. Il ne parle jamais à la base : il
continue de lire `_data/projects.json` et `_data/site.json`, et le build
continue de produire les mêmes 86 pages, sans une ligne modifiée.

```
téléphone ──► base Supabase ──► job « Sync » ──► _data/*.json ──► build ──► Pages
                    ▲                                   (ce que le site sert)
                    └── photos dans le bucket, recopiées dans assets/img
```

La base est la seule source d'écriture. Le job `Sync` tourne toutes les cinq
minutes (ou à la main) : il lit la base, réécrit les deux fichiers, recopie
les photos qui manquent et relance le build. Un projet publié apparaît donc
sur le site en quelques minutes, pas à la seconde.

## Les tables

| table | rôle |
| --- | --- |
| `site` | une seule ligne (`id = 'sk'`) : email, instagram, contacts, textes courts, plus `portfolio` et `build`, les deux blocs que le build lit et que le panneau ne modifie pas |
| `projects` | un projet : `slug`, `position`, `hidden`, `type`, `status`, la couverture (`card_img`, `card_w`, `card_h`, `card_cats`) |
| `project_texts` | une ligne par projet et par langue : `label`, `title`, `text`, `alt` (la carte) et `page` (la page entière, en `json`) |
| `revisions` | une ligne par écriture : qui, quand, quoi, et l'état d'avant dans `snapshot` — c'est le journal et c'est ce qui rend l'annulation possible |

Deux choix à expliquer :

- **`page` est un document, pas des colonnes.** La prose, les galeries et les
  métadonnées des dix-neuf projets écrits à la main ont été composées une par
  une ; les éclater en colonnes pour les recomposer à l'identique serait un
  risque pour aucun gain. Le panneau n'y touche que pour les projets qu'il
  crée lui-même.
- **`json` et non `jsonb`.** `jsonb` réordonne les clés : la synchronisation ne
  pourrait plus rendre les fichiers octet pour octet. `json` garde le texte tel
  quel, et le test `_gen/tests/test_roundtrip.py` le vérifie.

Les photos ne sont pas une table : une page désigne ses images par leur chemin
(`assets/img/...`), et c'est ce chemin qui dit au job quoi recopier depuis le
bucket. Une seule vérité, pas deux.

## Sécurité

- RLS partout, et **aucune politique pour `anon`** : la clé publique seule ne
  lit ni n'écrit rien.
- Le panneau se connecte avec un compte (email + mot de passe) ; les deux
  personnes du studio sont invitées depuis le tableau de bord. La session est
  rafraîchie automatiquement et reste sur l'appareil.
- La clé `service_role` ne quitte jamais GitHub Actions (deux secrets). Elle
  n'est ni dans le dépôt, ni dans le navigateur.
- Le bucket `photos` est privé.

## Ce que Yasser fait une fois, sur son téléphone

1. **Créer le compte Supabase** avec l'email de l'atelier, puis vérifier
   l'email (le code arrive dans cette boîte).
2. **New project** : nom `sk-atelier`, mot de passe de base de données (le
   garder de côté), région `eu-central` ou `eu-west`.
3. Attendre deux minutes que le projet soit prêt.
4. **SQL Editor → New query** : coller tout `db/schema.sql`, puis **Run**.
   Le script peut être relancé sans rien casser.
5. **Project Settings → API** : copier `Project URL` et la clé `anon`
   (les deux sont publiques, ce ne sont pas des secrets) et me les envoyer.
6. **Project Settings → API → service_role** : copier la clé `service_role`,
   puis dans GitHub → Settings → Secrets and variables → Actions, créer
   `SUPABASE_URL` et `SUPABASE_SERVICE_KEY` avec ces deux valeurs. Cette clé
   ne s'envoie à personne, pas même à moi.
7. **Authentication → Users → Invite** : inviter son adresse et celle de
   Siwar, et choisir les mots de passe. Puis **Authentication → Providers →
   Email** : désactiver « Allow new users to sign up », pour que personne
   d'autre ne puisse se créer un compte.
8. Me dire que c'est fait : je lance la migration (les 19 projets et les
   textes passent dans la base), je vérifie que le site reconstruit à
   l'identique, et je branche le panneau sur la base.

## Ce qui a été vérifié, et comment

- `_gen/tests/test_roundtrip.py` : les deux fichiers du dépôt passent par la
  migration puis par la synchronisation, et doivent ressortir **identiques
  octet pour octet**. C'est la preuve que la base ne perd rien.
- `_gen/tests/run.sh` : le panneau est piloté contre un faux serveur qui imite
  l'API GitHub et Supabase. Publication, édition, annulation, contacts — dans
  les deux dos.
- `_gen/tests/test_sync.sh` : la chaîne entière. Base intacte → fichiers
  identiques ; publication depuis le panneau → trois photos dans le bucket et
  une ligne de plus ; synchronisation → le projet et ses photos arrivent dans
  le dépôt, les dix-neuf autres projets inchangés ; build → seule la nouvelle
  page et les sitemaps bougent.

Ce qui n'a pas pu être vérifié ici : le comportement d'un vrai projet
Supabase (RLS réellement appliquée, latence, quotas). Il faut le compte pour
ça, et c'est la première chose à faire après l'étape 4.
