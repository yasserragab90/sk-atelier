# Comment modifier le site

Le site est publié automatiquement depuis ce dépôt (GitHub Pages).
Après chaque modification, la version en ligne se met à jour toute seule en une minute environ.

## Modifier un texte

1. Ouvrir la page du fichier à modifier (par exemple `services.html` pour la page Services en français,
   ou `ar/services.html` pour la même page en arabe).
2. Cliquer sur le crayon en haut à droite du fichier.
3. Corriger le texte entre les balises, sans toucher aux balises elles-mêmes (`<p>`, `<h2>`, `<strong>`…).
4. Cliquer sur le bouton vert **Commit changes**.

## Changer le nom du projet

Le nom du projet livré (le salon de beauté) n'apparaît qu'à un seul endroit par langue :
le grand titre de `projet.html` (français) et de `ar/projet.html` (arabe).
Un commentaire juste au-dessus du titre le signale. Modifier cette ligne suffit.

## Remplacer une image

1. Ouvrir le dossier `assets/img/`.
2. Cliquer sur **Add file** puis **Upload files**.
3. Déposer la nouvelle image **avec exactement le même nom de fichier** que l'ancienne
   (par exemple `concept-villa.jpg`). Elle remplace l'ancienne automatiquement.
4. Cliquer sur **Commit changes**.

## Règles à respecter

- Chaque page existe en deux langues : la version française à la racine du dépôt,
  la version arabe dans le dossier `ar/`. Une modification de texte doit être faite dans les deux.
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
