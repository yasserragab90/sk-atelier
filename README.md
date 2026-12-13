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

1. Remplacer `VOTRE-DOMAINE` dans `sitemap.xml` et `robots.txt`.
2. Décommenter les lignes `hreflang` dans le `<head>` de chaque page, avec le domaine réel.
3. Ajouter `og:url` sur chaque page.
4. Téléverser le contenu du dossier à la racine du serveur (pas dans un sous-dossier).
5. Déclarer le site et le sitemap dans Google Search Console.

## Formulaire

`devis.html` ouvre l'application de messagerie du visiteur avec le message pré-rempli
(`mailto:`), et propose l'envoi par WhatsApp. Aucune donnée n'est stockée.
Pour recevoir les demandes côté serveur : Netlify Forms, Formspree, ou un petit script PHP
sur l'hébergement — voir le walkthrough PDF, page « The inquiry form ».

## Images

Toutes les images sont des visuels 3D, signalés comme tels sur les pages.
Pour les remplacer par des photographies de chantiers livrés : déposer les fichiers dans
`assets/img/` sous le même nom (recadrage 4:3 ou 4:5), puis retirer la pastille
« Visuel 3D · concept non réalisé » de l'image concernée et ajuster la note du portfolio.

## Contenus à confirmer avant publication

Adresse postale, horaires, et remplacement des concepts par des réalisations.
Aucun nom de projet, client, lieu, date ni témoignage n'a été inventé.
