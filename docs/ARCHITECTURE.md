# Organisation en briques

## Principe

Le dépôt sépare la source de commandes des deux environnements physiques. Les briques échangent des messages ROS 2 ; elles ne partagent pas de calcul de dynamique. Cette séparation permet d'utiliser la même Xbox pour le sol ou l'eau, sans dupliquer la logique du stick et des boutons.

```mermaid
flowchart TB
    X[pilotage_manette<br/>Xbox → Joy → Twist]
    K[Clavier standard<br/>teleop_twist_keyboard]
    X --> T[simulation_terre<br/>Twist → roues cachées]
    X --> E[simulation_eau<br/>Twist → poussées]
    K --> T
    K --> E
    T --> G1[Gazebo Fortress<br/>sol et contacts]
    E --> G2[Gazebo Fortress<br/>flottabilité et résistance]
```

Il s'agit d'alternatives de pilotage : le dépôt ne fournit pas encore de multiplexeur capable d'arbitrer plusieurs commandes simultanées.

## Arborescence

```text
sealug/
├── CMakeLists.txt                 # Installation ROS du modèle terrestre
├── package.xml                   # Dépendances du paquet
├── simulation_terre/
│   ├── README.md
│   ├── demarrer.sh
│   ├── verifier.py
│   ├── config/                   # Dimensions et contrôleurs
│   ├── launch/                   # Lancement du robot terrestre
│   └── urdf/                     # Modèle Xacro
├── simulation_eau/
│   ├── README.md
│   ├── demarrer.sh
│   ├── parametres.yaml
│   ├── generer_monde.py
│   ├── controle_propulseurs.py
│   ├── simulation.launch.py
│   └── verifier.py
├── pilotage_manette/
│   ├── README.md
│   ├── config/manette_xbox.yaml
│   ├── launch/manette.launch.py
│   ├── scripts/pilotage_manette.py
│   └── tests/test_manette.py
├── scripts/
│   ├── demarrer.sh               # Relais de compatibilité vers simulation_terre
│   └── arreter.py                # Utilitaire partagé d'arrêt des descendants
└── docs/                         # Rapport et procédures transversales
```

Les dossiers `build/`, `install/`, `log/` et les caches Python sont générés localement et ne sont pas versionnés.

## Contrats d'interface

| Brique | Entrée | Sortie | Paramètres |
|---|---|---|---|
| Pilotage Xbox | `/sealug/joy`, `sensor_msgs/msg/Joy` | Topic `Twist` passé par `cmd_topic` | Profil, axes, boutons, signes, échelles et délais |
| Terre | `/propulsion/cmd_vel_unstamped`, `geometry_msgs/msg/Twist` | `/propulsion/odom`, `/joint_states` | Dimensions, contrôleur différentiel |
| Eau | `/sealug_eau/cmd_vel`, `geometry_msgs/msg/Twist` | `/sealug_eau/odom`, poussées gauche/droite | Géométrie, masses, eau, propulseurs et commande |

Les conventions sont communes : axe x vers l'avant, y vers la gauche, z vers le haut ; `linear.x` en m/s et `angular.z` en rad/s, positif pour un virage à gauche. Les poussées aquatiques sont exprimées en newtons.

## Lancements

```bash
./simulation_terre/demarrer.sh
./simulation_terre/demarrer.sh --manette
./simulation_eau/demarrer.sh
./simulation_eau/demarrer.sh --manette
```

L'ancien `./scripts/demarrer.sh` reste un relais pour la version terrestre. La construction `colcon` se fait depuis la racine : le paquet s'appelle toujours `sealug`. CMake installe les dossiers terrestres sous les noms `urdf`, `config` et `launch` dans le partage ROS du paquet ; le code de lancement continue donc à retrouver ses ressources par `get_package_share_directory('sealug')`.

La brique Xbox est indépendante de cette installation : elle se lance depuis ses chemins source. Elle peut être réutilisée seule avec un autre topic `cmd_topic`, dans le domaine ROS du système à piloter. La version aquatique se lance également depuis ses sources et génère son monde SDF temporaire.

## Isolation et arrêt

Les versions terre et eau utilisent respectivement les domaines ROS 42 et 45, et les partitions Gazebo `sealug` et `sealug_eau`. La brique Xbox hérite du domaine du script qui la lance. Le domaine 47 est réservé par convention aux tests synthétiques Xbox ; le domaine 48 peut servir à sa calibration sans simulation.

Le maintien LB et les délais de la brique Xbox agissent sur les consignes. Les contrôleurs ont leurs propres comportements d'arrêt. L'utilitaire partagé `scripts/arreter.py` concerne le cycle de vie des processus locaux ; il n'intervient pas dans la commande des propulseurs.
