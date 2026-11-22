"""Définition des 5 rubriques d'audit et de leurs points de contrôle.

Chaque point est un tuple (code, aspect, zone de contrôle, critère, point critique).
Pour ajouter, retirer ou renommer un critère, il suffit de modifier ce fichier :
les formulaires, le calcul du score et l'enregistrement en base suivent.

Audit Caisse et Audit Responsable Magasin reprennent les grilles Excel
sources/fiche_audit_poissonnerie_v2.xlsx (onglets CHECK LISTE CAISSIER et
CHECK LIST RESPONSABLE MAGASIN). Les trois autres rubriques sont provisoires.
"""

# Évaluation : code -> (libellé, points obtenus ; None = exclu du calcul)
EVALUATIONS = {
    "C": ("Conforme", 2),
    "PC": ("Partiellement conforme", 1),
    "NC": ("Non conforme", 0),
    "NA": ("Non applicable", None),
}
POINTS_MAX = 2
COEF_CRITIQUE = 3  # coefficient d'un point critique, 1 sinon

# Seuils du résultat (score en %)
SEUIL_SATISFAISANT = 85
SEUIL_A_AMELIORER = 70


_CAISSE = [
    ('p01', 'Merchandising', 'Vitrines positives', 'Produits traiteur séparés des produits gourmet', False),
    ('p02', 'Merchandising', 'Vitrines positives', 'Produits soigneusement présentés', False),
    ('p03', 'Merchandising', 'Vitrines positives', 'Pinces de service disponibles et propres', False),
    ('p04', 'Merchandising', 'Vitrines positives', 'Aucun poisson ni objet non conforme dans la vitrine', False),
    ('p05', 'Merchandising', 'Vitrines positives', 'Vitrine propre (vitres, étagères, joints)', False),
    ('p06', 'Merchandising', 'Vitrines positives', 'Éclairage fonctionnel', False),
    ('p07', 'Merchandising', 'Vitrines positives', 'Température relevée entre 0 et +4 °C (noter la valeur en observation)', True),
    ('p08', 'Merchandising', 'Vitrines négatives', 'Présentation soignée', False),
    ('p09', 'Merchandising', 'Vitrines négatives', 'Crevettes séparées par calibre (40/50 séparée de la 60/70)', False),
    ('p10', 'Merchandising', 'Vitrines négatives', "Croustillant asiatique séparé de l'oriental", False),
    ('p11', 'Merchandising', 'Vitrines négatives', 'Vitrine propre, givre et morceaux de glace éliminés', False),
    ('p12', 'Merchandising', 'Vitrines négatives', 'Éclairage fonctionnel', False),
    ('p13', 'Merchandising', 'Vitrines négatives', 'Aucun produit non conforme (emballage abîmé, produit décongelé)', True),
    ('p14', 'Merchandising', 'Vitrines négatives', 'Température relevée à -18 °C ou moins (noter la valeur en observation)', True),
    ('p15', 'Merchandising', 'Balisage (frais, surgelé, traiteur)', 'Un balisage affiché devant chaque produit', False),
    ('p16', 'Merchandising', 'Balisage (frais, surgelé, traiteur)', 'Nom du produit et prix imprimés, jamais écrits à la main', False),
    ('p17', 'Merchandising', 'Balisage (frais, surgelé, traiteur)', "Aucune faute d'orthographe", False),
    ('p18', 'Merchandising', 'Balisage (frais, surgelé, traiteur)', 'Prix affiché identique au prix en caisse (vérifier 3 produits)', False),
    ('p19', 'Organisation de la caisse', 'Propreté de la caisse', "Aucune étiquette ni trace d'étiquette sur la caisse ou le matériel informatique", False),
    ('p20', 'Organisation de la caisse', 'Propreté de la caisse', 'Aucun papier par terre ou sur la caisse (tout est jeté à la poubelle)', False),
    ('p21', 'Organisation de la caisse', 'Propreté de la caisse', 'Caisse très bien nettoyée', False),
    ('p22', 'Organisation de la caisse', 'Rangement de la caisse', 'Uniquement le matériel de travail : unité centrale, écran, douchette, clavier, souris, TPE', False),
    ('p23', 'Organisation de la caisse', 'Rangement de la caisse', 'Sacs non tissés bien rangés sous la caisse', False),
    ('p24', 'Organisation de la caisse', 'Fond de caisse et monnaie', 'Fond de caisse de 1 000 DH présent', False),
    ('p25', 'Organisation de la caisse', 'Fond de caisse et monnaie', 'Monnaie disponible en permanence : tous types de pièces et de billets', False),
    ('p26', 'Organisation de la caisse', 'Flyers et fiches de réclamation', 'Fiches de réclamation et flyers exposés et visibles pour les clients', False),
    ('p27', 'Organisation de la caisse', 'Flyers et fiches de réclamation', 'Supports des flyers et fiches bien nettoyés', False),
    ('p28', 'Produits', 'Produits en attente', 'Produits en attente (clients, livreurs) conservés dans la chaîne du froid', True),
    ('p29', 'Produits', 'Barquettes contrôlées', 'Aucune barquette prête à remettre au client ne contient de jus de poisson (sinon retour au réemballage)', False),
    ('p30', 'Produits', 'Barquettes contrôlées', 'Chaque barquette porte la bonne étiquette, une seule étiquette par barquette', False),
    ('p31', 'Hygiène et accueil', 'Tenue et accueil', 'Tenue de travail propre et complète', False),
    ('p32', 'Hygiène et accueil', 'Tenue et accueil', 'Accueil client : salutation, amabilité, remerciement', False),
]

_RESPONSABLE_MAGASIN = [
    ('p01', 'Merchandising', 'Étal de poisson', 'Produits disposés en arc et de manière croisée', False),
    ('p02', 'Merchandising', 'Étal de poisson', 'Glace en contact avec le ventre du poisson', False),
    ('p03', 'Merchandising', 'Étal de poisson', 'Poisson bien visible, pas noyé sous la glace', False),
    ('p04', 'Merchandising', 'Étal de poisson', "Fond de l'étal non visible (glace suffisante)", False),
    ('p05', 'Merchandising', 'Étal de poisson', 'Étal bien rempli, sans espaces vides', False),
    ('p06', 'Merchandising', 'Étal de poisson', 'Calamar, filets et darnes jamais en contact direct avec la glace', False),
    ('p07', 'Merchandising', 'Étal de poisson', 'Filets de sardine, crevette décortiquée et calamaritos présentés en bacs perforés', False),
    ('p08', 'Merchandising', 'Étal de poisson', 'Aucun poisson de mauvaise qualité ou au mauvais visuel (œil bombé et brillant, branchies rouges, odeur marine, chair ferme)', True),
    ('p09', 'Merchandising', 'Étal de poisson', 'Glace renouvelée ; température du produit entre 0 et +2 °C (noter la valeur en observation)', True),
    ('p10', 'Merchandising', 'Coquillages et crustacés', 'Coquillages exposés dans des contenants en forme de bateau', False),
    ('p11', 'Merchandising', 'Coquillages et crustacés', 'Gambas cuites présentées en bacs perforés', False),
    ('p12', 'Merchandising', 'Coquillages et crustacés', 'Crevette royale, crevette grise, homard, langouste et cigale sur grilles inox ou aluminium', False),
    ('p13', 'Merchandising', 'Coquillages et crustacés', 'Produits nobles bien visibles, jamais mélangés aux produits non nobles', False),
    ('p14', 'Merchandising', 'Coquillages et crustacés', 'Coquillages vivants : étiquette sanitaire présente et conservée', True),
    ('p15', 'Merchandising', 'Balisage', 'Nom et prix placés derrière chaque produit (derrière la queue pour les poissons)', False),
    ('p16', 'Merchandising', 'Balisage', "Aucune faute d'orthographe", False),
    ('p17', 'Hygiène des locaux', 'Espace client', "Sol de l'espace client nettoyé avant 9h (vérifier la fiche de nettoyage)", False),
    ('p18', 'Hygiène des locaux', 'Espace client', 'Sol nettoyé à nouveau à 13h30/14h et à 18h (fiche de nettoyage signée)', False),
    ('p19', 'Hygiène des locaux', 'Espace client', 'Assises clients nettoyées avant 9h, mouches mortes et insectes éliminées', False),
    ('p20', 'Hygiène des locaux', 'Espace client', "Bois décoratif de l'étal et des vitrines très propre", False),
    ('p21', 'Hygiène des locaux', 'Espace client', 'Inox très propre, sans écailles', False),
    ('p22', 'Hygiène des locaux', 'Espace client', 'Caisses de stockage très propres', False),
    ('p23', 'Hygiène des locaux', 'Espace de travail', 'Sol propre, sans carcasses de poisson', False),
    ('p24', 'Hygiène des locaux', 'Espace de travail', 'Carcasses jetées uniquement dans les poubelles', False),
    ('p25', 'Hygiène des locaux', 'Espace de travail', 'Carcasses poissons nobles ou de roches conservée en caisse propre au frais', False),
    ('p26', 'Hygiène des locaux', 'Espace de travail', 'Planches de découpe propres', False),
    ('p27', 'Hygiène des locaux', 'Espace de travail', 'Aucune étiquette sur la balance ou les murs', False),
    ('p28', 'Hygiène des locaux', 'Espace de travail', 'Barquettes et matériel de travail bien rangés', False),
    ('p29', 'Hygiène des locaux', 'Espace de travail', "Machine d'emballage bien nettoyée", False),
    ('p30', 'Hygiène des locaux', 'Vestiaires et toilettes', "Vestiaires et toilettes nettoyés quotidiennement à l'eau de javel et au désodorisant", False),
    ('p31', 'Hygiène des locaux', 'Vestiaires et toilettes', 'Affaires du personnel rangées dans les casiers, pas de chaussures par terre', False),
    ('p32', 'Hygiène des locaux', 'Vestiaires et toilettes', 'Lave-mains équipé : savon et essuie-mains à usage unique', True),
    ('p33', 'Hygiène des locaux', 'Couloir et zone de réception', "Caisses rangées dans l'espace dédié", False),
    ('p34', 'Hygiène des locaux', 'Couloir et zone de réception', 'Caisses marché séparées des caisses de stockage', False),
    ('p35', 'Hygiène des locaux', 'Couloir et zone de réception', 'Aucune caisse contenant des produits dans les couloirs après 10h', True),
    ('p36', 'Hygiène des locaux', 'Couloir et zone de réception', 'Murs des couloirs et portes des chambres froides propres', False),
    ('p37', 'Hygiène des locaux', 'Couloir et zone de réception', 'Poignées des portes et afficheurs de température sans graisse ni écailles', False),
    ('p38', 'Hygiène du personnel', 'Tenue et comportement', 'Tenue de travail propre (lavée le jour de repos)', False),
    ('p39', 'Hygiène du personnel', 'Tenue et comportement', 'Coiffe portée, aucun bijou ni montre', True),
    ('p40', 'Hygiène du personnel', 'Tenue et comportement', 'Port de gants alimentaire en latex', True),
    ('p41', 'Hygiène du personnel', 'Tenue et comportement', "Lavage des mains entre chaque tâche (observé pendant l'audit)", True),
    ('p42', 'Hygiène du personnel', 'Tenue et comportement', 'Plaies et coupures protégées (pansement + gant)', True),
    ('p43', 'Produits', 'Produits en attente', "Aucun produit en attente plus de 10 min dans l'espace emballage", True),
    ('p44', 'Produits', 'Produits en attente', 'Commandes contrôlées et passées immédiatement à la caisse', False),
    ('p45', 'Produits', 'Barquettes contrôlées', 'Aucune barquette prête à transférer à la caisse ne contient de jus de poisson (sinon retour au réemballage)', False),
    ('p46', 'Produits', 'Barquettes contrôlées', 'Chaque barquette porte la bonne étiquette, une seule étiquette par barquette', False),
    ('p47', 'Sécurité alimentaire', 'Nettoyage et nuisibles', 'Plan de nettoyage affiché et fiches signées à jour', False),
    ('p48', 'Sécurité alimentaire', 'Nettoyage et nuisibles', 'Passage du prestataire anti-nuisibles à jour, aucun signe de nuisibles', True),
    ('p49', "Gestion de l'équipe", 'Organisation', 'Planning affiché et respecté', False),
    ('p50', 'Gestion commerciale', 'Suivi quotidien', 'Invendus et pertes enregistrés (fiche de casse)', False),
    ('p51', 'Gestion commerciale', 'Suivi quotidien', 'Réclamations clients enregistrées et traitées', False),
]

_ZONE_STOCKAGE = [
    ('rangement', 'Contrôles', 'Général', 'Zone rangée, allées dégagées', False),
    ('sol', 'Contrôles', 'Général', 'Aucune marchandise posée à même le sol', False),
    ('fifo_caisses', 'Contrôles', 'Général', 'Rotation des stocks respectée (FIFO : article plus ancien en caisse du haut, nouvel arrivage en caisse du bas)', False),
    ('petite_qte', 'Contrôles', 'Général', 'Articles de caisse (crevettes, merlan ration, sole ration) stockés en petite quantité par caisse (5 kg maximum)', False),
    ('temp_froid', 'Contrôles', 'Général', 'Températures des chambres froides conformes', False),
    ('releves_temp', 'Contrôles', 'Général', 'Relevés de température enregistrés', False),
    ('separation', 'Contrôles', 'Général', "Séparation alimentaire / non alimentaire / produits d'entretien", False),
    ('poly_nobles', 'Contrôles', 'Général', 'Poissons nobles et poissons à écailles stockés dans des caisses en polystyrène (loup, daurade, rouget, saint-pierre...)', False),
    ('nuisibles', 'Contrôles', 'Général', 'Absence de nuisibles, plan de lutte à jour', False),
    ('proprete', 'Contrôles', 'Général', 'Propreté générale de la zone', False),
    ('caisses_propres', 'Contrôles', 'Général', 'Caisses de stockage très propres', False),
    ('glace_caisses', 'Contrôles', 'Général', 'Glace présente dans toutes les caisses, produits séparés de la glace par un plastique', False),
    ('bacs_eau_glace', 'Contrôles', 'Général', "Seiche nettoyée, crevette grise, sardine et anchois stockés en bac, trempés dans l'eau et la glace", False),
    ('etiquetage_surgeles', 'Contrôles', 'Stockage surgelé', "Barquettes bien étiquetées (identification du produit, poids, date de réception, date d'expiration)", False),
]

_CUISINE = [
    ('tenue_hygiene', 'Contrôles', 'Général', "Tenue d'hygiène complète (charlotte, blouse, gants)", False),
    ('mains', 'Contrôles', 'Général', 'Lavage des mains respecté, lave-mains équipé', False),
    ('plan_nettoyage', 'Contrôles', 'Général', 'Plan de nettoyage affiché et suivi', False),
    ('temp_cuisson', 'Contrôles', 'Général', 'Températures de cuisson contrôlées', False),
    ('refroidissement', 'Contrôles', 'Général', 'Refroidissement rapide maîtrisé', False),
    ('cru_cuit', 'Contrôles', 'Général', 'Séparation cru / cuit respectée', False),
    ('etiquetage', 'Contrôles', 'Général', 'Préparations étiquetées et datées', False),
    ('huiles', 'Contrôles', 'Général', 'Huiles de friture contrôlées', False),
    ('equipements', 'Contrôles', 'Général', 'Équipements propres et en bon état', False),
    ('dechets', 'Contrôles', 'Général', 'Gestion des déchets conforme', False),
]

_LABORATOIRE = [
    ('acces', 'Contrôles', 'Général', "Accès réservé et sas d'hygiène respecté", False),
    ('tenue', 'Contrôles', 'Général', 'Tenue de travail conforme (uniforme propre, cheveux couverts, absence de bijoux et de vernis, ongles coupés...)', False),
    ('matieres', 'Contrôles', 'Général', 'Matières premières tracées (lots, fournisseurs)', False),
    ('fiches_tech', 'Contrôles', 'Général', 'Fiches techniques des recettes disponibles', False),
    ('pesees', 'Contrôles', 'Général', 'Pesées et dosages respectés', False),
    ('temperatures', 'Contrôles', 'Général', 'Températures des enceintes conformes', False),
    ('echantillons', 'Contrôles', 'Général', 'Échantillons témoins conservés', False),
    ('allergenes', 'Contrôles', 'Général', 'Allergènes identifiés et maîtrisés', False),
    ('nettoyage', 'Contrôles', 'Général', 'Nettoyage et désinfection générale réalisés', False),
    ('autocontroles', 'Contrôles', 'Général', 'Autocontrôles et analyses à jour', False),
    ('mp_conservees', 'Contrôles', 'Général', 'Matières premières, sauces et ingrédients bien conservés et étiquetés', False),
    ('plan_travail_sol', 'Contrôles', 'Général', 'Plan de travail et sol bien organisés et nettoyés', False),
    ('pf_etiquetes', 'Contrôles', 'Général', "Produits finis bien étiquetés (identification du produit, poids, date de réception, date d'expiration)", False),
    ('plan_nettoyage', 'Contrôles', 'Général', 'Plan de nettoyage affiché et respecté', False),
    ('planning_equipes', 'Contrôles', 'Général', 'Planning des équipes affiché et respecté', False),
    ('caisses_propres', 'Contrôles', 'Général', 'Caisses de stockage des poissons et légumes bien nettoyées', False),
    ('legumes_laves', 'Contrôles', 'Général', 'Légumes bien lavés à la réception et très propres en zone de stockage', False),
    ('materiel_range', 'Contrôles', 'Général', 'Matériel de cuisine bien rangé et bien lavé', False),
    ('savon_lave_mains', 'Contrôles', 'Général', 'Quantité suffisante de savon dans les lave-mains', False),
    ('toilettes', 'Contrôles', 'Général', 'Toilettes bien nettoyées', False),
    ('vestiaires', 'Contrôles', 'Général', 'Vestiaires bien nettoyés et rangés', False),
    ('separation', 'Contrôles', 'Général', "Séparation alimentaire / non alimentaire / produits d'entretien", False),
    ('nuisibles', 'Contrôles', 'Général', 'Absence de nuisibles, plan de lutte à jour', False),
]


_SALLE_RESTAURANT = [
    ('proprete_salle', 'Espace client', 'Salle', 'Espace client propre (sols, tables, chaises, vitres, décoration)', False),
    ('mise_en_place', 'Espace client', 'Salle', "Tables clients dressées selon le standard (nappe, couverts, verres, serviettes) avant l'ouverture", False),
    ('entree_terrasse', 'Espace client', 'Salle', 'Entrée et terrasse propres et accueillantes', False),
    ('ambiance', 'Espace client', 'Salle', 'Ambiance maîtrisée : éclairage, musique, température, aucune odeur de friture ou de poisson en salle', False),
    ('toilettes_clients', 'Espace client', 'Toilettes clients', 'Toilettes clients propres et approvisionnées (savon, papier, essuie-mains)', True),
    ('vaisselier_haut', 'Vaisselle et linge', 'Rangement', 'Vaisselier de la salle du haut rangé et propre', False),
    ('vaisselier_bas', 'Vaisselle et linge', 'Rangement', 'Vaisselier de la salle du bas rangé et propre', False),
    ('stock_nappes', 'Vaisselle et linge', 'Rangement', 'Stock de nappes et de serviettes rangé, linge propre et repassé', False),
    ('couverts_dispo', 'Vaisselle et linge', 'Couverts et assiettes', 'Couverts disponibles en quantité suffisante pour le service', False),
    ('couverts_propres', 'Vaisselle et linge', 'Couverts et assiettes', 'Couverts propres, secs et sans traces', True),
    ('assiettes_dispo', 'Vaisselle et linge', 'Couverts et assiettes', 'Assiettes disponibles en quantité suffisante pour le service', False),
    ('assiettes_propres', 'Vaisselle et linge', 'Couverts et assiettes', 'Assiettes propres, sans traces ni ébréchures', True),
    ('verres_propres', 'Vaisselle et linge', 'Couverts et assiettes', 'Verres propres, sans traces ni ébréchures', False),
    ('uniformes', 'Personnel', 'Tenue et comportement', 'Uniforme propre et complet porté par tout le personnel de salle', False),
    ('accueil', 'Personnel', 'Tenue et comportement', 'Accueil client chaleureux (salutation, sourire, installation à table, remerciement au départ)', False),
    ('telephone', 'Personnel', 'Tenue et comportement', 'Aucun usage du téléphone personnel pendant le service', False),
    ('chefs_rang', 'Personnel', 'Organisation', 'Chefs de rang présents et disponibles dans leur rang', False),
    ('connaissance_produits', 'Personnel', 'Organisation', 'Personnel capable de conseiller le client (origine, espèce, mode de cuisson, accords)', False),
    ('pda', 'Service', 'Prise de commande', 'Commandes prises sur le PDA (aucun bon papier)', False),
    ('delai_commande', 'Service', 'Prise de commande', "Commande prise moins de 5 minutes après l'installation du client", False),
    ('fluidite', 'Service', 'Déroulement du service', 'Service fluide, sans attente anormale entre les plats', False),
    ('debarrassage', 'Service', 'Déroulement du service', 'Tables débarrassées rapidement après le repas et redressées pour les clients suivants', False),
    ('satisfaction', 'Service', 'Déroulement du service', 'Satisfaction du client vérifiée pendant le repas', False),
    ('addition', 'Service', 'Déroulement du service', 'Addition remise rapidement et exacte, ticket remis au client', False),
    ('cartes', 'Service', 'Carte et produits', 'Cartes et menus propres, à jour, prix conformes à la caisse', False),
    ('poisson_du_jour', 'Service', 'Carte et produits', 'Poissons du jour et arrivages annoncés aux clients (ardoise ou présentation orale), produits épuisés signalés', False),
    ('allergenes', 'Service', 'Carte et produits', 'Information sur les allergènes disponible et donnée sur demande', True),
    ('condiments', 'Service', 'Carte et produits', 'Pain, citron, sauces et condiments servis frais et en quantité suffisante', False),
    ('rince_doigts', 'Service', 'Carte et produits', 'Rince-doigts ou lingettes proposés avec les fruits de mer et crustacés', False),
]


RUBRIQUES = {
    "caisse": {
        "titre": "Audit Caisse",
        "couleur": "#2563EB",
        "icone": "point_of_sale",  # icône Material Symbols
        "description": "Grille Caissier : merchandising, organisation de la caisse, produits, hygiène et accueil.",
        "points": _CAISSE,
    },
    "responsable_magasin": {
        "titre": "Audit Responsable Magasin",
        "couleur": "#7C3AED",
        "icone": "storefront",  # icône Material Symbols
        "description": "Étal, hygiène des locaux et du personnel, produits, sécurité alimentaire, gestion.",
        "points": _RESPONSABLE_MAGASIN,
    },
    "zone_stockage": {
        "titre": "Audit Zone de stockage",
        "couleur": "#D97706",
        "icone": "inventory_2",  # icône Material Symbols
        "description": "Réserve et chambres froides : rotation, conditionnement en caisses, glace et propreté.",
        "points": _ZONE_STOCKAGE,
    },
    "cuisine": {
        "titre": "Audit Cuisine",
        "couleur": "#E11D48",
        "icone": "skillet",  # icône Material Symbols
        "description": "Hygiène, HACCP et bonnes pratiques de production (grille provisoire).",
        "points": _CUISINE,
    },
    "laboratoire": {
        "titre": "Audit Laboratoire",
        "couleur": "#0D9488",
        "icone": "science",  # icône Material Symbols
        "description": "Atelier de fabrication : produits, hygiène des locaux et du personnel, traçabilité.",
        "points": _LABORATOIRE,
    },
    "salle_restaurant": {
        "titre": "Audit Salle restaurant",
        "couleur": "#65A30D",
        "icone": "table_restaurant",  # icône Material Symbols
        "description": "Espace client, vaisselle et linge, personnel de salle et qualité du service.",
        "points": _SALLE_RESTAURANT,
    },
}
