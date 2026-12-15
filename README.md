# SK ATELIER — site bilingue français / arabe

Site statique, sans dépendance externe. Il s'ouvre directement depuis ce dossier
(double-clic sur `index.html`) et fonctionne tel quel sur un serveur.

## Structure

```
index.html  a-propos.html  services.html  portfolio.html  projet.html  contact.html  devis.html
ar/                     mêmes sept pages en arabe (dir="rtl", mise en page inversée)
assets/css/main.css     tout le style, y compris les règles arabes
assets/css/fonts.css    polices auto-hébergées (Cormorant Garamond, Inter, Noto Kufi Arabic)
assets/js/main.js       galerie, formulaire, menu
assets/img/             logo, favicons, images
sitemap.xml  robots.txt
```

## Mise en ligne

Le site est servi depuis un sous-dossier :
`https://yasserragab90.github.io/sk-atelier/` (GitHub Pages).

Les URL absolues (partage social et référencement) utilisent déjà cette base :
`og:url`, `og:image` et ses dimensions, les liens `hreflang`, `sitemap.xml`
et `robots.txt`. Chaque page porte un commentaire qui les signale.

Le jour où un domaine réel arrive, remplacer cette base partout :
`<head>` des quatorze pages, `sitemap.xml`, `robots.txt`.
Puis déclarer le site et le sitemap dans Google Search Console.

1. Téléverser le contenu de ce dossier dans le sous-dossier du site.
2. Vérifier que `assets/` suit, sinon les polices et les images manquent.

## Formulaire

`devis.html` n'envoie rien à un serveur. Le bouton principal prépare le message et
l'ouvre dans WhatsApp (`wa.me`) ; l'option secondaire prépare un e-mail (`mailto:`).
C'est le visiteur qui envoie, depuis son propre compte.

La validation (nom, téléphone, message, consentement) est dans `assets/js/main.js`,
avec les messages d'erreur écrits dans la page.

Pour recevoir les demandes côté serveur : renseigner `FORM_ENDPOINT`, en haut du bloc
« formulaire de devis » de `assets/js/main.js`, avec l'URL d'un service de formulaire
(Formspree, Netlify Forms, Basin, script PHP…). C'est le seul endroit à modifier :
le bouton principal envoie alors le formulaire par `fetch`, sans changer le HTML.

## Images

Deux familles, et elles ne se mélangent pas.

**Photographies (réalisé).** `salon-01.jpg` à `salon-07.jpg` sont des photographies
de l'espace livré (beauty center, Béni Khiar). Elles portent la mention « Réalisé ·
photographie » là où elles sont présentées, et nulle part la mention 3D.
`salon-01` est le format large 16/10 de la page d'accueil et de la fiche projet ;
les autres sont en 4/3 ou 4/5. Chaque fichier a une version `-sm` (800 px) pour les
petits écrans.

**Visuels 3D (concepts).** `concept-*.jpg` et `ig-*.jpg` sont des images de synthèse.
Elles restent signalées comme telles : pastille « Visuel 3D · concept non réalisé »
sur les pages, légende « Concept 3D » ou « Étude 3D » dans les galeries, et note en
tête de la section correspondante du portfolio. Ne jamais retirer ces mentions :
elles distinguent une intention d'un chantier livré.

Les trois études reprises d'Instagram (`ig-*.jpg`) mesurent 459 x 458 px : elles sont
déclarées à cette taille et affichées dans un cadre carré, sans agrandissement.

Pour remplacer une photographie : déposer le fichier dans `assets/img/` sous le même
nom, en gardant la même proportion.

## Nom du projet

Le nom du projet livré apparaît **une seule fois par langue**, dans le `<h1>` de
`projet.html` et de `ar/projet.html` (repéré par un commentaire juste au-dessus).
Le titre de l'onglet et les métadonnées de partage sont volontairement génériques
(« Réalisation — salon de beauté »), et les listes du portfolio et de l'accueil
parlent du « salon de beauté » sans nom de marque : changer le nom du projet, c'est
donc une ligne à modifier par langue.

## Contenus à confirmer avant publication

Adresse postale de l'atelier, horaires, et page Facebook (aucune adresse vérifiée à
ce jour : elle n'est donc pas affichée, plutôt que devinée).
Aucun nom de projet, client, lieu, date ni témoignage n'a été inventé.

## Pages projet (concepts 3D)

Dix pages projet, en français et en arabe, reprennent les dix études publiées sur
Instagram (`projet-villa-tunis.html`, `projet-villa-grombalia.html`,
`projet-terrasse-grombalia.html`, `projet-concept-villa.html`,
`projet-cuisine-luxueuse.html`, `projet-hall-villa.html`,
`projet-sk-creativity.html`, `projet-chambre-fille.html`,
`projet-hammam-oriental.html`, `projet-salon-nocturne.html`, et leurs équivalents
dans `ar/`).

Chaque page est construite sur le gabarit de `projet.html` : mêmes sections, mêmes
classes. Elle contient le titre, une phrase de description, les champs connus
(type, lieu, plateforme, statut, date de publication), une image légendée
« Concept 3D · non réalisé », la légende d'origine de l'auteure et le lien vers la
publication.

Les images `proj-*.jpg` sont découpées dans les publications d'origine (captures
d'écran de 3ds Max, vidéos verticales). Elles mesurent de 448 à 1048 px de large :
c'est la résolution disponible sur Instagram. Pour les améliorer, il suffit de
déposer un export rendu sous le même nom de fichier.

Aucun fait n'est ajouté à la légende d'origine : ni client, ni surface, ni budget,
ni date de livraison. Le lieu n'est indiqué que lorsque la légende le donne.
