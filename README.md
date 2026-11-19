# SEALUG — catamaran sur sol plat

Simulation ROS2 **Humble** / Gazebo **Fortress**, pour Ubuntu 22.04.
Deux flotteurs bleus, pont, boîtier électronique, caméra décorative et deux propulseurs décoratifs. Les marques rouges indiquent l'avant. Deux roues sans rendu visuel assurent le déplacement différentiel ; une petite bille sans rendu soutient l'avant.

Le modèle sert à tester les commandes et la logique de navigation. Il ne simule ni eau, ni flottabilité, ni hydrodynamique. La caméra est une forme visuelle, sans flux vidéo.

## Démarrer et piloter dans un seul terminal

Depuis le dossier du dépôt :

```bash
./scripts/demarrer.sh
```

Le script compile le paquet, ouvre Gazebo, attend le contrôleur puis lance la télécommande dans le même terminal. Garder ce terminal sélectionné pour piloter.

| Touche | Action |
|---|---|
| `i` | Avancer |
| `,` | Reculer |
| `j` / `l` | Tourner gauche / droite |
| `u` / `o` | Avancer en tournant |
| `k` | Arrêter |
| `q` / `z` | Augmenter / diminuer les vitesses demandées |
| Ctrl+C | Fermer le pilotage et la simulation lancée par le script |

Les commandes sont répétées à 10 Hz et reviennent à zéro après 0,6 s sans touche. Le contrôleur coupe sa consigne après 0,5 s sans message. Les limites de vitesse linéaire et angulaire sont désactivées, conformément au réglage demandé ; l'accélération reste limitée. La physique peut devenir irréaliste à des vitesses élevées.

Le domaine ROS `42` et la partition Gazebo `sealug` isolent ce projet de l'ancienne démonstration.

## Dimensions

Dimensions totales : **28 cm de longueur × 20 cm de largeur × 10,5 cm de hauteur**, du sol au sommet du boîtier, propulseurs décoratifs inclus dans la longueur.

Flotteurs : 26 × 5 × 4 cm, entraxe 15 cm ; pont : 18 × 16 × 0,5 cm ; boîtier : 8 × 7 × 5 cm. Les roues cachées ont un rayon de 1,5 cm. La vitesse initiale du clavier est de 0,1 m/s.

Les masses sont des hypothèses pour la simulation (environ 0,94 kg au total), pas des mesures du prototype. Les dimensions sont regroupées dans `config/dimensions.yaml` ; les positions des accessoires sont dans le Xacro. L'entraxe et le rayon sont reportés automatiquement au contrôleur.

## Interfaces ROS2

- `/propulsion/cmd_vel_unstamped` : `geometry_msgs/msg/Twist` (`linear.x` en m/s et `angular.z` en rad/s).
- `/propulsion/odom` : odométrie simulée.
- `/joint_states` : positions et vitesses des roues cachées.
- `/clock` : temps simulé.

La commande différentielle correspond à `v_gauche = v - omega × entraxe / 2` et `v_droite = v + omega × entraxe / 2`. Le contrôleur convertit ensuite ces vitesses en vitesses de rotation des roues. Pour le bateau réel, un autre composant devra convertir les ordres en commandes ESC ; ce dépôt ne pilote aucun matériel.

## Test d'intégration

Avec la simulation ouverte, arrêter temporairement la télécommande avant de lancer le test depuis un deuxième terminal :

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=42 IGN_PARTITION=sealug
python3 scripts/verifier.py
```

Le test commande une avance et une rotation puis confirme l'arrêt à partir de l'odométrie. Journal du lancement normal : `log/simulation.log`.

## Dépendances

Déjà installées sur le poste préparé : `ros-humble-desktop`, `ros-humble-ros-gz`, `ros-humble-gz-ros2-control`, `ros-humble-ros2-controllers`, `ros-humble-xacro`, `ros-humble-teleop-twist-keyboard`, `python3-colcon-common-extensions` et `python3-yaml`.

## Fichiers

- `urdf/catamaran.urdf.xacro` : géométrie et articulations.
- `config/dimensions.yaml` : cotes à renseigner.
- `config/controllers.yaml` : réglages de propulsion.
- `launch/simulation.launch.py` : lancement du modèle et des contrôleurs.
- `scripts/demarrer.sh` : simulation et pilotage dans un terminal.
- `scripts/verifier.py` : test des mouvements.

## Deuxième simulation : eau, flottabilité et propulseurs

Le dossier [`simulation_eau/`](simulation_eau/README.md) contient une version aquatique indépendante, sans roues, avec ses propres paramètres provisoires.

```bash
./simulation_eau/demarrer.sh
```

Les futurs composants se renseignent dans `simulation_eau/parametres.yaml`. La simulation terrestre existante se lance toujours avec `./scripts/demarrer.sh`.
