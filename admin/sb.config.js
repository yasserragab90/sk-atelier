'use strict';
/* Où est la base du studio.
   Ces deux valeurs ne sont pas des secrets : l'URL du projet et la clé
   « anon » sont publiques par construction, et la base refuse tout ce qui
   n'est pas une personne connectée (RLS). La clé « service », elle, ne doit
   jamais arriver ici : elle ne vit que dans les secrets GitHub.

   Tant que les deux champs sont vides, le panneau reste sur le dos GitHub. */
window.SB_CONFIG = {
  url: '',
  anon: ''
};
