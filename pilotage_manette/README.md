# Brique de pilotage Xbox

Source de commandes indépendante des simulations. Entrée : `/sealug/joy` (`sensor_msgs/msg/Joy`). Sortie : `geometry_msgs/msg/Twist` sur un topic choisi au lancement.

- [Guide de connexion et calibration](../docs/MANETTE_XBOX.md)
- [Architecture et interfaces](../docs/ARCHITECTURE.md)
- [Validation logicielle et limites](../docs/VALIDATION.md)

## Depuis la racine du dépôt

```bash
./simulation_terre/demarrer.sh --manette
# ou
./simulation_eau/demarrer.sh --manette
```

Pour lancer uniquement cette brique, dans le domaine ROS voulu :

```bash
source /opt/ros/humble/setup.bash
ros2 launch "$PWD/pilotage_manette/launch/manette.launch.py" cmd_topic:=/sealug/test_cmd_vel
```

Configuration : `config/manette_xbox.yaml`. Stick gauche pour avancer et tourner, maintien LB obligatoire, A pour arrêter la consigne. Relâcher LB avant la première autorisation et après perte de messages. Les tests ROS synthétiques passent ; l'essai avec une manette physique reste à réaliser.

Le pilote matériel provient de [ros-drivers/joystick_drivers](https://github.com/ros-drivers/joystick_drivers/tree/ros2/joy). L'adaptateur, les règles d'autorisation et les tests sont propres à SEALUG.

La marche arrière est bloquée : tirer le stick vers soi met l'avance à zéro. La rotation reste disponible. Ce blocage concerne la consigne de déplacement de la manette, pas les poussées individuelles des propulseurs ni le pilotage clavier.
