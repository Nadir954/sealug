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

Les valeurs dans `config/dimensions.yaml` sont un **exemple choisi pour la simulation**, conformément à la demande : le texte et le croquis du document partagé ne contiennent pas de cotes finales du bateau.

Valeurs initiales : flotteurs de 160 × 26 × 22 cm, entraxe 86 cm (largeur totale des flotteurs 112 cm), pont de 95 × 80 × 7 cm, boîtier de 40 × 34 × 23 cm. Les accessoires décoratifs débordent légèrement de cette enveloppe.

Modifier ce fichier en **mètres**, puis relancer. L'entraxe et le rayon des roues sont automatiquement reportés dans la configuration du contrôleur. Les masses et les inerties sont des approximations de simulation, pas des mesures du prototype. Après une modification importante des dimensions, il faut aussi adapter les positions des supports et les inerties dans le Xacro.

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
