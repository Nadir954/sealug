# Journal des décisions et retour d'expérience

Cette chronologie synthétise les échanges et les traces techniques du développement du 19 novembre 2026. Elle distingue une décision, sa mise en œuvre et sa validation.

| Étape | Décision ou difficulté | Suite donnée |
|---|---|---|
| Prise en main des supports | Comprendre les cinq Skill Books ROS 2 | Lecture du résumé fourni, puis inspection des passages pertinents des PDF téléchargés |
| Diagnostic du poste | Ubuntu 22.04.5, pas de ROS 2 détecté initialement | Choix de Humble/Fortress au lieu de Jazzy/Harmonic |
| Première installation | Droits administrateur nécessaires | Ouverture d'un terminal local pour la saisie du mot de passe |
| Dépôts tiers | Erreurs de signatures et changement de libellé | Sélection des sources utiles sans désactiver la vérification des signatures |
| Dépendances PostgreSQL | `libpq-dev` et `libpq5` de provenances différentes | Prise en compte du dépôt PGDG déjà utilisé, puis simulation APT avant installation |
| Script d'installation | Erreur de fin de fichier pendant une tentative | Script corrigé et relancé ; validation syntaxique ajoutée au déroulement |
| Contrôle de l'environnement | Vérifier avant de développer le bateau | Communication ROS 2, monde physique Gazebo, RViz et robot de démonstration testés |
| Télécommande clavier | Les valeurs augmentent avec `q`, mais le mouvement plafonne | Identification des limites du contrôleur ; distinction entre consigne et vitesse réelle |
| Approche terrestre | Priorité au test des mouvements sans eau | Catamaran visuel et propulsion différentielle par roues cachées |
| Versionnement | Création d'un dépôt privé `sealug` | Dépôt `Nadir954/sealug`, puis déplacement du clone local vers `/home/nadir95400/sealug` |
| Cotes initiales | Le document et le croquis ne donnent pas les dimensions finales | Dimensions d'exemple conservées temporairement et explicitement marquées |
| Isolation des simulations | Plusieurs mondes et contrôleurs entrent en concurrence | Domaines ROS et partitions Gazebo distincts |
| Fermeture | Des descendants Gazebo restent actifs | Utilitaire d'arrêt de l'arbre de processus lancé par le script |
| Dimensions finales précisées | Longueur 28 cm, largeur 20 cm, hauteur 10,5 cm | Redimensionnement de l'ensemble, contrôle géométrique et tests de mouvement |
| Essai de rotation interrompu | Le premier résultat après réduction est incomplet | Nouvelle session sans interface graphique : avance, rotation et arrêt confirmés |
| Transition vers l'eau | Conserver le même projet mais une autre physique | Ajout de `simulation_eau/`, sans roues et avec systèmes natifs de Fortress |
| Stabilité aquatique | Forte inclinaison au repos avec la première géométrie | Subdivision longitudinale des volumes de flottabilité ; flottement stable au test suivant |
| Préparation des composants futurs | Paramètres réels non disponibles | Centralisation des masses, positions, forces et amortissements dans le YAML |
| Demande de mouvement de surface | Ajouter un peu de houle | Évolution discutée, non implémentée à l'état documenté |
| Documentation et Xbox | Rapport pour enseignants et équipe, manette Xbox choisie | Préparation d'une interface `Joy → Twist`, documentation de calibration et tests synthétiques |
| Organisation en briques | Isoler véhicule, milieu et source de commandes | Dossiers `simulation_terre/`, `simulation_eau/` et `pilotage_manette/` avec interfaces explicites |

## Décisions à conserver lors de la reprise

La simulation terrestre reste utile pour le diagnostic des commandes. Elle ne doit pas être supprimée au seul motif que la version aquatique existe. Inversement, ses roues cachées ne doivent pas être présentées comme une simulation des propulseurs.

Les paramètres d'eau actuels sont des hypothèses. Ils devront être remplacés ou calibrés à partir des données de composants et d'essais. Les résultats fonctionnels obtenus avec ces paramètres ne valent pas validation du bateau réel.

La séparation en briques permet de changer la source d'ordres sans changer la physique, puis de changer le modèle physique sans réécrire l'interface utilisateur. Une seule source de consignes doit cependant commander une simulation à un instant donné ; il n'y a pas encore d'arbitre multi-sources.
