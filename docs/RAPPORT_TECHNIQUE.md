# SEALUG — conception et mise en place d'une simulation de catamaran sous ROS 2

**Rapport technique et retour d'expérience — 19 novembre 2026**

## 1. Objectif et périmètre

Le projet SEALUG porte sur un petit catamaran à deux propulseurs, dont le pilotage pourra évoluer du mode manuel vers des fonctions plus autonomes. Avant d'intégrer les moteurs, les ESC et l'électronique embarquée, nous avons mis en place un environnement permettant de comprendre et de tester la chaîne de commande.

Notre démarche s'est déroulée en deux étapes. Nous avons d'abord construit une simulation sur sol plat, avec des roues cachées, pour valider le pilotage différentiel et l'organisation ROS 2. Nous avons ensuite ajouté une simulation aquatique indépendante, dans laquelle le bateau est soutenu par la flottabilité et déplacé par deux propulseurs simulés. Le pilotage Xbox est préparé pour ces deux versions ; le clavier reste disponible pour le diagnostic.

Cette progression réduit le nombre d'inconnues à traiter simultanément. Le premier modèle permet de vérifier les communications et les consignes sans dépendre de réglages hydrodynamiques. Le second introduit les phénomènes propres à un véhicule flottant. Nous ne considérons cependant pas cette simulation comme un jumeau numérique calibré du prototype : plusieurs paramètres physiques sont encore provisoires.

Les dimensions extérieures retenues après clarification sont **28 cm de longueur, 20 cm de largeur et 10,5 cm de hauteur**. Les valeurs initiales, plus grandes, étaient uniquement un exemple de travail. Ni le texte ni le croquis du document de projet ne donnaient alors de cotes finales.

## 2. Des supports de formation à l'environnement de travail

Les cinq Skill Books constituent le socle pédagogique : commandes ROS 2, programmation de nœuds, outils de lancement et de diagnostic, modélisation URDF/Xacro, puis simulation et contrôle. Nous avons mobilisé ces notions pour construire une application cohérente autour de SEALUG.

La première vérification a porté sur le poste. Il utilisait Ubuntu 22.04.5 LTS, en architecture x86-64. Certains exemples des supports emploient Jazzy et Harmonic, mais cette combinaison ne correspondait pas à l'installation native du poste. Nous avons retenu **ROS 2 Humble et Gazebo Fortress**, afin de travailler avec une combinaison adaptée à Ubuntu 22.04 sans changer de système d'exploitation.

Ce choix a une conséquence pratique : les commandes et certains noms de plugins doivent correspondre à Fortress. Le simulateur se lance notamment avec `ign gazebo`, alors que des versions plus récentes utilisent `gz sim`. Nous avons également distingué Gazebo Sim de Gazebo Classic, dont les interfaces et plugins ne sont pas interchangeables.

L'installation a couvert ROS 2 Desktop, les outils de compilation C++/CMake/colcon, les outils URDF/Xacro, RViz2, ros2_control, les contrôleurs, l'intégration ROS/Gazebo, les démonstrations et la télécommande clavier. Le pilote `joy` est également présent. Installer les outils C++ ne signifie pas que nous avons développé un contrôleur C++ spécifique : le code applicatif ajouté est principalement en Python, Bash, XML/Xacro et YAML.

La procédure reproductible et les particularités du poste sont détaillées dans [INSTALLATION.md](INSTALLATION.md).

## 3. Première étape : le catamaran sur sol plat

### 3.1. Pourquoi utiliser des roues cachées ?

Le catamaran comporte deux propulseurs indépendants. Pour explorer rapidement la commande gauche/droite, nous avons utilisé l'analogie avec un robot mobile différentiel : deux roues motrices remplacent temporairement les deux propulseurs. Les roues ont une géométrie de collision mais pas de représentation visuelle. Une petite sphère à faible frottement soutient l'avant du modèle.

Cette approximation permet de tester l'avance, le recul, le pivot et les virages. Elle ne reproduit pas l'eau : le poids est soutenu par le sol et la propulsion résulte du contact des roues avec celui-ci. Cette distinction est essentielle pour interpréter les essais.

### 3.2. Architecture de commande

```mermaid
flowchart LR
    E[Clavier ou Xbox] --> T[Consigne Twist]
    T --> D[diff_drive_controller]
    D --> C[gz_ros2_control]
    C --> G[Deux roues cachées dans Gazebo]
    G --> O[Odométrie et joint_states]
```

La commande `Twist` porte une vitesse longitudinale `linear.x`, en m/s, et une vitesse de rotation `angular.z`, en rad/s. Le topic utilisé par cette version est `/propulsion/cmd_vel_unstamped`.

Le contrôleur différentiel calcule les vitesses linéaires des deux côtés à partir de la vitesse longitudinale demandée `v`, de la vitesse de rotation `ω` et de l'entraxe `b` :

```text
v_gauche = v − ω b / 2
v_droite = v + ω b / 2
ω_roue_gauche = v_gauche / rayon_roue
ω_roue_droite = v_droite / rayon_roue
```

Nous avons réutilisé `diff_drive_controller`, provenant du projet ros-controls, plutôt que réécrire cette cinématique. `gz_ros2_control` assure la liaison entre les interfaces de commande du contrôleur et les articulations du modèle Gazebo. Le point de départ technique était la démonstration de robot différentiel fournie dans `gz_ros2_control_demos` ; nous avons ensuite adapté la description, les fichiers de configuration et le lancement à SEALUG.

### 3.3. Modélisation et dimensions

Le fichier `simulation_terre/urdf/catamaran.urdf.xacro` décrit les flotteurs, le pont, le boîtier central, la caméra décorative, les propulseurs décoratifs et les supports physiques cachés. Les cotes principales se trouvent dans `simulation_terre/config/dimensions.yaml`. Le lancement reporte automatiquement l'entraxe et le rayon des roues dans la configuration du contrôleur, afin d'éviter une incohérence entre la géométrie et la cinématique.

Le passage du grand modèle d'exemple au format 28 × 20 × 10,5 cm ne consistait pas seulement à réduire les flotteurs. Nous avons aussi adapté les positions, les supports, les accessoires, les masses et les inerties approximatives. L'enveloppe géométrique a été vérifiée sur le modèle URDF généré : environ `[28,00000049 ; 20 ; 10,50000029]` cm, l'écart résiduel provenant des arrondis de rotation.

Les masses n'ont pas été mesurées sur un prototype. Dans cette version, leur somme est d'environ 0,94 kg ; elles servent au fonctionnement numérique du modèle. La caméra et les propulseurs visibles sont décoratifs : aucun flux vidéo ni effort de propulsion aquatique n'en provient.

### 3.4. Consignes, limites et temps d'arrêt

Une difficulté d'utilisation concernait la touche `q`. Elle augmente la vitesse demandée par la télécommande, mais ne représente pas une mesure de la vitesse réelle. Le robot de démonstration limitait initialement les vitesses à 1 m/s et 1 rad/s : les chiffres affichés pouvaient donc augmenter sans effet supplémentaire sur le mouvement.

Les limites de vitesse ont été désactivées dans la configuration terrestre, conformément au choix demandé pendant les essais. Les limites d'accélération restent actives : 1 m/s² en translation et 2 rad/s² en rotation. Cette configuration explique qu'un ordre d'arrêt puisse être suivi d'un ralentissement progressif. Le clavier ajoute aussi un délai maximal de 0,6 s sans touche avant de revenir à zéro. La touche `k` demande directement une consigne nulle ; elle ne supprime pas la dynamique du contrôleur.

Le redimensionnement a conduit à ramener la vitesse initiale du clavier à 0,1 m/s. La commande Xbox introduit ses propres échelles configurables, même si le contrôleur terrestre n'impose plus de plafond de vitesse.

## 4. Deuxième étape : la simulation aquatique

### 4.1. Une propulsion réellement différente

La version `simulation_eau/` ne contient pas de roues cachées. Elle génère un monde SDF comportant un bassin, un bateau dynamique et deux articulations de propulseur. Les efforts résultent des systèmes natifs de Gazebo Fortress : `Buoyancy`, `Hydrodynamics` et `Thruster`.

```mermaid
flowchart LR
    E[Clavier ou Xbox] --> T[/sealug_eau/cmd_vel]
    T --> P[Contrôleur Python de propulsion]
    O[Odométrie Gazebo] --> P
    P --> F[Poussées gauche et droite en N]
    F --> B[Pont ros_gz_bridge]
    B --> H[Deux systèmes Thruster]
    H --> M[Mouvement physique du catamaran]
    M --> O
    A[Flottabilité et résistance de l'eau] --> M
```

Cette simulation a été construite pour SEALUG en assemblant des composants Gazebo. Elle ne provient pas d'un clonage de VRX. VRX et d'autres projets maritimes ont été identifiés comme références possibles, mais ils ne sont pas intégrés au dépôt.

### 4.2. Flottabilité et stabilité

Le bassin sépare l'eau et l'air à l'altitude `z = 0`. Le système de flottabilité utilise les volumes de collision immergés pour calculer une poussée d'Archimède. La surface bleue est visuelle : elle ne comporte pas de collision qui porterait artificiellement le bateau. Un fond solide se trouve environ un mètre plus bas.

Pour les flotteurs d'exemple, le volume total vaut :

```text
V = 2 × 0,26 × 0,05 × 0,04 = 0,00104 m³ = 1,04 litre
```

Dans de l'eau à 1 000 kg/m³, ce volume correspond à environ 1,04 kg de déplacement maximal des flotteurs entièrement immergés. Ce calcul n'est ni une charge utile admissible ni une marge de sécurité ; il ne tient pas à lui seul compte de la stabilité ni des conditions de navigation. La masse aquatique initiale est fixée à 0,35 kg, comme hypothèse de simulation.

La première représentation par de longs volumes de collision a produit une assiette fortement inclinée au repos. Nous avons subdivisé chaque flotteur en **16 tranches longitudinales**, pour mieux distribuer les contributions de flottabilité. Le modèle a ensuite retrouvé une assiette proche de l'horizontale, avec un tangage résiduel d'environ −0,034 rad dans la configuration testée. Il s'agit d'un résultat expérimental sur ce modèle et cette version de Fortress ; nous n'en déduisons pas une correction générale de Gazebo.

### 4.3. Résistance de l'eau et poussées

Le système `Hydrodynamics` applique une résistance linéaire et quadratique sur les six axes. Les coefficients sont saisis comme valeurs positives dans le YAML puis convertis à la convention utilisée par le plugin. Ils sont provisoires et constants : nous ne recalculons pas la surface mouillée à chaque immersion. Les termes de masse ajoutée sont actuellement nuls. Le courant configurable vaut zéro par défaut.

**Sens des hélices :** avec une paire d'hélices à pas opposés (gauche/droite), les deux hélices tournent en sens inverses l'une de l'autre pour avancer, tout en poussant toutes les deux le bateau vers l'avant. Pour reculer, chacune inverse son sens de rotation. Les sens se comparent depuis le même point de vue. Cette description concerne le montage à hélices contrarotatives ; le modèle actuel applique les poussées en newtons et ne représente pas la géométrie du pas des pales.

Chaque système `Thruster` reçoit une poussée en newtons. Les deux forces déplacent le modèle et créent un couple de lacet lorsqu'elles diffèrent. La rotation visible des hélices est calculée à partir de la force et des paramètres du plugin. Nous ne simulons pas l'écoulement autour des pales ni la chaîne électrique ESC/batterie.

La différence entre les deux versions devient alors observable : sur l'eau, couper la poussée n'annule pas immédiatement la vitesse. Le bateau conserve son élan, puis la résistance hydrodynamique le ralentit. Ce comportement est distinct du délai de réception des commandes.

### 4.4. Contrôleur spécifique de propulsion

Le nœud `controle_propulseurs.py` reçoit une consigne `(v*, r*)` et les vitesses simulées `(u, r)`. Il calcule une force longitudinale `F` et un couple de lacet `τ`, avec une correction proportionnelle et une compensation des résistances configurées :

```text
F = d_u v* + d_uu |v*| v* + K_u (v* − u)
τ = d_r r* + d_rr |r*| r* + K_r (r* − r)
F_gauche = F / 2 − τ / b_propulseurs
F_droite = F / 2 + τ / b_propulseurs
```

La répartition est ensuite saturée par un facteur commun pour conserver le rapport des deux poussées demandées. Une rampe limite la variation des forces. Dans les paramètres initiaux, chaque propulseur est limité à ±0,5 N et la rampe à 2 N/s. Les consignes sont limitées à 0,5 m/s et 2 rad/s.

La boucle fonctionne à 50 Hz, avec une odométrie publiée à 50 Hz. Une consigne nulle coupe les poussées sans freinage actif. L'absence de commande ou de retour odométrique récent, au-delà de 0,5 s, provoque également une commande de poussée nulle. Cette logique prépare l'exploitation du simulateur ; elle ne constitue pas une chaîne de sécurité certifiée pour un bateau réel.

## 5. Préparation du pilotage Xbox

Le clavier était utile pour les premiers diagnostics, mais la manette offre une commande proportionnelle plus adaptée au pilotage manuel. Nous avons préparé une interface commune aux deux simulations : le pilote ROS 2 `joy` lit la manette via SDL2, puis un adaptateur spécifique transforme les messages `Joy` en commandes `Twist`.

La configuration choisie utilise le stick gauche pour la translation et la rotation. Le bouton LB doit être maintenu pour autoriser le mouvement ; A demande un arrêt prioritaire. Au démarrage et après une perte de messages, LB doit d'abord être relâché avant d'être utilisé à nouveau. Cela évite une reprise automatique avec un bouton déjà maintenu.

Une zone morte configurable évite que de faibles écarts du stick déclenchent un mouvement. Le nœud publie à 20 Hz et revient à zéro après 0,3 s sans message valide. Les axes, boutons, signes et échelles sont regroupés dans `pilotage_manette/config/manette_xbox.yaml`.

La validation de cette interface est séparée en deux niveaux : les échanges ROS et les comportements d'autorisation sont testables par messages synthétiques ; l'ergonomie, la reconnaissance USB/Bluetooth et le sens des axes doivent être confirmés avec la manette physique. Aucune manette n'était détectée au moment de la préparation. La procédure se trouve dans [MANETTE_XBOX.md](MANETTE_XBOX.md).

## 6. Difficultés rencontrées et solutions apportées

| Difficulté observée | Diagnostic et solution | Enseignement |
|---|---|---|
| Exemples Jazzy/Harmonic sur un poste Ubuntu 22.04 | Choix de Humble/Fortress et adaptation des commandes | Fixer la matrice de versions avant de multiplier les installations |
| Installation nécessitant des droits administrateur | Authentification dans un terminal local | Séparer la préparation des commandes de la saisie du mot de passe |
| Erreurs APT sur des dépôts tiers | Utilisation d'une sélection de dépôts pour cette installation | Un défaut du poste n'est pas nécessairement un défaut de ROS |
| Dépendance `libpq-dev` incompatible avec la bibliothèque déjà installée | Ajout du dépôt PostgreSQL déjà utilisé par le poste dans la sélection APT, après simulation de l'installation | Résoudre les versions sans rétrograder arbitrairement une bibliothèque existante |
| Première erreur de fin de fichier du script d'installation | Correction puis relance d'un script complet validé syntaxiquement | Éviter de modifier un script en cours d'exécution |
| Consignes clavier très élevées sans accélération visible | Identification des plafonds du contrôleur et distinction consigne/mesure | Observer les paramètres du composant effectivement commandé |
| Plusieurs mondes Gazebo et contrôleurs se perturbant | Domaines ROS et partitions Gazebo distincts | Les deux transports doivent être isolés séparément |
| Processus Gazebo encore présents après fermeture | Ajout d'un arrêt des descendants du lancement | Tester aussi le cycle de vie et pas uniquement le démarrage |
| Miniaturisation du modèle | Adaptation des positions, inerties et supports, puis contrôle de l'enveloppe | Un changement d'échelle modifie aussi la dynamique |
| Noms SDF non uniques | Noms distincts pour les collisions et les visuels | Une validation structurelle réduit les erreurs de lancement |
| Assiette aquatique excessive | Répartition de la flottabilité sur 16 tranches par flotteur | Vérifier le repos avant les tests de propulsion |
| Test de rotation interrompu lors du redimensionnement | Reprise du test dans une session isolée sans interface graphique | Distinguer un défaut du modèle d'une interruption de la session |

Les dépôts tiers défectueux n'ont pas été réparés globalement : la solution a permis l'installation du projet avec un périmètre maîtrisé. De même, les tests manuels ne remplacent pas une validation complète de la fermeture des processus dans toutes les situations.

## 7. Résultats, contributions et intérêt de la démarche

Nous disposons de deux chaînes fonctionnelles, conservées dans le même dépôt privé et lançables chacune depuis un terminal. Les tests ont confirmé les mouvements élémentaires et plusieurs comportements d'arrêt. Les résultats numériques et leurs conditions de validité sont rassemblés dans [VALIDATION.md](VALIDATION.md).

L'apport du projet se situe dans l'intégration : adaptation du modèle à une géométrie de catamaran, cohérence des paramètres, génération du monde aquatique, contrôleur de poussées, automatisation des lancements, isolation des environnements, préparation Xbox et tests. Les systèmes physiques génériques et le contrôleur différentiel restent des dépendances amont, identifiées dans [PROVENANCE.md](PROVENANCE.md).

Le développement a été réalisé avec l'assistance d'un agent de programmation, à partir des objectifs et clarifications du projet. Cette documentation explicite les choix et les hypothèses pour que l'équipe puisse les comprendre, les vérifier et les reprendre. Nous n'attribuons pas au projet la conception des composants ROS/Gazebo réutilisés.

## 8. Limites et prochaines étapes

La version aquatique est actuellement un bassin d'eau calme : **aucune houle animée, aucun sillage ni éclaboussure n'a été ajouté**. La demande d'un léger mouvement de surface reste une évolution à réaliser ; elle ne doit pas être présentée comme une fonctionnalité acquise.

Les prochaines étapes techniques sont la validation de la manette Xbox physique, la mesure de la masse et du centre de gravité, le renseignement des courbes de poussée des moteurs et l'identification de la résistance à partir d'essais. Il faudra ensuite préparer l'interface Arduino/ESP32–ESC et les modes de commande du bateau réel. Les caméras fonctionnelles, le GPS, les trajets autonomes et l'évitement d'obstacles ne sont pas encore développés dans ce dépôt.

Pour améliorer la fidélité, les comparaisons simulation/essais devront porter sur des mesures définies : vitesse stabilisée, réponse à un échelon, temps de ralentissement, rayon de virage et assiette en charge. Cette calibration donnera une portée physique aux paramètres qui sont aujourd'hui des valeurs d'exemple.
