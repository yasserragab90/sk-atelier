# -*- coding: utf-8 -*-
# Contenu français des nouvelles pages.

SERVICES = [
    ("service-design-interieur", "Design intérieur"),
    ("service-design-commercial", "Design commercial"),
    ("service-architecture-3d", "Architecture et 3D"),
    ("service-execution-finitions", "Exécution et finitions"),
    ("service-construction-gestion", "Construction et gestion de projet"),
]

CTA = ("cta", "Un projet en tête ?", "Envoyez-nous le plan, les photos du lieu, ou simplement l'idée.")

PAGES = {}

# --------------------------------------------------------------- 01 design intérieur
PAGES["service-design-interieur"] = dict(
    title="Design intérieur : plans, matières et lumière | SK ATELIER",
    desc="Design intérieur pour appartements, villas et maisons : relevé, plans d'aménagement, matières, mobilier, éclairage et vues 3D. Étude par l'atelier, à Nabeul et à Tunis.",
    eyebrow="Prestation 01",
    h1="Le design intérieur, de l'usage à la matière.",
    lead="Plans, aménagement, matières, mobilier et lumière. L'atelier dessine l'intérieur dans son ensemble, pour un appartement, une villa ou une maison de famille.",
    schema_type="InteriorDesign",
    schema_name="Design intérieur",
    schema_desc="Étude et conception d'intérieurs résidentiels : relevé, plans d'aménagement, matières, mobilier, éclairage, vues 3D.",
    blocks=[
        ("quality", "Ce que comprend la prestation", "", [
            ("Relevé et diagnostic", "Mesures, orientation, lumière naturelle, état de l'existant, contraintes du bâtiment."),
            ("Plans d'aménagement", "Circulations, zones, rangements : chaque mètre est arbitré avant d'être meublé."),
            ("Matières et couleurs", "Planches de matières, échantillons, accords de teintes, choix des finitions."),
            ("Mobilier et éclairage", "Sélection, dessin sur mesure, plans de lumière et températures de blanc."),
            ("Vues 3D", "Voir l'espace avant de le construire, pièce par pièce."),
        ]),
        ("split", "Pour qui", "<h2>Pour qui</h2><p>Appartements, villas, maisons de famille, et pièces isolées qu'on reprend : salon, cuisine, chambre, hall, hammam. La mission va du dessin d'une seule pièce à la refonte complète d'un logement.</p><h2>Ce que nous regardons d'abord</h2><p>L'usage avant le style : qui vit là, à quelle heure, avec quelle lumière. Puis les contraintes : la structure, les réseaux existants, ce qui ne peut pas bouger.</p><p>Le budget est traité comme une donnée du projet, pas comme une mauvaise nouvelle à la fin. Il oriente les matières et le niveau de détail.</p>",
         "salon-04.jpg", "Réalisé · photographie",
         "Les trois miroirs cintrés et leurs globes lumineux, fauteuil ivoire et vase de fleurs au premier plan", 969, 1212),
        ("process", "Le déroulé", "Quatre moments, et une sortie claire à chacun.", [
            ("Rencontre et brief", "Le lieu, les usages, le budget et ce qui est fixé d'avance."),
            ("Relevé et étude", "Mesures sur place, plans de l'existant, premières intentions."),
            ("Conception et 3D", "Plans d'aménagement, planches matières, vues 3D."),
            ("Devis et exécution", "Postes chiffrés, puis réalisation si vous nous la confiez."),
        ]),
        ("prose", "Ce que vous recevez",
         "<ul><li>Les plans de l'existant et les plans d'aménagement.</li><li>Les planches de matières et les références des finitions.</li><li>La sélection du mobilier et de l'éclairage, avec ses références.</li><li>Les vues 3D des espaces principaux.</li><li>Le descriptif des postes, prêt à être chiffré.</li></ul><p>Le dossier est remis en PDF et en plans à l'échelle.</p>"),
        ("notice", "L'étude, la conception, les plans et les vues 3D sont réalisés par l'atelier. La réalisation est assurée par des corps de métier spécialisés, que l'atelier coordonne et contrôle. Le partage exact des prestations est écrit dans le devis."),
        CTA,
    ],
)

# --------------------------------------------------------------- 02 design commercial
PAGES["service-design-commercial"] = dict(
    title="Design commercial : restaurants, boutiques, bureaux | SK ATELIER",
    desc="Design des espaces commerciaux : restaurants et cafés, boutiques, bureaux, cliniques. Circulation, lumière jour et nuit, matières résistantes, vues 3D.",
    eyebrow="Prestation 02",
    h1="Des lieux qui travaillent le jour et le soir.",
    lead="Restaurants, cafés, boutiques, bureaux, cliniques. L'atelier conçoit des espaces commerciaux où la circulation, la lumière et l'entretien comptent autant que l'allure.",
    schema_type="InteriorDesign",
    schema_name="Design commercial",
    schema_desc="Conception d'espaces commerciaux : restaurants, cafés, boutiques, bureaux et cliniques.",
    blocks=[
        ("quality", "Ce que comprend la prestation", "", [
            ("Étude de l'exploitation", "Comment le lieu se remplit, se sert et se nettoie : le plan suit le service."),
            ("Circulation et confort", "Entrées, flux, places assises, acoustique, largeurs de passage."),
            ("Image et matières", "Matières qui vieillissent bien, teintes de la maison, détails qui tiennent."),
            ("Lumière jour et nuit", "Deux scènes distinctes, avec leurs niveaux et leurs ambiances."),
            ("Vues 3D", "La salle, la vitrine et le comptoir montrés avant travaux."),
        ]),
        ("split", "Pour qui", "<h2>Pour qui</h2><p>Restaurants et cafés, boutiques, bureaux et espaces d'entreprise, cliniques et cabinets. Des lieux neufs, et des lieux en activité qu'on reprend sans tout arrêter.</p><h2>Ce que nous regardons d'abord</h2><p>Le parcours du client, du trottoir à la table. Puis ce que le lieu doit supporter : passage, entretien, usure, et les contraintes d'exploitation propres au métier.</p><p>Une salle se juge à sa lumière du soir autant qu'à celle du midi. Nous dessinons les deux.</p>",
         "concept-restaurant.jpg", "Visuel 3D · concept non réalisé",
         "Salle de restaurant : banquettes vertes, tables en marbre et arche vers le bar", 1600, 1067),
        ("process", "Le déroulé", "Du service à la matière, puis au chantier.", [
            ("Rencontre et brief", "Le métier, le service, la clientèle, les contraintes du lieu."),
            ("Étude et concept", "Plan d'exploitation, zones, premières intentions de matières."),
            ("Conception et 3D", "Plans, planches matières, lumière jour et nuit, vues 3D."),
            ("Devis et exécution", "Postes chiffrés, phasage, puis réalisation."),
        ]),
        ("prose", "Ce que vous recevez",
         "<ul><li>Le plan d'aménagement et le plan d'exploitation.</li><li>Les planches de matières et les références de finitions.</li><li>Les plans de lumière, jour et nuit.</li><li>Les vues 3D de la salle et de la vitrine.</li><li>Le descriptif des postes, prêt à être chiffré.</li></ul><p>Pour un lieu en activité, le phasage du chantier se discute dès le devis.</p>"),
        ("notice", "L'étude, la conception, les plans et les vues 3D sont réalisés par l'atelier. La réalisation est assurée par des corps de métier spécialisés, que l'atelier coordonne et contrôle. Le partage exact des prestations est écrit dans le devis."),
        CTA,
    ],
)

# --------------------------------------------------------------- 03 architecture & 3D
PAGES["service-architecture-3d"] = dict(
    title="Architecture et 3D : plans, façades, visualisation | SK ATELIER",
    desc="Conception architecturale et visualisation 3D : esquisse, plans, coupes, façades, images intérieures et extérieures. Villas, extensions, façades à reprendre.",
    eyebrow="Prestation 03",
    h1="Dessiner le bâtiment, puis le montrer.",
    lead="Plans, coupes, façades et visualisations 3D. L'atelier dessine les volumes, les distribue, et les montre avant travaux.",
    schema_type="ArchitecturalService",
    schema_name="Architecture et visualisation 3D",
    schema_desc="Conception architecturale et visualisation 3D : plans, coupes, façades et images du projet.",
    blocks=[
        ("quality", "Ce que comprend la prestation", "", [
            ("Esquisse et volumes", "Implantation, gabarits, hauteurs, rapport au jardin et à la rue."),
            ("Plans et coupes", "Distribution, circulations, ouvertures, proportions des pièces."),
            ("Façades et détails", "Matériaux de façade, menuiseries, garde-corps, auvents."),
            ("Visualisation 3D", "Images intérieures et extérieures, de jour et le soir."),
            ("Coordination technique", "Électricité, éclairage et plomberie étudiés avec le projet, pas après."),
        ]),
        ("split", "Pour qui", "<h2>Pour qui</h2><p>Villas neuves ou à transformer, extensions, façades à reprendre, et projets qui ont besoin d'être vus avant d'être lancés.</p><h2>Ce que nous regardons d'abord</h2><p>Le terrain et son orientation, la lumière, les vues, les accès. Puis ce que le lieu autorise : les règles d'urbanisme applicables sont vérifiées au cas par cas, avant de dessiner.</p><p>Une image 3D n'est pas un projet. Le projet, c'est le dossier de plans et le descriptif qui l'accompagne.</p>",
         "proj-villa-tunis-1.jpg", "Concept 3D · non réalisé",
         "Villa à Tunis de nuit : bassin éclairé, façade courbe et pièces allumées", 1200, 900),
        ("process", "Le déroulé", "De l'esquisse aux images, puis aux plans d'exécution.", [
            ("Esquisse", "Volumes, implantation, premières intentions."),
            ("Avant-projet", "Plans, coupes, façades, choix des matières."),
            ("Visualisation 3D", "Images intérieures et extérieures du projet."),
            ("Plans d'exécution", "Détails pour les corps de métier."),
        ]),
        ("prose", "Ce que vous recevez",
         "<ul><li>Les plans, coupes et façades à l'échelle.</li><li>Les vues 3D intérieures et extérieures.</li><li>Le descriptif des matières et des ouvrages.</li><li>Les plans d'exécution, quand la mission les comprend.</li></ul><p>Le dossier est remis en PDF et en plans à l'échelle.</p>"),
        ("notice", "L'atelier produit les plans et les vues 3D. Les études techniques et les démarches d'autorisation sont précisées dans le devis, avec les intervenants concernés, projet par projet."),
        CTA,
    ],
)

# --------------------------------------------------------------- 04 exécution & finitions
PAGES["service-execution-finitions"] = dict(
    title="Exécution : plans, coût estimé et suivi jusqu'à la remise | SK ATELIER",
    desc="Plans d'exécution et de structure, électricité, plafonds, plomberie, carrelage, menuiseries, portes et fenêtres. Conception et 3D, coût estimé, puis suivi du projet jusqu'à la remise de la clé.",
    eyebrow="Prestation 04",
    h1="Du terrain nu à la clé en main.",
    lead="L'atelier prend le projet dans l'état où il est, terrain nu ou bâtiment existant, et le mène jusqu'au bout : conception et visualisation, plans d'exécution, puis suivi jusqu'à la remise de la clé.",
    schema_type="HomeAndConstructionBusiness",
    schema_name="Exécution, plans et suivi de projet",
    schema_desc="Plans d'exécution et de structure, lots techniques, coût estimé et suivi du chantier jusqu'à la remise.",
    blocks=[
        ("quality", "Conception et visualisation", "Le projet se voit avant d'être construit.", [
            ("Le décor dans le détail", "Le design intérieur dessiné pièce par pièce, avec les matières et les finitions."),
            ("Vues 3D", "Chaque espace montré avant travaux, de jour et le soir."),
            ("Vidéo du bâtiment", "Le projet parcouru en images animées."),
        ]),
        ("prose", "Les plans d'exécution",
         "<p>L'atelier produit lui-même tous les plans, y compris les plans de structure. Ils sont dessinés pour être exécutés et construits, pas seulement présentés.</p>"
         "<ul>"
         "<li>Les plans de construction avec la distribution : plans d'étages, coupes 2D, façades 2D, et détails exécutables et constructibles.</li>"
         "<li>Les plans de structure : béton armé et charpente métallique.</li>"
         "<li>Les plans d'électricité, toutes sortes.</li>"
         "<li>Les plans de plafonds : plâtre, dalles, ou toute autre matière.</li>"
         "<li>Les plans de plomberie, toutes sortes.</li>"
         "<li>Les plans de carrelage, avec le choix et les quantités : sols intérieurs et extérieurs, façades s'il y en a, sanitaires et salles d'eau.</li>"
         "<li>Les plans de menuiserie en panneaux, toutes sortes.</li>"
         "<li>Les plans de menuiserie aluminium, toutes sortes, selon les exigences du bâtiment.</li>"
         "<li>Les plans des portes et fenêtres et de ce qui les accompagne en fer, avec des dessins contemporains.</li>"
         "</ul>"
         "<p>Le coût estimé du projet est remis avec les plans : le client sait ce que l'ensemble coûte avant que les travaux commencent.</p>"),
        ("prose", "Le suivi jusqu'à la remise",
         "<p>L'atelier suit l'avancement du projet depuis son état initial, terrain nu ou bâtiment existant, jusqu'à la dernière étape : la remise de la clé au client.</p>"
         "<ol>"
         "<li>L'état initial : ce que l'atelier reprend au point de départ.</li>"
         "<li>Les corps de métier : les entreprises coordonnées, et l'ordre des interventions.</li>"
         "<li>Le contrôle : le chantier visité et vérifié à chaque étape.</li>"
         "<li>La remise : l'espace fini remis au client, la clé à la main.</li>"
         "</ol>"
         "<p>Les ouvrages suivis vont du sol à la dernière couche : revêtements et carrelages, plafonds et lumière, menuiseries et mobilier sur mesure, peinture et détails de finition.</p>"),
        ("split", "Pour qui", "<h2>Pour qui</h2><p>Une construction neuve à mener de bout en bout, une rénovation lourde, un bâtiment existant qu'on reprend depuis son état d'origine, ou un dossier dessiné ailleurs qu'il faut tenir sur le chantier.</p><h2>Ce que nous regardons d'abord</h2><p>L'état réel du point de départ : terrain nu, gros œuvre, ou bâtiment à reprendre. C'est lui qui décide de ce qui peut rester et de ce qui doit être refait.</p><p>Une finition réussie se joue sur des jonctions de deux millimètres.</p>",
         "salon-06.jpg", "Réalisé · photographie",
         "Le mur courbe éclairé en gorge derrière l'écran mural, horloge dorée à droite, sol en marbre", 1165, 874),
        ("notice", "Les plans, les vues 3D et le coût estimé sont établis par l'atelier. L'exécution est réalisée par des corps de métier spécialisés, coordonnés et contrôlés par l'atelier. Le périmètre exact de chaque mission est écrit dans le devis."),
        CTA,
    ],
)

# --------------------------------------------------------------- 05 construction & gestion
PAGES["service-construction-gestion"] = dict(
    title="Construction et gestion de projet, entreprise générale | SK ATELIER",
    desc="Construction, entreprise générale et gestion de projet : planning, coordination des lots, contrôle qualité et réception. Un seul interlocuteur du début à la remise.",
    eyebrow="Prestation 05",
    h1="Un seul interlocuteur, du gros œuvre à la remise.",
    lead="Construction, entreprise générale, supervision et coordination. L'atelier tient le planning, l'ordre des métiers et le contrôle qualité.",
    schema_type="GeneralContractor",
    schema_name="Construction et gestion de projet",
    schema_desc="Construction, entreprise générale, supervision de chantier et coordination des corps de métier.",
    blocks=[
        ("quality", "Ce que comprend la prestation", "", [
            ("Entreprise générale", "Un interlocuteur pour l'ensemble des lots."),
            ("Planning", "Étapes datées, approvisionnements, ordre des corps de métier."),
            ("Coordination", "Électricité, plomberie, menuiserie, peinture : les interfaces sont tenues."),
            ("Contrôle qualité", "Chantier visité et vérifié, pas seulement livré."),
            ("Réception", "Visite de réception, liste des points, reprises suivies."),
        ]),
        ("split", "Pour qui", "<h2>Pour qui</h2><p>Construction neuve, extension, rénovation lourde, et projets suivis à distance par un client qui ne peut pas passer sur le chantier.</p><h2>Ce que nous regardons d'abord</h2><p>Le budget et le calendrier, traités ensemble : un projet qui va vite coûte plus cher, un projet trop serré prend plus de temps. Puis les interfaces entre les lots, qui sont l'endroit où les chantiers dérapent.</p><p>Le suivi est un travail de présence : visites, vérifications, décisions prises à temps.</p>",
         "salon-03.jpg", "Réalisé · photographie",
         "Le mur des miroirs : trois miroirs cintrés à cadre doré, suspensions à globe de verre, fauteuils et tables rondes", 1240, 930),
        ("process", "Le déroulé", "Du budget au procès de réception.", [
            ("Cadrage et budget", "Ce que le projet demande, ce qu'il coûte."),
            ("Devis et planning", "Un devis par lot, un planning daté."),
            ("Lancement du chantier", "Installation, ordre des métiers, premières livraisons."),
            ("Suivi et coordination", "Visites, vérifications, décisions."),
            ("Réception", "Visite de réception et reprises suivies."),
        ]),
        ("prose", "Ce que vous recevez",
         "<ul><li>Un devis par lot et un planning daté.</li><li>Le pilotage des entreprises et la coordination des interfaces.</li><li>Le contrôle des ouvrages à chaque étape.</li><li>Une visite de réception, avec la liste des points à reprendre.</li></ul>"),
        ("notice", "L'atelier dirige et contrôle ; les travaux sont exécutés par des entreprises spécialisées. Le périmètre exact de chaque mission est écrit dans le devis. Pour un projet suivi à distance, le rythme des visites est fixé au même endroit."),
        CTA,
    ],
)

# --------------------------------------------------------------- processus
PAGES["processus"] = dict(
    title="Les étapes d'un projet, du premier entretien à la remise | SK ATELIER",
    desc="Les dix étapes d'un projet SK ATELIER : entretien, brief, relevé, concept, 3D, documentation technique, budget, coordination, contrôle qualité et réception.",
    eyebrow="La méthode",
    h1="Dix étapes, du premier entretien à la remise.",
    lead="Le même parcours pour tous les projets, avec une étendue qui change selon la mission confiée.",
    schema_type=None, schema_name=None, schema_desc=None,
    blocks=[
        ("notice", "Toutes les étapes ne s'appliquent pas à toutes les missions. Une décoration seule ne demande pas de documentation technique ; une construction neuve les demande toutes. Le parcours en six étapes de la page d'accueil est la version condensée de cette page."),
        ("process", "Le parcours", "Ce qui se passe, et ce que vous en retirez.", [
            ("Premier entretien", "Nous écoutons le lieu, les usages, le budget et le calendrier. Rien n'est décidé, rien n'est signé."),
            ("Brief", "Ce que vous voulez, ce que vous ne voulez pas, ce qui est fixé d'avance : mis par écrit, et relu avec vous."),
            ("Visite et relevé du lieu", "Mesures, orientation, lumière, état de l'existant, contraintes techniques."),
            ("Étude et concept", "Plans d'aménagement, intentions de matières et de lumière. Deux ou trois directions, puis une."),
            ("Conception et visualisation 3D", "Les espaces se voient avant d'être construits, de jour et le soir."),
            ("Documentation technique", "Plans d'exécution et détails pour les corps de métier, quand la mission les comprend."),
            ("Budget et devis", "Un poste par ouvrage, avec les matières : chiffré, daté, écrit."),
            ("Coordination de l'exécution", "Corps de métier pilotés, planning tenu, interfaces vérifiées."),
            ("Contrôle qualité", "Chantier visité et vérifié à chaque étape, pas seulement à la fin."),
            ("Réception et remise", "Visite de réception, liste des points, reprises suivies, remise de l'espace fini."),
        ]),
        ("quality", "Ce qui ne change pas", "Quel que soit le niveau de mission.", [
            ("Un interlocuteur", "L'atelier suit le projet de bout en bout, sans relais."),
            ("Le budget traité en amont", "Il oriente les matières et le niveau de détail, dès le concept."),
            ("Le détail décidé avant le chantier", "Chaque jonction et chaque profil sont dessinés, pas improvisés."),
            ("La vérification", "Un chantier se contrôle ; il ne se livre pas à l'aveugle."),
        ]),
        CTA,
    ],
)

# --------------------------------------------------------------- FAQ
FAQ_ITEMS = [
    ("Quels lieux prenez-vous en charge ?",
     "<p>Les appartements, villas et maisons, les commerces et restaurants, les bureaux et les cliniques. La même base de travail s'applique à tous : étude, conception, puis réalisation si vous nous la confiez.</p>"),
    ("Où intervenez-vous ?",
     "<p>L'atelier est établi à Nabeul et à Tunis, et les projets en Tunisie sont visités sur place. Pour un projet en Égypte, à Dubaï ou ailleurs, écrivez-nous en précisant la ville : nous vous dirons si le projet peut être suivi à distance, et comment. L'atelier n'annonce pas de bureau en dehors de la Tunisie.</p>"),
    ("Design seul, design et exécution, ou clé en main ?",
     "<p>Trois niveaux. Design seul : plans, matières et 3D, vous réalisez avec vos propres artisans. Design et exécution : l'atelier conçoit, puis réalise avec les corps de métier qu'il coordonne. Clé en main : de la première rencontre à la remise, un seul interlocuteur.</p>"),
    ("Puis-je réaliser avec mes propres artisans ?",
     "<p>Oui. C'est le niveau design seul. Vous recevez un dossier assez précis pour être exécuté par quelqu'un d'autre, avec les plans, les matières et les références.</p>"),
    ("Comment se passe le premier rendez-vous ?",
     "<p>Un échange, puis une visite du lieu quand il y en a un. Nous regardons l'existant, nous écoutons l'usage et le budget. Aucun engagement n'est demandé à ce stade.</p>"),
    ("Quels documents préparer ?",
     "<p>Les plans existants s'il y en a, des photos du lieu, les mesures si vous les avez, et une liste de ce qui vous gêne aujourd'hui. C'est déjà beaucoup.</p>"),
    ("Combien de temps prend un projet ?",
     "<p>Cela dépend de la surface, du niveau de mission et du nombre de corps de métier. Le calendrier est fixé dans le devis, étape par étape, avant le début des travaux.</p>"),
    ("Combien coûte une étude ?",
     "<p>Le montant dépend de la surface et de l'étendue de la mission. Il est donné par écrit après la visite du lieu, avant tout engagement.</p>"),
    ("Les images 3D sont-elles le projet final ?",
     "<p>Non. Une image 3D montre une intention : des volumes, des matières, une lumière. Le projet, c'est le dossier de plans et le descriptif qui l'accompagne. Une image peut être belle et un détail impossible à construire ; c'est le dossier qui tranche.</p>"),
    ("Faites-vous la construction et le gros œuvre ?",
     "<p>Oui. L'atelier prend en charge la construction et l'entreprise générale, avec les corps de métier spécialisés qu'il coordonne et contrôle.</p>"),
    ("Travaillez-vous avec des partenaires ?",
     "<p>Oui, pour l'exécution. L'étude, la conception, les plans, les vues 3D et le suivi sont faits par l'atelier ; les travaux sont exécutés par des entreprises spécialisées. Le partage exact est écrit dans le devis, poste par poste.</p>"),
    ("Comment se règlent les honoraires ?",
     "<p>Le devis fixe le montant et l'échéancier, projet par projet, avant le début des travaux.</p>"),
    ("Comment vous envoyer des photos ou des plans ?",
     "<p>Par WhatsApp ou par e-mail, en pièce jointe. Le formulaire du site n'enregistre rien : il prépare un message que vous envoyez vous-même, avec WhatsApp ou votre application de messagerie.</p>"),
    ("Puis-je voir des réalisations ?",
     "<p>Oui : un espace livré est photographié sur le site, le beauty center Grain de Beauté à Béni Khiar. Les autres pages présentent des concepts 3D, identifiés comme tels. L'atelier ne présente jamais un concept comme un espace livré.</p>"),
]

PAGES["faq"] = dict(
    title="Questions fréquentes | SK ATELIER",
    desc="Les questions posées avant de commencer : lieux, zones d'intervention, niveaux de prestation, délais, honoraires, images 3D et réalisations.",
    eyebrow="Questions fréquentes",
    h1="Les questions qu'on nous pose avant de commencer.",
    lead="Des réponses courtes, sans promesse en l'air. Si la vôtre n'est pas là, écrivez-nous.",
    schema_type=None, schema_name=None, schema_desc=None,
    blocks=[
        ("faq", "Questions fréquentes", "", FAQ_ITEMS),
        CTA,
    ],
)
