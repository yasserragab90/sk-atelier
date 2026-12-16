# Comment modifier le site

Le site est publié automatiquement depuis ce dépôt (GitHub Pages).
Après chaque modification, la version en ligne se met à jour toute seule en une minute environ.

## Modifier un texte

1. Ouvrir la page du fichier à modifier (par exemple `services.html` pour la page Services en français,
   ou `ar/services.html` pour la même page en arabe).
2. Cliquer sur le crayon en haut à droite du fichier.
3. Corriger le texte entre les balises, sans toucher aux balises elles-mêmes (`<p>`, `<h2>`, `<strong>`…).
4. Cliquer sur le bouton vert **Commit changes**.

## Les pages projet et le portfolio sont fabriquées

Les 57 pages projet, leurs versions anglaise et arabe, et les trois pages
portfolio ne s'écrivent plus à la main : elles sont fabriquées par un programme
à partir de `_data/`. Voir `BUILD.md`.

- Pour changer un projet, une légende de photo ou un texte : passer par
  l'éditeur, `https://yasserragab90.github.io/sk-atelier/admin/` (mode d'emploi
  dans `admin/README.md`). À la main, c'est le fichier du projet dans
  `_data/projects/`, puis relancer le build.
- Ne pas corriger directement `projet.html`, `projet-*.html` ou `portfolio.html` :
  la correction disparaîtrait au build suivant.
- Les pages `services.html`, `processus.html` et `faq.html` viennent de
  `_gen/c_fr.py`, `_gen/c_en.py` et `_gen/c_ar.py`.
- `index.html`, `a-propos.html`, `contact.html` et `devis.html` restent écrites
  à la main : c'est là que la modification au crayon reste la bonne méthode.

## Remplacer une image

1. Ouvrir le dossier `assets/img/`.
2. Cliquer sur **Add file** puis **Upload files**.
3. Déposer la nouvelle image **avec exactement le même nom de fichier** que l'ancienne
   (par exemple `concept-villa.jpg`). Elle remplace l'ancienne automatiquement.
4. Cliquer sur **Commit changes**.

## Règles à respecter

- Chaque page existe en trois langues : le français à la racine du dépôt,
  l'anglais dans `en/`, l'arabe dans `ar/`. Une modification de texte doit être
  faite dans les trois.
- Ne pas renommer les fichiers, ne pas déplacer les dossiers, ne pas supprimer `assets/`.
- Le téléphone, l'e-mail et le lien WhatsApp sont répétés dans chaque page : si l'un change,
  il faut le corriger partout (recherche du texte dans le dépôt).
- Le bouton WhatsApp flottant est en bas de chaque page. Son message pré-rempli est
  écrit dans le lien `wa.me` : en français « Bonjour, j'ai vu votre site et j'aimerais
  un devis. », en arabe une phrase équivalente. Pour le changer, modifier le lien.
- Les photographies de réalisations (`assets/img/salon-*.jpg`) ne doivent jamais être
  présentées comme des visuels 3D, et inversement : les mentions « Réalisé » et
  « Concept 3D » qui les accompagnent sont à conserver.
- Pour changer l'adresse du site (domaine personnalisé), voir la section « Mise en ligne » du `README.md`.
