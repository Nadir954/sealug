# Provenance des composants et contributions propres à SEALUG

## 1. Principe d'attribution

SEALUG assemble des composants ROS 2 et Gazebo existants et du code spécifique au projet. Les paquets amont ont été installés depuis les dépôts ; leurs algorithmes n'ont pas été réécrits. Les liens ci-dessous indiquent leur code source, pas des sous-modules Git présents dans notre dépôt.

La simulation aquatique n'est pas un fork de VRX. Elle a été générée pour ce projet avec les systèmes natifs de Fortress. VRX et `asv_wave_sim` ont été évoqués comme références possibles ; aucun des deux n'est une dépendance actuelle.

## 2. Composants amont effectivement utilisés

| Composant | Origine et emplacement | Utilisation dans SEALUG |
|---|---|---|
| `diff_drive_controller` | [ros-controls/ros2_controllers, branche humble](https://github.com/ros-controls/ros2_controllers/tree/humble/diff_drive_controller) | Conversion des vitesses du modèle terrestre en vitesses de roues |
| `gz_ros2_control` | [ros-controls/gz_ros2_control, branche humble](https://github.com/ros-controls/gz_ros2_control/tree/humble/gz_ros2_control) | Liaison entre ros2_control et les articulations simulées |
| Exemple différentiel | [gz_ros2_control_demos](https://github.com/ros-controls/gz_ros2_control/tree/humble/gz_ros2_control_demos), notamment `launch/diff_drive_example.launch.py`, `urdf/test_diff_drive.xacro.urdf` et `config/diff_drive_controller.yaml` | Point de départ de l'architecture terrestre et de son intégration |
| Flottabilité | [gazebosim/gz-sim, ign-gazebo6, src/systems/buoyancy](https://github.com/gazebosim/gz-sim/tree/ign-gazebo6/src/systems/buoyancy) | Efforts liés aux volumes immergés à l'interface eau/air |
| Hydrodynamique | [src/systems/hydrodynamics](https://github.com/gazebosim/gz-sim/tree/ign-gazebo6/src/systems/hydrodynamics) | Résistance linéaire et quadratique |
| Propulseurs | [src/systems/thruster](https://github.com/gazebosim/gz-sim/tree/ign-gazebo6/src/systems/thruster) | Application des poussées en newtons et rotation des hélices |
| Odométrie du modèle aquatique | [src/systems/odometry_publisher](https://github.com/gazebosim/gz-sim/tree/ign-gazebo6/src/systems/odometry_publisher) | Retour parfait du simulateur pour la commande et les tests |
| Interface eau/air | [examples/worlds/graded_buoyancy.sdf](https://github.com/gazebosim/gz-sim/blob/ign-gazebo6/examples/worlds/graded_buoyancy.sdf) | Référence pour la configuration des densités et de la surface visuelle |
| Exemple de propulsion aquatique | [examples/worlds/auv_controls.sdf](https://github.com/gazebosim/gz-sim/blob/ign-gazebo6/examples/worlds/auv_controls.sdf) | Référence de configuration des plugins maritimes de Fortress |
| Pont ROS/Gazebo | [gazebosim/ros_gz, branche humble](https://github.com/gazebosim/ros_gz/tree/humble) | Conversion des commandes et retours entre les transports ROS et Gazebo |
| Clavier | [ros2/teleop_twist_keyboard](https://github.com/ros2/teleop_twist_keyboard) | Production de `Twist` par les touches |
| Manette | [ros-drivers/joystick_drivers, joy](https://github.com/ros-drivers/joystick_drivers/tree/ros2/joy) | Lecture Xbox via `game_controller_node` et SDL2 |
| Description du robot | [ros/xacro](https://github.com/ros/xacro) et [ros/robot_state_publisher](https://github.com/ros/robot_state_publisher) | Génération URDF et publication de l'état cinématique terrestre |
| Configuration des dépôts | [ros-infrastructure/ros-apt-source, version 1.3.0](https://github.com/ros-infrastructure/ros-apt-source/releases/tag/1.3.0) | Configuration du dépôt APT ROS 2 sur Ubuntu Jammy |

Les noms historiques `ignition-gazebo-*` et `ignition::gazebo::systems::*` apparaissent dans le SDF parce que le projet cible Fortress. Le dépôt amont s'appelle aujourd'hui `gz-sim` ; ce changement de nom ne transforme pas ces composants en plugins propres à SEALUG.

## 3. Ce qui a été ajouté ou adapté pour le projet

| Brique | Travail spécifique |
|---|---|
| `simulation_terre/` | Apparence du catamaran, géométrie à 28 × 20 × 10,5 cm, roues sans rendu visuel, supports, inerties approximatives, paramètres de contrôle et lancement adapté |
| `simulation_eau/` | Générateur SDF paramétrique, bassin local, placement des propulseurs, répartition de la flottabilité par tranches et configuration des systèmes physiques |
| Contrôle aquatique | Nœud Python de correction des vitesses, compensation des résistances, mixage des forces, saturation, rampe et coupure des commandes |
| `pilotage_manette/` | Adaptateur `Joy → Twist`, profil Xbox configurable, zone morte, maintien de LB, arrêt A, délai de perte de messages et réautorisation explicite |
| Exploitation | Scripts pour lancer simulation et pilotage dans un terminal, attente des composants, isolation des transports et arrêt des descendants |
| Validation | Tests physiques terre/eau, vérification géométrique réalisée pendant le développement et test ROS de la manette sans matériel |
| Documentation | Rapport, installation, provenance, décisions, interfaces et procédures de reprise par l'équipe |

« Ajouté pour le projet » décrit le code d'intégration et de commande présent dans ce dépôt, élaboré avec assistance de programmation. Cela ne signifie pas que les principes de cinématique différentielle, de poussée d'Archimède ou de commande proportionnelle sont des inventions du projet.

## 4. Traçabilité historique

Les commits suivants permettent de retrouver les principales étapes avant la réorganisation en briques :

| Commit | Étape |
|---|---|
| `d0731de` | Première simulation terrestre et commande clavier |
| `9b15ff8` | Documentation des dimensions d'exemple |
| `ebe9705` | Traitement des processus Gazebo détachés |
| `b874984` | Redimensionnement à 28 × 20 × 10,5 cm |
| `36b2fd5` | Ajout de la version aquatique paramétrable |

Les fichiers ont ensuite été regroupés en briques pour distinguer le véhicule, le milieu et la source de commandes. L'historique Git conserve les versions précédentes.

## 5. Licences et redistribution

Les dépendances conservent leurs licences respectives, consultables dans leurs dépôts et les paquets installés. Le paquet SEALUG est actuellement déclaré `UNLICENSED` dans `package.xml` : il ne faut pas en déduire une licence de redistribution publique. Avant une publication publique ou une reprise de code amont supplémentaire, l'équipe devra choisir la licence du projet et vérifier les notices applicables. Cette documentation assure l'attribution technique ; elle ne remplace pas cette vérification.
