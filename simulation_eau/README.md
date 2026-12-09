# SEALUG — simulation aquatique (ROS 2 Humble / Gazebo Fortress)

Deuxième simulation indépendante, dans le même dépôt. Aucun moteur réel n'est commandé. Le modèle utilise deux propulseurs Gazebo, la flottabilité à l'interface eau/air et un amortissement hydrodynamique, sans roues cachées.

## Démarrage avec deux terminaux

Depuis la racine du dépôt :

```bash
./simulation_eau/demarrer.sh
```

Gazebo s'ouvre puis un deuxième terminal affiche les commandes (GNOME Terminal ou xterm requis). Garder ce deuxième terminal sélectionné pour piloter. Marques rouges = avant. `i` avance, `,` recule, `j` / `l` pivotent, `u` / `o` avancent en tournant, `k` coupe les poussées, `q` / `z` modifient la consigne. Ctrl+C dans le premier terminal ou la fermeture du deuxième ferme cette session.

**Dans l'eau, couper les poussées n'arrête pas instantanément le bateau** : la résistance de l'eau dissipe progressivement son élan. La commande revient à zéro après 0,4 s sans touche ; le contrôleur coupe aussi les poussées après 0,5 s sans commande ou sans odométrie récente.

Les valeurs demandées au clavier sont limitées par `control.max_speed_m_s` et `control.max_yaw_rad_s`. Les forces sont limitées par les paramètres des propulseurs. La vitesse initiale du clavier est 0,1 m/s ; la rotation initiale 0,5 rad/s.

## Paramètres à remplacer avec les vrais composants

Modifier `simulation_eau/parametres.yaml`, puis relancer la simulation.

| Groupe | Données à fournir plus tard |
|---|---|
| `geometry` | Dimensions et entraxe des flotteurs, enveloppe du bateau |
| `mass` | Masse totale chargée, masse des hélices, centre de gravité, inerties si connues |
| `water` | Masse volumique et courant constant |
| `thrusters` | Position, entraxe des moteurs, diamètre, poussées maximales avant/arrière, coefficient d'hélice et montée en poussée |
| `drag` | Résistance à l'avancement et à la rotation, à identifier par essais |
| `control` | Gains de vitesse, limites de consigne et délais de coupure |

**Hypothèses initiales :** bateau de 28 × 20 × 10,5 cm, masse totale **0,35 kg**, deux poussées de **±0,5 N**, eau douce calme. Ces valeurs sont des exemples de fonctionnement, pas les performances annoncées de vos composants. Les deux flotteurs de 26 × 5 × 4 cm représentent environ 1,04 litre, soit environ 1,04 kg de déplacement maximal dans l'eau douce, flotteurs totalement immergés (hors autres volumes). Le générateur signale si la masse dépasse cette capacité des flotteurs seuls.

La masse totale inclut les deux petites masses des hélices. L'inertie automatique représente approximativement le corps principal ; on peut renseigner ses trois valeurs diagonales explicitement. Une batterie différente change la masse et son emplacement peut changer le centre de gravité.

**Sens des hélices :** avec une paire d'hélices à pas opposés (gauche/droite), les deux hélices tournent en sens inverses l'une de l'autre pour avancer, tout en poussant toutes les deux le bateau vers l'avant. Pour reculer, chacune inverse son sens de rotation. Les sens se comparent depuis le même point de vue. Cette description concerne le montage à hélices contrarotatives ; le modèle actuel applique les poussées en newtons et ne représente pas la géométrie du pas des pales.

Le plugin reçoit des **forces en newtons** ; le coefficient d'hélice sert ici à calculer sa rotation visuelle à partir de la force. Cette version ne simule pas les PWM, les ESC, la consommation, les tensions ni la décharge d'une batterie. La poussée limite doit être réglée d'après des mesures ou une fiche de propulseur adaptée à la tension utilisée ; la puissance électrique seule ne suffit pas.

## Modèle physique et limites

- Gravité et mouvements physiques en 3D ; eau sous `z = 0`, air au-dessus.
- Poussée d'Archimède appliquée aux volumes de collision immergés. Les flotteurs sont subdivisés en tranches pour représenter leur couple de rappel sur Fortress.
- Deux forces appliquées aux propulseurs gauche et droit, qui font réellement avancer et pivoter le bateau.
- Résistance linéaire et quadratique sur les six axes. Les valeurs sont constantes, sans recalcul de la surface mouillée selon l'immersion.
- Surface bleue uniquement visuelle : aucune collision qui soutiendrait artificiellement le bateau. Un fond solide se trouve un mètre plus bas.
- Eau calme : pas de vagues, embruns ni simulation détaillée de l'écoulement. Ce modèle ne prédit pas encore les performances du prototype.
- Les formes des flotteurs et du boîtier sont des boîtes ; les détails mécaniques et le placement précis des futurs composants seront ajustés ensuite.

Le contrôleur reçoit une consigne de vitesse et utilise une correction proportionnelle avec compensation de résistance pour calculer une force totale et un couple. Il répartit ces efforts entre les deux propulseurs, puis limite les forces. Le capteur de retour est l'odométrie parfaite de Gazebo, sans bruit ni GPS simulé.

## Interfaces ROS 2

Domaine `45`, partition Gazebo `sealug_eau`, distincts de la simulation terrestre.

| Topic | Type | Sens |
|---|---|---|
| `/sealug_eau/cmd_vel` | `geometry_msgs/msg/Twist` | Consigne avance `linear.x` (m/s), rotation `angular.z` (rad/s) |
| `/sealug_eau/left_thrust` | `std_msgs/msg/Float64` | Poussée gauche (N) |
| `/sealug_eau/right_thrust` | `std_msgs/msg/Float64` | Poussée droite (N) |
| `/sealug_eau/odom` | `nav_msgs/msg/Odometry` | Position, orientation et vitesses du simulateur |

## Test automatique

Fermer la télécommande avant le test pour ne pas envoyer des ordres concurrents. Dans un premier terminal :

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=45 IGN_PARTITION=sealug_eau
ros2 launch "$PWD/simulation_eau/simulation.launch.py" headless:=true
```

Puis, depuis la racine du dépôt, dans un second terminal :

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=45 IGN_PARTITION=sealug_eau
python3 simulation_eau/verifier.py
```

Le test vérifie la stabilité au repos, l'avance, le recul, la rotation, la coupure en absence de commandes et l'amortissement de la rotation. Il est calibré pour les paramètres d'exemple et devra être adapté si vous changez radicalement les caractéristiques.

## Fichiers et dépendances

- `generer_monde.py` : génère le SDF depuis le YAML, avec validation des paramètres.
- `controle_propulseurs.py` : nœud ROS 2 de commande des propulseurs.
- `simulation.launch.py` : Gazebo, pont ROS/Gazebo et contrôleur.
- `demarrer.sh` : simulation et ouverture du terminal de pilotage séparé.
- `piloter.sh` : environnement ROS et télécommande du deuxième terminal.
- `parametres.yaml` : configuration physique et commande.
- `verifier.py` : test d'intégration physique.

Utilise les paquets déjà installés : ROS 2 Humble, `ros-humble-ros-gz`, `ros-humble-teleop-twist-keyboard`, `python3-yaml` et les systèmes natifs de Gazebo Fortress. Aucun téléchargement de modèle n'est requis. Le monde généré est temporaire ; le journal est dans `simulation_eau/log/simulation.log`.

Références techniques : [Thruster Fortress](https://gazebosim.org/api/gazebo/6/classignition_1_1gazebo_1_1systems_1_1Thruster.html), [Hydrodynamics Fortress](https://gazebosim.org/api/gazebo/6/classignition_1_1gazebo_1_1systems_1_1Hydrodynamics.html), et l'exemple `graded_buoyancy.sdf` fourni avec Gazebo Fortress.

## Pilotage par la brique Xbox

```bash
./simulation_eau/demarrer.sh --manette
```

L'adaptateur est isolé dans `pilotage_manette/` et conserve le même contrôleur aquatique. Voir le [guide Xbox](../docs/MANETTE_XBOX.md) et l'[architecture](../docs/ARCHITECTURE.md).
